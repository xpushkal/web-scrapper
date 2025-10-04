# 🚀 Quick Start Guide

Get up and running with WebScraper in under 2 minutes!

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Run Your First Scrape

```bash
./webscraper https://example.com/data --out my_first_scrape
```

That's it! Check the output:
- `my_first_scrape.json` - JSON format
- `my_first_scrape.csv` - CSV format

## Common Use Cases

### Scrape a Table
```bash
./webscraper https://site.com/table --mode table --out data
```

### Scrape Products/Items
```bash
./webscraper https://shop.com/products --items ".product" --out products
```

### JavaScript Site
```bash
./webscraper https://site.com/dynamic --dynamic --out data
```

### Custom Fields
```bash
./webscraper https://site.com --items ".card" \
  --field "title=h2" \
  --field "price=.price" \
  --field "url=a@href" \
  --out custom
```

## What If It Doesn't Work?

### No items found?
Try different modes:
```bash
# Try table mode
./webscraper URL --mode table --out data

# Try with custom selector
./webscraper URL --items "div.card" --out data
```

### SSL/TLS errors?
The scraper handles this automatically with curl fallback!

### JavaScript-rendered content?
Use `--dynamic`:
```bash
./webscraper URL --dynamic --scroll --out data
```

## Need More Help?

- 📖 [README.md](README.md) - Full documentation
- 📚 [Quick Reference](docs/QUICK_REFERENCE.md) - All options explained
- 💡 [Examples](examples/) - Real-world examples

## Next Steps

1. ✅ Try scraping different websites
2. ✅ Customize field selectors for your needs
3. ✅ Check out the examples directory
4. ✅ Read the full documentation

Happy scraping! 🎉
