# Examples

This directory contains example scripts and output data demonstrating WebScraper's capabilities.

## Files

### Scripts

#### `scrape_sih.py`
Complete example of scraping the SIH 2025 Problem Statements website. Demonstrates:
- Handling SSL/TLS errors with curl fallback
- Parsing HTML tables
- Auto-detecting structure
- Saving JSON and CSV outputs

**Usage:**
```bash
cd examples
PYTHONPATH=../src python3 scrape_sih.py
```

#### `clean_sih_data.py`
Post-processing script that cleans raw scraped data. Demonstrates:
- Loading and filtering JSON data
- Extracting specific fields from complex structures
- Removing duplicates and empty records
- Saving cleaned data

**Usage:**
```bash
cd examples
python3 clean_sih_data.py
```

### Output Data

#### `sih_output/`
Contains sample output from scraping the SIH 2025 website:
- `sih2025_clean.json` - 253 cleaned problem statements
- `sih2025_clean.csv` - Same data in CSV format

Each problem statement includes:
- Problem Statement ID (e.g., SIH25001)
- Title
- Organization
- Category (Software/Hardware)
- Theme

## Running the Examples

### Basic Scraping
```bash
# From project root
./webscraper https://example.com/data --out examples/output/mydata
```

### Table-based Site
```bash
./webscraper https://www.sih.gov.in/sih2025PS --mode table --out examples/output/sih
```

### Item-based Site (Products, Posts, etc.)
```bash
./webscraper https://example.com/products \
  --items ".product-card" \
  --field "name=.product-title" \
  --field "price=.price" \
  --out examples/output/products
```

### JavaScript-Rendered Site
```bash
./webscraper https://example.com/dynamic \
  --dynamic \
  --scroll \
  --load-more ".load-more-btn" \
  --max-pages 10 \
  --out examples/output/dynamic
```

## Creating Your Own Example

1. Create a new Python file in `examples/`
2. Import the scraper:
   ```python
   import sys
   sys.path.insert(0, '../src')
   from webscraper import GenericScraper
   ```
3. Write your scraping logic
4. Save outputs to `examples/output/`
5. Document your example in this README

## Tips

- Start with auto-detect mode to see what the scraper finds
- Use `--headful` to watch Playwright in action
- Check `robots.txt` before scraping
- Add delays for production scraping
- Respect rate limits and ToS
