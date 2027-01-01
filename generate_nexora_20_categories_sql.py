"""
Generates the safe, repeatable, idempotent SQL seed script for all 20 requested
Nexora categories (16-20 diverse realistic products per category = 336 new products),
plus a cleanup script for confirmed-broken legacy image paths and a full audit CSV.

Does NOT execute any SQL automatically!
Does NOT drop, truncate, or delete any existing user, cart, order, or product record.
"""

import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB_DIR = ROOT / "database"
DB_DIR.mkdir(parents=True, exist_ok=True)
IMG_DIR = ROOT / "frontend" / "public" / "product-images"

CATEGORIES_20 = {
    "Mobiles and tablets": [
        ("Samsung Galaxy A55 5G 128GB", "Samsung", "Smartphones", 36999, 24, "6.6-inch 120Hz Super AMOLED 5G phone with metal frame, 50MP OIS camera, and IP67 rating.", None),
        ("Samsung Galaxy A35 5G 128GB", "Samsung", "Smartphones", 27999, 30, "Smooth 120Hz AMOLED display smartphone with Exynos 1380 processor and 5000mAh battery.", None),
        ("OnePlus Nord CE4 Lite 5G 128GB", "OnePlus", "Smartphones", 17999, 36, "Everyday 5G smartphone featuring 5500mAh battery, 80W fast charging, and bright OLED screen.", None),
        ("OnePlus Nord 4 5G 256GB", "OnePlus", "Smartphones", 29999, 22, "Metal-unibody Snapdragon 7+ Gen 3 5G phone with 100W SUPERVOOC charging.", None),
        ("Motorola G85 5G 128GB Curved pOLED", "Motorola", "Smartphones", 16999, 32, "Ultra-slim 3D curved pOLED 5G smartphone with clean Android UI and Dolby stereo speakers.", None),
        ("Redmi Note 13 5G 128GB", "Redmi", "Smartphones", 15999, 44, "Slim bezel 120Hz AMOLED 5G handset with 108MP triple camera and 33W charging.", None),
        ("Redmi 13 5G 128GB Dual Glass", "Redmi", "Smartphones", 13999, 50, "Affordable 5G phone with Gorilla Glass, 108MP main lens, and 5030mAh battery.", None),
        ("Realme Narzo 70 Turbo 5G 128GB", "Realme", "Smartphones", 15999, 34, "Performance-tuned 5G phone with vapor chamber cooling and 120Hz esports display.", None),
        ("Vivo T3 5G 128GB", "Vivo", "Smartphones", 18999, 28, "Bright AMOLED 5G handset with Dimensity 7200 chipset and 44W flash charging.", None),
        ("iQOO Z9s 5G 128GB", "iQOO", "Smartphones", 19999, 26, "Curved-display 5G smartphone equipped with Sony IMX882 OIS camera and 5500mAh battery.", None),
        ("Samsung Galaxy Tab S9 FE 10.9-inch Wi-Fi", "Samsung", "Tablets", 34999, 18, "IP68 water-resistant 90Hz tablet bundled with S Pen and 8000mAh all-day battery.", None),
        ("Apple iPad 10th Gen 10.9-inch 64GB Wi-Fi", "Apple", "Tablets", 33900, 16, "All-screen Liquid Retina tablet powered by A14 Bionic with USB-C connectivity.", None),
        ("Apple iPad Air M2 11-inch 128GB", "Apple", "Tablets", 59900, 10, "Thin and powerful tablet running Apple M2 silicon with landscape stereo speakers.", None),
        ("Xiaomi Pad 6 11-inch 144Hz Tablet", "Xiaomi", "Tablets", 23999, 22, "2.8K productivity tablet built with Snapdragon 870, quad Dolby speakers, and metal chassis.", None),
        ("OnePlus Pad Go 11.35-inch ReadFit", "OnePlus", "Tablets", 19999, 26, "Eye-care 2.4K LCD tablet with 8000mAh battery and quad speakers for reading and video.", None),
        ("Lenovo Tab M11 with Pen 11-inch FHD", "Lenovo", "Tablets", 14999, 30, "Student-ready tablet featuring included stylus pen, split screen, and reading mode.", None),
        ("Amazon Kindle Paperwhite 11th Gen 16GB", "Amazon", "E-Readers", 14999, 25, "Glare-free 6.8-inch waterproof e-reader with adjustable warm light and weeks of battery.", None),
        ("Nokia 2660 Flip 4G VoLTE Phone", "Nokia", "Feature Phones", 4699, 42, "Classic dual-screen flip 4G phone with large tactile keys and reliable standby battery.", None),
    ],
    "Men's and women's fashion": [
        ("Allen Solly Royal Blue Oxford Shirt", "Allen Solly", "Casual Shirts", 1799, 45, "Breathable 100% cotton oxford shirt ideal for smart-casual office and weekend wear.", "shirt-blue.jpg"),
        ("Raymond Pure White Poplin Formal Shirt", "Raymond", "Formal Shirts", 2199, 38, "Tailored cotton poplin dress shirt offering crisp all-day comfort and clean collar line.", "shirt-white.jpg"),
        ("Van Heusen Jet Black Slim Formal Shirt", "Van Heusen", "Formal Shirts", 1999, 42, "Wrinkle-resistant cotton-blend dress shirt with spread collar and mitered cuffs.", "shirt-black.jpg"),
        ("Louis Philippe Maroon Twill Formal Shirt", "Louis Philippe", "Formal Shirts", 2299, 30, "Refined maroon fine-twill formal shirt crafted for executive meetings and evenings.", "shirt-maroon.jpg"),
        ("Peter England Emerald Green Formal Shirt", "Peter England", "Formal Shirts", 1649, 48, "Easy-care emerald green full-sleeve formal shirt with classic placket and pocket.", "shirt-green.jpg"),
        ("Levis Charcoal Pleated Formal Trousers", "Levis", "Formal Trousers", 2499, 36, "Structured charcoal wool-blend trousers with sharp front crease for formal attire.", "pants-formal-trousers.jpg"),
        ("Wrangler Khaki Relaxed Cotton Pants", "Wrangler", "Relaxed Fit Pants", 1899, 44, "Everyday relaxed-fit khaki twill pants featuring reinforced stitching and deep pockets.", "pants-relaxed-fit.jpg"),
        ("US Polo Olive Utility Cargo Pants", "US Polo", "Cargo Pants", 2299, 33, "Durable multi-pocket cargo trousers cut in a relaxed straight-leg silhouette.", "product-67.jpg"),
        ("Mufti Washed Stretch Cotton Chinos", "Mufti", "Cotton Chinos", 1999, 40, "Soft washed stretch cotton chinos tailored with a clean tapered ankle fit.", "product-66.jpg"),
        ("Roadster Men's Solid Crew T-Shirt Duo", "Roadster", "T-Shirts", 899, 80, "Pack of two combed cotton regular-fit crew-neck t-shirts with soft jersey finish.", None),
        ("Jack & Jones Indigo Slim Tapered Jeans", "Jack & Jones", "Jeans", 2799, 35, "Mid-rise stretch denim jeans in classic dark indigo wash with 5-pocket styling.", None),
        ("Fabindia Handloom Cotton Straight Kurta", "Fabindia", "Kurtas & Ethnic", 1890, 28, "Lightweight breathable cotton kurta with mandarin collar for festive gatherings.", None),
        ("Jockey Men's Brushed Fleece Zip Hoodie", "Jockey", "Winter Wear", 1749, 52, "Warm cotton-blend hooded sweatshirt with ribbed cuffs and front kangaroo pockets.", None),
        ("Marks & Spencer Tailored Navy Blazer", "Marks & Spencer", "Formal Wear", 5499, 18, "Single-breasted slim-fit navy blazer with notched lapel and smooth inner lining.", None),
        ("W for Woman Floral Printed Cotton Kurti", "W", "Women's Ethnic", 1599, 38, "A-line printed cotton kurti with three-quarter sleeves and subtle yoke detailing.", None),
        ("Biba Women's Festive Anarkali Kurta Set", "Biba", "Women's Ethnic", 3499, 22, "Flared cotton-silk anarkali kurta paired with matching straight pants and dupatta.", None),
        ("Vero Moda Women's High-Rise Mom Jeans", "Vero Moda", "Women's Western", 2499, 32, "Comfortable vintage-wash denim jeans featuring relaxed hip and tapered leg profile.", None),
        ("ONLY Women's Pleated Midi Wrap Dress", "ONLY", "Women's Western", 2199, 29, "Flowy lightweight woven midi dress with belted waist suited for brunch and office.", None),
        ("H&M Women's Ribbed Knit Cardigan", "H&M", "Winter Wear", 1899, 34, "Soft fine-knit button-front cardigan ideal for effortless layering across seasons.", None),
        ("Soch Women's Kanjeevaram Blend Saree", "Soch", "Sarees & Kurtis", 4299, 16, "Graceful woven saree accented with traditional zari border and matching blouse piece.", None),
    ],
    "Electronics and laptops": [
        ("Apple MacBook Air M3 13.6-inch 256GB", "Apple", "Laptops", 104900, 12, "Fanless ultrathin laptop featuring M3 silicon, Liquid Retina display, and 18-hour battery.", None),
        ("HP Pavilion 15 Core i5 13th Gen 16GB/512GB", "HP", "Laptops", 59990, 18, "Balanced productivity laptop with FHD IPS screen, backlit keyboard, and NVMe SSD.", None),
        ("Dell Inspiron 14 Ryzen 5 16GB/512GB SSD", "Dell", "Laptops", 52990, 20, "Compact 14-inch aluminum-lid laptop suited for coding, students, and hybrid work.", None),
        ("Lenovo IdeaPad Gaming 3 RTX 3050 16GB", "Lenovo", "Laptops", 64990, 14, "120Hz Full HD gaming laptop with dual-fan thermal system and dedicated graphics.", None),
        ("ASUS Vivobook 16 OLED Core i7 16GB/1TB", "ASUS", "Laptops", 74990, 10, "Vibrant 16-inch OLED creator laptop featuring thin bezels and ErgoSense keyboard.", None),
        ("Samsung 43-inch Crystal 4K UHD Smart TV", "Samsung", "Smart TVs", 31990, 14, "Ultra HD HDR television with PurColor panel, voice remote, and built-in streaming apps.", None),
        ("LG 55-inch 4K WebOS OLED Smart TV", "LG", "Smart TVs", 94990, 7, "Self-lit OLED TV supporting Dolby Vision, Dolby Atmos, and 120Hz gaming features.", None),
        ("LG UltraGear 27-inch QHD 165Hz Monitor", "LG", "Monitors", 21999, 16, "2560x1440 IPS gaming monitor with 1ms response time and HDR10 support.", None),
        ("Dell P2422H 24-inch FHD IPS Monitor", "Dell", "Monitors", 13499, 25, "Ergonomic height-and-pivot office monitor with ComfortView Plus low blue light.", None),
        ("Sony WH-1000XM5 Wireless ANC Headphones", "Sony", "Audio Systems", 26990, 18, "Industry-leading over-ear noise-canceling headphones with 30-hour battery life.", "demo-101.webp"),
        ("JBL Cinema SB271 2.1 Channel Soundbar", "JBL", "Audio Systems", 11999, 21, "220W Dolby Digital soundbar paired with wireless subwoofer and HDMI ARC.", None),
        ("Amazon Echo Plus Smart Home Speaker", "Amazon", "Audio Systems", 7999, 30, "Room-filling 360-degree smart speaker with built-in voice assistant hub.", "demo-99.webp"),
        ("Apple HomePod Mini Compact Speaker", "Apple", "Audio Systems", 9900, 24, "Compact spherical speaker delivering crisp balanced audio and smart controls.", "demo-103.webp"),
        ("Logitech MX Master 3S Wireless Mouse", "Logitech", "Keyboards & Mice", 8995, 34, "Ergonomic precision mouse with quiet clicks, 8000 DPI sensor, and MagSpeed wheel.", None),
        ("Keychron K2 V2 Mechanical Keyboard", "Keychron", "Keyboards & Mice", 7499, 22, "Compact 75% wireless mechanical keyboard with tactile switches for Mac and Windows.", None),
        ("Samsung T7 Shield 1TB Portable SSD", "Samsung", "Storage Drives", 8999, 38, "Rugged IP65 external NVMe SSD reaching up to 1050MB/s sequential read speeds.", None),
        ("Canon EOS R50 Mirrorless Camera Kit", "Canon", "Cameras", 64990, 9, "Lightweight 24.2MP APS-C mirrorless camera with 4K video and 18-45mm lens.", None),
        ("TP-Link Archer AX23 Wi-Fi 6 Router", "TP-Link", "Networking", 3299, 36, "AX1800 dual-band Wi-Fi 6 router optimized for streaming and low-latency gaming.", None),
    ],
    "Mobile accessories": [
        ("Anker 65W GaN Dual-Port USB-C Charger", "Anker", "Fast Charger", 2499, 45, "Compact GaN fast wall adapter powering smartphones, tablets, and ultrabooks.", "demo-104.webp"),
        ("Samsung 25W Super Fast Travel Adapter", "Samsung", "Fast Charger", 1299, 62, "Official compact USB-C Power Delivery wall charger optimized for Galaxy devices.", "demo-104.webp"),
        ("Belkin Braided USB-C to USB-C Cable 2m", "Belkin", "USB Cable", 999, 75, "Double-braided tangle-free 100W charging cable tested for 30,000+ bends.", "macc-usb-cable.jpg"),
        ("Portronics Konnect L 65W Fast USB-C Cable", "Portronics", "USB Cable", 399, 110, "Durable nylon-wrapped data and fast-charging cable with aluminum connector shells.", "macc-usb-cable.jpg"),
        ("Mi 20000mAh 33W SonicCharge Power Bank", "Xiaomi", "Power Bank", 2199, 52, "High-capacity triple-port portable battery pack with two-way 33W fast charging.", "demo-105.webp"),
        ("Ambrane 10000mAh Slim Pocket Power Bank", "Ambrane", "Power Bank", 1099, 68, "Compact matte-finish lithium polymer power bank with dual USB output ports.", None),
        ("Apple MagSafe Wireless Charging Puck", "Apple", "Wireless Charging Pad", 4299, 26, "Snap-on magnetic wireless charger delivering clean aligned desk charging.", "demo-102.webp"),
        ("Sony WF-C700N ANC True Wireless Earbuds", "Sony", "Wireless Earbuds", 6990, 24, "Compact noise-canceling TWS earbuds with clear vocal calls and IPX4 resistance.", "demo-100.webp"),
        ("Beats Flex Wireless Neckband Earphones", "Beats", "Wireless Earbuds", 4999, 30, "Magnetic tangle-free wireless neckband earphones delivering up to 12 hours playtime.", "demo-107.webp"),
        ("boAt Airdopes 141 True Wireless Earbuds", "boAt", "Wireless Earbuds", 1299, 72, "Budget-friendly TWS earbuds featuring low-latency mode and long case battery.", "demo-100.webp"),
        ("JBL Flip 6 Waterproof Bluetooth Speaker", "JBL", "Bluetooth Speaker", 9499, 20, "Rugged IP67 portable wireless speaker with bold bass and 12-hour playtime.", "demo-99.webp"),
        ("Spigen Mag Armor Matte Phone Case", "Spigen", "Mobile Case", 1499, 60, "Shock-absorbing protective smartphone case with raised bezel and textured grip.", "demo-108.webp"),
        ("ESR 3-Pack Tempered Glass Screen Guard", "ESR", "Screen Protector", 699, 95, "9H scratch-resistant glass screen protector bundle with alignment tray.", None),
        ("Portronics Adjustable Aluminum Phone Stand", "Portronics", "Mobile Stand", 499, 88, "Foldable dual-hinge desk mobile holder compatible with phones and mini tablets.", None),
        ("Anker 3-in-1 Foldable Travel Charging Pad", "Anker", "Wireless Charging Pad", 3499, 32, "Compact multi-device charging mat ideal for bedside tables and travel kits.", "demo-102.webp"),
        ("Logitech Bluetooth Selfie Ring Light Tripod", "Logitech", "Content Gear", 1699, 40, "Adjustable desk ring light with smartphone clamp for video calls and reels.", None),
    ],
    "Grocery, rice and pulses": [
        ("India Gate Feast Rozzana Basmati Rice 5kg", "India Gate", "Basmati Rice", 495, 85, "Aged long-grain fragrant basmati rice suited for daily pulao, biryani, and steamed rice.", None),
        ("Daawat Traditional Basmati Rice 5kg", "Daawat", "Basmati Rice", 699, 64, "Extra-long slender aromatic basmati grains that cook fluffy and separate.", None),
        ("24 Mantra Sona Masoori Raw Rice 10kg", "24 Mantra", "Everyday Rice", 760, 50, "Lightweight medium-grain table rice ideal for everyday South Indian meals.", None),
        ("Aashirvaad Shudh Chakki Wheat Atta 10kg", "Aashirvaad", "Atta & Flour", 465, 110, "Stone-ground whole wheat flour producing soft, wholesome homemade chapatis.", None),
        ("Pillsbury Multigrain Healthy Atta 5kg", "Pillsbury", "Atta & Flour", 315, 78, "Nutritious blend of wheat, oats, ragi, maize, chana, barley, and soya.", None),
        ("Fortune Besan Chana Flour 1kg", "Fortune", "Atta & Flour", 118, 120, "Fine-milled Bengal gram flour ideal for crispy pakoras, cheelas, and sweets.", None),
        ("Tata Sampann Unpolished Toor Dal 1kg", "Tata Sampann", "Dal & Pulses", 215, 95, "Naturally protein-rich unpolished split pigeon peas for authentic dal tadka.", None),
        ("Tata Sampann Unpolished Chana Dal 1kg", "Tata Sampann", "Dal & Pulses", 145, 130, "Sorted Bengal gram split lentils cooked smooth for curries and puran poli.", None),
        ("Organic Tattva Yellow Moong Dal 1kg", "Organic Tattva", "Dal & Pulses", 198, 92, "Easy-to-digest organic split yellow moong lentils for khichdi and soups.", None),
        ("Rajma Chitra Unpolished Kidney Beans 1kg", "Tata Sampann", "Dal & Pulses", 229, 76, "Uniform light-speckled kidney beans that turn creamy in Punjabi rajma gravies.", None),
        ("Fortune Sunlite Refined Sunflower Oil 5L", "Fortune", "Cooking Oil", 749, 60, "Light clear sunflower cooking oil fortified with vitamins A and D.", None),
        ("Saffola Gold Blended Edible Oil 5L", "Saffola", "Cooking Oil", 879, 54, "Rice bran and corn cooking oil blend formulated for balanced daily frying.", None),
        ("Borges Extra Virgin Olive Oil 1L Tin", "Borges", "Cooking Oil", 1399, 36, "First cold-pressed Mediterranean olive oil for salads, pasta, and roasting.", None),
        ("Amul Pure Cow Ghee 1L Tin", "Amul", "Ghee & Fats", 645, 68, "Rich grainy aroma pure cow ghee churned from fresh dairy cream.", None),
        ("Tata Salt Iodized Vacuum Evaporated 1kg", "Tata", "Sugar & Salt", 28, 300, "Free-flowing iodized table salt packed in moisture-locked retail pouch.", None),
        ("Everest Kashmiri Lal Chilli Powder 200g", "Everest", "Spices & Masala", 148, 110, "Vibrant deep-red mild-heat chilli powder suited for curries and tandoori dishes.", None),
        ("MDH Garam Masala Spice Blend 100g", "MDH", "Spices & Masala", 96, 125, "Classic aromatic blend of roasted Indian whole spices for home gravies.", None),
        ("Madhur Pure Hygienic Refined Sugar 5kg", "Madhur", "Sugar & Salt", 248, 90, "Sulphur-free crystal white sugar processed cleanly in a durable 5kg pack.", None),
    ],
    "Snacks, chocolates and beverages": [
        ("Tata Tea Gold Leaf & Dust Blend 1kg", "Tata Tea", "Tea & Coffee", 565, 85, "Rich Assam tea combining 15% rolled long leaves for fragrant golden brew.", None),
        ("Nescafé Classic Instant Coffee 200g Jar", "Nescafé", "Tea & Coffee", 645, 70, "Medium-dark roasted instant coffee granules with bold smooth aroma.", None),
        ("Bru Gold Freeze-Dried Coffee 100g", "Bru", "Tea & Coffee", 385, 60, "Rich blend of South Indian Arabica and Robusta beans roasted cleanly.", None),
        ("Twinings Chamomile & Honey Tea 25 Bags", "Twinings", "Tea & Coffee", 340, 64, "Caffeine-free soothing herbal infusion blending chamomile petals and honey notes.", None),
        ("Britannia Good Day Butter Cookies 600g", "Britannia", "Biscuits & Cookies", 120, 180, "Crispy golden butter biscuits baked fresh for daily tea-time snacking.", None),
        ("Sunfeast Dark Fantasy Choco Fills 300g", "Sunfeast", "Biscuits & Cookies", 145, 130, "Crunchy cocoa shells filled with velvety molten dark chocolate cream.", None),
        ("Oreo Vanilla Creme Sandwich Biscuits 500g", "Cadbury", "Biscuits & Cookies", 165, 145, "Family pack of crisp chocolate sandwich cookies layered with sweet vanilla creme.", None),
        ("Haldiram's Aloo Bhujia Crispy Namkeen 1kg", "Haldiram's", "Chips & Namkeen", 240, 125, "Savory spiced potato and gram-flour crispy sev ideal for family tea time.", None),
        ("Lay's Magic Masala Potato Chips 143g", "Lay's", "Chips & Namkeen", 50, 240, "Thin crispy potato chips seasoned with bold tangy Indian spice blend.", None),
        ("Bikaji Bikaneri Bhujia Sev 1kg", "Bikaji", "Chips & Namkeen", 265, 110, "Authentic crispy moth-bean savory snack spiced with black pepper and cardamom.", None),
        ("Lindt Excellence 70% Dark Chocolate 100g", "Lindt", "Chocolates", 495, 52, "Fine Swiss dark chocolate bar crafted with balanced cocoa richness and crisp snap.", None),
        ("Cadbury Dairy Milk Silk Roast Almond 143g", "Cadbury", "Chocolates", 185, 120, "Smooth creamy milk chocolate studded with crunchy roasted almond pieces.", None),
        ("Ferrero Rocher Hazelnut Chocolates 24 pcs", "Ferrero", "Chocolates", 895, 42, "Gift box of crispy wafer shells filled with hazelnut cream and whole roasted nut.", None),
        ("Real Fruit Power Mixed Fruit Juice 1L", "Real", "Juices & Drinks", 125, 110, "Blended tetra-pack juice drink made from real fruit concentrates.", None),
        ("Paper Boat Aamras Mango Drink 1L", "Paper Boat", "Juices & Drinks", 115, 95, "Velvety ripe mango beverage inspired by classic homemade summer aamras.", None),
        ("Tropicana 100% Orange Juice 1L", "Tropicana", "Juices & Drinks", 145, 88, "No-added-sugar refreshing citrus juice packed cleanly for breakfast tables.", None),
        ("Bournvita Chocolate Health Drink 1kg", "Cadbury", "Health Drinks", 415, 75, "Malted cocoa nutrition drink mix enriched with vitamin D, iron, and calcium.", None),
        ("Happilo Premium California Almonds 500g", "Happilo", "Healthy Snacks", 489, 80, "Raw crunchy whole almonds naturally rich in vitamin E, fiber, and plant protein.", None),
    ],
    "Detergents and cleaning supplies": [
        ("Surf Excel Matic Front Load Liquid 2L", "Surf Excel", "Laundry Detergent", 465, 95, "Fast-dissolving concentrated liquid detergent tailored for front-load washers.", None),
        ("Surf Excel Easy Wash Powder 5kg", "Surf Excel", "Laundry Detergent", 745, 70, "Stain-lifting hand- and machine-wash powder removing stubborn collar grime.", None),
        ("Ariel Complete Detergent Powder 4kg", "Ariel", "Laundry Detergent", 699, 78, "Enzyme-boosted laundry powder brightening whites and protecting vibrant colors.", None),
        ("Tide Double Power Lemon Powder 4kg", "Tide", "Laundry Detergent", 495, 86, "Fresh citrus-scented laundry detergent delivering crisp everyday fabric cleanliness.", None),
        ("Comfort After Wash Fabric Conditioner 2L", "Comfort", "Fabric Care", 419, 82, "Morning-fresh fabric softener keeping laundry smooth and gently fragranced.", None),
        ("Vanish Oxi Action Stain Remover 800ml", "Vanish", "Fabric Care", 249, 88, "Chlorine-free oxygen stain liquid safe on both white and colored garments.", None),
        ("Vim Dishwash Lemon Gel Refill 2L", "Vim", "Dishwash", 395, 115, "Grease-cutting concentrated lemon dish gel tough on oily pans, gentle on hands.", None),
        ("Pril Tamarind Shine Dishwash Liquid 750ml", "Pril", "Dishwash", 195, 108, "High-foam utensil cleanser formulated to remove burnt grease and food odors.", None),
        ("Finish All-in-One Dishwasher Tabs 60 Pack", "Finish", "Dishwash", 1199, 42, "Powerball dishwasher tablets cutting baked-on residue and protecting glassware.", None),
        ("Lizol Citrus Disinfectant Floor Cleaner 2L", "Lizol", "Floor Cleaners", 395, 105, "Multi-surface disinfectant liquid effective across tile, marble, and granite floors.", None),
        ("Harpic Power Plus Toilet Cleaner 2x1L", "Harpic", "Bathroom Cleaners", 365, 112, "Thick angled-nozzle gel tackling limescale and deep bathroom stains effortlessly.", None),
        ("Colin Glass & Surface Cleaner Spray 1L", "Colin", "Surface Sprays", 195, 128, "Streak-free shine spray suited for mirrors, glass tables, windows, and chrome.", None),
        ("Mr. Muscle Kitchen Degreaser Spray 500ml", "Mr. Muscle", "Surface Sprays", 245, 76, "Foaming stove and chimney cleaner breaking down sticky cooking oil splatter.", None),
        ("Scotch-Brite Heavy Duty Scrub Pad 6 Pack", "Scotch-Brite", "Cleaning Tools", 139, 160, "Long-lasting scouring pads removing stubborn cookware residue without tearing.", None),
        ("Gala Microfiber Spin Mop Bucket Set", "Gala", "Cleaning Tools", 1299, 34, "360-degree rotating microfiber mop with steel rod and quick-wring twin bucket.", None),
        ("Odonil Lavender Room Freshener Spray 220ml", "Odonil", "Air Fresheners", 159, 110, "Fine-mist ambient freshener neutralizing indoor odors with soft floral scent.", None),
    ],
    "Beauty and skincare": [
        ("CeraVe Foaming Facial Cleanser 236ml", "CeraVe", "Cleansers", 1199, 48, "Ceramide and niacinamide foaming gel cleanser suited for normal to oily skin.", None),
        ("Cetaphil Gentle Skin Cleanser 500ml", "Cetaphil", "Cleansers", 899, 62, "Fragrance-free soap-free creamy face wash formulated for sensitive skin.", None),
        ("Minimalist Niacinamide 10% Face Serum 30ml", "Minimalist", "Serums", 599, 76, "Lightweight daily treatment serum helping refine uneven texture and oiliness.", None),
        ("The Derma Co 10% Vitamin C Serum 30ml", "The Derma Co", "Serums", 649, 64, "Brightening antioxidant serum crafted to soften dullness and uneven skin tone.", None),
        ("Neutrogena Hydro Boost Water Gel 50g", "Neutrogena", "Moisturizers", 1099, 52, "Oil-free hyaluronic acid gel moisturizer locking in hydration without stickiness.", None),
        ("Pond's Super Light Gel Moisturizer 200ml", "Pond's", "Moisturizers", 425, 88, "Fast-absorbing water-fresh gel cream ideal for humid everyday skincare routines.", None),
        ("La Roche-Posay Anthelios SPF 50+ 50ml", "La Roche-Posay", "Sunscreens", 1850, 32, "Broad-spectrum ultra-light fluid sunscreen leaving an invisible non-greasy finish.", None),
        ("Aqualogica Glow+ Dewy Sunscreen SPF 50", "Aqualogica", "Sunscreens", 399, 94, "No-white-cast lightweight gel sunscreen enriched with papaya and vitamin C.", None),
        ("L'Oreal Paris Total Repair 5 Shampoo 650ml", "L'Oreal", "Haircare", 545, 74, "Repairing everyday shampoo infused with pro-keratin and ceramides.", None),
        ("Mamaearth Onion Hair Oil 250ml", "Mamaearth", "Haircare", 499, 68, "Nourishing botanical scalp oil blending onion seed, redensyl, and almond oil.", None),
        ("Tresemme Keratin Smooth Conditioner 335ml", "Tresemme", "Haircare", 395, 72, "Frizz-controlling smoothing conditioner leaving hair soft and manageable.", None),
        ("Maybelline Lash Sensational Mascara", "Maybelline", "Makeup", 449, 84, "Curved fanning brush mascara separating lashes cleanly for smudge-free definition.", None),
        ("Lakme 9to5 Matte Primer + Lipstick Duo", "Lakme", "Makeup", 599, 66, "Long-stay smooth matte lip color formulated to glide evenly without drying.", None),
        ("Biotique Bio Fruit Depigmentation Pack 75g", "Biotique", "Face Masks", 199, 92, "Botanical fruit-extract rinse-off mask refreshing tired and sun-exposed skin.", None),
        ("Vaseline Healthy Bright Body Lotion 400ml", "Vaseline", "Body Care", 345, 96, "Daily vitamin B3 nourishing lotion restoring soft moisture after bathing.", None),
        ("Himalaya Purifying Neem Face Wash 300ml", "Himalaya", "Cleansers", 329, 115, "Gentle herbal foaming face wash targeting excess oil and everyday impurities.", None),
    ],
    "Perfumes and personal care": [
        ("Calvin Klein CK One Eau de Toilette 100ml", "Calvin Klein", "Eau de Toilette", 3699, 32, "Iconic unisex citrus-green fragrance pairing bergamot, cardamom, and clean musk.", "demo-6.webp"),
        ("Chanel Coco Noir Eau de Parfum 100ml", "Chanel", "Eau de Parfum", 13900, 14, "Refined amber-woody evening perfume blending bergamot, rose, and patchouli.", "demo-7.webp"),
        ("Dior J'adore Eau de Parfum 100ml", "Dior", "Eau de Parfum", 12500, 16, "Luminous floral bouquet crafted from ylang-ylang, Damascena rose, and jasmine.", "demo-8.webp"),
        ("Dolce & Gabbana Dolce Shine EDP 75ml", "Dolce & Gabbana", "Eau de Parfum", 6850, 20, "Bright fruity-floral fragrance opening with juicy mango and sunlit jasmine.", "demo-9.webp"),
        ("Gucci Bloom Eau de Parfum 100ml", "Gucci", "Eau de Parfum", 9800, 18, "Rich white-floral perfume centered on natural tuberose and jasmine bud.", "demo-10.webp"),
        ("Davidoff Cool Water Men's EDT 125ml", "Davidoff", "Eau de Toilette", 4250, 36, "Crisp oceanic fragrance blending peppermint, lavender, and warm sandalwood.", None),
        ("Titan Skinn Raw Eau de Parfum 100ml", "Titan Skinn", "Eau de Parfum", 2395, 44, "Fresh everyday citrus-woody fragrance crafted for warm urban climates.", None),
        ("Bella Vita CEO Man Eau de Parfum 100ml", "Bella Vita", "Eau de Parfum", 699, 75, "Warm aromatic lemon, lavender, and vetiver scent built for office wear.", None),
        ("Nivea Fresh Active Men's Deodorant 150ml", "Nivea", "Deodorants", 225, 130, "Long-lasting ocean-extract deodorant spray keeping underarms fresh all day.", None),
        ("Fogg Master Napoleon Body Spray 150ml", "Fogg", "Deodorants", 249, 125, "No-gas concentrated fragrance spray delivering crisp everyday freshness.", None),
        ("Victoria's Secret Pure Seduction Mist 250ml", "Victoria's Secret", "Body Mists", 1799, 38, "Light refreshing body mist layered with sweet red plum and freesia notes.", None),
        ("Philips Series 3000 Cordless Beard Trimmer", "Philips", "Grooming", 1695, 45, "Self-sharpening steel blade trimmer with 20 lock-in length settings and USB charge.", None),
        ("Gillette Mach3 Turbo Razor + 4 Blades", "Gillette", "Grooming", 699, 80, "Ergonomic 3-blade razor handle with lubrication strip for smooth shaves.", None),
        ("Nivea Cocoa Nourish Body Lotion 600ml", "Nivea", "Bath & Body", 425, 92, "Deep-moisture body lotion infused with cocoa butter and vitamin E.", None),
        ("The Body Shop Tea Tree Body Wash 250ml", "The Body Shop", "Bath & Body", 595, 58, "Refreshing gel body wash formulated with purifying tea tree oil.", None),
        ("Plum BodyLovin' Hawaiian Rumba Shower Gel", "Plum", "Bath & Body", 345, 76, "Sulphate-free tropical cleansing body wash leaving soft beachy freshness.", None),
    ],
    "Home and kitchen": [
        ("Philips Viva 4.1L Digital Air Fryer", "Philips", "Air Fryers", 8499, 24, "Rapid Air technology fryer preparing crispy snacks and meals with minimal oil.", None),
        ("Prestige Iris 750W 4-Jar Mixer Grinder", "Prestige", "Mixer Grinders", 3299, 42, "Powerful copper-motor mixer featuring three steel jars and one juicer jar.", None),
        ("Sujata Dynamix 900W Mixer Grinder", "Sujata", "Mixer Grinders", 5899, 28, "Heavy-duty double-ball-bearing mixer built for dense spice grinding and batters.", None),
        ("Prestige PKOSS 1.5L Electric Kettle", "Prestige", "Electric Kettles", 799, 95, "Cordless stainless steel kettle with auto cut-off for boiling water quickly.", None),
        ("Philips 2000W Digital Induction Cooktop", "Philips", "Induction Cooktops", 2899, 46, "Touch-panel induction stove with preset menus and cool-touch glass surface.", None),
        ("Morphy Richards 2-Slice Pop-Up Toaster", "Morphy Richards", "Toasters", 1899, 52, "Wide-slot brushed steel toaster offering 7 browning shades and crumb tray.", None),
        ("Borosil Prima 42L Oven Toaster Griller", "Borosil", "OTGs", 8999, 17, "Motorized rotisserie convection OTG suited for baking, grilling, and roasting.", None),
        ("Prestige 5L Svachh Pressure Cooker", "Prestige", "Cookware", 2199, 60, "Deep-lid spillage-control pressure cooker compatible with gas and induction.", None),
        ("Hawkins Futura Non-Stick Dosa Tawa 28cm", "Hawkins", "Cookware", 1599, 54, "Hard-anodized even-heating flat tawa crafted for crisp dosas and rotis.", None),
        ("Wonderchef Nutri-Blend 400W Blender", "Wonderchef", "Blenders", 2699, 44, "Compact smoothie maker and dry spice grinder with two BPA-free jars.", None),
        ("Milton Thermosteel Flip Lid Flask 1L", "Milton", "Storage & Flasks", 999, 78, "Vacuum-insulated stainless steel bottle keeping drinks hot or cold all day.", None),
        ("Cello Checkers 18-Piece Storage Jar Set", "Cello", "Kitchen Storage", 899, 64, "Airtight transparent stackable pantry containers keeping pulses and snacks crisp.", None),
        ("Signoraware Borosilicate Glass Lunch Box", "Signoraware", "Kitchen Storage", 749, 70, "Microwave-safe leak-proof 3-container glass tiffin set with insulated carry bag.", None),
        ("Solimo Ceramic Coffee Mug Set of 6", "Solimo", "Dining", 649, 82, "Lead-free matte-glazed 330ml everyday mugs suitable for dishwasher and microwave.", None),
        ("Philips Hue White Ambiance Table Lamp", "Philips", "Home Decor", 4999, 22, "Minimalist bedside shade lamp offering dimmable warm-to-cool LED glow.", None),
        ("Ajanta Silent Sweep Wall Clock 12-inch", "Ajanta", "Home Decor", 649, 68, "No-ticking quartz wall clock featuring bold numerals and clean matte rim.", None),
        ("Story@Home Blackout Curtains Set of 2", "Story@Home", "Home Decor", 1399, 54, "Heavy-weave 7ft thermal blackout eyelet curtains softening bright glare.", None),
        ("Ugaoo Ceramic Indoor Planter Set of 3", "Ugaoo", "Home Decor", 899, 58, "Glazed stoneware tabletop pots with drainage holes for indoor desk plants.", None),
    ],
    "Home appliances": [
        ("Dyson V8 Absolute Cordless Vacuum", "Dyson", "Vacuum Cleaners", 32900, 10, "Lightweight cordless stick vacuum with up to 40 minutes fade-free suction.", None),
        ("Philips PowerPro Bagless Vacuum Cleaner", "Philips", "Vacuum Cleaners", 7999, 22, "1900W PowerCyclone 5 compact vacuum equipped with washable allergy filter.", None),
        ("Philips Dry Iron GC1905 1440W", "Philips", "Irons", 1599, 58, "Non-stick soleplate iron heating rapidly with pointed tip for shirt collars.", None),
        ("Tefal Steam Iron FV2838 2400W", "Tefal", "Irons", 3299, 34, "Ceramic-glide steam iron delivering strong continuous burst for crisp creases.", None),
        ("Honeywell Air Touch V2 Air Purifier", "Honeywell", "Air Purifiers", 8499, 20, "Three-stage H13 HEPA room purifier removing fine dust, smoke, and pollen.", None),
        ("Kent Grand Plus RO + UV Water Purifier", "Kent", "Water Purifiers", 16999, 15, "8-liter multi-stage RO, UV, and UF water purifier with TDS control valve.", None),
        ("Aquaguard Aura RO+UV+Copper Purifier", "Eureka Forbes", "Water Purifiers", 15499, 14, "Compact wall-mounted water purifier infused with active copper cartridge.", None),
        ("Crompton SilentPro BLDC Ceiling Fan", "Crompton", "Fans", 3499, 40, "Whisper-quiet energy-saving 1200mm smart ceiling fan with remote control.", None),
        ("Havells Swing Pedestal Fan 400mm", "Havells", "Fans", 2699, 36, "High-speed oscillating stand fan built with thermal overload protection.", None),
        ("Bajaj PMH 25 DLX 24L Air Cooler", "Bajaj", "Air Coolers", 4999, 28, "Compact honeycomb-pad personal room cooler on smooth castor wheels.", None),
        ("Bosch 7kg Front Load Washing Machine", "Bosch", "Washing Machines", 31990, 9, "5-star EcoSilence Drive inverter washer featuring hygiene steam cycle.", None),
        ("IFB 25L Convection Microwave Oven", "IFB", "Microwaves", 13490, 16, "Stainless steel cavity convection oven for baking, grilling, and reheating.", None),
        ("LG 260L Frost-Free Double Door Fridge", "LG", "Refrigerators", 26490, 8, "3-star smart inverter refrigerator with multi-airflow cooling shelves.", None),
        ("Racold Eterno Pro 15L Water Heater", "Racold", "Water Heaters", 8999, 19, "Titanium-enamel 5-star storage geyser built for high-rise water pressure.", None),
        ("Voltas 1.5 Ton 3-Star Inverter Split AC", "Voltas", "Air Conditioners", 33990, 7, "Convertible 4-in-1 copper condenser split AC delivering rapid summer cooling.", None),
        ("Usha Stitch Magic Portable Sewing Machine", "Usha", "Utility Appliances", 11990, 15, "Compact electric sewing machine with 21 built-in stitch patterns and free arm.", None),
    ],
    "Furniture": [
        ("Green Soul Monster Ergonomic Chair", "Green Soul", "Office Chairs", 14990, 14, "High-back lumbar-support desk chair featuring 4D armrests and tilt lock.", None),
        ("Cellbell Desire Mesh Office Chair", "Cellbell", "Office Chairs", 4999, 28, "Breathable mid-back swivel computer chair with cushioned seat for home offices.", None),
        ("Wakefit Orthopedic Memory Foam Mattress", "Wakefit", "Mattresses", 11999, 16, "7-zone queen-size orthopedic mattress with breathable washable outer cover.", None),
        ("Sleepyhead Original 3-Layer Foam Mattress", "Sleepyhead", "Mattresses", 9499, 18, "Medium-firm body-contouring double mattress shipped compressed in a box.", None),
        ("IKEA LINNMON / ADILS Study Desk 120cm", "IKEA", "Study Desks", 4999, 25, "Minimalist clean white work desk supported by sturdy powder-coated steel legs.", None),
        ("Pepperfry Foldable Wall Laptop Table", "Pepperfry", "Study Desks", 2499, 30, "Space-saving fold-flat wooden study desk ideal for compact bedrooms.", None),
        ("Solimo Engineered Wood 5-Tier Bookshelf", "Solimo", "Bookshelves", 4299, 22, "Walnut-finish open display rack organizing books, frames, and planters cleanly.", None),
        ("Urban Ladder Sheesham Coffee Table", "Urban Ladder", "Coffee Tables", 8999, 12, "Solid sheesham wood living room center table with lower storage shelf.", None),
        ("Nilkamal 4-Shelf Plastic Storage Rack", "Nilkamal", "Storage Racks", 2199, 38, "Tool-free ventilated utility organizer suited for kitchen pantry or balcony.", None),
        ("DeckUp Engineered Wood TV Console", "DeckUp", "TV Units", 5499, 18, "Walnut-finished entertainment unit fitting TVs up to 55 inches neatly.", None),
        ("Godrej Interio 2-Door Steel Wardrobe", "Godrej Interio", "Wardrobes", 16999, 8, "Powder-coated scratch-resistant almirah with built-in locker and hanging rail.", None),
        ("Sleepwell Folding Guest Mattress Bed", "Sleepwell", "Beds", 7499, 15, "Tri-fold portable dual-layer foam guest bed with removable zip cover.", None),
        ("Royaloak Fabric 3-Seater Sofa", "Royaloak", "Sofas", 22990, 6, "Modern tufted grey fabric living room sofa supported by solid wood legs.", None),
        ("Home Centre Solid Wood Dining Set (4-Seat)", "Home Centre", "Dining", 24990, 7, "Warm teak-finish four-seater dining table paired with cushioned slat chairs.", None),
        ("Solimo Shoe Rack Cabinet 12 Pairs", "Solimo", "Storage Racks", 3699, 20, "Compact closed-door foyer shoe cabinet keeping entryway tidy and dust-free.", None),
        ("IKEA LACK Floating Wall Shelf Set", "IKEA", "Shelving", 1499, 44, "Clean matte floating wall shelves with concealed mounting brackets.", None),
    ],
    "Hardware and power tools": [
        ("Bosch GSB 500W 10mm Impact Drill Kit", "Bosch", "Drill Machines", 3499, 26, "Variable-speed corded hammer drill bundled with 100-piece household bit kit.", None),
        ("Black+Decker 12V Cordless Drill Driver", "Black+Decker", "Drill Machines", 4299, 20, "Rechargeable lithium-ion cordless drill with 11 torque settings and LED light.", None),
        ("Stanley 69-Piece Home Hand Tool Kit", "Stanley", "Hand Tool Kits", 2899, 34, "Sturdy carry case storing hammer, pliers, ratchet, sockets, and screwdrivers.", None),
        ("Taparia 12-Piece Ring Spanner Set", "Taparia", "Wrenches", 1099, 48, "Forged chrome-vanadium steel open-and-ring wrenches built for workshop jobs.", None),
        ("Taparia 8-Piece Insulated Screwdriver Set", "Taparia", "Screwdrivers", 499, 76, "Magnetic-tip precision and flathead screwdrivers with anti-slip acetate handles.", None),
        ("Black+Decker 3.6V Cordless Screwdriver", "Black+Decker", "Screwdrivers", 1899, 42, "Compact USB-rechargeable electric screwdriver ideal for flat-pack furniture.", None),
        ("Bosch GWS 600 Angle Grinder 100mm", "Bosch", "Power Saws", 2699, 24, "670W compact metal and tile cutting grinder with burst-proof guard.", None),
        ("Freemans 5m Lockable Measuring Tape", "Freemans", "Measuring Tools", 249, 120, "Durable ABS-cased steel tape displaying crisp metric and imperial markings.", None),
        ("Bosch GLM 40 Laser Distance Measurer", "Bosch", "Measuring Tools", 4499, 18, "Digital laser meter calculating room length, area, and volume up to 40m.", None),
        ("Stanley Spirit Level Aluminum 30cm", "Stanley", "Measuring Tools", 549, 58, "Shock-resistant magnetic bubble level for hanging shelves and frames straight.", None),
        ("3M Heavy-Duty Mounting Tape 5m", "3M", "Adhesives", 349, 96, "Weather-resistant foam double-sided tape anchoring hooks and mirrors cleanly.", None),
        ("Pidilite Fevicol SH Wood Adhesive 1kg", "Pidilite", "Adhesives", 295, 110, "Strong synthetic resin woodworking glue trusted for carpentry and crafts.", None),
        ("WD-40 Multi-Use Maintenance Spray 420ml", "WD-40", "Lubricants", 449, 85, "Rust-loosening moisture-displacing spray protecting hinges, locks, and tools.", None),
        ("Stanley Cut-Resistant Work Gloves (2 Pairs)", "Stanley", "Safety Gear", 399, 90, "Breathable coated-palm safety gloves improving grip during DIY repairs.", None),
        ("Godrej Heavy-Duty Brass Padlock 60mm", "Godrej", "Locks", 549, 68, "Double-locking anti-rust brass padlock bundled with three precision keys.", None),
        ("Philips 10m Heavy-Duty Extension Reel", "Philips", "Electrical", 1299, 40, "Surge-protected 4-socket power extension board ideal for workshops and garages.", None),
    ],
    "Kids and toys": [
        ("LEGO Classic Creative Brick Box 484 pcs", "LEGO", "Building Blocks", 2799, 35, "Open-ended colorful brick tub encouraging imaginative builds for ages 4+.", None),
        ("LEGO Technic Pull-Back Race Car", "LEGO", "Building Blocks", 1999, 28, "Authentic mechanical gear build kit featuring pullback action motor.", None),
        ("Hot Wheels 10-Car Die-Cast Gift Pack", "Hot Wheels", "Die-Cast Cars", 1499, 48, "Assorted 1:64 scale metal stunt cars with smooth-rolling wheels and bold decals.", None),
        ("Hasbro Monopoly Classic Board Game", "Hasbro", "Board Games", 1199, 44, "Family property-trading board game complete with metal tokens and dice.", None),
        ("Funskool Scrabble Original Word Game", "Funskool", "Board Games", 799, 52, "Classic crossword strategy tabletop game building vocabulary for kids and adults.", None),
        ("Mattel Uno Classic Card Game", "Mattel", "Card Games", 199, 140, "Fast-paced color-and-number matching card game for 2 to 10 players.", None),
        ("Rubik's 3x3 Speed Cube Original", "Rubik's", "Puzzles", 499, 72, "Smooth-turning stickerless brain-teaser cube for focus and dexterity.", None),
        ("Skillmatics Science & Space Flash Cards", "Skillmatics", "Educational Toys", 399, 85, "Illustrated double-sided STEM learning cards sparking curiosity in young minds.", None),
        ("Smartivity Hydraulic Crane DIY Kit", "Smartivity", "Educational Toys", 1099, 38, "Build-it-yourself eco-wood crane demonstrating real syringe hydraulic motion.", None),
        ("Barbie Dreamtopia Princess Fashion Doll", "Barbie", "Dolls", 899, 46, "Posable fashion doll dressed in removable sparkly skirt, tiara, and shoes.", None),
        ("Dimpy Stuff Plush Teddy Bear 45cm", "Dimpy", "Soft Toys", 699, 64, "Ultra-soft washable plush teddy bear sewn with child-safe embroidered eyes.", None),
        ("Intex Inflatable Backyard Pool 5ft", "Intex", "Outdoor Toys", 1299, 26, "Sturdy three-ring splash pool fabricated from puncture-resistant vinyl.", None),
        ("R for Rabbit Kick Scooter with LED Wheels", "R for Rabbit", "Ride-Ons", 2499, 22, "Height-adjustable lean-to-steer 3-wheel scooter with rear foot brake.", None),
        ("Fisher-Price Rock-a-Stack Infant Toy", "Fisher-Price", "Toddler Toys", 499, 68, "Bright graduated stacking rings helping babies practice color and motor skills.", None),
        ("Crayola Washable Super Tips Markers 20", "Crayola", "Arts & Crafts", 549, 74, "Dual-line non-toxic washable coloring pens designed for school art projects.", None),
        ("Remote Control 1:16 Off-Road Monster Truck", "TechRC", "RC Toys", 1599, 34, "Rechargeable 2.4GHz RC stunt truck fitted with spring suspension and rubber tires.", None),
    ],
    "Books and stationery": [
        ("Atomic Habits by James Clear", "Penguin", "Non-Fiction", 449, 110, "Bestselling practical guide explaining how small habits create lasting results.", None),
        ("The Psychology of Money by Morgan Housel", "Jaico", "Non-Fiction", 325, 125, "Engaging essays unpacking mindset, patience, and smart financial choices.", None),
        ("Ikigai: Japanese Secret to a Long Life", "Penguin", "Non-Fiction", 399, 98, "Calm thoughtful book exploring purpose, balance, and mindful everyday habits.", None),
        ("Deep Work by Cal Newport", "Grand Central", "Non-Fiction", 425, 84, "Actionable strategies for focused, distraction-free creative and technical work.", None),
        ("The Alchemist by Paulo Coelho", "HarperCollins", "Fiction", 265, 130, "Timeless allegorical novel celebrating curiosity, courage, and personal dreams.", None),
        ("To Kill a Mockingbird by Harper Lee", "Arrow", "Fiction", 349, 90, "Pulitzer-winning classic novel exploring empathy, justice, and moral courage.", None),
        ("Sapiens by Yuval Noah Harari", "Vintage", "Non-Fiction", 499, 76, "Sweeping narrative tracing human history, culture, science, and cooperation.", None),
        ("Classmate Pulse Spiral Notebook Pack of 6", "Classmate", "Notebooks", 480, 140, "Smooth 70gsm ruled A4 spiral notebooks tailored for college and office notes.", None),
        ("Moleskine Classic Ruled Hardcover", "Moleskine", "Notebooks", 1799, 28, "Thread-bound archival journal with elastic closure and expandable rear pocket.", None),
        ("Parker Vector Matte Black Rollerball Pen", "Parker", "Pens & Markers", 375, 90, "Sleek stainless-clip rollerball pen engineered for smooth crisp signatures.", None),
        ("Pilot V7 Liquid Ink Pens Pack of 3", "Pilot", "Pens & Markers", 210, 160, "Precision 0.7mm needle-tip liquid ink pens favored for clean handwriting.", None),
        ("Faber-Castell Connector Sketch Pens 25", "Faber-Castell", "Art Supplies", 199, 120, "Washable vibrant clip-together coloring markers packed in sturdy carry case.", None),
        ("Post-it Super Sticky Notes Cube 400", "3M Post-it", "Desk Organizers", 285, 115, "Colorful repositionable memo cube adhering neatly to planners and monitors.", None),
        ("Casio FX-991CW Scientific Calculator", "Casio", "Calculators", 1495, 42, "High-resolution 540+ function calculator built for engineering and science exams.", None),
        ("Kabeer 7-Slot Mesh Metal Desk Organizer", "Kabeer", "Desk Organizers", 549, 64, "Powder-coated steel caddy neatly storing pens, scissors, clips, and sticky pads.", None),
        ("Camlin Kokuyo Camel Acrylic Color Set 12", "Camlin", "Art Supplies", 345, 86, "Rich opaque fast-drying artist acrylic tubes suited for canvas and craft board.", None),
    ],
    "Sports and fitness": [
        ("Boldfit TPE Non-Slip Yoga Mat 6mm", "Boldfit", "Yoga & Mats", 699, 85, "Double-sided textured eco-friendly exercise mat bundled with carrying strap.", None),
        ("Kore PVC Hex Dumbbell Set 10kg (2x5kg)", "Kore", "Dumbbells & Weights", 1199, 48, "Anti-roll hexagonal home workout dumbbells suited for strength conditioning.", None),
        ("Kore Adjustable Steel Dumbbell Set 20kg", "Kore", "Dumbbells & Weights", 3299, 26, "Customizable plate-loaded dumbbell kit with knurled anti-slip chrome rods.", None),
        ("Yonex Nanoray Light 18i Badminton Racquet", "Yonex", "Badminton", 1899, 36, "Full-graphite lightweight racquet crafted for quick net play and crisp clears.", None),
        ("Yonex Mavis 350 Nylon Shuttlecock Tube", "Yonex", "Badminton", 1099, 52, "Durable tournament-flight medium-speed nylon shuttles in tube of six.", None),
        ("Nivia Storm Rubber Football Size 5", "Nivia", "Football", 499, 65, "Durable 32-panel molded soccer ball engineered for turf, grass, and street play.", None),
        ("SG RSD Spark Kashmir Willow Cricket Bat", "SG", "Cricket", 1599, 32, "Full-size Kashmir willow bat offering thick edges and comfortable chevron grip.", None),
        ("Strauss Adjustable Skipping Jump Rope", "Strauss", "Cardio Gear", 299, 110, "Tangle-free ball-bearing jump rope with ergonomic foam grip handles.", None),
        ("Domyos Resistance Loop Bands Set of 5", "Domyos", "Strength Bands", 549, 76, "Progressive latex stretch bands ideal for warmups, mobility, and rehab work.", None),
        ("Vector X Matte Black Cycling Helmet", "Vector X", "Cycling", 999, 42, "Ventilated lightweight bike helmet with dial-fit adjustment and visor.", None),
        ("Cosco Championship Tennis Balls (3 Pack)", "Cosco", "Tennis", 265, 95, "High-bounce pressurized felt balls suitable for hard and clay courts.", None),
        ("Optimum Nutrition Gold Standard Whey 1kg", "ON", "Nutrition", 3299, 30, "Double-rich chocolate whey protein blend supporting post-workout recovery.", None),
        ("Boldfit Gym Shaker Bottle 700ml", "Boldfit", "Hydration", 279, 120, "Leak-proof BPA-free protein shaker featuring stainless steel mixing whisk.", None),
        ("Nivia Adjustable Wrist Support Pair", "Nivia", "Protective Gear", 249, 98, "Breathable elastic wrist wraps adding stability during heavy lifting.", None),
        ("Spalding TF-150 Outdoor Basketball Size 7", "Spalding", "Basketball", 1299, 38, "Pebbled rubber outdoor basketball with deep channels for confident dribbling.", None),
        ("Decathlon Fold-Flat Push-Up Bars Pair", "Domyos", "Strength Training", 599, 64, "Non-slip cushioned grip bars reducing wrist strain during bodyweight workouts.", None),
    ],
    "Footwear": [
        ("Nike Revolution 7 Running Shoes", "Nike", "Running Shoes", 3695, 34, "Lightweight breathable mesh runner with plush foam midsole and rubber outsole.", None),
        ("Adidas Ultrabounce Sports Sneakers", "Adidas", "Running Shoes", 4299, 26, "Responsive Bounce midsole trainers suited for daily runs and gym sessions.", None),
        ("ASICS Gel-Contend 8 Running Shoes", "ASICS", "Running Shoes", 3999, 28, "Supportive heel GEL cushioning shoes engineered for road distance running.", None),
        ("Campus Running Knit Lace-Up Shoes", "Campus", "Running Shoes", 1399, 58, "Breathable knitted upper sports shoes delivering everyday lightweight comfort.", None),
        ("Puma Smash v2 Leather Sneakers", "Puma", "Casual Sneakers", 2799, 42, "Classic court-inspired low-top sneakers with clean suede trim and rubber grip.", None),
        ("Red Tape White Minimalist Sneakers", "Red Tape", "Casual Sneakers", 1699, 50, "Versatile crisp white everyday sneakers featuring padded ankle collar.", None),
        ("Converse Chuck Taylor High-Top Canvas", "Converse", "Casual Sneakers", 3499, 24, "Iconic high-top canvas sneakers with vulcanized sole and contrast stitching.", None),
        ("Woodland Camel Nubuck Outdoor Boots", "Woodland", "Outdoor Boots", 3895, 22, "Rugged ankle-length outdoor boots with water-resistant leather and lug sole.", None),
        ("Bata Men's Black Derby Formal Shoes", "Bata", "Formal Shoes", 2199, 39, "Classic lace-up office derby shoes crafted with cushioned footbed.", None),
        ("Clarks Tan Slip-On Leather Loafers", "Clarks", "Loafers", 4599, 19, "Refined stitched tan leather loafers with breathable lining and flexible sole.", None),
        ("Hush Puppies Men's Oxford Dress Shoes", "Hush Puppies", "Formal Shoes", 3799, 25, "Polished formal leather oxfords built for long standing comfort.", None),
        ("Crocs Classic Lightweight Clogs", "Crocs", "Clogs", 2995, 55, "Water-friendly ventilated slip-on clogs with pivoting heel strap.", None),
        ("Sparx Men's Velcro Sports Sandals", "Sparx", "Sandals & Floaters", 949, 64, "Adjustable-strap outdoor sandals featuring contoured EVA footbed.", None),
        ("Skechers Go Walk Slip-On Shoes", "Skechers", "Walking Shoes", 4199, 28, "Flexible knit walking shoes with Air-Cooled memory foam insole.", None),
        ("Liberty Women's Cushioned Wedge Sandals", "Liberty", "Women's Footwear", 1299, 37, "Supportive everyday wedge sandals combining office polish with soft sole.", None),
        ("Bata Women's Ballet Flat Slip-Ons", "Bata", "Women's Footwear", 999, 46, "Simple flexible rounded-toe ballet flats tailored for daily commutes.", None),
    ],
    "Watches and accessories": [
        ("Longines Master Steel Chronograph Watch", "Longines", "Wrist Watches", 14500, 12, "Brushed stainless steel dress chronograph featuring clean dark dial and date.", "demo-94.webp"),
        ("Classic Two-Tone Steel Datejust Watch", "Rolex Style", "Wrist Watches", 9999, 16, "Two-tone stainless steel bracelet timepiece with fluted bezel elegance.", "demo-97.webp"),
        ("Classic Dive-Style Metal Sport Watch", "Submariner Style", "Wrist Watches", 8499, 20, "Bold black rotating-bezel sports watch with luminous hour markers.", "demo-98.webp"),
        ("Moonphase Brown Leather Dress Watch", "Cellini Style", "Wrist Watches", 7999, 18, "Rose-tone dress watch displaying moonphase sub-dial on stitched leather strap.", "demo-96.webp"),
        ("Classic Brown Leather Strap Wrist Watch", "Fossil Style", "Wrist Watches", 4999, 28, "Timeless cream-dial analog wristwatch paired with textured brown leather band.", "demo-93.webp"),
        ("Tortoiseshell Wayfarer Sunglasses", "Ray-Ban Style", "Sunglasses", 2299, 44, "Classic tortoiseshell browline UV-protection sunglasses with dark tinted lenses.", "demo-154.webp"),
        ("Classic Metal Aviator Sunglasses", "Ray-Ban Style", "Sunglasses", 2499, 40, "Timeless thin-frame aviator sunglasses with gradient tinted UV lenses.", "demo-155.webp"),
        ("Green Lens Sport Frame Sunglasses", "Oakley Style", "Sunglasses", 1999, 48, "Lightweight matte-black frame sunglasses fitted with emerald tinted lenses.", "demo-156.webp"),
        ("Clear Geometric Frame Sunglasses", "Urban Vogue", "Sunglasses", 1499, 52, "Contemporary translucent frame eyewear suited for sunny casual outings.", "demo-158.webp"),
        ("Urban Forest Brown Leather Bifold Wallet", "Urban Forest", "Wallets", 699, 85, "Stitched genuine dark brown leather wallet featuring card slots and bill sleeve.", "acc-wallet.jpg"),
        ("Navy Cotton Twill Baseball Cap", "Puma Style", "Caps", 599, 76, "Breathable structured navy six-panel cotton cap with curved brim.", "acc-cap.jpg"),
        ("Braided Black Leather Steel Bracelet", "Fossil Style", "Bracelets", 899, 64, "Hand-braided black leather wrist bracelet finished with brushed steel clasp.", "acc-bracelet.jpg"),
        ("Black Leather & Steel Keychain Fob", "Urban Forest", "Keychains", 399, 95, "Minimalist stitched leather loop keychain with brushed stainless split ring.", "acc-keychain.jpg"),
        ("Charcoal Canvas Leather Duffel Bag", "Urban Jungle", "Travel Bags", 2499, 34, "Roomy weekend travel duffel crafted in dark canvas with brown leather trim.", "acc-travel-bag.jpg"),
        ("White Faux-Leather Minimalist Backpack", "Skybags Style", "Backpacks", 1499, 48, "Structured daypack featuring drawstring top flap and slim shoulder straps.", "demo-175.webp"),
        ("Woodland Full-Grain Reversible Belt", "Woodland", "Belts", 1099, 56, "Classic black and brown reversible formal leather belt with rotating buckle.", None),
    ],
    "Daily essentials": [
        ("Colgate Total Advanced Toothpaste 300g", "Colgate", "Oral Care", 245, 150, "Antibacterial fluoride toothpaste protecting teeth, gums, and breath for 12 hours.", None),
        ("Oral-B CrossAction Soft Toothbrush 4 Pack", "Oral-B", "Oral Care", 199, 140, "Criss-cross angled bristles engineered for thorough gentle plaque removal.", None),
        ("Listerine Cool Mint Mouthwash 500ml", "Listerine", "Oral Care", 265, 95, "Refreshing mint oral rinse keeping breath cool after everyday brushing.", None),
        ("Dettol Original Bath Soap 4x125g", "Dettol", "Bath & Soaps", 215, 165, "Trusted germ-protection bathing bar infused with crisp clean pine fragrance.", None),
        ("Dove Cream Beauty Bath Bar Pack of 4", "Dove", "Bath & Soaps", 275, 140, "Moisturizing cream cleansing bars gentle on dry and sensitive everyday skin.", None),
        ("Pears Pure & Gentle Glycerine Soap 4 Pack", "Pears", "Bath & Soaps", 249, 130, "Mild transparent amber bathing bar enriched with pure glycerine and natural oils.", None),
        ("Origami Kitchen Paper Towels 4 Rolls", "Origami", "Paper Products", 229, 110, "Absorbent 2-ply food-safe kitchen tissue rolls suited for spills and drying.", None),
        ("Kleenex Soft Facial Tissue Box 3 Pack", "Kleenex", "Paper Products", 289, 98, "Lint-free soft 2-ply facial tissue boxes handy for desks and bedside tables.", None),
        ("Duracell Ultra AA Batteries Pack of 8", "Duracell", "Batteries", 299, 120, "Long-lasting alkaline AA cells powering remotes, toys, clocks, and mice.", None),
        ("Eveready AAA Alkaline Batteries Pack of 8", "Eveready", "Batteries", 215, 125, "Reliable compact AAA power cells suited for wireless keyboards and trimmers.", None),
        ("Philips 9W Cool Daylight LED Bulb 4 Pack", "Philips", "LED Bulbs", 349, 105, "Energy-saving flicker-free B22 LED bulbs designed with eye-comfort diffuser.", None),
        ("Freshwrapp Aluminium Foil Roll 72m", "Hindalco", "Kitchen Wrap", 329, 86, "Food-grade heat-retaining foil roll with built-in edge cutter for lunch prep.", None),
        ("Glad Cling Wrap Food Storage 30m", "Glad", "Kitchen Wrap", 185, 90, "BPA-free tight-seal cling wrap keeping chopped produce and leftovers fresh.", None),
        ("Presto Drawstring Trash Bags 90 Count", "Presto", "Waste Bags", 249, 130, "Leak-resistant medium garbage bags on three convenient perforated rolls.", None),
        ("All Out Ultra Mosquito Repellent Kit", "All Out", "Home Care", 195, 110, "Plug-in vaporizer machine plus dual refills for peaceful mosquito-free sleep.", None),
        ("Bajaj Almond Drops Hair Oil 300ml", "Bajaj", "Everyday Care", 215, 108, "Lightweight non-sticky daily hair oil enriched with almond and vitamin E.", None),
    ],
    "Health and hygiene": [
        ("Dettol Instant Hand Sanitizer 500ml", "Dettol", "Hand Sanitizers", 249, 125, "Quick-drying alcohol-based hand rub killing common surface germs without water.", None),
        ("Lifebuoy Total 10 Handwash Refill 1.5L", "Lifebuoy", "Hand Hygiene", 265, 115, "Mild foaming antibacterial liquid handwash keeping kitchens and baths hygienic.", None),
        ("Savlon Antiseptic Disinfectant Liquid 1L", "Savlon", "First Aid", 325, 98, "Sting-free antiseptic solution for minor cuts, scrapes, and hygiene laundry.", None),
        ("Band-Aid Washproof Adhesive Strips 100", "Band-Aid", "First Aid", 225, 140, "Flexible breathable adhesive bandages protecting small everyday scrapes cleanly.", None),
        ("Omron Digital Forehead/Oral Thermometer", "Omron", "Thermometers", 349, 76, "Fast accurate fever thermometer featuring audible ready alert and memory recall.", None),
        ("Omron HEM-7120 Automatic BP Monitor", "Omron", "BP Monitors", 2199, 28, "One-touch upper-arm blood pressure monitor displaying clear digital readings.", None),
        ("Dr Trust Pulse Oximeter Fingertip", "Dr Trust", "Monitoring Devices", 1499, 44, "Compact OLED fingertip SpO2 and pulse rate reader with lanyard included.", None),
        ("3M N95 Particulate Respirator Mask 5 Pack", "3M", "Masks", 399, 92, "Multi-layer snug-fit protective dust masks offering low breathing resistance.", None),
        ("Whisper Ultra Clean Sanitary Pads XL 44", "Whisper", "Feminine Hygiene", 495, 108, "Cottony-soft absorbent pads engineered for leak-free day and night comfort.", None),
        ("Carefree Breathable Panty Liners 40 Pack", "Carefree", "Feminine Hygiene", 249, 86, "Thin cotton-feel everyday liners providing fresh confidence between periods.", None),
        ("HealthKart HK Vitals Multivitamin 60", "HealthKart", "Supplements", 449, 72, "Daily balanced tablet blend of essential vitamins, minerals, and amino acids.", None),
        ("Carbamide Forte Vitamin D3 + K2 120 Tabs", "Carbamide Forte", "Supplements", 499, 64, "Bone and immune support supplement tablets in vegetarian formulation.", None),
        ("Volini Pain Relief Spray 100g", "Volini", "First Aid", 299, 95, "Fast-acting cooling topical spray easing muscle stiffness, sprains, and backache.", None),
        ("Hansaplast Cotton Crepe Bandage 8cm", "Hansaplast", "First Aid", 185, 105, "Washable elastic compression bandage offering secure joint support during recovery.", None),
        ("Sterillium Alcohol Hand Rub 500ml Pump", "Sterillium", "Hand Sanitizers", 399, 80, "Skin-gentle hospital-grade pump sanitizer ideal for office desks and clinics.", None),
        ("Himalaya PureHands Wipes 50 Count", "Himalaya", "Hand Hygiene", 149, 130, "Moist aloe-vera antibacterial pocket wipes handy for travel and commuting.", None),
    ],
}

def esc(s):
    return str(s).replace("'", "''")

def main():
    seed = [
        "-- =====================================================================",
        "-- Nexora 20-Category Safe Idempotent Product Seed Script",
        "-- Guarantees 16-20 diverse products in every requested category!",
        "-- Preserves all existing categories, products, IDs, users, carts & orders.",
        "-- Safe to re-run: uses INSERT IGNORE and WHERE NOT EXISTS guards.",
        "-- DO NOT execute automatically without backup & explicit user approval.",
        "-- =====================================================================",
        "USE salessavvy;",
        "START TRANSACTION;",
        "",
        "-- 1. Ensure all 20 requested Nexora categories exist",
    ]

    for cat in CATEGORIES_20.keys():
        seed.append(f"INSERT IGNORE INTO categories (category_name) VALUES ('{esc(cat)}');")

    seed.append("")
    seed.append("-- 2. Insert diverse, non-repetitive products per category")

    audit_rows = []
    img_counter = Counter()
    total_new = 0
    total_with_img = 0

    for cat_name, products in CATEGORIES_20.items():
        seed.append("")
        seed.append(f"-- Category: {cat_name} ({len(products)} products)")
        for (name, brand, sub, price, stock, desc, img_file) in products:
            if img_file and not (IMG_DIR / img_file).is_file():
                raise RuntimeError(f"Missing image file on disk: {img_file}")
            seed.append(
                "INSERT INTO products (name, description, price, stock, category_id, subcategory, brand, created_at, updated_at) "
                f"SELECT '{esc(name)}', '{esc(desc)}', {price:.2f}, {stock}, c.category_id, '{esc(sub)}', '{esc(brand)}', NOW(), NOW() "
                f"FROM categories c WHERE c.category_name = '{esc(cat_name)}' "
                f"AND NOT EXISTS (SELECT 1 FROM products p WHERE p.name = '{esc(name)}');"
            )
            local_path = f"/product-images/{img_file}" if img_file else ""
            if img_file:
                total_with_img += 1
                img_counter[local_path] += 1
                seed.append(
                    "INSERT INTO productimages (product_id, image_url) "
                    f"SELECT p.product_id, '{local_path}' FROM products p "
                    f"WHERE p.name = '{esc(name)}' "
                    "AND NOT EXISTS (SELECT 1 FROM productimages pi WHERE pi.product_id = p.product_id);"
                )
            audit_rows.append([
                cat_name, name, brand, sub, price, stock,
                "MATCHED" if img_file else "PENDING_PHOTO",
                local_path,
                "Verified local studio photo" if img_file else "No verified exact photo yet; UI renders clean placeholder"
            ])
            total_new += 1

    seed.extend([
        "",
        "COMMIT;",
        "",
        "-- Verification query",
        "SELECT c.category_id, c.category_name, COUNT(p.product_id) AS product_count",
        "  FROM categories c LEFT JOIN products p ON p.category_id = c.category_id",
        "  GROUP BY c.category_id, c.category_name ORDER BY c.category_name;",
    ])

    (DB_DIR / "04_nexora_20_categories_seed.sql").write_text("\n".join(seed) + "\n", encoding="utf-8")

    # Cleanup script for confirmed-bad / broken legacy image URLs (clears broken URL to empty string so clean placeholder shows instead of 404 or wrong phone!)
    cleanup = [
        "-- =====================================================================",
        "-- Nexora Safe Cleanup of Broken / Outdated / Placeholder Legacy Images",
        "-- Clears ONLY confirmed-broken, wrong-model, or placehold.co image URLs",
        "-- so the frontend displays a clean SVG placeholder instead of 404/wrong photo.",
        "-- Preserves all product records, IDs, prices, carts, and orders.",
        "-- =====================================================================",
        "USE salessavvy;",
        "START TRANSACTION;",
        "",
        "-- Clear deleted outdated mobile images (iPhone 5s, S7, S1, A57, C35)",
        "UPDATE productimages SET image_url = '' WHERE image_url IN (",
        "  '/product-images/demo-121.webp',",
        "  '/product-images/demo-125.webp',",
        "  '/product-images/demo-128.webp',",
        "  '/product-images/demo-131.webp',",
        "  '/product-images/demo-134.webp'",
        ");",
        "",
        "-- Clear deleted avatar jeans URL",
        "UPDATE productimages SET image_url = '' WHERE image_url LIKE '%product-68.jpg';",
        "",
        "-- Clear wrong watch image assigned to Belt products (IDs 147-151)",
        "UPDATE productimages SET image_url = '' WHERE product_id BETWEEN 147 AND 151 AND image_url = '/product-images/demo-93.webp';",
        "",
        "-- Clear external placehold.co URLs (Screen Protector & Mobile Stand)",
        "UPDATE productimages SET image_url = '' WHERE image_url LIKE 'https://placehold.co/%';",
        "",
        "COMMIT;",
    ]
    (DB_DIR / "05_nexora_cleanup_broken_images.sql").write_text("\n".join(cleanup) + "\n", encoding="utf-8")

    with (DB_DIR / "06_nexora_20_categories_report.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["category", "product_name", "brand", "subcategory", "price_inr", "stock", "image_status", "local_image_path", "notes"])
        w.writerows(audit_rows)

    print(f"Categories: {len(CATEGORIES_20)}")
    print(f"Total new products: {total_new}")
    print(f"With verified local image: {total_with_img}")
    print(f"Pending verified photo: {total_new - total_with_img}")
    for cat, items in CATEGORIES_20.items():
        print(f"  - {cat}: {len(items)} products")

if __name__ == "__main__":
    main()
