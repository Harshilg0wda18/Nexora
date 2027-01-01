"""
Politely queries Openverse API (commercial-reuse licensed images only) for
exact flagship Nexora products, validates title/dimensions/MIME, downloads
candidates to staging folder `scratch_ov_candidates/` for VISUAL inspection.
Does NOT write directly into `frontend/public/product-images/` or MySQL yet!
"""

import csv
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STAGE = ROOT / "scratch_ov_candidates"
STAGE.mkdir(parents=True, exist_ok=True)
UA = "NexoraCatalog/1.0 (local educational e-commerce demo; respectful rate limit)"

# (tag, mysql_product_name_exact, search_query, required_tokens_all_lowercase)
TARGETS = [
    ("canon_r50", "Canon EOS R50 Mirrorless Camera Kit", "Canon EOS R50 camera", ["canon", "r50"]),
    ("gopro_12", "GoPro HERO12 Black Action Camera", "GoPro HERO12 Black", ["gopro", "12"]),
    ("iphone_15", "Apple iPhone 15 128GB Black", "iPhone 15 black", ["iphone", "15"]),
    ("iphone_16_pro_blk", "iPhone 16 Pro - Black Titanium", "iPhone 16 Pro black", ["iphone", "16", "pro"]),
    ("iphone_16_pro_nat", "iPhone 16 Pro - Natural Titanium", "iPhone 16 Pro natural titanium", ["iphone", "16", "pro"]),
    ("iphone_16_pro_des", "iPhone 16 Pro - Desert Titanium", "iPhone 16 Pro desert titanium", ["iphone", "16", "pro"]),
    ("iphone_16_pro_wht", "iPhone 16 Pro - White Titanium", "iPhone 16 Pro white titanium", ["iphone", "16", "pro"]),
    ("iphone_16_ultra", "Apple iPhone 16 128GB Ultramarine", "iPhone 16 ultramarine", ["iphone", "16"]),
    ("ipad_10", "Apple iPad 10th Gen 10.9-inch 64GB Wi-Fi", "iPad 10th generation", ["ipad"]),
    ("macbook_air_m3", "Apple MacBook Air M3 13.6-inch 256GB", "MacBook Air M3", ["macbook", "air"]),
    ("airpods_pro_2", "Apple AirPods Pro (2nd Gen) USB-C", "AirPods Pro 2", ["airpods", "pro"]),
    ("sony_xm5", "Sony WH-1000XM5 Wireless ANC Headphones", "Sony WH-1000XM5", ["sony", "xm5"]),
    ("pixel_8a", "Google Pixel 8a 5G 128GB Obsidian", "Google Pixel 8a", ["pixel", "8a"]),
    ("pixel_9_pro", "Google Pixel 9 Pro - Black", "Google Pixel 9 Pro", ["pixel", "9", "pro"]),
    ("nothing_2a", "Nothing Phone 2a - Black", "Nothing Phone 2a", ["nothing", "2a"]),
    ("galaxy_s25", "Samsung Galaxy S25 - Black", "Samsung Galaxy S25", ["galaxy", "s25"]),
    ("kindle_pw", "Amazon Kindle Paperwhite 11th Gen 16GB", "Kindle Paperwhite", ["kindle", "paperwhite"]),
    ("rubiks_cube", "Rubik's 3x3 Speed Cube Original", "Rubik's Cube 3x3 white background", ["rubik"]),
    ("uno_cards", "Mattel Uno Classic Card Game", "Uno card game", ["uno"]),
    ("monopoly", "Hasbro Monopoly Classic Board Game", "Monopoly board game", ["monopoly"]),
    ("wd40", "WD-40 Multi-Use Maintenance Spray 420ml", "WD-40 spray can", ["wd-40"]),
    ("casio_calc", "Casio FX-991CW Scientific Calculator", "Casio scientific calculator", ["casio"]),
    ("lego_classic", "LEGO Classic Creative Brick Box 484 pcs", "LEGO classic bricks", ["lego"]),
    ("jbl_flip_6", "JBL Flip 6 Waterproof Bluetooth Speaker", "JBL Flip 6 speaker", ["jbl", "flip"]),
    ("dyson_v8", "Dyson V8 Absolute Cordless Vacuum", "Dyson V8 vacuum", ["dyson", "v8"]),
]

BAD_WORDS = ("diagram", "logo", "icon", "chart", "screenshot", "poster", "store", "shop", "crowd", "selfie", "event", "conference", "billboard", "magazine", "box", "package", "comparison", "vs", "repair", "teardown", "broken")

def get_bytes(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read(), r.headers.get_content_type()

def search_ov(query):
    params = urllib.parse.urlencode({
        "q": query,
        "page_size": 10,
        "mature": "false",
        "license_type": "commercial",
    })
    url = "https://api.openverse.org/v1/images/?" + params
    data, _ = get_bytes(url)
    return json.loads(data.decode("utf-8")).get("results", [])

def main():
    report = []
    saved = 0
    for idx, (tag, prod_name, query, req_tokens) in enumerate(TARGETS, 1):
        print(f"[{idx}/{len(TARGETS)}] {query}", flush=True)
        try:
            results = search_ov(query)
        except urllib.error.HTTPError as e:
            print(f"  HTTP {e.code} — stopping politely to respect rate limits.", flush=True)
            report.append([tag, prod_name, "", f"HTTP {e.code}", "", "", ""])
            if e.code == 429:
                break
            continue
        except Exception as e:
            print(f"  Error: {e}", flush=True)
            report.append([tag, prod_name, "", str(e), "", "", ""])
            continue

        picked = None
        for item in results:
            title = (item.get("title") or "").lower()
            if not all(tok in title for tok in req_tokens):
                continue
            if any(bw in title for bw in BAD_WORDS):
                continue
            img_url = item.get("thumbnail") or item.get("url")
            if not img_url:
                continue
            try:
                blob, mime = get_bytes(img_url)
            except Exception:
                continue
            ext = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}.get(mime)
            if not ext or len(blob) < 4000:
                continue
            fname = f"{tag}.{ext}"
            (STAGE / fname).write_bytes(blob)
            picked = (fname, item)
            saved += 1
            print(f"  STAGED {fname} | title={item.get('title')[:60]} | lic={item.get('license')}", flush=True)
            break

        if picked:
            fname, item = picked
            report.append([
                tag, prod_name, fname, item.get("title", ""),
                item.get("license", ""), item.get("creator", ""),
                item.get("foreign_landing_url", ""),
            ])
        else:
            print("  NO STRICT MATCH", flush=True)
            report.append([tag, prod_name, "", "NO_STRICT_MATCH", "", "", ""])

        time.sleep(2.2)

    out_csv = ROOT / "database" / "openverse_candidates_report.csv"
    with out_csv.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["tag", "product_name", "staged_file", "image_title", "license", "creator", "source_url"])
        w.writerows(report)

    print(f"\nDone. Staged {saved}/{len(TARGETS)} candidates for visual review in {STAGE}")
    print(f"Report: {out_csv}")

if __name__ == "__main__":
    main()
