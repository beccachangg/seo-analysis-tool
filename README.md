# 🔍 SEO & Content Analysis Tool

> scrape, analyze, and benchmark competitor content to uncover ranking patterns and content gaps in any niche.

---

## 📁 project structure

```
seo-analysis-tool/
├── README.md               ← you are here
├── requirements.txt        ← python dependencies
├── .env.example            ← API key template
├── src/
│   ├── scraper.py          ← page scraping logic
│   ├── analyzer.py         ← NLP & content analysis
│   ├── keyword_tracker.py  ← keyword/trend data
│   └── report.py           ← case study generator
├── data/
│   └── urls.txt            ← your competitor URLs
└── output/
    └── (generated reports go here)
```

---

## how to download and use

### 1. clone & install

```bash
git clone https://github.com/yourname/seo-analysis-tool
cd seo-analysis-tool
pip install -r requirements.txt
```

### 2. add your API Keys

```bash
cp .env.example .env
# then edit .env with your keys
```

### 3. add competitor uRLs

edit `data/urls.txt` — one URL per line:

```
https://competitor-one.com/blog/target-keyword
https://competitor-two.com/article/target-keyword
https://competitor-three.com/guide/target-keyword
```

### 4. run the tool

```bash
# scrape + analyze all URLs
python src/scraper.py

# run content analysis
python src/analyzer.py

# pull keyword trend data
python src/keyword_tracker.py

# generate the case study report
python src/report.py
```

---

## ⚙️ configuration

| variable | description | required |
|---|---|---|
| `SERPAPI_KEY` | SerpAPI key for SERP scraping | optional |
| `TARGET_KEYWORD` | primary keyword to analyze | yes |
| `NICHE` | your niche label (for report) | yes |
| `OUTPUT_FORMAT` | `markdown`, `html`, or `pdf` | yes |

---

## 🧠 what it analyzes

### content metrics
- **word count** per page
- **readability score** (Flesch-Kincaid)
- **keyword density** for target + related terms
- **heading structure** (H1 / H2 / H3 distribution)
- **internal link count**

### SEO signals
- title tag & meta description length
- keyword placement (title, H1, first 100 words)
- page structure patterns across top rankers

### competitive intelligence
- topic clusters shared across top-ranking pages
- content gaps — subtopics your competitors cover that you don't
- TF-IDF scoring to identify uniquely important terms

---

## 📊 example output

after running the tool, your `/output` folder will contain:

```
output/
├── raw_data.csv           ← scraped metrics for all URLs
├── tfidf_scores.csv       ← term importance rankings
├── visualizations/
│   ├── word_count_chart.png
│   ├── readability_scatter.png
│   └── keyword_density_heatmap.png
└── case_study.md          ← the final write-up
```

---

## 📝 case study template

the `report.py` script auto-generates a case study in this format:

```
1. problem statement
2. methodology
3. key findings  (data-backed, 3–5 insights)
4. content gap analysis
5. recommendations
6. appendix (raw data tables)
```

---

## 🗺️ roadmap

- [ ] SerpAPI integration for live ranking data
- [ ] Automated weekly reports via email
- [ ] SERP feature tracker (snippets, PAA boxes)
- [ ] Sentiment analysis on niche comments/reviews
- [ ] Streamlit dashboard for visual exploration

---

## 📦 dependencies

see `requirements.txt`. Key libraries:

| library | purpose |
|---|---|
| `requests` + `beautifulsoup4` | web scraping |
| `playwright` | JS-heavy site scraping |
| `spacy` / `nltk` | NLP processing |
| `textstat` | readability scoring |
| `scikit-learn` | TF-IDF analysis |
| `pandas` | data wrangling |
| `matplotlib` / `seaborn` | visualizations |
| `pytrends` | google trends data |
| `python-dotenv` | environment variables |

---

## 🎯 portfolio notes

this project is designed to demonstrate skills relevant to **product marketing and growth roles**:

- data-driven content strategy
- competitive analysis methodology
- translating raw data into business recommendations

---
