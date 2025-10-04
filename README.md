# 🕷️ WebScraper# General-Purpose Web Scraper



[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)A powerful, flexible web scraping toolkit that works across multiple websites with automatic content detection and smart field extraction. No need to write custom scrapers for each site — this tool automatically detects whether a page uses tables or card layouts and extracts data intelligently.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)Installation and setup



A powerful, intelligent web scraping toolkit that works across multiple websites with **automatic content detection** and **smart field extraction**. No need to write custom scrapers for each site!1. Create and activate a virtual environment (recommended):



## ✨ Features```bash

python3 -m venv .venv

- 🎯 **Automatic Content Detection** — Detects tables vs card/item layouts automaticallysource .venv/bin/activate

- 🧠 **Smart Field Extraction** — Identifies titles, descriptions, URLs, images, prices, and dates```

- 🔄 **Multiple Fetch Methods** — Static (fast), curl fallback (SSL issues), Playwright (JavaScript)

- 🔗 **Pagination Support** — Handles "load more" buttons and page navigation2. Install Python dependencies:

- 🧹 **Auto Deduplication** — Removes duplicate records automatically

- 📊 **Multiple Output Formats** — JSON and CSV```bash

- 🛡️ **Robust Error Handling** — Graceful fallbacks for SSL, timeout, and parsing errorspip install -r requirements.txt

- 🎨 **Flexible Customization** — Override any auto-detected setting```



## 🚀 Quick Start3. If you plan to use dynamic (JavaScript-rendered) pages with Playwright, install the browsers:



### Installation```bash

playwright install

```bash```

# Clone the repository

git clone https://github.com/xpushkal/ai-interview.gitIf you don't need Playwright, you can still use the static scraper (requests + BeautifulSoup).

cd "web scrapper"

Usage

# Install dependencies

pip install -r requirements.txt## Quick Start (Auto-detect everything)



# Optional: Install Playwright for JavaScript-rendered sitesThe simplest way to scrape any website:

pip install playwright

playwright install```bash

```python3 scrape.py https://example.com/data --out results

```

### Basic Usage

This automatically:

Scrape any website with a single command:- Detects if the page uses tables or card/item structures

- Identifies common fields (title, description, url, image, price, date)

```bash- Tries static fetch first, falls back to curl if SSL issues

python -m webscraper.cli https://example.com/data --out results- Removes duplicates

```- Saves JSON and CSV outputs



That's it! The scraper will:## Common Scraping Patterns

- ✅ Auto-detect the page structure

- ✅ Extract common fields### Tables (auto-detected)

- ✅ Handle SSL issues automatically```bash

- ✅ Remove duplicatespython3 scrape.py https://www.sih.gov.in/sih2025PS --out sih_data

- ✅ Save JSON and CSV outputs```



## 📖 Usage Examples### E-commerce Products

```bash

### Auto-detect Everythingpython3 scrape.py https://example.com/products --mode items --items ".product" --out products

```bash```

python -m webscraper.cli https://example.com/data --out results

```### Blog Posts/Articles

```bash

### Scrape Tablespython3 scrape.py https://example.com/blog --mode items --items "article" --field "title=h2" --field "date=.date" --out blog

```bash```

python -m webscraper.cli https://www.sih.gov.in/sih2025PS --mode table --out sih_data

```### JavaScript-Rendered Pages

```bash

### Scrape E-commerce Productspython3 scrape.py https://example.com/dynamic --dynamic --scroll --out dynamic_data

```bash```

python -m webscraper.cli https://shop.com/products \

  --items ".product" \### With Load More Button

  --field "name=.product-title" \```bash

  --field "price=.price" \python3 scrape.py https://example.com/listings --dynamic --load-more ".load-more-btn" --max-pages 20 --out listings

  --field "image=img@src" \```

  --out products

```## Advanced Usage



### JavaScript-Rendered Sites### Custom Field Mapping

```bash```bash

python -m webscraper.cli https://site.com/dynamic \python3 scrape.py https://example.com --items ".card" \

  --dynamic \  --field "title=h2.title" \

  --scroll \  --field "price=.price" \

  --out data  --field "url=a@href" \

```  --out custom_fields

```

### With Load More Button

```bashField format: `name=selector` or `name=selector@attr`. Multiple fallbacks can be separated by commas in the selector.

python -m webscraper.cli https://site.com/listings \

  --dynamic \### Force Table Mode

  --load-more ".load-more-btn" \```bash

  --max-pages 20 \python3 scrape.py https://example.com/table --mode table --out table_data

  --out listings```

```

### Original CLI (more options)

## 🔧 Command Line Options```bash

python3 cli.py https://example.com --items ".post" --field "title=h2.title" --field "url=a@href" --out out/example

| Option | Description | Example |```

|--------|-------------|---------|

| `url` | Target URL to scrape | `https://example.com` |Advanced CLI options

| `--out PATH` | Output file prefix | `--out results/data` |

| `--mode MODE` | `auto`, `table`, or `items` | `--mode table` |- --slowmo N         Slow Playwright actions by N milliseconds

| `--items SEL` | CSS selector for items | `--items ".product"` |- --timeout MS       Timeout in milliseconds for navigation/waits (default 15000)

| `--field NAME=SEL` | Field mapping (repeatable) | `--field "title=h2"` |- --network-idle     Wait for networkidle after navigation (when using --dynamic)

| `--dynamic` | Use Playwright for JS sites | `--dynamic` |- --scroll           Scroll to bottom after load

| `--scroll` | Scroll to bottom | `--scroll` |- --load-more SEL    Click a 'load more' button repeatedly (comma separated fallbacks)

| `--load-more SEL` | Load more button selector | `--load-more ".btn"` |- --paginate-next SEL Click a pagination "next" selector repeatedly (comma separated fallbacks)

| `--max-pages N` | Maximum pages/clicks | `--max-pages 20` |- --max-pages N      Maximum times to click load-more/paginate (default 10)

| `--dedup` | Remove duplicates (default: on) | `--dedup` |- --dedup            Attempt to dedupe records before saving

| `--headful` | Show browser window | `--headful` |

| `--timeout MS` | Timeout in milliseconds | `--timeout 30000` |Example: dynamic page with load-more and dedupe

Project layout

## 📚 Python API

**Core Files:**

```python- `scrape.py` — **Main general-purpose scraper** with auto-detection, smart field extraction, curl fallback, and deduplication. Use this for most scraping tasks.

from webscraper import GenericScraper- `scraper.py` — GenericScraper library with `fetch_static`, `fetch_dynamic`, `parse_items`, `parse_table`, `save_json`, `save_csv`.

- `cli.py` — Alternative CLI with more granular control over fetch/parse options.

# Initialize scraper

scraper = GenericScraper()**Example Scripts:**

- `scrape_sih.py` — Example: SIH 2025 problem statements scraper

# Fetch HTML- `clean_sih_data.py` — Example: Post-processing script to clean scraped data

html, final_url = scraper.fetch_static("https://example.com")

**Other:**

# Parse items- `requirements.txt` — Dependencies (requests, beautifulsoup4, lxml, playwright)

fields = {"title": "h2", "url": "a@href", "price": ".price"}- `tests/` — Unit tests (run with pytest)

records = scraper.parse_items(html, ".product", fields)- `main.py` — Legacy SIH scraper using Playwright directly



# Or parse tablesHow it works (brief)

records = scraper.parse_table(html, "table")

- Provide a URL and tell the CLI which CSS selector matches repeated items on the page (for example `.post`, `.card`).

# Save outputs- Define which fields to extract using `--field name=selector` where `selector` can include an `@attr` to extract an attribute, and can include comma-separated fallbacks.

scraper.save_json("output.json", records)- The scraper collects items, optionally clicking "load more" or paginating if requested, and writes JSON and CSV outputs.

scraper.save_csv("output.csv", records)

```Testing



## 🎓 Field Selector SyntaxRun the unit tests with:



- **Text extraction:** `--field "title=h2.title"````bash

- **Attribute extraction:** `--field "url=a@href"`python3 -m pytest -q

- **Multiple fallbacks:** `--field "title=h1, h2, .title"````

- **Nested selectors:** `--field "price=.product .price"`

This repository includes a basic parsing unit test that runs without network or Playwright.

## 🧪 Auto-detected Fields

Troubleshooting

When you don't specify fields, the scraper automatically detects:

- If BeautifulSoup complains about the parser, install `lxml`:

| Field | Detected From |

|-------|---------------|```bash

| `title` | h1, h2, h3, .title, [class*="title"] |pip install lxml

| `description` | p, .description, .summary |```

| `url` | a[href] |

| `image` | img[src] |- If you want to use Playwright but get an import error, ensure `playwright` is installed and run `playwright install` to fetch browser binaries.

| `price` | .price, [class*="price"] |

| `date` | .date, time, .timestamp |- When scraping sites protected by anti-bot measures (Cloudflare, captchas), consider using slower requests with realistic User-Agent headers, or obtain permission / use official APIs when available.



## 📁 Project StructureSecurity and ethics



```- Respect robots.txt and the target site's terms of service. Don't scrape data you don't have permission to use.

webscraper/- Add delays, rate-limiting, and avoid excessive concurrent requests when running at scale.

├── src/

│   └── webscraper/

│       ├── __init__.py         # Package initialization```bash

│       ├── core.py             # Core scraping logicpython cli.py https://example.com --dynamic --items ".post" --field "title=h2" --field "url=a@href" --load-more "button.load-more" --max-pages 20 --dedup --out out/site

│       └── cli.py              # Command-line interface```

├── examples/

│   ├── scrape_sih.py           # SIH problem statements scraper
│   ├── clean_sih_data.py       # Data cleaning example
│   └── sih_output/             # Sample output data
├── tests/
│   └── test_scraper.py         # Unit tests
├── docs/
│   └── QUICK_REFERENCE.md      # Quick reference guide
├── setup.py                    # Package setup
├── requirements.txt            # Dependencies
├── LICENSE                     # MIT License
└── README.md                   # This file
```

## 🧰 Development

### Install in Development Mode

```bash
pip install -e .
```

### Run Tests

```bash
pytest -v
```

### Run with Coverage

```bash
pytest --cov=webscraper --cov-report=html
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes, please open an issue first to discuss what you would like to change.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ⚠️ Disclaimer

This tool is for educational and research purposes. When scraping websites:
- ✅ Always check `robots.txt`
- ✅ Respect rate limits
- ✅ Review the site's Terms of Service
- ✅ Don't overload servers with requests
- ✅ Use official APIs when available

## 🙏 Acknowledgments

- Built with [BeautifulSoup4](https://www.crummy.com/software/BeautifulSoup/)
- Dynamic scraping powered by [Playwright](https://playwright.dev/)
- HTTP requests via [Requests](https://requests.readthedocs.io/)

## 📞 Support

If you encounter any issues or have questions:
- 📖 Check the [Quick Reference Guide](docs/QUICK_REFERENCE.md)
- 🐛 [Open an issue](https://github.com/xpushkal/ai-interview/issues)
- 💬 Start a [discussion](https://github.com/xpushkal/ai-interview/discussions)

---

Made with ❤️ by the WebScraper team
# web-scrapper
