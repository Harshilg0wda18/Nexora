import csv
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT_CSV = ROOT / "database" / "full_image_audit_633.csv"

SQL = (
    "SELECT p.product_id, c.category_name, IFNULL(p.brand,''), IFNULL(p.subcategory,''), "
    "p.name, IFNULL(pi.image_url,'') "
    "FROM products p "
    "JOIN categories c ON c.category_id = p.category_id "
    "LEFT JOIN productimages pi ON pi.product_id = p.product_id "
    "ORDER BY c.category_name, p.product_id;"
)

def main():
    raw = subprocess.check_output(
        [r"C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe", "-u", "root", "-pveee18", "salessavvy", "-N", "-B", "-e", SQL],
        stderr=subprocess.DEVNULL,
    ).decode("utf-8", errors="replace").splitlines()

    rows = [line.split("\t") for line in raw if line.strip()]
    url_counts = Counter(r[5] for r in rows if r[5])
    cat_stats = defaultdict(lambda: {"total": 0, "unique": 0, "dup": 0, "missing": 0})

    with OUT_CSV.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["product_id", "category", "brand", "subcategory", "name", "image_url", "status", "share_count"])
        for r in rows:
            pid, cat, brand, sub, name, url = r
            cat_stats[cat]["total"] += 1
            if not url:
                st, cnt = "MISSING", 0
                cat_stats[cat]["missing"] += 1
            elif url_counts[url] > 1:
                st, cnt = "DUPLICATE_SHARED", url_counts[url]
                cat_stats[cat]["dup"] += 1
            else:
                st, cnt = "UNIQUE_MAPPED", 1
                cat_stats[cat]["unique"] += 1
            w.writerow([pid, cat, brand, sub, name, url, st, cnt])

    print(f"Total rows:       {len(rows)}")
    print(f"UNIQUE_MAPPED:    {sum(s['unique'] for s in cat_stats.values())}")
    print(f"DUPLICATE_SHARED: {sum(s['dup'] for s in cat_stats.values())}")
    print(f"MISSING:          {sum(s['missing'] for s in cat_stats.values())}")
    print(f"Shared URLs (>1): {sum(1 for u, c in url_counts.items() if c > 1)}")
    print("\nPer category:")
    for cat in sorted(cat_stats):
        s = cat_stats[cat]
        print(f"  {cat:34s} total={s['total']:2d} unique={s['unique']:2d} dup={s['dup']:2d} missing={s['missing']:2d}")

if __name__ == "__main__":
    main()
