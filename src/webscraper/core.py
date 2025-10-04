from dataclasses import dataclass, asdict
from typing import List, Dict, Optional, Tuple
import json
import csv

import requests
from bs4 import BeautifulSoup

try:
    # Playwright is optional; dynamic fetching will raise a clear error if missing
    from playwright.sync_api import sync_playwright
except Exception:
    sync_playwright = None


@dataclass
class Record:
    data: Dict


class GenericScraper:
    def __init__(self):
        pass

    def _make_soup(self, html: str) -> BeautifulSoup:
        """Create a BeautifulSoup object, preferring lxml but falling back to html.parser."""
        try:
            return BeautifulSoup(html, "lxml")
        except Exception:
            return BeautifulSoup(html, "html.parser")

    # --- Fetchers -------------------------------------------------
    def fetch_static(self, url: str, timeout: int = 10, headers: Optional[Dict] = None) -> Tuple[str, str]:
        """Fetch page with requests and return (html_text, final_url)."""
        headers = headers or {"User-Agent": "generic-scraper/1.0"}
        r = requests.get(url, timeout=timeout, headers=headers)
        r.raise_for_status()
        return r.text, r.url

    def fetch_dynamic(self, url: str, headful: bool = False, slow_mo: int = 0, timeout_ms: int = 30000, scroll: bool = False, load_more: Optional[str] = None, max_clicks: int = 5) -> Tuple[str, str]:
        """Fetch page using Playwright and return (html, current_url).

        Optional behaviours: scroll to bottom, repeatedly click a load_more selector
        (comma-separated fallbacks) up to max_clicks.
        """
        if sync_playwright is None:
            raise RuntimeError("Playwright is not installed. Install 'playwright' and the browsers (playwright install).")

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=not headful, slow_mo=slow_mo)
            ctx = browser.new_context()
            page = ctx.new_page()
            page.goto(url, timeout=timeout_ms)
            if scroll:
                page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            if load_more:
                selectors = [s.strip() for s in load_more.split(",") if s.strip()]
                clicks = 0
                for _ in range(max_clicks):
                    clicked = False
                    for sel in selectors:
                        try:
                            locator = page.locator(sel)
                            if locator.count() > 0 and locator.first.is_visible() and locator.first.is_enabled():
                                locator.first.click(timeout=timeout_ms)
                                clicked = True
                                clicks += 1
                                break
                        except Exception:
                            continue
                    if not clicked:
                        break
            html = page.content()
            cur = page.url
            browser.close()
            return html, cur

    # --- Parsers --------------------------------------------------
    def parse_items(self, html: str, items_selector: str, fields: Dict[str, str]) -> List[Record]:
        """Parse repeated items using BeautifulSoup.

        - items_selector: CSS selector that matches each item/card
        - fields: mapping field_name -> selector_csv where selector_csv can contain
          comma-separated fallbacks. Each fallback may use "@attr" suffix to extract
          an attribute instead of text.
        """
        soup = self._make_soup(html)
        items = soup.select(items_selector)
        results: List[Record] = []
        for el in items:
            row = {}
            for key, selector_csv in fields.items():
                val = self._extract_within_bs(el, selector_csv)
                row[key] = val
            results.append(Record(data=row))
        return results

    def parse_table(self, html: str, table_selector: str) -> List[Record]:
        """Parse an HTML table into a list of records. Uses first row as header when possible."""
        soup = self._make_soup(html)
        tbl = soup.select_one(table_selector)
        if tbl is None:
            return []
        rows = []
        # try header
        header_cells = tbl.select("thead th") or tbl.select("tr th")
        headers = [c.get_text(strip=True) for c in header_cells] if header_cells else None
        for tr in tbl.select("tbody tr") or tbl.select("tr")[1:]:
            cells = tr.find_all(["td", "th"])
            if not cells:
                continue
            if headers and len(headers) == len(cells):
                obj = {headers[i]: cells[i].get_text(strip=True) for i in range(len(cells))}
            else:
                obj = {str(i): cells[i].get_text(strip=True) for i in range(len(cells))}
            rows.append(Record(data=obj))
        return rows

    def _extract_within_bs(self, element, selector_csv: str) -> Optional[str]:
        """Given a BeautifulSoup element and a CSV of selectors, try each and return text or attribute."""
        for raw in [s.strip() for s in selector_csv.split(",") if s.strip()]:
            # attr syntax: selector@attr
            if "@" in raw:
                sel, attr = raw.split("@", 1)
                sel = sel.strip()
                attr = attr.strip()
                if sel:
                    found = element.select_one(sel)
                    if found:
                        val = found.get(attr)
                        if val:
                            return val.strip()
                else:
                    # selector empty, try attribute directly on element
                    val = element.get(attr)
                    if val:
                        return val.strip()
            else:
                # If selector is an attribute-only like [data-id], BS4 will return element; try to interpret
                try:
                    found = element.select_one(raw)
                except Exception:
                    found = None
                if found:
                    # if the selector looks like [data-foo], try to extract attribute name
                    if raw.startswith("[") and raw.endswith("]"):
                        attr_name = raw.strip("[]").split("=")[0]
                        val = found.get(attr_name)
                        if val:
                            return val.strip()
                    # otherwise return text
                    txt = found.get_text(strip=True)
                    if txt:
                        return txt
        return None

    # --- Output helpers ------------------------------------------
    def save_json(self, path: str, records: List[Record]):
        with open(path, "w", encoding="utf-8") as f:
            json.dump([r.data for r in records], f, ensure_ascii=False, indent=2)

    def save_csv(self, path: str, records: List[Record]):
        if not records:
            # create empty file
            with open(path, "w", encoding="utf-8"):
                return
        # Collect all keys
        keys = set()
        for r in records:
            keys.update(r.data.keys())
        keys = list(keys)
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=keys)
            w.writeheader()
            for r in records:
                w.writerow({k: r.data.get(k, "") for k in keys})
