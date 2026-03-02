"""
analyzer.py — NLP and content analysis: readability, keyword density, TF-IDF.
"""

import json
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import textstat
from sklearn.feature_extraction.text import TfidfVectorizer
from pathlib import Path
from dotenv import load_dotenv
import os

load_dotenv()

TARGET_KEYWORD = os.getenv("TARGET_KEYWORD", "your target keyword")
OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)
(OUTPUT_DIR / "visualizations").mkdir(exist_ok=True)


def load_data() -> list[dict]:
    with open(OUTPUT_DIR / "raw_data.json") as f:
        return [r for r in json.load(f) if r.get("status") == "success"]


def keyword_density(text: str, keyword: str) -> float:
    words = text.lower().split()
    kw_words = keyword.lower().split()
    count = sum(
        1 for i in range(len(words) - len(kw_words) + 1)
        if words[i:i+len(kw_words)] == kw_words
    )
    return round((count / len(words)) * 100, 2) if words else 0.0


def analyze_readability(pages: list[dict]) -> pd.DataFrame:
    rows = []
    for page in pages:
        text = page.get("body_text", "")
        rows.append({
            "url": page["url"],
            "flesch_reading_ease": textstat.flesch_reading_ease(text),
            "flesch_kincaid_grade": textstat.flesch_kincaid_grade(text),
            "smog_index": textstat.smog_index(text),
            "avg_sentence_length": textstat.avg_sentence_length(text),
        })
    return pd.DataFrame(rows)


def analyze_keywords(pages: list[dict]) -> pd.DataFrame:
    rows = []
    for page in pages:
        text = page.get("body_text", "")
        rows.append({
            "url": page["url"],
            "word_count": page.get("word_count", 0),
            "keyword_density": keyword_density(text, TARGET_KEYWORD),
            "keyword_in_title": TARGET_KEYWORD.lower() in page.get("title", "").lower(),
            "keyword_in_h1": any(
                TARGET_KEYWORD.lower() in h.lower()
                for h in page.get("h1_text", [])
            ),
        })
    return pd.DataFrame(rows)


def run_tfidf(pages: list[dict], top_n=20) -> pd.DataFrame:
    corpus = [p["body_text"] for p in pages]
    urls = [p["url"] for p in pages]

    vectorizer = TfidfVectorizer(
        stop_words="english",
        max_features=200,
        ngram_range=(1, 2)
    )
    tfidf_matrix = vectorizer.fit_transform(corpus)
    feature_names = vectorizer.get_feature_names_out()

    avg_scores = np.asarray(tfidf_matrix.mean(axis=0)).flatten()
    top_indices = avg_scores.argsort()[::-1][:top_n]

    df = pd.DataFrame({
        "term": feature_names[top_indices],
        "avg_tfidf_score": avg_scores[top_indices].round(4)
    })
    return df


def plot_word_counts(df: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(10, 5))
    labels = [u.split("/")[2] for u in df["url"]]
    ax.barh(labels, df["word_count"], color="#4F8EF7")
    ax.set_xlabel("Word Count")
    ax.set_title(f'Word Count by Page — Keyword: "{TARGET_KEYWORD}"')
    ax.axvline(df["word_count"].mean(), color="red", linestyle="--", label="Average")
    ax.legend()
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "visualizations/word_count_chart.png", dpi=150)
    plt.close()
    print("  ✓ Saved word_count_chart.png")


def plot_readability(read_df: pd.DataFrame, kw_df: pd.DataFrame):
    merged = read_df.merge(kw_df[["url", "word_count"]], on="url")
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.scatter(merged["word_count"], merged["flesch_reading_ease"],
               s=100, color="#F76F4F", edgecolors="black", linewidths=0.5)
    for _, row in merged.iterrows():
        ax.annotate(row["url"].split("/")[2], (row["word_count"], row["flesch_reading_ease"]),
                    fontsize=7, ha="right")
    ax.set_xlabel("Word Count")
    ax.set_ylabel("Flesch Reading Ease (higher = easier)")
    ax.set_title("Readability vs. Content Length")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "visualizations/readability_scatter.png", dpi=150)
    plt.close()
    print("  ✓ Saved readability_scatter.png")


def plot_tfidf(tfidf_df: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.barh(tfidf_df["term"][:15][::-1], tfidf_df["avg_tfidf_score"][:15][::-1], color="#6FCF97")
    ax.set_xlabel("Avg TF-IDF Score")
    ax.set_title("Top 15 Terms Across Competitor Pages (TF-IDF)")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "visualizations/tfidf_chart.png", dpi=150)
    plt.close()
    print("  ✓ Saved tfidf_chart.png")


if __name__ == "__main__":
    print("📊 Running Content Analysis...\n")

    pages = load_data()
    print(f"Analyzing {len(pages)} pages...\n")

    kw_df = analyze_keywords(pages)
    read_df = analyze_readability(pages)
    tfidf_df = run_tfidf(pages)

    kw_df.to_csv(OUTPUT_DIR / "keyword_analysis.csv", index=False)
    read_df.to_csv(OUTPUT_DIR / "readability_analysis.csv", index=False)
    tfidf_df.to_csv(OUTPUT_DIR / "tfidf_scores.csv", index=False)
    print("✓ CSVs saved.\n")

    print("Generating visualizations...")
    plot_word_counts(kw_df)
    plot_readability(read_df, kw_df)
    plot_tfidf(tfidf_df)

    print("\n✅ Analysis complete.")
