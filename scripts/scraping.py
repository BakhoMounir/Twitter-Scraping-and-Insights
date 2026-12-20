import os
import re
import requests
import csv
import time
from datetime import datetime
from email.utils import parsedate_to_datetime

if os.getenv("EDA_X_PROVIDER") == "blipbird":
    USERNAME = os.getenv("EDA_X_USERNAME", "").strip().lstrip("@")
    API_KEY = os.getenv("BLIPBIRD_API_KEY", "").strip()
    if not re.fullmatch(r"[A-Za-z0-9_]{1,15}", USERNAME) or not API_KEY:
        raise SystemExit("Set EDA_X_USERNAME and BLIPBIRD_API_KEY before collecting posts.")
    BASE_URL = "https://api.blipbird.com/twitter/user/last_tweets"
else:
    import utils

    USERNAME = utils.USERNAME
    API_KEY = utils.API_KEY
    BASE_URL = "https://api.twitterapi.io/twitter/user/last_tweets"

OUTPUT_FILE = f"{USERNAME}_tweets.csv"
INCLUDE_REPLIES = False
headers = {"X-API-Key": API_KEY}

def format_date(date_string):
    """Format Twitter date into readable format."""
    try:
        try:
            dt = datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            dt = parsedate_to_datetime(date_string)
        return dt.strftime("%B %d, %Y %I:%M %p")
    except Exception:
        return date_string

all_tweets = []
cursor = ""  # start from first page
page = 1
seen_cursors = set()

print("➡️ Querying tweets for user:", USERNAME)

while True:
    params = {
        "userName": USERNAME,   # use username instead of userId
        "cursor": cursor,
        "includeReplies": str(INCLUDE_REPLIES).lower()  # "true" or "false"
    }

    # Do not overwrite a good CSV with partial results if a later page fails.
    response = requests.get(BASE_URL, headers=headers, params=params, timeout=30, allow_redirects=False)
    if response.status_code != 200:
        raise SystemExit(f"Timeline request failed (HTTP {response.status_code})")
    data = response.json()

    # Debug: show first part of raw response
    print(f"DEBUG Page {page} response keys: {list(data.keys())}")

    if data.get("status") != "success":
        raise SystemExit("Timeline API returned an error")

    # Some APIs nest tweets inside `data` → handle both cases
    tweets = data.get("tweets") or data.get("data", {}).get("tweets", [])

    if not tweets:
        print(f"⚠️ Page {page}: No tweets found, stopping.")
        break

    for tweet in tweets:
        all_tweets.append({
            "id": tweet.get("id", ""),
            "url": tweet.get("url", ""),
            "text": tweet.get("text", "").replace("\n", " "),  # keep CSV clean
            "retweetCount": tweet.get("retweetCount", 0),
            "replyCount": tweet.get("replyCount", 0),
            "likeCount": tweet.get("likeCount", 0),
            "quoteCount": tweet.get("quoteCount", 0),
            "viewCount": tweet.get("viewCount", 0),
            "createdAt": format_date(tweet.get("createdAt", "")),
            "lang": tweet.get("lang", "")
        })

    print(f"📄 Page {page}: fetched {len(tweets)} tweets, total so far = {len(all_tweets)}")

    # pagination check
    if not data.get("has_next_page"):
        print("✅ No more tweets available.")
        break

    cursor = data.get("next_cursor", "")
    if not cursor or cursor in seen_cursors:
        raise SystemExit("Invalid timeline cursor. Previous CSV left intact.")
    seen_cursors.add(cursor)

    page += 1
    time.sleep(1)  # polite delay to avoid rate limits

print(f"\n🎉 Done! Total tweets collected: {len(all_tweets)}")

# --- Save to CSV ---
if all_tweets:
    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=all_tweets[0].keys())
        writer.writeheader()
        writer.writerows(all_tweets)

    print(f"💾 Saved tweets to {OUTPUT_FILE}")
else:
    print("⚠️ No tweets to save.")
