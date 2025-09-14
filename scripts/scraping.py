import requests
import csv
import time
from datetime import datetime
import utils
USERNAME= utils.USERNAME
API_KEY= utils.API_KEY
OUTPUT_FILE = f"{USERNAME}_tweets.csv"
INCLUDE_REPLIES = False

BASE_URL = "https://api.twitterapi.io/twitter/user/last_tweets"
headers = {"X-API-Key": API_KEY}

def format_date(date_string):
    """Format Twitter date into readable format."""
    try:
        dt = datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        return dt.strftime("%B %d, %Y %I:%M %p")
    except Exception:
        return date_string

all_tweets = []
cursor = ""  # start from first page
page = 1

print("➡️ Querying tweets for user:", USERNAME)

while True:
    params = {
        "userName": USERNAME,   # use username instead of userId
        "cursor": cursor,
        "includeReplies": str(INCLUDE_REPLIES).lower()  # "true" or "false"
    }

    response = requests.get(BASE_URL, headers=headers, params=params)
    try:
        data = response.json()
    except Exception:
        print("❌ Could not decode response:", response.text[:300])
        break

    # Debug: show first part of raw response
    print(f"DEBUG Page {page} response keys: {list(data.keys())}")

    if data.get("status") != "success":
        print("❌ Error:", data.get("message", "Unknown error"))
        break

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
    if not cursor:
        print("⚠️ No cursor provided, stopping.")
        break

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
