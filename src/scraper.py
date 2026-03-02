"""
scraper.py — Scrapes competitor pages and extracts SEO/content metrics.
"""

import requests
import pandas as pd
from bs4 import BeautifulSoup
from pathlib import Path
import time
import json

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}


def load_urls(filepath="data/urls.txt") -> list[str]:
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"URL file not found: {filepath}")
    return [line.strip() for line in path.read_text().splitlines() if line.strip()]


def scrape_page(url: str) -> dict:
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "lxml")

        for tag in soup(["script", "style", "nav", "footer"]):
            tag.decompose()

        body_text = soup.get_text(separator=" ", strip=True)
        words = body_text.split()

        meta_tag = soup.find("meta", attrs={"name": "description"})
        meta_desc = meta_tag["content"] if meta_tag and meta_tag.get("content") else ""

        return {
            "url": url,
            "title": soup.title.string.strip() if soup.title else "",
            "title_length": len(soup.title.string.strip()) if soup.title else 0,
            "meta_description": meta_desc,
            "meta_desc_length": len(meta_desc),
            "word_count": len(words),
            "h1_count": len(soup.find_all("h1")),
            "h2_count": len(soup.find_all("h2")),
            "h3_count": len(soup.find_all("h3")),
            "h1_text": [h.get_text(strip=True) for h in soup.find_all("h1")],
            "h2_text": [h.get_text(strip=True) for h in soup.find_all("h2")],
            "internal_links": len([
                a for a in soup.find_all("a", href=True)
                if url.split("/")[2] in a["href"] or a["href"].startswith("/")
            ]),
            "external_links": len([
                a for a in soup.find_all("a", href=True)
                if a["href"].startswith("http") and url.split("/")[2] not in a["href"]
            ]),
            "images": len(soup.find_all("img")),
            "body_text": body_text,
            "status": "success",
        }

    except Exception as e:
        print(f"  ✗ Failed: {url} — {e}")
        return {"url": url, "status": "error", "error": str(e)}


def scrape_all(urls: list[str], delay: float = 1.5) -> list[dict]:
    """Scrape all URLs with a polite delay between requests."""
    results = []
    for i, url in enumerate(urls, 1):
        print(f"[{i}/{len(urls)}] Scraping: {url}")
        result = scrape_page(url)
        results.append(result)
        time.sleep(delay)
    return results


def save_results(results: list[dict], output_dir="output"):
    """Save scraped data to CSV and JSON."""
    Path(output_dir).mkdir(exist_ok=True)

    with open(f"{output_dir}/raw_data.json", "w") as f:
        json.dump(results, f, indent=2)

    metrics = [{k: v for k, v in r.items() if k not in ("body_text", "h1_text", "h2_text")}
               for r in results if r.get("status") == "success"]
    df = pd.DataFrame(metrics)
    df.to_csv(f"{output_dir}/raw_data.csv", index=False)
    print(f"\n✓ Saved {len(metrics)} results to {output_dir}/")
    return df


if __name__ == "__main__":
    print("🔍 SEO Scraper Starting...\n")
    urls = load_urls()
    print(f"Found {len(urls)} URLs to scrape.\n")
    results = scrape_all(urls)
    save_results(results)
    print("\n✅ Scraping complete.")
