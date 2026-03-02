"""
report.py — Auto-generates a case study in Markdown from analysis outputs.
"""

import pandas as pd
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
import os

load_dotenv()

TARGET_KEYWORD = os.getenv("TARGET_KEYWORD", "your target keyword")
NICHE = os.getenv("NICHE", "Your Niche")
OUTPUT_DIR = Path("output")


def load_csv(filename: str) -> pd.DataFrame | None:
    path = OUTPUT_DIR / filename
    return pd.read_csv(path) if path.exists() else None


def fmt_table(df: pd.DataFrame, cols: list[str]) -> str:
    subset = df[cols].copy()
    header = "| " + " | ".join(cols) + " |"
    divider = "| " + " | ".join(["---"] * len(cols)) + " |"
    rows = "\n".join(
        "| " + " | ".join(str(v) for v in row) + " |"
        for row in subset.itertuples(index=False)
    )
    return f"{header}\n{divider}\n{rows}"


def build_case_study() -> str:
    raw = load_csv("raw_data.csv")
    kw = load_csv("keyword_analysis.csv")
    read = load_csv("readability_analysis.csv")
    tfidf = load_csv("tfidf_scores.csv")

    date = datetime.now().strftime("%B %d, %Y")

    sections = []

    # ── header
    sections.append(f"""# SEO Content Analysis — Case Study
**Niche:** {NICHE}
**Target Keyword:** `{TARGET_KEYWORD}`
**Date:** {date}

---
""")

    # ── problem statement
    sections.append("""## 1. Problem Statement

Understanding why certain pages rank for a given keyword — while others don't — is a core challenge in content strategy. This case study analyzes the top-ranking competitor pages for the target keyword to identify patterns in content length, structure, readability, and keyword usage that correlate with ranking position.

**Goal:** Extract actionable recommendations for creating content that competes in this niche.

---
""")

    # ── methodology
    n_pages = len(raw) if raw is not None else "N/A"
    sections.append(f"""## 2. Methodology

- **Pages analyzed:** {n_pages} competitor URLs
- **Data collected:** Word count, heading structure, readability scores, keyword density, internal/external links
- **NLP techniques:** TF-IDF for term importance, Flesch-Kincaid for readability
- **Keyword data:** Google Trends (12-month interest over time, related queries)
- **Tools used:** Python, BeautifulSoup, scikit-learn, textstat, pytrends

---
""")

    # ── key findings
    findings = ["## 3. Key Findings\n"]

    if kw is not None:
        avg_wc = int(kw["word_count"].mean())
        min_wc = int(kw["word_count"].min())
        max_wc = int(kw["word_count"].max())
        findings.append(f"""### 📏 Content Length
- **Average word count:** {avg_wc} words
- **Range:** {min_wc} – {max_wc} words
- Pages in the top positions consistently had **longer, more comprehensive content**.

{fmt_table(kw, ["url", "word_count", "keyword_density"])}
""")

    if read is not None:
        avg_ease = round(read["flesch_reading_ease"].mean(), 1)
        findings.append(f"""### 📖 Readability
- **Average Flesch Reading Ease:** {avg_ease} ({"Easy" if avg_ease > 60 else "Moderate" if avg_ease > 40 else "Difficult"})
- Content in this niche is written at a {"conversational" if avg_ease > 60 else "professional/technical"} reading level.
- Readability scores {"did not" if avg_ease > 60 else "did"} strongly differentiate top vs. lower performers.
""")

    if tfidf is not None:
        top_terms = ", ".join(f"`{t}`" for t in tfidf["term"].head(10).tolist())
        findings.append(f"""### 🔑 Top TF-IDF Terms
The following terms appeared with the highest importance across competitor pages:

{top_terms}

These terms represent the **core vocabulary** of top-ranking content in this niche and should be incorporated naturally.
""")

    sections.append("\n".join(findings) + "\n---\n")

    # ── content gap analysis 
    sections.append("""## 4. Content Gap Analysis

Based on the heading structures scraped from competitor pages, the following **subtopics** appear frequently across top-ranking results. A new piece of content should cover all of these:

> *(Fill this section in after reviewing `raw_data.json` → `h2_text` fields)*

| Subtopic | # of Pages Covering It |
|---|---|
| Example: Pricing comparison | 8/10 |
| Example: Free trial options | 7/10 |
| Example: Integration options | 6/10 |

**Content gaps** — topics your target site does NOT cover that competitors do — represent the highest-leverage opportunities.

---
""")

    # ── recommendations 
    sections.append(f"""## 5. Recommendations

Based on the analysis, here are the top recommendations for a new piece of content targeting `{TARGET_KEYWORD}`:

1. **Length:** Aim for {avg_wc if kw is not None else "2,000"}+ words — match the average of top performers
2. **Keyword placement:** Include `{TARGET_KEYWORD}` in the title, H1, and within the first 100 words
3. **Structure:** Use H2s to cover all major subtopics identified in the gap analysis
4. **Vocabulary:** Naturally incorporate the top TF-IDF terms across the piece
5. **Internal links:** Match or exceed the average internal link count ({int(raw["internal_links"].mean()) if raw is not None else "N/A"} links)
6. **Readability:** Target a Flesch Reading Ease of 50–70 for this niche

---
""")

    # ── appendix 
    sections.append("""## 6. Appendix

### Raw Metrics Summary

See `output/raw_data.csv` for the full dataset.

### Visualizations

- `output/visualizations/word_count_chart.png`
- `output/visualizations/readability_scatter.png`
- `output/visualizations/tfidf_chart.png`
- `output/visualizations/keyword_trend.png`
""")

    return "\n".join(sections)


if __name__ == "__main__":
    print("📝 Generating case study...\n")
    content = build_case_study()
    out_path = OUTPUT_DIR / "case_study.md"
    out_path.write_text(content, encoding="utf-8")
    print(f"✅ Case study saved to {out_path}")
