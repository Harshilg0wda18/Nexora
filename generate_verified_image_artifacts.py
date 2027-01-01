import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
IMG_DIR = ROOT / "frontend" / "public" / "product-images"
PRODUCTS_CSV = ROOT / "products.csv"
SQL_OUT = ROOT / "update_product_images_verified.sql"
REPORT_OUT = ROOT / "verified_image_report.csv"

# Verified local image mapping (every file below was visually inspected)
# Format: (filename, status, source_type, source_or_license, notes)

SHIRT_COLOR_MAP = {
    "Maroon": ("shirt-maroon.jpg", "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Clean white-bg maroon formal shirt"),
    "Green":  ("shirt-green.jpg",  "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Clean white-bg emerald green formal shirt"),
    "Blue":   ("shirt-blue.jpg",   "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Clean white-bg royal blue formal shirt"),
    "White":  ("shirt-white.jpg",  "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Clean white-bg white formal shirt"),
    "Black":  ("shirt-black.jpg",  "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Clean white-bg black formal shirt"),
}

PANTS_STYLE_MAP = {
    "Relaxed Fit Pants": ("pants-relaxed-fit.jpg", "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Clean white-bg khaki relaxed-fit pants"),
    "Formal Trousers":   ("pants-formal-trousers.jpg", "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Clean white-bg charcoal formal trousers"),
    "Cotton Chinos":     ("product-66.jpg", "PRESERVED", "Openverse / Flickr", "CC BY 2.0 - Menswear Market", "Preserved existing clean chino stack photo"),
    "Cargo Pants":       ("product-67.jpg", "PRESERVED", "Openverse / Flickr", "CC BY-SA 2.0 - May Lee213", "Preserved existing white-bg navy cargo pants photo"),
    # Slim Fit Jeans intentionally unmatched (image gen quota exhausted; removed avatar jeans)
}

ACCESSORY_MAP = {
    ("Wallet", "Modern"):   ("acc-wallet.jpg", "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Clean white-bg leather bifold wallet"),
    ("Wallet", "Luxury"):   ("acc-wallet.jpg", "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Clean white-bg leather bifold wallet"),
    ("Wallet", "Sport"):    ("acc-wallet.jpg", "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Clean white-bg leather bifold wallet"),
    ("Wallet", "Premium"):  ("acc-wallet.jpg", "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Clean white-bg leather bifold wallet"),
    ("Wallet", "Classic"):  ("acc-wallet.jpg", "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Clean white-bg leather bifold wallet"),

    ("Sunglasses", "Modern"):  ("demo-154.webp", "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Tortoiseshell wayfarer sunglasses on white bg"),
    ("Sunglasses", "Luxury"):  ("demo-155.webp", "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Classic aviator sunglasses on white bg"),
    ("Sunglasses", "Sport"):   ("demo-156.webp", "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Green tinted sport sunglasses on white bg"),
    ("Sunglasses", "Premium"): ("demo-155.webp", "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Classic aviator sunglasses (excluded pixel party glasses)"),
    ("Sunglasses", "Classic"): ("demo-158.webp", "PRESERVED", "DummyJSON CDN", "Demo product asset (local)", "Preserved sunglasses photo on white bg"),

    ("Wrist Watch", "Modern"):  ("demo-94.webp", "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Longines Master Collection steel watch on white bg"),
    ("Wrist Watch", "Luxury"):  ("demo-97.webp", "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Two-tone classic datejust watch on white bg"),
    ("Wrist Watch", "Sport"):   ("demo-98.webp", "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Dive-style sport watch on white bg"),
    ("Wrist Watch", "Premium"): ("demo-96.webp", "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Moonphase leather strap watch on white bg"),
    ("Wrist Watch", "Classic"): ("demo-93.webp", "PRESERVED", "DummyJSON CDN", "Demo product asset (local)", "Preserved brown leather strap watch on white bg"),

    ("Backpack", "Modern"):  ("demo-175.webp", "PRESERVED", "DummyJSON CDN", "Demo product asset (local)", "Preserved white faux-leather backpack"),
    ("Backpack", "Luxury"):  ("demo-175.webp", "PRESERVED", "DummyJSON CDN", "Demo product asset (local)", "Preserved white faux-leather backpack"),
    ("Backpack", "Sport"):   ("demo-175.webp", "PRESERVED", "DummyJSON CDN", "Demo product asset (local)", "Preserved white faux-leather backpack"),
    ("Backpack", "Premium"): ("demo-175.webp", "PRESERVED", "DummyJSON CDN", "Demo product asset (local)", "Preserved white faux-leather backpack"),
    ("Backpack", "Classic"): ("demo-175.webp", "PRESERVED", "DummyJSON CDN", "Demo product asset (local)", "Preserved white faux-leather backpack"),

    ("Cap", "Modern"):  ("acc-cap.jpg", "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Replaced wrongly assigned cooking pot"),
    ("Cap", "Luxury"):  ("acc-cap.jpg", "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Replaced wrongly assigned cooking pot"),
    ("Cap", "Sport"):   ("acc-cap.jpg", "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Replaced wrongly assigned cooking pot"),
    ("Cap", "Premium"): ("acc-cap.jpg", "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Replaced wrongly assigned cooking pot"),
    ("Cap", "Classic"): ("acc-cap.jpg", "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Replaced wrongly assigned cooking pot"),

    ("Bracelet", "Modern"):  ("acc-bracelet.jpg", "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Clean white-bg braided leather & steel bracelet"),
    ("Bracelet", "Luxury"):  ("acc-bracelet.jpg", "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Clean white-bg braided leather & steel bracelet"),
    ("Bracelet", "Sport"):   ("acc-bracelet.jpg", "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Clean white-bg braided leather & steel bracelet"),
    ("Bracelet", "Premium"): ("acc-bracelet.jpg", "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Clean white-bg braided leather & steel bracelet"),
    ("Bracelet", "Classic"): ("acc-bracelet.jpg", "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Clean white-bg braided leather & steel bracelet"),

    ("Perfume", "Modern"):  ("demo-6.webp", "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Minimalist perfume bottle (CK One) on white bg"),
    ("Perfume", "Luxury"):  ("demo-7.webp", "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Black luxury perfume bottle (Chanel Coco Noir)"),
    ("Perfume", "Sport"):   ("demo-9.webp", "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Fresh perfume bottle (Dolce Shine) on white bg"),
    ("Perfume", "Premium"): ("demo-8.webp", "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Gold perfume bottle (Dior J'adore) on white bg"),
    ("Perfume", "Classic"): ("demo-10.webp", "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Classic perfume bottle (Gucci Bloom) on white bg"),

    ("Travel Bag", "Modern"):  ("acc-travel-bag.jpg", "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Clean white-bg charcoal & leather duffel travel bag"),
    ("Travel Bag", "Luxury"):  ("acc-travel-bag.jpg", "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Clean white-bg charcoal & leather duffel travel bag"),
    ("Travel Bag", "Sport"):   ("acc-travel-bag.jpg", "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Clean white-bg charcoal & leather duffel travel bag"),
    ("Travel Bag", "Premium"): ("acc-travel-bag.jpg", "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Clean white-bg charcoal & leather duffel travel bag"),
    ("Travel Bag", "Classic"): ("acc-travel-bag.jpg", "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Clean white-bg charcoal & leather duffel travel bag"),

    ("Keychain", "Modern"):  ("acc-keychain.jpg", "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Clean white-bg black leather & steel keychain"),
    ("Keychain", "Luxury"):  ("acc-keychain.jpg", "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Clean white-bg black leather & steel keychain"),
    ("Keychain", "Sport"):   ("acc-keychain.jpg", "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Clean white-bg black leather & steel keychain"),
    ("Keychain", "Premium"): ("acc-keychain.jpg", "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Clean white-bg black leather & steel keychain"),
    ("Keychain", "Classic"): ("acc-keychain.jpg", "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Clean white-bg black leather & steel keychain"),
}

MOBILE_ACC_MAP = {
    ("Fast Charger", "Ultra"):    ("demo-104.webp", "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Wall charger adapter & cable (replaced wireless pad)"),
    ("Fast Charger", "Premium"):  ("demo-104.webp", "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Wall charger adapter & cable (replaced wireless pad)"),
    ("Fast Charger", "Pro"):      ("demo-104.webp", "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Wall charger adapter & cable (replaced wireless pad)"),
    ("Fast Charger", "Standard"): ("demo-104.webp", "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Wall charger adapter & cable (replaced wireless pad)"),
    ("Fast Charger", "Basic"):    ("demo-104.webp", "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Wall charger adapter & cable (replaced wireless pad)"),

    ("USB Cable", "Ultra"):    ("macc-usb-cable.jpg", "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Clean white-bg braided USB-C cable"),
    ("USB Cable", "Premium"):  ("macc-usb-cable.jpg", "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Clean white-bg braided USB-C cable"),
    ("USB Cable", "Pro"):      ("macc-usb-cable.jpg", "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Clean white-bg braided USB-C cable"),
    ("USB Cable", "Standard"): ("macc-usb-cable.jpg", "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Clean white-bg braided USB-C cable"),
    ("USB Cable", "Basic"):    ("macc-usb-cable.jpg", "MATCHED", "Generated Studio Photo", "Original asset (full reuse)", "Clean white-bg braided USB-C cable"),

    ("Power Bank", "Ultra"):    ("demo-105.webp", "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Portable MagSafe battery pack power bank"),
    ("Power Bank", "Premium"):  ("demo-105.webp", "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Portable MagSafe battery pack power bank"),
    ("Power Bank", "Pro"):      ("demo-105.webp", "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Portable MagSafe battery pack power bank"),
    ("Power Bank", "Standard"): ("demo-105.webp", "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Portable MagSafe battery pack power bank"),
    ("Power Bank", "Basic"):    ("demo-105.webp", "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Portable MagSafe battery pack power bank"),

    ("Wireless Earbuds", "Ultra"):    ("demo-100.webp", "PRESERVED", "DummyJSON CDN", "Demo product asset (local)", "Preserved white TWS wireless earbuds"),
    ("Wireless Earbuds", "Premium"):  ("demo-100.webp", "PRESERVED", "DummyJSON CDN", "Demo product asset (local)", "Preserved white TWS wireless earbuds"),
    ("Wireless Earbuds", "Pro"):      ("demo-100.webp", "PRESERVED", "DummyJSON CDN", "Demo product asset (local)", "Preserved white TWS wireless earbuds"),
    ("Wireless Earbuds", "Standard"): ("demo-107.webp", "MATCHED",   "DummyJSON CDN", "Demo product asset (local)", "Wireless earphones neckband (Beats Flex)"),
    ("Wireless Earbuds", "Basic"):    ("demo-107.webp", "MATCHED",   "DummyJSON CDN", "Demo product asset (local)", "Wireless earphones neckband (Beats Flex)"),

    ("Bluetooth Headphones", "Ultra"):    ("demo-101.webp", "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Over-ear silver wireless headphones"),
    ("Bluetooth Headphones", "Premium"):  ("demo-101.webp", "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Over-ear silver wireless headphones"),
    ("Bluetooth Headphones", "Pro"):      ("demo-101.webp", "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Over-ear silver wireless headphones"),
    ("Bluetooth Headphones", "Standard"): ("demo-101.webp", "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Over-ear silver wireless headphones"),
    ("Bluetooth Headphones", "Basic"):    ("demo-101.webp", "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Over-ear silver wireless headphones"),

    ("Mobile Case", "Ultra"):    ("demo-108.webp", "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Silicone protective smartphone case"),
    ("Mobile Case", "Premium"):  ("demo-108.webp", "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Silicone protective smartphone case"),
    ("Mobile Case", "Pro"):      ("demo-108.webp", "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Silicone protective smartphone case"),
    ("Mobile Case", "Standard"): ("demo-108.webp", "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Silicone protective smartphone case"),
    ("Mobile Case", "Basic"):    ("demo-108.webp", "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Silicone protective smartphone case"),

    ("Bluetooth Speaker", "Ultra"):    ("demo-99.webp",  "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Cylindrical wireless smart speaker"),
    ("Bluetooth Speaker", "Premium"):  ("demo-103.webp", "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Compact spherical wireless speaker"),
    ("Bluetooth Speaker", "Pro"):      ("demo-99.webp",  "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Cylindrical wireless smart speaker"),
    ("Bluetooth Speaker", "Standard"): ("demo-103.webp", "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Compact spherical wireless speaker"),
    ("Bluetooth Speaker", "Basic"):    ("demo-99.webp",  "MATCHED", "DummyJSON CDN", "Demo product asset (local)", "Cylindrical wireless smart speaker"),

    ("Wireless Charging Pad", "Ultra"):    ("demo-102.webp", "PRESERVED", "DummyJSON CDN", "Demo product asset (local)", "Preserved white wireless charging pad"),
    ("Wireless Charging Pad", "Premium"):  ("demo-102.webp", "PRESERVED", "DummyJSON CDN", "Demo product asset (local)", "Preserved white wireless charging pad"),
    ("Wireless Charging Pad", "Pro"):      ("demo-102.webp", "PRESERVED", "DummyJSON CDN", "Demo product asset (local)", "Preserved white wireless charging pad"),
    ("Wireless Charging Pad", "Standard"): ("demo-102.webp", "PRESERVED", "DummyJSON CDN", "Demo product asset (local)", "Preserved white wireless charging pad"),
    ("Wireless Charging Pad", "Basic"):    ("demo-102.webp", "PRESERVED", "DummyJSON CDN", "Demo product asset (local)", "Preserved white wireless charging pad"),
}

def resolve_product(name, category):
    if category == "Shirts":
        for color, meta in SHIRT_COLOR_MAP.items():
            if name.endswith(f"{color} Shirt"):
                return meta
        return None
    if category == "Pants":
        for style, meta in PANTS_STYLE_MAP.items():
            if name.endswith(style):
                return meta
        return (None, "UNMATCHED", "", "", "Image generation quota exhausted; removed unrelated/avatar image")
    if category == "Accessories":
        parts = name.split(" - ")
        if len(parts) == 2:
            key = (parts[0].strip(), parts[1].strip())
            if key in ACCESSORY_MAP:
                return ACCESSORY_MAP[key]
        return (None, "UNMATCHED", "", "", "Image generation quota exhausted; removed wrong image if any")
    if category == "Mobile Accessories":
        parts = name.split(" - ")
        if len(parts) == 2:
            key = (parts[0].strip(), parts[1].strip())
            if key in MOBILE_ACC_MAP:
                return MOBILE_ACC_MAP[key]
        return (None, "UNMATCHED", "", "", "Image generation quota exhausted; needs dedicated clean product photo")
    if category == "Mobiles":
        return (None, "UNMATCHED", "", "", "Removed wrong/outdated phone model image (e.g. iPhone 5s, S7, S1, A57, C35); exact model & color photo required")
    return None

def main():
    with PRODUCTS_CSV.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    sql_lines = [
        "-- =====================================================================",
        "-- SalesSavvy Verified Product Images SQL Update Script",
        "-- REVIEW IMAGES & verified_image_report.csv BEFORE EXECUTING.",
        "-- Uses relative /product-images/<file> paths served from frontend/public.",
        "-- Only updates validated PRESERVED/MATCHED products; unmatched rows",
        "-- (e.g., exact-model Mobiles) are intentionally left untouched.",
        "-- =====================================================================",
        "USE salessavvy;",
        "START TRANSACTION;",
        "",
    ]

    report_rows = []
    counts = {"MATCHED": 0, "PRESERVED": 0, "UNMATCHED": 0}
    missing_on_disk = []

    for row in rows:
        pid = int(row["product_id"])
        name = row["name"]
        cat = row["category_name"]
        res = resolve_product(name, cat)
        if not res:
            filename, status, src_type, src_lic, notes = None, "UNMATCHED", "", "", "No verified mapping"
        else:
            filename, status, src_type, src_lic, notes = res

        if filename:
            if not (IMG_DIR / filename).is_file():
                missing_on_disk.append((pid, filename))
                filename, status, notes = None, "UNMATCHED", f"Missing file on disk: {filename}"

        counts[status] += 1
        local_path = f"/product-images/{filename}" if filename else ""
        report_rows.append([pid, name, cat, status, local_path, src_type, src_lic, notes])

        if filename:
            escaped_name = name.replace("'", "''")
            sql_lines.append(
                f"UPDATE productimages SET image_url = '{local_path}' "
                f"WHERE product_id = {pid} AND EXISTS ("
                f"SELECT 1 FROM products WHERE products.product_id = {pid} AND products.name = '{escaped_name}');"
            )

    sql_lines.extend([
        "",
        "COMMIT;",
        "",
        "-- Verification query:",
        "SELECT COUNT(*) AS local_verified_images FROM productimages WHERE image_url LIKE '/product-images/%';",
    ])

    SQL_OUT.write_text("\n".join(sql_lines) + "\n", encoding="utf-8")

    with REPORT_OUT.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["product_id", "name", "category_name", "status", "local_image_path", "source_type", "source_or_license", "notes"])
        w.writerows(report_rows)

    print(f"Total products: {len(rows)}")
    print(f"MATCHED:   {counts['MATCHED']}")
    print(f"PRESERVED: {counts['PRESERVED']}")
    print(f"UNMATCHED: {counts['UNMATCHED']}")
    print(f"Total SQL updates written: {counts['MATCHED'] + counts['PRESERVED']}")
    if missing_on_disk:
        print("MISSING ON DISK:", missing_on_disk)
    print(f"SQL saved to:    {SQL_OUT}")
    print(f"Report saved to: {REPORT_OUT}")

if __name__ == "__main__":
    main()
