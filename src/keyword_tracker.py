"""
keyword_tracker.py — pulls google trends data for target keyword and related terms.
"""

import pandas as pd
import matplotlib.pyplot as plt
from pytrends.request import TrendReq
from pathlib import Path
from dotenv import load_dotenv
import os
import time

load_dotenv()

TARGET_KEYWORD = os.getenv("TARGET_KEYWORD", "your target keyword")
OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)
(OUTPUT_DIR / "visualizations").mkdir(exist_ok=True)


def get_interest_over_time(keyword: str) -> pd.DataFrame:
    pytrends = TrendReq(hl="en-US", tz=360)
    pytrends.build_payload([keyword], cat=0, timeframe="today 12-m")
    df = pytrends.interest_over_time()
    return df


def get_related_queries(keyword: str) -> dict:
    pytrends = TrendReq(hl="en-US", tz=360)
    pytrends.build_payload([keyword], cat=0, timeframe="today 12-m")
    related = pytrends.related_queries()
    return {
        "top": related[keyword]["top"],
        "rising": related[keyword]["rising"],
    }


def get_regional_interest(keyword: str) -> pd.DataFrame:
    pytrends = TrendReq(hl="en-US", tz=360)
    pytrends.build_payload([keyword], cat=0, timeframe="today 12-m", geo="US")
    return pytrends.interest_by_region(resolution="REGION", inc_low_vol=True)


def plot_trend(df: pd.DataFrame, keyword: str):
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(df.index, df[keyword], color="#4F8EF7", linewidth=2)
    ax.fill_between(df.index, df[keyword], alpha=0.15, color="#4F8EF7")
    ax.set_title(f'Search Interest Over Time — "{keyword}"')
    ax.set_ylabel("Relative Interest (0–100)")
    ax.set_xlabel("Date")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "visualizations/keyword_trend.png", dpi=150)
    plt.close()
    print("  ✓ Saved keyword_trend.png")


if __name__ == "__main__":
    print(f"📈 Fetching keyword data for: '{TARGET_KEYWORD}'\n")

    try:
        print("Fetching interest over time...")
        trend_df = get_interest_over_time(TARGET_KEYWORD)
        trend_df.to_csv(OUTPUT_DIR / "keyword_trend.csv")
        plot_trend(trend_df, TARGET_KEYWORD)

        time.sleep(2)  

        print("Fetching related queries...")
        related = get_related_queries(TARGET_KEYWORD)
        if related["top"] is not None:
            related["top"].to_csv(OUTPUT_DIR / "related_queries_top.csv", index=False)
            print("  ✓ Saved related_queries_top.csv")
        if related["rising"] is not None:
            related["rising"].to_csv(OUTPUT_DIR / "related_queries_rising.csv", index=False)
            print("  ✓ Saved related_queries_rising.csv")

        print("\n✅ Keyword tracking complete.")

    except Exception as e:
        print(f"⚠ Error fetching trends data: {e}")
        print("  (Google Trends may rate-limit requests. Try again in a few minutes.)")
