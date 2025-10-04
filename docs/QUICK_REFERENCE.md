# Web Scraper - Quick Reference

## Main Command

```bash
python3 scrape.py <URL> [options]
```

## Common Use Cases

### 1. Auto-detect and scrape (simplest)
```bash
python3 scrape.py https://example.com/data --out results
```
**What it does:** Automatically detects tables or items, extracts fields, handles SSL issues with curl fallback

### 2. Scrape a table-based site
```bash
python3 scrape.py https://site.com/table --mode table --out data
```

### 3. Scrape card/item-based sites
```bash
python3 scrape.py https://site.com/products --mode items --items ".product" --out products
```

### 4. JavaScript-rendered pages
```bash
python3 scrape.py https://site.com/dynamic --dynamic --scroll --out data
```

### 5. Pages with "Load More" buttons
```bash
python3 scrape.py https://site.com/listings --dynamic --load-more ".load-more-btn" --max-pages 20 --out listings
```

### 6. Custom field mapping
```bash
python3 scrape.py https://site.com --items ".card" \
  --field "title=h2" \
  --field "price=.price-tag" \
  --field "image=img@src" \
  --field "url=a.link@href" \
  --out custom
```

## Key Options

| Option | Description | Example |
|--------|-------------|---------|
| `--out PATH` | Output file prefix | `--out results/data` |
| `--mode MODE` | Scraping mode: auto, table, items | `--mode table` |
| `--items SEL` | CSS selector for items | `--items ".product"` |
| `--field NAME=SEL` | Field mapping (repeatable) | `--field "title=h2"` |
| `--dynamic` | Use Playwright (JavaScript) | `--dynamic` |
| `--scroll` | Scroll to bottom | `--scroll` |
| `--load-more SEL` | Load more button selector | `--load-more ".btn-more"` |
| `--max-pages N` | Max pages/clicks | `--max-pages 20` |
| `--dedup` | Remove duplicates (default: on) | `--dedup` |
| `--headful` | Show browser window | `--headful` |
| `--timeout MS` | Timeout in milliseconds | `--timeout 30000` |

## Field Selector Syntax

- **Text extraction:** `--field "title=h2.title"`
- **Attribute extraction:** `--field "url=a@href"`
- **Multiple fallbacks:** `--field "title=h1, h2, .title"`
- **Nested selectors:** `--field "price=.product .price"`

## Auto-detected Fields

When you don't specify fields, the scraper tries to detect:
- `title` — from h1, h2, h3, .title, [class*="title"]
- `description` — from p, .description, .summary
- `url` — from a[href]
- `image` — from img[src]
- `price` — from .price, [class*="price"]
- `date` — from .date, time, .timestamp

## Output Files

Every scrape creates two files:
- `<output>.json` — JSON array of records
- `<output>.csv` — CSV file with headers

## Examples from Real Sites

### SIH Problem Statements
```bash
python3 scrape.py https://www.sih.gov.in/sih2025PS --mode table --out sih_data
```

### E-commerce (example pattern)
```bash
python3 scrape.py https://shop.example.com/products \
  --items ".product-card" \
  --field "name=.product-title" \
  --field "price=.price" \
  --field "image=img@src" \
  --field "url=a@href" \
  --out products
```

### Blog/News (example pattern)
```bash
python3 scrape.py https://blog.example.com \
  --items "article" \
  --field "title=h2" \
  --field "date=time@datetime" \
  --field "excerpt=.summary" \
  --field "link=a@href" \
  --out blog_posts
```

## Troubleshooting

### SSL/TLS errors
The scraper automatically falls back to curl. If that doesn't work:
```bash
# Upgrade Python packages
pip install --upgrade certifi requests urllib3

# Or use Playwright (bypasses SSL issues)
python3 scrape.py URL --dynamic --out data
```

### No items found
Try different modes:
```bash
# Try table mode
python3 scrape.py URL --mode table --out data

# Try with custom item selector
python3 scrape.py URL --mode items --items "div.card" --out data
```

### JavaScript-rendered content
Use `--dynamic`:
```bash
python3 scrape.py URL --dynamic --scroll --out data
```

## Library Usage (Python)

```python
from scraper import GenericScraper

s = GenericScraper()

# Fetch
html, final_url = s.fetch_static("https://example.com")

# Parse items
fields = {"title": "h2", "url": "a@href"}
records = s.parse_items(html, ".card", fields)

# Parse table
records = s.parse_table(html, "table")

# Save
s.save_json("output.json", records)
s.save_csv("output.csv", records)
```

## Post-processing

After scraping, you can clean/filter data:

```python
import json

with open("output.json") as f:
    data = json.load(f)

# Filter by condition
filtered = [r for r in data if "keyword" in r.get("title", "")]

# Save filtered
with open("filtered.json", "w") as f:
    json.dump(filtered, f, indent=2)
```

## Tips

1. **Start simple:** Use auto-detect first, then refine with options
2. **Inspect the page:** Open DevTools to find CSS selectors
3. **Test incrementally:** Try with small `--max-pages` first
4. **Use curl fallback:** Built-in automatically for SSL issues
5. **Respect robots.txt:** Check `https://site.com/robots.txt`
6. **Add delays:** For production, add rate limiting between requests
