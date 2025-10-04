#!/usr/bin/env python3
"""
General-purpose web scraper that works across multiple websites.

This script intelligently detects whether a page uses tables or card/item structures,
tries static fetch first (with curl fallback), then dynamic if needed, and extracts
data with smart field detection.

Usage:
    python3 scrape.py <url> [options]

Examples:
    # Auto-detect and scrape
    python3 scrape.py https://example.com/data --out results
    
    # Specify table mode
    python3 scrape.py https://example.com/table --mode table --out data
    
    # Specify item mode with custom selectors
    python3 scrape.py https://example.com/cards --mode items --items ".card" --field "title=h2" --out cards
    
    # Use dynamic (Playwright) fetch
    python3 scrape.py https://example.com/dynamic --dynamic --scroll --out dynamic_data
"""

import argparse
import json
import os
import subprocess
import sys
from typing import List, Dict, Optional
from webscraper.core import GenericScraper, Record


def fetch_with_curl(url: str) -> Optional[str]:
    """Fetch HTML using curl as fallback when requests fails."""
    try:
        result = subprocess.run(['curl', '-s', '-L', url], capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            return result.stdout
    except Exception as e:
        print(f"curl fetch failed: {e}")
    return None


def ensure_out_dir(prefix: str):
    """Create output directory if it doesn't exist."""
    outdir = os.path.dirname(os.path.abspath(prefix))
    if outdir and not os.path.exists(outdir):
        os.makedirs(outdir, exist_ok=True)


def auto_detect_mode(html: str, scraper: GenericScraper) -> str:
    """Auto-detect if page uses tables or card/item structure."""
    from bs4 import BeautifulSoup
    soup = scraper._make_soup(html)
    
    # Check for tables with substantial content
    tables = soup.find_all('table')
    for table in tables:
        rows = table.find_all('tr')
        if len(rows) > 5:  # Substantial table
            return 'table'
    
    # Check for common card/item patterns
    common_selectors = ['.card', '.item', '.post', '.product', '.listing', 
                       '[class*="card"]', '[class*="item"]', '[class*="post"]']
    for sel in common_selectors:
        items = soup.select(sel)
        if len(items) > 3:
            return 'items'
    
    # Check for divs with repeated structure
    divs = soup.find_all('div', class_=True)
    class_counts = {}
    for div in divs:
        classes = ' '.join(div.get('class', []))
        if classes:
            class_counts[classes] = class_counts.get(classes, 0) + 1
    
    # Find most common repeated class (likely items)
    if class_counts:
        most_common = max(class_counts.items(), key=lambda x: x[1])
        if most_common[1] > 5:
            return 'items'
    
    return 'table'  # Default to table if unsure


def get_common_item_selector(html: str, scraper: GenericScraper) -> str:
    """Try to detect the most likely item selector."""
    from bs4 import BeautifulSoup
    soup = scraper._make_soup(html)
    
    # Try common patterns
    patterns = [
        '.card', '.item', '.post', '.product', '.listing', '.result',
        '[class*="card"]', '[class*="item"]', '[class*="post"]',
        'article', '.entry'
    ]
    
    for pattern in patterns:
        items = soup.select(pattern)
        if len(items) > 3:
            return pattern
    
    # Fallback: find most repeated class
    divs = soup.find_all('div', class_=True)
    class_counts = {}
    for div in divs:
        classes = div.get('class', [])
        if classes:
            first_class = classes[0]
            class_counts[first_class] = class_counts.get(first_class, 0) + 1
    
    if class_counts:
        most_common = max(class_counts.items(), key=lambda x: x[1])
        if most_common[1] > 3:
            return f'.{most_common[0]}'
    
    return '.card, .item, .post'  # Fallback


def extract_fields_from_items(html: str, item_selector: str, scraper: GenericScraper) -> Dict[str, str]:
    """Auto-detect likely fields within items."""
    from bs4 import BeautifulSoup
    soup = scraper._make_soup(html)
    items = soup.select(item_selector)
    
    if not items or len(items) == 0:
        return {}
    
    # Analyze first item to detect fields
    first_item = items[0]
    fields = {}
    
    # Title detection
    title_selectors = ['h1', 'h2', 'h3', '.title', '[class*="title"]', '.name', '[class*="name"]']
    for sel in title_selectors:
        el = first_item.select_one(sel)
        if el and el.get_text(strip=True):
            fields['title'] = sel
            break
    
    # Description detection
    desc_selectors = ['p', '.description', '[class*="desc"]', '.summary', '.excerpt']
    for sel in desc_selectors:
        el = first_item.select_one(sel)
        if el and len(el.get_text(strip=True)) > 20:
            fields['description'] = sel
            break
    
    # Link detection
    link = first_item.select_one('a[href]')
    if link:
        fields['url'] = 'a@href'
    
    # Image detection
    img = first_item.select_one('img[src]')
    if img:
        fields['image'] = 'img@src'
    
    # Price detection (if e-commerce)
    price_selectors = ['.price', '[class*="price"]', '.cost', '[class*="cost"]']
    for sel in price_selectors:
        el = first_item.select_one(sel)
        if el and el.get_text(strip=True):
            fields['price'] = sel
            break
    
    # Date detection
    date_selectors = ['.date', '[class*="date"]', 'time', '.timestamp']
    for sel in date_selectors:
        el = first_item.select_one(sel)
        if el and el.get_text(strip=True):
            fields['date'] = sel
            break
    
    return fields


def clean_records(records: List[Record], dedup: bool = True) -> List[Record]:
    """Clean and optionally deduplicate records."""
    if not records:
        return records
    
    cleaned = []
    seen = set()
    
    for rec in records:
        # Remove empty records
        if not any(v for v in rec.data.values() if v):
            continue
        
        # Deduplicate if requested
        if dedup:
            key = tuple(sorted((k, v) for k, v in rec.data.items() if v))
            if key in seen:
                continue
            seen.add(key)
        
        cleaned.append(rec)
    
    return cleaned


def main():
    parser = argparse.ArgumentParser(
        description='General-purpose web scraper',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Auto-detect and scrape
  python3 scrape.py https://example.com/data --out results
  
  # Force table mode
  python3 scrape.py https://example.com/table --mode table --out data
  
  # Force items mode with custom selector
  python3 scrape.py https://example.com/cards --mode items --items ".product" --out products
  
  # Use dynamic fetch (Playwright)
  python3 scrape.py https://example.com/js-site --dynamic --scroll --out data
        """
    )
    
    parser.add_argument('url', help='URL to scrape')
    parser.add_argument('--out', default='out/scraped_data', help='Output path prefix (without extension)')
    parser.add_argument('--mode', choices=['auto', 'table', 'items'], default='auto', 
                       help='Scraping mode: auto-detect, table, or items')
    parser.add_argument('--dynamic', action='store_true', help='Use Playwright for dynamic content')
    parser.add_argument('--items', help='CSS selector for items (when mode=items)')
    parser.add_argument('--field', action='append', help='Field mapping name=selector (can repeat)')
    parser.add_argument('--scroll', action='store_true', help='Scroll to bottom when using dynamic fetch')
    parser.add_argument('--load-more', help='Load more button selector')
    parser.add_argument('--max-pages', type=int, default=10, help='Max pages/clicks')
    parser.add_argument('--dedup', action='store_true', default=True, help='Remove duplicate records')
    parser.add_argument('--headful', action='store_true', help='Show browser (when using --dynamic)')
    parser.add_argument('--timeout', type=int, default=30000, help='Timeout in ms')
    
    args = parser.parse_args()
    
    ensure_out_dir(args.out)
    scraper = GenericScraper()
    
    # Fetch HTML
    print(f"Fetching {args.url}...")
    html = None
    
    if args.dynamic:
        print("Using dynamic (Playwright) fetch...")
        try:
            html, _ = scraper.fetch_dynamic(
                args.url, 
                headful=args.headful,
                scroll=args.scroll,
                load_more=args.load_more,
                max_clicks=args.max_pages,
                timeout_ms=args.timeout
            )
        except Exception as e:
            print(f"Dynamic fetch failed: {e}")
    else:
        # Try static fetch first
        try:
            html, _ = scraper.fetch_static(args.url)
            print("Static fetch successful")
        except Exception as e:
            print(f"Static fetch failed: {e}")
            print("Trying curl fallback...")
            html = fetch_with_curl(args.url)
            if html:
                print("Curl fetch successful")
    
    if not html:
        print("ERROR: Could not fetch page content")
        sys.exit(1)
    
    # Determine mode
    mode = args.mode
    if mode == 'auto':
        mode = auto_detect_mode(html, scraper)
        print(f"Auto-detected mode: {mode}")
    
    # Parse based on mode
    records = []
    
    if mode == 'table':
        print("Parsing as table...")
        records = scraper.parse_table(html, 'table')
        print(f"Found {len(records)} table rows")
    
    else:  # items mode
        # Determine item selector
        item_selector = args.items
        if not item_selector:
            item_selector = get_common_item_selector(html, scraper)
            print(f"Auto-detected item selector: {item_selector}")
        
        # Determine fields
        fields = {}
        if args.field:
            for f in args.field:
                if '=' in f:
                    k, v = f.split('=', 1)
                    fields[k.strip()] = v.strip()
        
        if not fields:
            fields = extract_fields_from_items(html, item_selector, scraper)
            print(f"Auto-detected fields: {list(fields.keys())}")
        
        if not fields:
            print("WARNING: No fields detected. Using generic field extraction.")
            fields = {'content': 'p, div, span'}
        
        print(f"Parsing items with selector: {item_selector}")
        records = scraper.parse_items(html, item_selector, fields)
        print(f"Found {len(records)} items")
    
    # Clean records
    if args.dedup:
        original_count = len(records)
        records = clean_records(records, dedup=True)
        if len(records) < original_count:
            print(f"Removed {original_count - len(records)} duplicates")
    
    # Save outputs
    scraper.save_json(args.out + '.json', records)
    scraper.save_csv(args.out + '.csv', records)
    
    print(f"\n✓ Saved {len(records)} records to:")
    print(f"  - {args.out}.json")
    print(f"  - {args.out}.csv")
    
    # Print sample
    if records:
        print("\nSample records:")
        for i, rec in enumerate(records[:3]):
            print(f"\n  Record {i+1}:")
            for k, v in list(rec.data.items())[:5]:
                v_str = str(v)[:80] if v else ''
                print(f"    {k}: {v_str}")


if __name__ == '__main__':
    main()
