"""Post-process raw SIH scrape to extract clean problem statements."""
import json
import csv

def clean_data():
    # Load raw JSON
    with open("out/sih2025_problem_statements.json", "r", encoding="utf-8") as f:
        raw = json.load(f)
    
    # The main table rows have sequential numbers in column 0 (1, 2, 3...)
    # and have columns: [#, Organization, Title+Modal, ...]
    # Let's filter to rows where column 0 is a digit (row number)
    
    problems = []
    for row in raw:
        # Check if this is a main data row (column 0 is a number like "1", "2", etc)
        col0 = row.get("0", "").strip()
        if col0.isdigit():
            # This is likely a main row
            # Column structure appears to be:
            # 0: row number
            # 1: Organization
            # 2: Title (with modal data attached)
            # Extract clean fields
            org = row.get("1", "")
            title_raw = row.get("2", "")
            
            # The title field contains the title text before the × symbol
            title = title_raw.split("×")[0].strip() if "×" in title_raw else title_raw.strip()
            
            # Try to find PS ID from later columns (column 24 seems to have SIH codes)
            ps_id = row.get("24", "").strip()
            category = row.get("23", "").strip() or row.get("14", "").strip()
            theme = row.get("26", "").strip() or row.get("16", "").strip()
            
            problems.append({
                "row_number": col0,
                "ps_id": ps_id,
                "title": title,
                "organization": org,
                "category": category,
                "theme": theme
            })
    
    # Save cleaned data
    with open("out/sih2025_clean.json", "w", encoding="utf-8") as f:
        json.dump(problems, f, ensure_ascii=False, indent=2)
    
    with open("out/sih2025_clean.csv", "w", newline="", encoding="utf-8") as f:
        if problems:
            w = csv.DictWriter(f, fieldnames=["row_number", "ps_id", "title", "organization", "category", "theme"])
            w.writeheader()
            w.writerows(problems)
    
    print(f"Cleaned {len(problems)} problem statements")
    print("Sample:")
    for p in problems[:5]:
        print(f"  {p['ps_id']}: {p['title'][:80]}...")
    
    return problems

if __name__ == "__main__":
    clean_data()
