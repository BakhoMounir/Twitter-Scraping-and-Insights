# Twitter EDA Project

This project demonstrates **exploratory data analysis (EDA)** on a Twitter user's tweets collected using [TwitterAPI.io](https://twitterapi.io/).

---

## Project Overview

### 1. Data Collection
- Used `TwitterAPI.io` to fetch tweets from a user account.
- Leveraged the **cursor** attribute to collect all tweets until the profile had no more tweets.
- Raw tweets were exported in **CSV** (`data/csv/`) and **Word** (`data/docx/`) formats.
- `scripts/scraping.py` handles tweet extraction and uses `scripts/utils.py` for API keys and username.

### 2. Data Cleaning
- Standardized language codes (`ar`, `en`, `Link`, `mention`).
- Extracted URLs from tweets and labeled mentions.
- Handled rare or malformed language entries.

### 3. Exploratory Data Analysis (EDA)
Performed in `notebooks/report.ipynb`:
- **Tweet Volume & Activity**
  - Tweets per day, hour, weekday, and month.
- **Content Analysis**
  - Tweets with vs. without links.
  - Mentions vs. non-mentions.
  - Tweet length distribution.
- **Engagement Analysis**
  - Average engagement by language.
  - Correlation between likes, retweets, replies, quotes, views, and total engagement.
  - Trends of engagement over time.
- **Visualizations**
  - Bar plots, line plots, scatter plots, pie charts, and heatmaps.

### 4. Tools & Libraries
- Python 3.x
- pandas, numpy, docx
- matplotlib, seaborn
- twitterapi.io
