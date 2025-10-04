"""Scrape SIH 2025 Problem Statements and save output.

This script uses the GenericScraper helper. It will attempt a static fetch first
and parse items with sensible selectors. If no items are found and Playwright is
available, it will retry with the dynamic fetcher.
"""
import sys
sys.path.insert(0, '../src')
from webscraper.core import GenericScraper
import os
import json
import subprocess


DEFAULT_SELECTORS = {
    "item": ".ps-card, .problem-card, .card, .MuiCard-root",
    "title": ".ps-title, .title, h3, h2",
    "org": ".ps-org, .organization, .org, [data-org]",
    "category": ".ps-category, .category, [data-category]",
    "domain": ".ps-domain, .domain, [data-domain]",
    "id": "[data-ps-id], .ps-id, .psId, .id, [data-id]",
}


def ensure_out_dir(prefix: str):
    outdir = os.path.dirname(os.path.abspath(prefix))
    if outdir and not os.path.exists(outdir):
        os.makedirs(outdir, exist_ok=True)


def fetch_with_curl(url: str) -> str:
    """Fetch HTML using curl as a fallback when requests fails due to SSL issues."""
    try:
        result = subprocess.run(['curl', '-s', '-L', url], capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            return result.stdout
    except Exception as e:
        print(f"curl fetch failed: {e}")
    return None


def run():
    url = "https://www.sih.gov.in/sih2025PS"
    out_prefix = "out/sih2025_problem_statements"
    ensure_out_dir(out_prefix)

    s = GenericScraper()

    print("Attempting static fetch...")
    html = None
    try:
        html, final = s.fetch_static(url)
    except Exception as e:
        print("Static fetch failed:", e)
        print("Trying curl fallback...")
        html = fetch_with_curl(url)

    records = []
    if html:
        # Try table parsing since the page uses a DataTable
        print("Parsing table structure...")
        records = s.parse_table(html, "table")
        print(f"Table parse found {len(records)} rows.")
        
        # If table parsing didn't work, try item-based parsing
        if not records:
            fields = {
                "id": DEFAULT_SELECTORS["id"],
                "title": DEFAULT_SELECTORS["title"],
                "organization": DEFAULT_SELECTORS["org"],
                "category": DEFAULT_SELECTORS["category"],
                "domain": DEFAULT_SELECTORS["domain"],
                "url": "a@href",
            }
            records = s.parse_items(html, DEFAULT_SELECTORS["item"], fields)
            print(f"Item parse found {len(records)} items.")

    if not records:
        # Try dynamic if available
        print("No items found with static fetch. Trying dynamic fetch (Playwright)...")
        try:
            html, final = s.fetch_dynamic(url, headful=False, slow_mo=0, timeout_ms=30000, scroll=True, load_more=None, max_clicks=5)
            records = s.parse_table(html, "table")
            if not records:
                fields = {
                    "id": DEFAULT_SELECTORS["id"],
                    "title": DEFAULT_SELECTORS["title"],
                    "organization": DEFAULT_SELECTORS["org"],
                    "category": DEFAULT_SELECTORS["category"],
                    "domain": DEFAULT_SELECTORS["domain"],
                    "url": "a@href",
                }
                records = s.parse_items(html, DEFAULT_SELECTORS["item"], fields)
            print(f"Dynamic parse found {len(records)} items.")
        except RuntimeError as re:
            print("Playwright not available or failed:", re)
        except Exception as e:
            print("Dynamic fetch failed:", e)

    # Save outputs
    s.save_json(out_prefix + ".json", records)
    s.save_csv(out_prefix + ".csv", records)

    # Print sample
    sample = [r.data for r in records[:10]]
    print(f"Wrote {len(records)} records to {out_prefix}.json and .csv")
    print(json.dumps(sample, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    run()
