"""
Adds the extra requested brand & model coverage (POCO, Honor, OPPO, Nothing, Google Pixel,
Galaxy Buds, OPPO Enco, OnePlus Buds, Noise, Boult, Realme, Zebronics, Sennheiser,
Acer, Garnier, Nykaa Cosmetics, Parle, Maggi, H&M, etc.) so major categories reach 22-30+ items.

Safe & idempotent (WHERE NOT EXISTS guards). Does NOT modify or delete existing rows.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB_DIR = ROOT / "database"

EXTRA_BRANDS_CATALOG = {
    "Mobiles and tablets": [
        ("Apple iPhone 16 128GB Ultramarine", "Apple", "Smartphones", 79900, 18, "6.1-inch Super Retina XDR OLED smartphone with A18 chip, Action button, and Camera Control."),
        ("Apple iPhone 15 128GB Black", "Apple", "Smartphones", 64900, 24, "Dynamic Island smartphone with 48MP main camera, USB-C charging, and Ceramic Shield."),
        ("Samsung Galaxy S24 FE 5G 128GB Graphite", "Samsung", "Smartphones", 59999, 20, "6.7-inch 120Hz Dynamic AMOLED 2X phone with Galaxy AI features and triple pro camera."),
        ("OnePlus 12R 5G 256GB Iron Gray", "OnePlus", "Smartphones", 39999, 22, "Snapdragon 8 Gen 2 flagship killer with 5500mAh battery and 100W fast charging."),
        ("OPPO Reno 12 Pro 5G 256GB Sunset Gold", "OPPO", "Smartphones", 36999, 19, "Slim quad-curved 120Hz AMOLED smartphone with 50MP telephoto portrait camera."),
        ("OPPO F27 Pro+ 5G 128GB Dusk Pink", "OPPO", "Smartphones", 27999, 25, "IP69 rugged dust- and waterproof 5G smartphone featuring vegan leather back."),
        ("Vivo V40 5G 256GB Ganges Blue", "Vivo", "Smartphones", 34999, 21, "ZEISS co-engineered portrait camera smartphone with Aura Light and 5500mAh battery."),
        ("Google Pixel 8a 5G 128GB Obsidian", "Google", "Smartphones", 49999, 16, "Compact Tensor G3 AI smartphone featuring 7 years of OS updates and clean Pixel camera."),
        ("Nothing Phone (2a) Plus 5G 256GB Grey", "Nothing", "Smartphones", 27999, 24, "Signature transparent Glyph-interface smartphone with Dimensity 7350 Pro processor."),
        ("POCO F6 5G 256GB Titanium", "POCO", "Smartphones", 29999, 26, "Snapdragon 8s Gen 3 performance smartphone with 1.5K 120Hz AMOLED and 90W charging."),
        ("POCO X6 Pro 5G 256GB Spectre Black", "POCO", "Smartphones", 24999, 30, "High-refresh Flow AMOLED 5G phone with Dimensity 8300-Ultra and OIS camera."),
        ("Honor 200 5G 256GB Moonlight White", "Honor", "Smartphones", 31999, 17, "Studio-grade portrait 5G phone with 120Hz OLED display and 5200mAh silicon-carbon battery."),
    ],
    "Mobile accessories": [
        ("Apple AirPods Pro (2nd Gen) USB-C", "Apple", "Wireless Earbuds", 24900, 18, "Active Noise Cancellation earbuds with Adaptive Audio, Transparency mode, and MagSafe case."),
        ("Samsung Galaxy Buds3 Pro Silver", "Samsung", "Wireless Earbuds", 19999, 20, "Dual-amplifier Hi-Fi ANC wireless earbuds featuring blade lights and adaptive EQ."),
        ("OPPO Enco Air3 Pro Wireless Earbuds", "OPPO", "Wireless Earbuds", 4999, 34, "Bamboo-fiber diaphragm LDAC earbuds offering 49dB ANC and 30-hour battery life."),
        ("OnePlus Buds 3 Metallic Gray", "OnePlus", "Wireless Earbuds", 5499, 38, "Dual-driver Hi-Res wireless earbuds with sliding volume touch controls and 49dB ANC."),
        ("Noise Buds VS104 Pro TWS Earbuds", "Noise", "Wireless Earbuds", 1699, 64, "Quad-mic ENC earbuds featuring Instacharge and 40-hour total playback."),
        ("Boult Audio Z40 Pro TWS Earbuds", "Boult", "Wireless Earbuds", 1499, 72, "Low-latency gaming wireless earbuds with deep bass drivers and 100-hour case playtime."),
        ("Realme Buds Air 6 Pro Glacier Silver", "Realme", "Wireless Earbuds", 4999, 30, "50dB smart ANC dual-driver earbuds with spatial audio and LDAC hi-res streaming."),
        ("Zebronics Zeb-Duke Wireless Headphones", "Zebronics", "Bluetooth Headphones", 1399, 55, "Over-ear cushioned Bluetooth headphones featuring RGB LEDs and 60-hour backup."),
        ("Sennheiser Momentum 4 Wireless Headphones", "Sennheiser", "Bluetooth Headphones", 24990, 12, "Audiophile-grade adaptive ANC headphones delivering an extraordinary 60-hour battery."),
        ("boAt Rockerz 450 Pro Wireless Headphones", "boAt", "Bluetooth Headphones", 1999, 58, "Lightweight on-ear Bluetooth headphones with 40mm drivers and 70-hour playback."),
    ],
    "Electronics and laptops": [
        ("Acer Aspire Lite Core i5 12th Gen 16GB", "Acer", "Laptops", 43990, 22, "Slim metal-body everyday laptop with 15.6-inch FHD display and 512GB NVMe SSD."),
        ("Acer Nitro V Gaming RTX 4050 16GB/512GB", "Acer", "Laptops", 76990, 12, "144Hz IPS gaming laptop featuring Intel Core i5 13th Gen and RTX 4050 graphics."),
        ("HP Victus 15 Ryzen 7 16GB/512GB RTX 3050", "HP", "Laptops", 69990, 14, "Balanced gaming and creator laptop with wide thermal vents and crisp 144Hz screen."),
        ("Lenovo ThinkPad E14 Gen 5 Core i5 16GB", "Lenovo", "Laptops", 68990, 15, "Business-grade durable laptop with tactile keyboard, fingerprint reader, and FHD+ panel."),
        ("Dell XPS 13 Intel Core Ultra 7 16GB/512GB", "Dell", "Laptops", 139990, 6, "Ultra-compact machined aluminum flagship ultrabook with edge-to-edge InfinityEdge screen."),
        ("ASUS ROG Zephyrus G14 OLED 16GB/1TB", "ASUS", "Laptops", 149990, 5, "Portable OLED creator and gaming powerhouse in sleek CNC aluminum chassis."),
        ("Apple Watch SE (2nd Gen) GPS 44mm", "Apple", "Smartwatches", 29900, 16, "Lightweight smartwatch with Retina display, crash detection, and workout tracking."),
        ("Samsung Galaxy Watch6 44mm Bluetooth", "Samsung", "Smartwatches", 22999, 19, "Sapphire crystal circular smartwatch with body composition and sleep coaching."),
    ],
    "Beauty and skincare": [
        ("Lakme Absolute Skin Natural Mousse Foundation", "Lakme", "Makeup", 850, 54, "Feather-light SPF 8 matte mousse foundation blending smoothly for natural coverage."),
        ("Maybelline Fit Me Matte+Poreless Foundation", "Maybelline", "Makeup", 549, 78, "Buildable medium-coverage liquid foundation tailored for normal to oily skin."),
        ("Garnier Bright Complete Vitamin C Face Wash", "Garnier", "Cleansers", 249, 96, "Brightening lemon-yuzu foam cleanser washing away dullness, oil, and urban grime."),
        ("Plum Green Tea Renewed Clarity Night Gel", "Plum", "Moisturizers", 575, 62, "Non-greasy overnight gel cream infused with green tea extracts and glycolic acid."),
        ("Nykaa Cosmetics Matte to Last Liquid Lipstick", "Nykaa Cosmetics", "Makeup", 599, 68, "Transfer-proof velvety matte liquid lip color offering rich single-swipe pigment."),
        ("L'Oreal Paris Revitalift Hyaluronic Serum 30ml", "L'Oreal Paris", "Serums", 999, 50, "Micro-hyaluronic acid plumping serum hydrating fine lines for supple skin."),
        ("Dove Intense Repair Hair Mask 300ml", "Dove", "Haircare", 495, 70, "Deep conditioning keratin-repair treatment restoring strength to dry brittle hair."),
        ("Mamaearth Ubtan Face Wash with Turmeric 150ml", "Mamaearth", "Cleansers", 399, 84, "Gentle saffron and turmeric foaming cleanser helping lift everyday tan and dirt."),
    ],
    "Snacks, chocolates and beverages": [
        ("Parle-G Gold Glucose Biscuits 1kg Pack", "Parle", "Biscuits & Cookies", 150, 210, "Classic crispy golden wheat glucose biscuits loved across Indian tea-time households."),
        ("Parle Hide & Seek Chocolate Chip Cookies 400g", "Parle", "Biscuits & Cookies", 130, 145, "Rich baked cocoa cookies generously studded with crunchy chocolate chips."),
        ("Maggi 2-Minute Masala Instant Noodles 12 Pack", "Maggi", "Noodles", 168, 195, "Quick family pack of India's favorite masala instant noodles with signature tastemaker."),
        ("Maggi Special Masala Instant Noodles 4 Pack", "Maggi", "Noodles", 76, 160, "Rich roasted aromatic spice variant of classic Maggi noodles ready in minutes."),
        ("Cadbury Celebrations Assorted Chocolate Gift Box", "Cadbury", "Chocolates", 250, 110, "Festive assortment box featuring Dairy Milk, 5 Star, and Gems favorites."),
        ("Britannia Marie Gold Tea Biscuits 950g", "Britannia", "Biscuits & Cookies", 140, 175, "Light crunchy wheat tea biscuits enriched with vitamins for everyday mornings."),
    ],
    "Men's and women's fashion": [
        ("H&M Relaxed Fit Cotton Poplin Shirt White", "H&M", "Casual Shirts", 1999, 34, "Clean modern relaxed-fit cotton shirt with pointed collar and rounded hem."),
        ("H&M Women's Ribbed Cotton Crew T-Shirt", "H&M", "Women's Western", 799, 52, "Soft fitted ribbed jersey tee tailored for effortless denim layering."),
        ("Nike Dri-FIT Men's Training T-Shirt", "Nike", "Activewear", 1795, 40, "Sweat-wicking breathable athletic tee keeping you cool through intense workouts."),
        ("Adidas Essentials 3-Stripes Track Pants", "Adidas", "Activewear", 2499, 36, "Tapered tricot joggers featuring signature side stripes and zip ankle cuffs."),
        ("Puma Essentials Fleece Pullover Hoodie", "Puma", "Winter Wear", 2799, 28, "Soft cotton-fleece hoodie with adjustable drawcord hood and front kangaroo pocket."),
    ],
}

def esc(s):
    return str(s).replace("'", "''")

def main():
    lines = [
        "-- =====================================================================",
        "-- Nexora Brand Coverage Expansion SQL (Safe & Repeatable)",
        "-- Adds requested flagship brands across Mobiles, Audio, Laptops,",
        "-- Beauty, Grocery/Snacks, and Fashion with WHERE NOT EXISTS guards.",
        "-- =====================================================================",
        "USE salessavvy;",
        "START TRANSACTION;",
        "",
    ]
    total = 0
    for cat, items in EXTRA_BRANDS_CATALOG.items():
        lines.append(f"-- {cat} (+{len(items)} requested brand products)")
        for name, brand, sub, price, stock, desc in items:
            lines.append(
                "INSERT INTO products (name, description, price, stock, category_id, subcategory, brand, created_at, updated_at) "
                f"SELECT '{esc(name)}', '{esc(desc)}', {price:.2f}, {stock}, c.category_id, '{esc(sub)}', '{esc(brand)}', NOW(), NOW() "
                f"FROM categories c WHERE c.category_name = '{esc(cat)}' "
                f"AND NOT EXISTS (SELECT 1 FROM products p WHERE p.name = '{esc(name)}');"
            )
            total += 1
        lines.append("")
    lines.append("COMMIT;")
    out = DB_DIR / "07_nexora_brand_expansion_seed.sql"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Generated {out} with {total} brand-expansion products.")

if __name__ == "__main__":
    main()
