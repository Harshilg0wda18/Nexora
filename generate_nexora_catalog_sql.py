"""
Generates safe, repeatable, idempotent SQL migration & 500+ product seed scripts
plus a full image audit CSV for the Nexora upgrade of SalesSavvy.

Does NOT execute any SQL against MySQL.
Does NOT delete, drop, truncate, or modify existing product IDs/prices/users/carts/orders.
"""

import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB_DIR = ROOT / "database"
DB_DIR.mkdir(parents=True, exist_ok=True)
IMG_DIR = ROOT / "frontend" / "public" / "product-images"

# All 25 requested Nexora categories (preserving the 5 existing legacy categories untouched)
NEW_CATEGORIES = [
    "Fashion and Clothing",
    "Footwear",
    "Mobiles and Tablets",
    "Mobile Accessories",
    "Electronics",
    "Computers and Laptops",
    "Grocery and Staples",
    "Rice, Flour, Pulses and Cooking Oil",
    "Snacks and Beverages",
    "Daily Essentials",
    "Detergents and Cleaning Supplies",
    "Beauty and Personal Care",
    "Perfumes and Fragrances",
    "Home Appliances",
    "Kitchen Appliances",
    "Furniture",
    "Home Decor",
    "Kids and Toys",
    "Baby Care",
    "Books and Stationery",
    "Sports and Fitness",
    "Hardware and Power Tools",
    "Automotive Accessories",
    "Pet Supplies",
    "Travel and Luggage",
]

# Diverse, realistic, non-repetitive demo products (NO artificial Modern/Luxury/Sport/Premium/Classic filler!)
# Tuple format: (name, brand, subcategory, price_inr, stock, description, verified_local_image_or_None)
CATALOG = {
    "Fashion and Clothing": [
        ("Allen Solly Navy Oxford Button-Down Shirt", "Allen Solly", "Casual Shirts", 1799, 45, "Breathable 100% cotton oxford shirt with button-down collar suited for office and weekend wear.", "shirt-blue.jpg"),
        ("Raymond Crisp White Poplin Dress Shirt", "Raymond", "Formal Shirts", 2199, 38, "Tailored-fit pure cotton poplin formal shirt designed for sharp all-day comfort.", "shirt-white.jpg"),
        ("Van Heusen Jet Black Slim Formal Shirt", "Van Heusen", "Formal Shirts", 1999, 42, "Wrinkle-resistant cotton-blend dress shirt with spread collar and mitered cuffs.", "shirt-black.jpg"),
        ("Louis Philippe Maroon Cotton Formal Shirt", "Louis Philippe", "Formal Shirts", 2299, 30, "Fine-twill maroon formal shirt crafted for executive and evening occasions.", "shirt-maroon.jpg"),
        ("Peter England Emerald Green Formal Shirt", "Peter England", "Formal Shirts", 1649, 48, "Easy-care emerald green full-sleeve formal shirt with classic placket and chest pocket.", "shirt-green.jpg"),
        ("Levis Charcoal Pleated Formal Trousers", "Levis", "Formal Trousers", 2499, 36, "Structured charcoal wool-blend trousers with crisp front crease for professional styling.", "pants-formal-trousers.jpg"),
        ("Wrangler Khaki Relaxed-Fit Cotton Pants", "Wrangler", "Relaxed Fit Pants", 1899, 44, "Everyday relaxed-fit khaki twill pants featuring reinforced seams and deep side pockets.", "pants-relaxed-fit.jpg"),
        ("US Polo Olive Utility Cargo Trousers", "US Polo", "Cargo Pants", 2299, 33, "Durable multi-pocket cargo pants cut in a comfortable straight-leg silhouette.", "product-67.jpg"),
        ("Mufti Assorted Stretch Cotton Chinos", "Mufti", "Cotton Chinos", 1999, 40, "Soft washed stretch cotton chinos with tapered ankles for versatile smart-casual wear.", "product-66.jpg"),
        ("Roadster Crew-Neck Cotton T-Shirt Pack", "Roadster", "T-Shirts", 899, 85, "Pack of two combed cotton solid crew-neck t-shirts with pre-shrunk soft jersey finish.", None),
        ("Fabindia Handloom Cotton Straight Kurta", "Fabindia", "Ethnic Wear", 1890, 28, "Lightweight breathable handloom cotton kurta with mandarin collar for festive gatherings.", None),
        ("Jockey Men's Zip-Up Fleece Hoodie", "Jockey", "Winter Wear", 1749, 52, "Cozy brushed cotton-blend hooded sweatshirt with ribbed cuffs and kangaroo pockets.", None),
        ("W for Woman Floral Printed Cotton Kurti", "W", "Ethnic Wear", 1599, 35, "A-line printed cotton kurti with three-quarter sleeves and subtle neckline detailing.", None),
        ("Marks & Spencer Tailored Navy Blazer", "Marks & Spencer", "Formal Wear", 5499, 18, "Single-breasted slim-fit navy blazer with notched lapel and breathable inner lining.", None),
    ],
    "Footwear": [
        ("Nike Revolution 7 Running Shoes", "Nike", "Running Shoes", 3695, 34, "Lightweight mesh running shoes with responsive foam midsole and flexible rubber outsole.", None),
        ("Adidas Ultrabounce Sports Sneakers", "Adidas", "Running Shoes", 4299, 26, "Cushioned Bounce midsole trainers designed for daily runs, gym workouts, and walking.", None),
        ("Puma Smash v2 Leather Casual Sneakers", "Puma", "Casual Sneakers", 2799, 42, "Low-top court-inspired casual sneakers with soft suede accents and grippy outsole.", None),
        ("Woodland Camel Nubuck Outdoor Boots", "Woodland", "Outdoor Boots", 3895, 22, "Rugged ankle-length outdoor boots built with water-resistant leather and lugged traction sole.", None),
        ("Bata Men's Black Derby Formal Shoes", "Bata", "Formal Shoes", 2199, 39, "Classic lace-up derby dress shoes with cushioned insole for office and formal events.", None),
        ("Clarks Tan Slip-On Leather Loafers", "Clarks", "Formal Shoes", 4599, 19, "Refined hand-stitched tan leather loafers featuring breathable lining and flexible sole.", None),
        ("Crocs Classic Lightweight Clogs", "Crocs", "Sandals & Floaters", 2995, 55, "Iconic water-friendly slip-on clogs with pivoting heel strap and ventilation ports.", None),
        ("Sparx Men's Athletic Sports Sandals", "Sparx", "Sandals & Floaters", 949, 64, "Adjustable Velcro-strap sports sandals with contoured EVA footbed for all-day grip.", None),
        ("Skechers Go Walk Slip-On Walking Shoes", "Skechers", "Walking Shoes", 4199, 28, "Breathable knit slip-on walking shoes with Air-Cooled memory foam insole.", None),
        ("Red Tape White Minimalist Sneakers", "Red Tape", "Casual Sneakers", 1699, 50, "Clean white synthetic leather everyday sneakers with padded collar and cupsole.", None),
        ("Liberty Women's Comfortable Wedge Sandals", "Liberty", "Women's Footwear", 1299, 37, "Supportive cushioned wedge sandals suitable for office commutes and festive occasions.", None),
        ("Campus Running Knit Lace-Up Shoes", "Campus", "Running Shoes", 1399, 58, "Breathable knitted upper sports shoes offering lightweight cushioning at everyday value.", None),
    ],
    "Mobiles and Tablets": [
        ("Samsung Galaxy Tab S9 FE 10.9-inch Wi-Fi", "Samsung", "Tablets", 34999, 20, "10.9-inch 90Hz display tablet with S Pen included, IP68 water resistance, and 8000mAh battery.", None),
        ("Apple iPad 10th Gen 10.9-inch 64GB Wi-Fi", "Apple", "Tablets", 33900, 18, "All-screen Liquid Retina tablet powered by A14 Bionic chip with USB-C and landscape camera.", None),
        ("Xiaomi Pad 6 11-inch 144Hz Tablet", "Xiaomi", "Tablets", 23999, 25, "Metal-body productivity tablet featuring Snapdragon 870, quad speakers, and 2.8K display.", None),
        ("OnePlus Pad Go 11.35-inch ReadFit Display", "OnePlus", "Tablets", 19999, 28, "2.4K eye-care LCD tablet with Dolby Atmos quad speakers and 8000mAh battery.", None),
        ("Lenovo Tab M11 with Pen 11-inch FHD", "Lenovo", "Tablets", 14999, 30, "Compact study and entertainment tablet bundled with stylus pen and split-screen mode.", None),
        ("Nokia 2660 Flip 4G VoLTE Feature Phone", "Nokia", "Feature Phones", 4699, 44, "Dual-screen clamshell 4G feature phone with large tactile buttons and long standby battery.", None),
        ("Samsung Galaxy A55 5G 128GB", "Samsung", "Smartphones", 36999, 22, "Metal-frame 5G smartphone with 120Hz Super AMOLED display, 50MP OIS camera, and IP67 rating.", None),
        ("OnePlus Nord CE4 Lite 5G 128GB", "OnePlus", "Smartphones", 17999, 34, "Everyday 5G smartphone featuring 5500mAh battery, 80W fast charging, and bright AMOLED screen.", None),
        ("Motorola G85 5G 128GB Curved pOLED", "Motorola", "Smartphones", 16999, 29, "Ultra-slim 3D curved pOLED 5G phone with clean Android experience and stereo speakers.", None),
        ("Redmi 13 5G 128GB Dual Glass", "Redmi", "Smartphones", 13999, 46, "108MP dual-camera 5G smartphone with 120Hz adaptive display and 33W fast charger.", None),
        ("Realme Narzo 70 Turbo 5G 128GB", "Realme", "Smartphones", 15999, 31, "Performance-tuned 5G smartphone with vapor chamber cooling and 120Hz OLED display.", None),
        ("Apple iPad Air M2 11-inch 128GB", "Apple", "Tablets", 59900, 12, "Pro-grade thin tablet powered by the Apple M2 chip supporting Apple Pencil Pro.", None),
    ],
    "Mobile Accessories": [
        ("Anker 65W GaN Dual-Port USB-C Fast Charger", "Anker", "Fast Charger", 2499, 45, "Compact GaN wall adapter capable of fast charging smartphones, tablets, and ultrabooks.", "demo-104.webp"),
        ("Belkin Braided USB-C to USB-C 100W Cable 2m", "Belkin", "USB Cable", 999, 75, "Tangle-free double-braided nylon charging cable tested for 30,000+ bends.", "macc-usb-cable.jpg"),
        ("Mi 20000mAh 33W SonicCharge Power Bank", "Xiaomi", "Power Bank", 2199, 52, "High-capacity triple-port portable power bank with two-way 33W fast charging support.", "demo-105.webp"),
        ("Apple MagSafe Wireless Charging Puck", "Apple", "Wireless Charging Pad", 4299, 26, "Magnetic alignment fast wireless charger delivering effortless snap-on charging.", "demo-102.webp"),
        ("Sony WF-C700N ANC True Wireless Earbuds", "Sony", "Wireless Earbuds", 6990, 24, "Compact noise-canceling TWS earbuds with clear vocal call quality and IPX4 splash resistance.", "demo-100.webp"),
        ("Beats Flex All-Day Wireless Neckband Earphones", "Beats", "Wireless Earbuds", 4999, 30, "Magnetic tangle-free wireless neckband earphones with up to 12 hours of listening time.", "demo-107.webp"),
        ("JBL Flip 6 Portable Waterproof Bluetooth Speaker", "JBL", "Bluetooth Speaker", 9499, 22, "Rugged IP67 portable wireless speaker with two-way driver system and 12-hour playtime.", "demo-99.webp"),
        ("Spigen Mag Armor Matte Protective Phone Case", "Spigen", "Mobile Case", 1499, 60, "Shock-absorbing TPU protective case with raised camera bezel and textured anti-slip grip.", "demo-108.webp"),
        ("ESR 3-Pack Tempered Glass Screen Protector", "ESR", "Screen Protector", 699, 95, "9H scratch-resistant edge-to-edge tempered glass with alignment installation frame.", None),
        ("Portronics Adjustable Aluminum Desk Phone Stand", "Portronics", "Mobile Stand", 499, 88, "Foldable dual-hinge aluminum smartphone and tablet holder with silicone anti-scratch pads.", None),
        ("Boat Airdopes 141 True Wireless Earbuds", "boAt", "Wireless Earbuds", 1299, 70, "Budget-friendly TWS earbuds with low-latency mode, ENx calls, and 42-hour combined playback.", "demo-100.webp"),
        ("Samsung 25W Super Fast Travel Adapter", "Samsung", "Fast Charger", 1299, 62, "Official compact USB-C Power Delivery wall adapter optimized for Galaxy smartphones.", "demo-104.webp"),
    ],
    "Electronics": [
        ("Samsung 43-inch Crystal 4K UHD Smart TV", "Samsung", "Smart TVs", 31990, 14, "Ultra HD HDR smart television with PurColor display, voice remote, and built-in streaming apps.", None),
        ("LG 55-inch 4K WebOS OLED Smart TV", "LG", "Smart TVs", 94990, 7, "Self-lit OLED panel television with Dolby Vision, Dolby Atmos, and 120Hz gaming mode.", None),
        ("Sony WH-1000XM5 Wireless ANC Headphones", "Sony", "Audio Systems", 26990, 19, "Flagship over-ear noise-canceling headphones with 30-hour battery and multipoint Bluetooth.", "demo-101.webp"),
        ("JBL Cinema SB271 2.1 Channel Soundbar", "JBL", "Audio Systems", 11999, 21, "220W Dolby Digital soundbar with wireless subwoofer and HDMI ARC connectivity.", None),
        ("Amazon Echo Plus Smart Home Speaker", "Amazon", "Audio Systems", 7999, 32, "360-degree room-filling smart speaker with built-in voice assistant and smart-home hub.", "demo-99.webp"),
        ("Apple HomePod Mini Compact Smart Speaker", "Apple", "Audio Systems", 9900, 24, "Compact spherical speaker delivering rich computational audio and seamless ecosystem control.", "demo-103.webp"),
        ("Canon EOS R50 Mirrorless Camera Kit", "Canon", "Cameras", 64990, 10, "Lightweight 24.2MP APS-C mirrorless camera with 4K video and 18-45mm kit lens.", None),
        ("GoPro HERO12 Black Action Camera", "GoPro", "Cameras", 34990, 15, "Waterproof 5.3K60 HDR action camera with HyperSmooth 6.0 stabilization for adventure filming.", None),
        ("Amazfit GTR 4 AMOLED Smartwatch", "Amazfit", "Smartwatches", 14999, 28, "Dual-band GPS smartwatch with classic circular dial, 150+ sports modes, and 14-day battery.", None),
        ("Noise ColorFit Pro 5 Smart Fitness Watch", "Noise", "Smartwatches", 3499, 48, "1.85-inch AMOLED smartwatch featuring Bluetooth calling, health tracking, and custom watch faces.", None),
        ("TP-Link Archer AX23 Wi-Fi 6 Dual-Band Router", "TP-Link", "Networking", 3299, 36, "AX1800 next-gen Wi-Fi 6 router designed for multi-device streaming and low-latency gaming.", None),
        ("Epson EcoTank L3250 All-in-One Wi-Fi Printer", "Epson", "Printers", 14299, 17, "Refillable ink-tank color print, scan, and copy printer with mobile wireless printing.", None),
    ],
    "Computers and Laptops": [
        ("Apple MacBook Air M3 13.6-inch 256GB", "Apple", "Laptops", 104900, 12, "Fanless ultrathin laptop featuring M3 chip, Liquid Retina display, and 18-hour battery life.", None),
        ("HP Pavilion 15 Core i5 13th Gen 16GB/512GB", "HP", "Laptops", 59990, 18, "Balanced everyday productivity laptop with FHD IPS screen, backlit keyboard, and SSD storage.", None),
        ("Dell Inspiron 14 Ryzen 5 16GB/512GB SSD", "Dell", "Laptops", 52990, 20, "Compact 14-inch aluminum-lid laptop ideal for students, coding, and remote work.", None),
        ("Lenovo IdeaPad Gaming 3 RTX 3050 16GB", "Lenovo", "Laptops", 64990, 14, "120Hz Full HD gaming laptop with dual-fan thermal cooling and fast NVMe storage.", None),
        ("ASUS Vivobook 16 OLED Core i7 16GB/1TB", "ASUS", "Laptops", 74990, 11, "16-inch vibrant OLED creator laptop with ergonomic ErgoSense keyboard and thin bezels.", None),
        ("LG UltraGear 27-inch QHD 165Hz Gaming Monitor", "LG", "Monitors", 21999, 16, "2560x1440 IPS display with 1ms response time, HDR10 support, and height-adjustable stand.", None),
        ("Dell P2422H 24-inch FHD IPS Office Monitor", "Dell", "Monitors", 13499, 25, "Ergonomic pivot-and-tilt office monitor featuring ComfortView Plus low blue light filter.", None),
        ("Logitech MX Master 3S Wireless Mouse", "Logitech", "Keyboards & Mice", 8995, 34, "Ergonomic precision mouse with 8000 DPI sensor, quiet clicks, and MagSpeed scroll wheel.", None),
        ("Keychron K2 V2 Mechanical Wireless Keyboard", "Keychron", "Keyboards & Mice", 7499, 22, "Compact 75% Bluetooth/USB-C mechanical keyboard with tactile switches for Mac and Windows.", None),
        ("Samsung T7 Shield 1TB Portable NVMe SSD", "Samsung", "Storage Drives", 8999, 39, "Rugged IP65 water- and dust-resistant external SSD with up to 1050MB/s read speeds.", None),
        ("WD Elements 2TB USB 3.0 External HDD", "Western Digital", "Storage Drives", 5899, 44, "Reliable plug-and-play desktop and photo backup hard drive with fast USB 3.0 transfer.", None),
        ("Anker 7-in-1 USB-C Multiport Hub Adapter", "Anker", "Laptop Accessories", 3199, 42, "Adds 4K HDMI, 100W PD passthrough, SD/microSD readers, and USB-A ports via one cable.", None),
    ],
    "Grocery and Staples": [
        ("Tata Sampann Unpolished Chana Dal 1kg", "Tata Sampann", "Dry Pulses", 145, 140, "Unpolished protein-rich Bengal gram split lentils sorted for consistent cooking quality.", None),
        ("Tata Salt Vacuum Evaporated Iodized 1kg", "Tata", "Sugar & Salt", 28, 320, "Free-flowing pure iodized table salt sealed in moisture-resistant retail pouch.", None),
        ("Everest Kashmiri Lal Chilli Powder 200g", "Everest", "Spices & Masala", 148, 110, "Vibrant mild-heat red chilli spice powder ideal for curries, tandoori marinades, and tadkas.", None),
        ("MDH Garam Masala Whole Spice Blend 100g", "MDH", "Spices & Masala", 96, 130, "Classic aromatic blend of roasted Indian spices for everyday home-style gravies.", None),
        ("Catch Sprinklers Black Pepper Powder 100g", "Catch", "Spices & Masala", 132, 95, "Freshly ground fine black pepper packed in an easy-dispensing sprinkler bottle.", None),
        ("Happilo Premium California Almonds 500g", "Happilo", "Dry Fruits", 489, 80, "Crunchy raw whole almonds rich in natural protein, vitamin E, and dietary fiber.", None),
        ("Vedaka Whole Cashew Nuts W320 500g", "Vedaka", "Dry Fruits", 515, 65, "Selected plump whole cashew nuts ideal for snacking, desserts, and rich curries.", None),
        ("Dabur Pure Forest Honey 1kg Glass Jar", "Dabur", "Condiments", 425, 72, "Natural unflavored honey packed in reusable glass jar for tea, toast, and dressings.", None),
        ("Kissan Fresh Tomato Ketchup 950g Bottle", "Kissan", "Condiments", 142, 115, "Thick tangy tomato ketchup made from sun-ripened tomatoes with no artificial colors.", None),
        ("Madhur Pure Hygienic Refined Sugar 5kg", "Madhur", "Sugar & Salt", 248, 90, "Sulphur-free crystal white sugar processed untouched by hand in sturdy 5kg pack.", None),
        ("Saffola Classic Masala Oats 500g", "Saffola", "Breakfast Staples", 199, 88, "Wholegrain savory oats blended with spices and vegetables for a quick warm breakfast.", None),
        ("Quaker Rolled Wholegrain Oats 1.5kg", "Quaker", "Breakfast Staples", 285, 96, "100% natural wholegrain oats ready in 3 minutes for porridge, smoothies, and baking.", None),
    ],
    "Rice, Flour, Pulses and Cooking Oil": [
        ("India Gate Feast Rozzana Basmati Rice 5kg", "India Gate", "Basmati Rice", 495, 85, "Aged long-grain fragrant basmati rice ideal for everyday pulao, biryani, and steamed rice.", None),
        ("Daawat Traditional Basmati Rice 5kg", "Daawat", "Basmati Rice", 699, 64, "Extra-long slender aromatic basmati grains that fluff cleanly and stay separate.", None),
        ("Sona Masoori Raw Ponni Rice 10kg Bag", "24 Mantra", "Everyday Rice", 760, 50, "Lightweight medium-grain South Indian table rice suited for daily meals and pongal.", None),
        ("Aashirvaad Shudh Chakki Whole Wheat Atta 10kg", "Aashirvaad", "Atta & Flour", 465, 110, "Stone-ground whole wheat flour producing soft, fluffy chapatis and rotis.", None),
        ("Pillsbury Multigrain Healthy Atta 5kg", "Pillsbury", "Atta & Flour", 315, 78, "Nutritious blend of wheat, oats, ragi, maize, chana, barley, and soya flour.", None),
        ("Fortune Besan Chana Flour 1kg", "Fortune", "Atta & Flour", 118, 120, "Fine-milled Bengal gram flour for crispy pakoras, cheelas, and traditional sweets.", None),
        ("24 Mantra Organic Toor Dal 1kg", "24 Mantra", "Dal & Pulses", 235, 75, "Certified organic split pigeon peas cultivated without synthetic pesticides.", None),
        ("Organic Tattva Yellow Moong Dal 1kg", "Organic Tattva", "Dal & Pulses", 198, 92, "Easy-to-digest yellow split moong lentils ideal for khichdi, soups, and tadka dal.", None),
        ("Fortune Sunlite Refined Sunflower Oil 5L", "Fortune", "Cooking Oil", 749, 60, "Light clear sunflower cooking oil fortified with vitamins A and D in easy-pour jar.", None),
        ("Saffola Gold Blended Edible Oil 5L", "Saffola", "Cooking Oil", 879, 54, "Heart-friendly rice bran and corn oil blend engineered for balanced fatty acid profile.", None),
        ("Borges Extra Virgin Olive Oil 1L Tin", "Borges", "Cooking Oil", 1399, 36, "First cold-pressed Mediterranean extra virgin olive oil for salads and light sautéing.", None),
        ("Amul Pure Cow Ghee 1L Tin", "Amul", "Ghee & Fats", 645, 68, "Rich grainy aroma pure cow ghee crafted from fresh dairy cream.", None),
    ],
    "Snacks and Beverages": [
        ("Tata Tea Gold Leaf & Dust Blend 1kg", "Tata Tea", "Tea & Coffee", 565, 85, "Balanced Assam tea blend with 15% gently rolled long leaves for rich aroma.", None),
        ("Nescafé Classic Instant Coffee 200g Jar", "Nescafé", "Tea & Coffee", 645, 70, "Medium-dark roasted instant coffee granules delivering smooth full-bodied flavor.", None),
        ("Bru Gold Freeze-Dried Coffee 100g", "Bru", "Tea & Coffee", 385, 60, "Rich blend of South Indian Arabica and Robusta beans with unmistakable roast.", None),
        ("Britannia Good Day Butter Cookies 600g", "Britannia", "Biscuits & Cookies", 120, 180, "Crispy golden butter biscuits baked for everyday tea-time snacking.", None),
        ("Sunfeast Dark Fantasy Choco Fills 300g", "Sunfeast", "Biscuits & Cookies", 145, 130, "Crunchy cocoa cookie shells filled with molten smooth dark chocolate cream.", None),
        ("Haldiram's Aloo Bhujia Crispy Namkeen 1kg", "Haldiram's", "Chips & Namkeen", 240, 125, "Savory spiced potato and gram flour crispy snack packed fresh for family gatherings.", None),
        ("Lay's India's Magic Masala Potato Chips 143g", "Lay's", "Chips & Namkeen", 50, 240, "Crispy ridge-thin potato chips dusted with bold tangy Indian spice seasoning.", None),
        ("Real Fruit Power Mixed Fruit Juice 1L", "Real", "Juices & Drinks", 125, 110, "Tetra-packed blended juice drink made from real fruit concentrates with zero preservatives.", None),
        ("Paper Boat Aamras Mango Drink 1L", "Paper Boat", "Juices & Drinks", 115, 95, "Velvety thick ripe mango beverage inspired by classic homemade summer aamras.", None),
        ("Bournvita Chocolate Health Drink 1kg Refill", "Cadbury", "Health Drinks", 415, 75, "Malted chocolate nutrition drink mix fortified with vitamin D, iron, and calcium.", None),
        ("Lindt Excellence 70% Dark Chocolate Bar 100g", "Lindt", "Chocolates", 495, 52, "Smooth Swiss dark chocolate bar crafted with balanced cocoa bitterness and snap.", None),
        ("Twinings Chamomile & Honey Herbal Tea 25 Bags", "Twinings", "Tea & Coffee", 340, 64, "Caffeine-free calming evening infusion combining golden chamomile flowers and honey notes.", None),
    ],
    "Daily Essentials": [
        ("Colgate Total Advanced Health Toothpaste 300g", "Colgate", "Oral Care", 245, 150, "Antibacterial fluoride toothpaste offering 12-hour whole-mouth protection.", None),
        ("Oral-B CrossAction Soft Toothbrush Pack of 4", "Oral-B", "Oral Care", 199, 140, "Angled criss-cross bristles reach deep between teeth for thorough gentle plaque removal.", None),
        ("Listerine Cool Mint Mouthwash 500ml", "Listerine", "Oral Care", 265, 95, "Refreshing mint antiseptic mouthwash leaving breath cool and clean after brushing.", None),
        ("Dettol Original Germ Protection Bath Soap 4x125g", "Dettol", "Bath & Soaps", 215, 165, "Trusted everyday bathing bar soap with fresh pine scent for hygienic cleansing.", None),
        ("Dove Cream Beauty Bathing Bar Pack of 4", "Dove", "Bath & Soaps", 275, 140, "Moisturizing cream cleansing bar gentle on dry and sensitive skin.", None),
        ("Origami So Soft Kitchen Paper Towels 4 Rolls", "Origami", "Paper Products", 229, 110, "Highly absorbent 2-ply kitchen tissue rolls made from virgin food-safe pulp.", None),
        ("Kleenex Facial Tissues Soft Box Pack of 3", "Kleenex", "Paper Products", 289, 98, "Ultra-soft 2-ply lint-free facial tissue boxes suited for home and office desks.", None),
        ("Duracell Ultra AA Alkaline Batteries Pack of 8", "Duracell", "Batteries", 299, 120, "Long-lasting alkaline batteries engineered for remotes, toys, and wireless mice.", None),
        ("Philips 9W B22 Cool Daylight LED Bulb Pack of 4", "Philips", "Lighting", 349, 105, "Energy-saving flicker-free LED bulbs with eye-comfort diffuser and long lifespan.", None),
        ("Freshwrapp Aluminium Food Foil Roll 72m", "Hindalco", "Kitchen Wrap", 329, 86, "Food-grade heat-retaining foil roll with serrated cutter box for packing lunches and roasting.", None),
        ("Glad Cling Wrap Food Storage Roll 30m", "Glad", "Kitchen Wrap", 185, 90, "BPA-free tight-seal plastic wrap preserving freshness of cut fruits and leftovers.", None),
        ("Handy Plastic Trash Bags Medium 90 Count", "Presto", "Waste Bags", 249, 130, "Leak-resistant drawstring medium garbage bags on three convenient tear-off rolls.", None),
    ],
    "Detergents and Cleaning Supplies": [
        ("Surf Excel Matic Liquid Front Load 2L", "Surf Excel", "Laundry Detergent", 465, 95, "Fast-dissolving concentrated liquid detergent tailored for front-load washing machines.", None),
        ("Ariel Complete Detergent Powder 4kg", "Ariel", "Laundry Detergent", 699, 78, "Stain-fighting enzyme laundry powder brightening whites and preserving fabric colors.", None),
        ("Comfort After Wash Fabric Conditioner 2L", "Comfort", "Fabric Care", 419, 82, "Morning-fresh fabric softener keeping clothes smooth, static-free, and subtly scented.", None),
        ("Vim Dishwash Gel Lemon Refill Pouch 2L", "Vim", "Dishwash", 395, 115, "Grease-cutting lemon dishwashing liquid tough on burnt oil and gentle on hands.", None),
        ("Finish All-in-One Dishwasher Tablets 60 Pack", "Finish", "Dishwash", 1199, 42, "Multi-action dishwasher powerballs removing baked-on residue and leaving glassware spotless.", None),
        ("Lizol Citrus Disinfectant Floor Cleaner 2L", "Lizol", "Floor Cleaners", 395, 105, "Multi-surface disinfectant liquid removing stains and odor across tile, marble, and granite.", None),
        ("Harpic Power Plus Toilet Cleaner 1L Pack of 2", "Harpic", "Bathroom Cleaners", 365, 112, "Thick angled-nozzle disinfectant gel tackling tough limescale and bathroom stains.", None),
        ("Colin Glass & Surface Cleaner Spray 1L", "Colin", "Surface Sprays", 195, 128, "Streak-free shine cleaner ideal for mirrors, glass tables, windows, and appliances.", None),
        ("Scotch-Brite Heavy Duty Scrub Pad Pack of 6", "Scotch-Brite", "Cleaning Tools", 139, 160, "Long-lasting scouring pads removing stubborn cookware grease without shredding.", None),
        ("Gala Microfiber Spin Mop Bucket Set", "Gala", "Cleaning Tools", 1299, 34, "360-degree rotating microfiber spin mop with telescopic steel handle and twin-drain bucket.", None),
        ("Odonil Room Freshener Spray Lavender 220ml", "Odonil", "Air Fresheners", 159, 110, "Fine-mist room freshener spray neutralizing odors with gentle lavender fragrance.", None),
        ("Vanish Oxi Action Stain Remover Liquid 800ml", "Vanish", "Fabric Care", 249, 88, "Chlorine-free oxygen stain remover safe for colored and white garments.", None),
    ],
    "Beauty and Personal Care": [
        ("CeraVe Foaming Facial Cleanser 236ml", "CeraVe", "Skincare", 1199, 48, "Dermatologist-developed gel cleanser with ceramides and niacinamide for normal to oily skin.", None),
        ("Minimalist Niacinamide 10% Face Serum 30ml", "Minimalist", "Skincare", 599, 76, "Lightweight daily serum helping refine uneven texture and balance excess oil.", None),
        ("Neutrogena Hydro Boost Water Gel 50g", "Neutrogena", "Skincare", 1099, 52, "Oil-free hyaluronic acid gel moisturizer delivering lasting hydration without heaviness.", None),
        ("La Roche-Posay Anthelios SPF 50+ Sunscreen 50ml", "La Roche-Posay", "Skincare", 1850, 32, "Broad-spectrum ultra-light fluid sunscreen leaving an invisible non-greasy finish.", None),
        ("L'Oréal Paris Total Repair 5 Shampoo 650ml", "L'Oreal", "Haircare", 545, 74, "Repairing everyday shampoo infused with pro-keratin and ceramide for smoother hair.", None),
        ("Mamaearth Onion Hair Oil 250ml", "Mamaearth", "Haircare", 499, 68, "Nourishing botanical hair oil enriched with onion seed, redensyl, and almond oil.", None),
        ("Philips Series 3000 Cordless Beard Trimmer", "Philips", "Grooming", 1695, 45, "Self-sharpening steel blade trimmer with 20 lock-in length settings and USB charging.", None),
        ("Gillette Mach3 Turbo Razor + 4 Blades", "Gillette", "Grooming", 699, 80, "Ergonomic 3-blade shaving handle with lubrication strip for smooth comfortable glides.", None),
        ("Nivea Cocoa Nourish Body Lotion 600ml", "Nivea", "Bath & Body", 425, 92, "Deep-moisture body lotion infused with cocoa butter and vitamin E for dry skin.", None),
        ("The Body Shop Tea Tree Body Wash 250ml", "The Body Shop", "Bath & Body", 595, 58, "Refreshing gel body wash formulated with purifying community-trade tea tree oil.", None),
        ("Maybelline Lash Sensational Mascara", "Maybelline", "Makeup", 449, 84, "Curved fanning brush mascara separating lashes cleanly for smudge-resistant definition.", None),
        ("Cetaphil Gentle Skin Cleanser 500ml", "Cetaphil", "Skincare", 899, 62, "Fragrance-free soap-free creamy cleanser formulated for sensitive everyday skincare.", None),
    ],
    "Perfumes and Fragrances": [
        ("Calvin Klein CK One Eau de Toilette 100ml", "Calvin Klein", "Eau de Toilette", 3699, 32, "Iconic unisex citrus-green fragrance blending bergamot, cardamom, and clean musk.", "demo-6.webp"),
        ("Chanel Coco Noir Eau de Parfum 100ml", "Chanel", "Eau de Parfum", 13900, 14, "Refined amber-woody evening perfume featuring bergamot, rose, patchouli, and tonka bean.", "demo-7.webp"),
        ("Dior J'adore Eau de Parfum 100ml", "Dior", "Eau de Parfum", 12500, 16, "Luminous floral bouquet pairing ylang-ylang, Damascena rose, and jasmine notes.", "demo-8.webp"),
        ("Dolce & Gabbana Dolce Shine EDP 75ml", "Dolce & Gabbana", "Eau de Parfum", 6850, 20, "Bright fruity-floral fragrance opening with juicy mango, quince, and sunlit jasmine.", "demo-9.webp"),
        ("Gucci Bloom Eau de Parfum 100ml", "Gucci", "Eau de Parfum", 9800, 18, "Rich white-floral perfume centered on natural tuberose, jasmine bud, and Rangoon creeper.", "demo-10.webp"),
        ("Davidoff Cool Water Men's EDT 125ml", "Davidoff", "Eau de Toilette", 4250, 36, "Crisp oceanic fragrance blending peppermint, lavender, coriander, and warm sandalwood.", None),
        ("Titan Skinn Raw Eau de Parfum 100ml", "Titan Skinn", "Eau de Parfum", 2395, 44, "Fresh everyday citrus-woody Indian fragrance created for humid urban climates.", None),
        ("Bella Vita Luxury CEO Man EDP 100ml", "Bella Vita", "Eau de Parfum", 699, 75, "Warm aromatic lemon, lavender, and vetiver scent built for versatile office wear.", None),
        ("Nivea Fresh Active Men's Deodorant 150ml", "Nivea", "Deodorants", 225, 130, "Long-lasting ocean-extract body spray keeping underarms fresh throughout the day.", None),
        ("Victoria's Secret Pure Seduction Body Mist 250ml", "Victoria's Secret", "Body Mists", 1799, 38, "Light refreshing body mist layered with sweet red plum and crushed freesia notes.", None),
    ],
    "Home Appliances": [
        ("Dyson V8 Absolute Cordless Vacuum Cleaner", "Dyson", "Vacuum Cleaners", 32900, 10, "Lightweight cordless stick vacuum with up to 40 minutes fade-free suction and tangle-free brush.", None),
        ("Philips PowerPro Compact Bagless Vacuum", "Philips", "Vacuum Cleaners", 7999, 22, "1900W PowerCyclone 5 vacuum cleaner with washable HEPA-grade allergy filter.", None),
        ("Philips Dry Iron GC1905 1440W", "Philips", "Irons", 1599, 58, "Quick-heat non-stick soleplate iron with pointed tip for collars and button plackets.", None),
        ("Tefal Steam Iron FV2838 2400W", "Tefal", "Irons", 3299, 34, "Ceramic-glide steam iron delivering strong continuous steam burst for crisp creases.", None),
        ("Honeywell Air Touch V2 Air Purifier", "Honeywell", "Air Purifiers", 8499, 20, "Three-stage H13 HEPA air purifier quietly filtering dust, pollen, and indoor odors.", None),
        ("Kent Grand Plus RO + UV Water Purifier", "Kent", "Water Purifiers", 16999, 15, "8-liter multi-stage RO, UV, and UF water purifier with TDS control valve.", None),
        ("Crompton SilentPro Enso Ceiling Fan 1200mm", "Crompton", "Fans", 3499, 40, "Whisper-quiet BLDC energy-efficient ceiling fan bundled with smart remote control.", None),
        ("Bajaj PMH 25 DLX 24L Personal Air Cooler", "Bajaj", "Air Coolers", 4999, 28, "Honeycomb-pad compact room cooler featuring powerful air throw and castor wheels.", None),
        ("Bosch 7kg 5-Star Front Load Washing Machine", "Bosch", "Washing Machines", 31990, 9, "EcoSilence Drive inverter washing machine with hygiene steam and quick 15-min wash.", None),
        ("IFB 25L Convection Microwave Oven", "IFB", "Microwaves", 13490, 16, "Stainless steel cavity convection oven supporting baking, grilling, defrost, and reheating.", None),
        ("LG 260L 3-Star Frost-Free Double Door Fridge", "LG", "Refrigerators", 26490, 8, "Smart inverter refrigerator with multi-air flow cooling and convertible freezer space.", None),
        ("Racold Eterno Pro 15L Storage Water Heater", "Racold", "Water Heaters", 8999, 19, "Titanium-enamel 5-star geyser engineered for high-rise pressure and fast heating.", None),
    ],
    "Kitchen Appliances": [
        ("Philips Viva Collection 4.1L Digital Air Fryer", "Philips", "Air Fryers", 8499, 24, "Rapid Air technology fryer delivering crispy snacks and meals with minimal oil.", None),
        ("Prestige Iris 750W 4-Jar Mixer Grinder", "Prestige", "Mixer Grinders", 3299, 42, "Powerful copper-motor mixer with three stainless steel jars and transparent juicer jar.", None),
        ("Sujata Dynamix 900W Heavy-Duty Mixer Grinder", "Sujata", "Mixer Grinders", 5899, 28, "Commercial-grade double-ball-bearing mixer built for tough spice grinding and batters.", None),
        ("Prestige PKOSS 1.5L Electric Kettle", "Prestige", "Electric Kettles", 799, 95, "Stainless steel cordless kettle with automatic cut-off for boiling water and tea rapidly.", None),
        ("Philips 2000W Digital Induction Cooktop", "Philips", "Induction Cooktops", 2899, 46, "Touch-panel induction stove with preset Indian cooking menus and cool-touch glass surface.", None),
        ("Morphy Richards 2-Slice Pop-Up Toaster", "Morphy Richards", "Toasters", 1899, 52, "Wide-slot stainless steel toaster with 7 browning levels, cancel, and crumb tray.", None),
        ("Borosil Prima 42L Oven Toaster Griller", "Borosil", "OTGs", 8999, 17, "Motorized rotisserie convection OTG ideal for baking cakes, pizzas, and roasted dishes.", None),
        ("Nespresso Essenza Mini Espresso Machine", "Nespresso", "Coffee Makers", 13990, 12, "Compact 19-bar capsule espresso maker heating up in under 30 seconds.", None),
        ("Prestige 5L Svachh Aluminium Pressure Cooker", "Prestige", "Cookware", 2199, 60, "Deep-lid spillage-control pressure cooker compatible with gas and induction stoves.", None),
        ("Hawkins Futura Non-Stick Dosa Tawa 28cm", "Hawkins", "Cookware", 1599, 54, "Hard-anodized even-heating flat tawa crafted for crisp dosas, rotis, and pancakes.", None),
        ("Wonderchef Nutri-Blend 400W Personal Blender", "Wonderchef", "Blenders", 2699, 44, "Compact smoothie maker and dry spice grinder with two interchangeable BPA-free jars.", None),
        ("Milton Thermosteel Flip Lid Flask 1L", "Milton", "Storage & Flasks", 999, 78, "Double-wall vacuum-insulated stainless steel bottle keeping drinks hot or cold for hours.", None),
    ],
    "Furniture": [
        ("Green Soul Monster Ergonomic Office Chair", "Green Soul", "Office Chairs", 14990, 14, "High-back mesh and lumbar-support chair featuring 4D armrests and smooth multi-tilt lock.", None),
        ("Wakefit ShapeSense Orthopedic Memory Foam Mattress Queen", "Wakefit", "Mattresses", 11999, 16, "7-zone orthopedic queen mattress balancing spinal alignment with breathable knitted cover.", None),
        ("IKEA LINNMON / ADILS Study Desk 120cm", "IKEA", "Study Desks", 4999, 25, "Minimalist clean white study and work-from-home desk with sturdy powder-coated steel legs.", None),
        ("Solimo Engineered Wood 5-Tier Bookshelf", "Solimo", "Bookshelves", 4299, 22, "Modern walnut-finish open bookshelf offering tall vertical storage for books and decor.", None),
        ("Urban Ladder Solid Sheesham Coffee Table", "Urban Ladder", "Coffee Tables", 8999, 12, "Hand-finished solid wood living room center table with lower magazine shelf.", None),
        ("Nilkamal 4-Shelf Multipurpose Plastic Storage Rack", "Nilkamal", "Storage Racks", 2199, 38, "Tool-free lightweight ventilated organizer rack ideal for pantry, balcony, or utility room.", None),
        ("DeckUp Engineered Wood TV Entertainment Unit", "DeckUp", "TV Units", 5499, 18, "Walnut-finished media console accommodating TVs up to 55 inches with hidden cable slots.", None),
        ("Pepperfry Foldable Wall-Mounted Laptop Table", "Pepperfry", "Study Desks", 2499, 30, "Space-saving fold-flat wooden study shelf ideal for compact apartments and bedrooms.", None),
        ("Godrej Interio Compact 2-Door Steel Wardrobe", "Godrej Interio", "Wardrobes", 16999, 8, "Scratch-resistant powder-coated wardrobe with built-in locker and hanging rod.", None),
        ("Sleepwell Dual-Layer Foam Folding Guest Bed", "Sleepwell", "Beds", 7499, 15, "Tri-fold portable mattress bed with breathable washable zip cover for overnight guests.", None),
    ],
    "Home Decor": [
        ("Philips Hue White Ambiance Table Lamp", "Philips", "Table Lamps", 4999, 22, "Modern fabric-shade bedside lamp with smooth dimmable warm-to-cool LED illumination.", None),
        ("Ajanta Silent Sweep Minimalist Wall Clock 12-inch", "Ajanta", "Wall Clocks", 649, 68, "No-ticking quartz wall clock featuring bold easy-to-read numerals and matte frame.", None),
        ("Story@Home Blackout Eyelet Curtains Set of 2 (7ft)", "Story@Home", "Curtains", 1399, 54, "Heavy-weave thermal blackout window curtains blocking harsh glare and street light.", None),
        ("Art Street Set of 10 Gallery Wall Photo Frames", "Art Street", "Photo Frames", 999, 46, "Shatterproof acrylic-front matte black collage frames with hanging hardware included.", None),
        ("Ugaoo Ceramic Indoor Planter Set of 3", "Ugaoo", "Indoor Planters", 899, 58, "Minimalist glazed stoneware pots with drainage holes ideal for succulents and desk plants.", None),
        ("Home Centre Handwoven Cotton Cushion Covers (Set of 5)", "Home Centre", "Soft Furnishings", 1199, 64, "Textured geometric-pattern 16x16 inch cushion covers with concealed zippers.", None),
        ("Aura Warm White Copper Wire Fairy Lights 10m", "Aura", "Decorative Lighting", 299, 140, "USB-powered waterproof micro-LED string lights for bedrooms, balconies, and celebrations.", None),
        ("Jaipur Rugs Geometric Cotton Area Carpet 5x7ft", "Jaipur Rugs", "Rugs & Carpets", 3499, 18, "Soft flat-weave washable living room rug adding warmth and subtle pattern underfoot.", None),
        ("Iris Reed Diffuser Lemongrass 100ml", "Iris", "Home Fragrance", 499, 72, "Flameless rattan reed diffuser releasing crisp citrus-lemongrass scent steadily for weeks.", None),
        ("ExclusiveLane Handcrafted Brass Table Diya Pair", "ExclusiveLane", "Showpieces", 1299, 34, "Traditional antique-finish brass oil lamps crafted by artisans for festive home styling.", None),
    ],
    "Kids and Toys": [
        ("LEGO Classic Medium Creative Brick Box 484 pcs", "LEGO", "Building Blocks", 2799, 35, "Open-ended colorful brick tub sparking imaginative builds for kids aged 4 and up.", None),
        ("Hot Wheels 10-Car Gift Pack Die-Cast Vehicles", "Hot Wheels", "Die-Cast Cars", 1499, 48, "Assorted 1:64 scale metal stunt cars featuring bold decals and smooth-rolling wheels.", None),
        ("Hasbro Monopoly Classic Board Game", "Hasbro", "Board Games", 1199, 44, "Family property-trading tabletop game with metal tokens, houses, hotels, and dice.", None),
        ("Funskool Uno Classic Card Game", "Mattel", "Card Games", 199, 140, "Fast-paced color-and-number matching card game for 2 to 10 players.", None),
        ("Rubik's 3x3 Speed Cube Original", "Rubik's", "Puzzles", 499, 72, "Smooth-turning stickerless brain-teaser puzzle cube for kids and adults.", None),
        ("Skillmatics Flash Cards Science & Space", "Skillmatics", "Educational Toys", 399, 85, "Double-sided illustrated learning cards reinforcing curiosity and early STEM concepts.", None),
        ("Barbie Dreamtopia Princess Fashion Doll", "Barbie", "Dolls & Action Figures", 899, 46, "Posable fashion doll with removable sparkly skirt, tiara, and matching shoes.", None),
        ("Smartivity Hydraulic Crane STEM DIY Kit", "Smartivity", "Educational Toys", 1099, 38, "Build-it-yourself eco-wood engineering crane demonstrating real hydraulic syringe mechanics.", None),
        ("Dimpy Stuff Plush Teddy Bear 45cm", "Dimpy", "Soft Toys", 699, 64, "Ultra-soft washable plush teddy bear sewn with child-safe embroidered eyes.", None),
        ("Intex Inflatable Swimming Pool 5ft", "Intex", "Outdoor Toys", 1299, 26, "Sturdy three-ring backyard splash pool made from puncture-resistant vinyl.", None),
    ],
    "Baby Care": [
        ("Pampers Active Baby Diapers Large 64 Count", "Pampers", "Diapers & Wipes", 1099, 68, "Extra-absorbent taped diapers with magic gel lock keeping babies dry up to 12 hours.", None),
        ("Huggies Complete Comfort Wet Wipes 216 Count", "Huggies", "Diapers & Wipes", 449, 95, "Alcohol-free thick aloe-vera wipes gentle enough for delicate newborn skin.", None),
        ("Philips Avent Natural Response Feeding Bottle 260ml", "Philips Avent", "Feeding Bottles", 649, 58, "Anti-colic BPA-free baby bottle designed to mirror natural breastfeeding flow.", None),
        ("Himalaya Gentle Baby Lotion 400ml", "Himalaya", "Baby Skincare", 295, 86, "Olive oil and almond oil moisturizing lotion formulated for soft newborn skin.", None),
        ("Johnson's Baby No More Tears Shampoo 500ml", "Johnson's", "Baby Skincare", 365, 90, "Hypoallergenic mild tear-free cleanser leaving baby hair soft and lightly scented.", None),
        ("Sebamed Baby Protective Facial Cream 50ml", "Sebamed", "Baby Skincare", 495, 52, "pH 5.5 dermatologist-tested soothing cream shielding baby cheeks from dryness.", None),
        ("LuvLap Comfy Baby Stroller & Pram", "LuvLap", "Baby Gear", 5499, 14, "Reversible-handle foldable stroller with canopy shade, safety harness, and storage basket.", None),
        ("Mee Mee Digital Baby Bath Thermometer", "Mee Mee", "Bath Safety", 349, 60, "Instant-read waterproof floating thermometer ensuring safe warm bath temperatures.", None),
        ("Chicco Soft Silicone Teether Cooling Ring", "Chicco", "Teethers", 299, 75, "Textured food-grade silicone ring soothing sore gums safely during early teething.", None),
        ("R for Rabbit First Feed High Chair", "R for Rabbit", "Baby Gear", 3899, 16, "Compact wipe-clean feeding high chair with removable tray and 5-point safety belt.", None),
    ],
    "Books and Stationery": [
        ("Atomic Habits by James Clear (Paperback)", "Penguin", "Non-Fiction", 449, 110, "Practical bestseller exploring small daily habits that compound into remarkable results.", None),
        ("The Psychology of Money by Morgan Housel", "Jaico", "Non-Fiction", 325, 125, "Timeless essays illustrating how mindset and behavior shape personal financial decisions.", None),
        ("Ikigai: Japanese Secret to a Long Life (Hardcover)", "Penguin", "Non-Fiction", 399, 98, "Calm, inspiring guide exploring purpose, routine, and mindfulness across everyday life.", None),
        ("The Alchemist by Paulo Coelho (Paperback)", "HarperCollins", "Fiction", 265, 130, "Beloved modern fable following a young shepherd's journey of discovery and dreams.", None),
        ("Classmate Pulse Spiral Notebook Pack of 6 (A4)", "Classmate", "Notebooks", 480, 140, "Smooth 70gsm ruled spiral notebooks with sturdy covers for college and office notes.", None),
        ("Parker Vector Matte Black Rollerball Pen", "Parker", "Pens & Markers", 375, 90, "Sleek stainless-clip rollerball pen delivering consistent smooth ink flow.", None),
        ("Pilot V7 Hi-Tecpoint Liquid Ink Pens Pack of 3", "Pilot", "Pens & Markers", 210, 160, "Precision 0.7mm needle-tip liquid ink pens favored for neat crisp handwriting.", None),
        ("Post-it Super Sticky Notes Cube 400 Sheets", "3M Post-it", "Desk Organizers", 285, 115, "Vibrant repositionable memo cube sticking cleanly to monitors, walls, and planners.", None),
        ("Casio FX-991CW Scientific Calculator", "Casio", "Calculators", 1495, 42, "High-resolution 540+ function non-programmable scientific calculator for engineering exams.", None),
        ("Faber-Castell Connector Sketch Pens 25 Shades", "Faber-Castell", "Art Supplies", 199, 120, "Washable vibrant clip-together sketch pens in reusable travel carrying case.", None),
        ("Kabeer Mesh Metal Desk Organizer 7-Compartment", "Kabeer", "Desk Organizers", 549, 64, "Powder-coated steel caddy neatly holding pens, sticky notes, scissors, and clips.", None),
        ("Moleskine Classic Ruled Hardcover Notebook", "Moleskine", "Notebooks", 1799, 28, "Thread-bound archival journal with elastic band, ribbon bookmark, and expandable pocket.", None),
    ],
    "Sports and Fitness": [
        ("Boldfit TPE Non-Slip Yoga Mat 6mm with Strap", "Boldfit", "Yoga & Mats", 699, 85, "Double-sided textured eco-friendly exercise mat providing cushioned knee and joint grip.", None),
        ("Kore PVC Hex Dumbbell Set 10kg (2x5kg)", "Kore", "Dumbbells & Weights", 1199, 48, "Anti-roll hexagonal home workout dumbbells suited for strength training and toning.", None),
        ("Yonex Nanoray Light 18i Badminton Racquet", "Yonex", "Badminton", 1899, 36, "Full-graphite lightweight racquet crafted for fast net defense and crisp smashes.", None),
        ("Nivia Storm Rubber Football Size 5", "Nivia", "Football", 499, 65, "Durable 32-panel molded outdoor soccer ball built for turf, grass, and street play.", None),
        ("SG RSD Spark Kashmir Willow Cricket Bat", "SG", "Cricket", 1599, 32, "Full-size Kashmir willow bat with thick edges and comfortable chevron grip.", None),
        ("Strauss Adjustable Skipping Jump Rope", "Strauss", "Cardio Gear", 299, 110, "Ball-bearing tangle-free workout rope with ergonomic foam handles for home cardio.", None),
        ("Decathlon Resistance Loop Bands Set of 5", "Domyos", "Strength Bands", 549, 76, "Progressive latex stretch bands ideal for warmups, glute drills, and physical therapy.", None),
        ("Vector X Matte Black Cycling Helmet", "Vector X", "Cycling", 999, 42, "Ventilated lightweight bike helmet with dial-fit adjustment and detachable sun visor.", None),
        ("Cosco Championship Tennis Balls Tube of 3", "Cosco", "Tennis", 265, 95, "High-bounce pressurized felt balls suited for concrete and clay courts.", None),
        ("Optimum Nutrition Gold Standard Whey 1kg", "ON", "Nutrition", 3299, 30, "Double-rich chocolate whey protein blend supporting post-workout muscle recovery.", None),
        ("Boldfit Insulated Gym Shaker Bottle 700ml", "Boldfit", "Hydration", 279, 120, "Leak-proof BPA-free shaker bottle with stainless whisk ball for smooth protein shakes.", None),
        ("Nivia Adjustable Wrist Support Pair", "Nivia", "Protective Gear", 249, 98, "Breathable elastic wrap offering steady wrist compression during heavy lifting.", None),
    ],
    "Hardware and Power Tools": [
        ("Bosch GSB 500W 10mm Impact Drill Kit", "Bosch", "Drill Machines", 3499, 26, "Variable-speed corded hammer drill with 100-piece household bit and wall-plug kit.", None),
        ("Stanley 69-Piece Home Repair Hand Tool Kit", "Stanley", "Hand Tool Kits", 2899, 34, "Blow-molded case organizing claw hammer, pliers, ratchet, screwdrivers, and tape measure.", None),
        ("Taparia 12-Piece Ring Spanner Wrench Set", "Taparia", "Wrenches", 1099, 48, "Forged chrome-vanadium steel open-and-ring wrenches for automotive and DIY maintenance.", None),
        ("Black+Decker 3.6V Cordless Screwdriver", "Black+Decker", "Screwdrivers", 1899, 42, "Compact USB-rechargeable electric screwdriver with built-in LED work light and bits.", None),
        ("Freemans 5m Lockable Measuring Tape", "Freemans", "Measuring Tools", 249, 120, "ABS-cased steel measuring tape displaying clear metric and imperial graduations.", None),
        ("Bosch GLM 40 Laser Distance Measurer", "Bosch", "Measuring Tools", 4499, 18, "Digital laser measurer computing room lengths, areas, and volumes accurately up to 40m.", None),
        ("3M Heavy-Duty Double-Sided Mounting Tape 5m", "3M", "Adhesives", 349, 96, "Weather-resistant foam mounting tape holding hooks, mirrors, and frames securely.", None),
        ("Pidilite Fevicol SH Synthetic Resin Adhesive 1kg", "Pidilite", "Adhesives", 295, 110, "Strong white woodworking glue trusted for furniture assembly, veneers, and crafts.", None),
        ("WD-40 Multi-Use Maintenance Spray 420ml", "WD-40", "Lubricants", 449, 85, "Moisture-displacing rust-loosening spray protecting hinges, tools, and bicycle chains.", None),
        ("Safety Work Gloves Cut-Resistant (2 Pairs)", "Stanley", "Safety Gear", 399, 90, "Breathable polyurethane-coated palm gloves enhancing grip during gardening and repairs.", None),
    ],
    "Automotive Accessories": [
        ("70mai A500S Pro Plus+ Dual Dash Cam", "70mai", "Dash Cams", 8999, 20, "1944p GPS front dashboard camera with night vision, ADAS alerts, and parking monitor.", None),
        ("Bergmann Typhoon Heavy-Duty Digital Tyre Inflator", "Bergmann", "Tyre Inflators", 2499, 36, "12V DC portable car air compressor with auto shut-off gauge and bright LED work lamp.", None),
        ("Portronics Clamp M3 Dashboard Car Phone Mount", "Portronics", "Phone Mounts", 449, 92, "Strong suction-cup 360-degree mobile holder keeping navigation secure on rough roads.", None),
        ("3M Car Care Shampoo & Wax Kit", "3M", "Car Care", 799, 64, "pH-neutral foaming car wash shampoo paired with microfiber drying cloth and tyre dresser.", None),
        ("Vega Crux Matte Black Full-Face Helmet", "Vega", "Helmets", 1499, 44, "ISI-certified aerodynamic motorcycle helmet with clear scratch-resistant visor.", None),
        ("Autofurnish 3D Waterproof Car Floor Mats (Set of 5)", "Autofurnish", "Interior Gear", 1999, 28, "All-weather easy-rinse raised-edge mats catching dust, sand, and spilled liquids.", None),
        ("Ambi Pur Car Air Freshener Lavender 7.5ml", "Ambi Pur", "Air Fresheners", 349, 110, "Clip-on dashboard vent freshener releasing calm subtle scent up to 60 days.", None),
        ("Philips X-tremeVision Pro150 H4 Headlight Bulb Pair", "Philips", "Lighting", 1299, 40, "High-visibility halogen headlight upgrade throwing brighter road beam without glare.", None),
        ("SOFTSPUN Microfiber Car Cleaning Towels Pack of 4", "SOFTSPUN", "Car Care", 399, 105, "Lint-free 400 GSM dual-sided towels polishing paintwork safely without swirl marks.", None),
        ("Boat Dual-Port Rapid Car Charger 36W Metal", "boAt", "Chargers", 549, 88, "Compact aluminum cigarette-lighter charger powering two phones quickly on road trips.", None),
    ],
    "Pet Supplies": [
        ("Pedigree Adult Dry Dog Food Chicken & Veg 10kg", "Pedigree", "Dog Food", 2149, 36, "Balanced daily kibble formulated with protein, omega fatty acids, and essential vitamins.", None),
        ("Royal Canin Maxi Adult Dog Food 4kg", "Royal Canin", "Dog Food", 3099, 20, "Digestive-care tailored nutrition crafted specifically for large-breed adult dogs.", None),
        ("Whiskas Adult Dry Cat Food Ocean Fish 3kg", "Whiskas", "Cat Food", 1125, 48, "Crunchy ocean-fish pockets enriched with taurine supporting feline heart and eye health.", None),
        ("Drools Purepet Tuna & Salmon Cat Treats 100g", "Drools", "Cat Food", 199, 92, "Crunchy grain-balanced reward bites packed with savory fish aroma cats love.", None),
        ("Pets Empire Stainless Steel Double Pet Bowl Set", "Pets Empire", "Bowls & Beds", 499, 64, "Non-skid raised-frame feeder holding food and fresh water cleanly off the floor.", None),
        ("Heads Up For Tails Orthopedic Dog Bed Large", "HUFT", "Bowls & Beds", 2999, 16, "Washable canvas-bolster pet bed cushioning senior joints for restful deep sleep.", None),
        ("Buraq Self-Cleaning Slicker Grooming Brush", "Buraq", "Toys & Grooming", 349, 78, "One-click bristle release brush removing loose shedding fur without scratching skin.", None),
        ("Trixie Heavy-Duty Nylon Retractable Dog Leash 5m", "Trixie", "Collars & Leashes", 799, 44, "Ergonomic push-brake leash giving dogs controlled freedom during evening walks.", None),
        ("Litter Box High-Rim Covered Cat Tray + Scoop", "Petsafe", "Litter", 1499, 24, "Odor-reducing hooded litter enclosure keeping pellets tucked neatly inside.", None),
        ("KONG Classic Durable Rubber Chew Toy", "KONG", "Toys & Grooming", 899, 52, "Bouncy natural-rubber treat-dispensing dog toy keeping active chewers engaged.", None),
    ],
    "Travel and Luggage": [
        ("American Tourister Kamiliant Cabin Trolley 55cm", "American Tourister", "Cabin Trolleys", 3299, 32, "Hard-shell polycarbonate 4-spinner carry-on suitcase with TSA-style combination lock.", None),
        ("Safari Pentagon Hard-Sided Check-in Luggage 65cm", "Safari", "Check-in Luggage", 4199, 26, "Scratch-textured polypropylene medium trolley bag with smooth 360-degree dual wheels.", None),
        ("Urban Jungle Charcoal Canvas Weekend Duffel Bag", "Urban Jungle", "Duffel Bags", 2499, 40, "Spacious canvas and brown leather trim carry-on duffel with shoulder strap and brass hardware.", "acc-travel-bag.jpg"),
        ("Skybags Brat 30L Water-Resistant Backpack", "Skybags", "Backpacks", 1199, 68, "Lightweight padded-strap college and travel daypack with front organizer pocket.", "demo-175.webp"),
        ("Wildcraft Wiki 45L Hiking Rucksack", "Wildcraft", "Backpacks", 2999, 30, "Ergonomic rain-cover trekking backpack featuring waist support belt and hydration slot.", None),
        ("Lavie Luxe 6-Piece Packing Cube Organizer Set", "Lavie", "Travel Organizers", 799, 74, "Breathable mesh compression cubes keeping clothes, shoes, and toiletries sorted cleanly.", None),
        ("Urban Forest Dark Brown Leather Bifold Wallet", "Urban Forest", "Wallets & Organizers", 699, 85, "Classic stitched genuine leather travel wallet with multiple card slots and bill sleeve.", "acc-wallet.jpg"),
        ("Fossil Classic Steel Chronograph Wrist Watch", "Fossil", "Travel Accessories", 7995, 18, "Reliable stainless steel travel wristwatch with crisp dial and water resistance.", "demo-94.webp"),
        ("Bange Travel Neck Pillow Memory Foam", "Bange", "Comfort Gear", 699, 62, "Ergonomic contoured flight pillow with breathable washable velour cover and pouch.", None),
        ("Ray-Ban Classic Aviator Gradient Sunglasses", "Ray-Ban", "Travel Eyewear", 6490, 22, "Timeless UV-protection metal-frame aviator sunglasses built for bright road and beach days.", "demo-155.webp"),
    ],
}

def esc(s):
    return str(s).replace("'", "''")

def infer_existing_meta(name, cat):
    known_brands = [
        ("Peter England", "Peter England"), ("Allen Solly", "Allen Solly"),
        ("Van Heusen", "Van Heusen"), ("Louis Philippe", "Louis Philippe"),
        ("Roadster", "Roadster"), ("US Polo", "US Polo"),
        ("Levis", "Levis"), ("Wrangler", "Wrangler"), ("Raymond", "Raymond"),
        ("Mufti", "Mufti"), ("Pepe Jeans", "Pepe Jeans"),
        ("Flying Machine", "Flying Machine"), ("Lee", "Lee"),
        ("iPhone", "Apple"), ("Samsung", "Samsung"), ("OnePlus", "OnePlus"),
        ("Google Pixel", "Google"), ("Redmi", "Redmi"), ("Vivo", "Vivo"),
        ("OPPO", "OPPO"), ("Realme", "Realme"), ("Motorola", "Motorola"),
        ("Nothing", "Nothing"),
    ]
    brand = ""
    for prefix, mapped in known_brands:
        if name.lower().startswith(prefix.lower()):
            brand = mapped
            break
    sub = ""
    if cat == "Shirts":
        sub = "Formal Shirts"
    elif cat == "Pants":
        for k in ["Relaxed Fit Pants", "Formal Trousers", "Cotton Chinos", "Cargo Pants", "Slim Fit Jeans"]:
            if name.endswith(k):
                sub = k
                break
    elif cat == "Mobiles":
        sub = "Smartphones"
    elif cat in ("Accessories", "Mobile Accessories") and " - " in name:
        sub = name.split(" - ")[0].strip()
    return brand, sub

def main():
    # 1. Read existing 250 products & existing verified image mapping
    with (ROOT / "products.csv").open(encoding="utf-8-sig", newline="") as f:
        existing_products = list(csv.DictReader(f))

    existing_img_map = {}
    verified_report_path = ROOT / "verified_image_report.csv"
    if verified_report_path.exists():
        with verified_report_path.open(encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                existing_img_map[int(r["product_id"])] = r

    # ---- Write 01_nexora_schema_migration.sql ----
    mig = [
        "-- =====================================================================",
        "-- Nexora Safe Idempotent Schema Migration",
        "-- Database: salessavvy (preserved — NO DROP/TRUNCATE/TABLE RECREATION)",
        "-- Run manually AFTER taking a mysqldump backup.",
        "-- =====================================================================",
        "USE salessavvy;",
        "",
        "-- 1. Add nullable `subcategory` column on products if missing",
        "SET @col_exists := (SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS",
        "  WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'products' AND COLUMN_NAME = 'subcategory');",
        "SET @sql := IF(@col_exists = 0, 'ALTER TABLE products ADD COLUMN subcategory VARCHAR(100) NULL AFTER category_id', 'SELECT \"subcategory already exists\"');",
        "PREPARE stmt FROM @sql; EXECUTE stmt; DEALLOCATE PREPARE stmt;",
        "",
        "-- 2. Add nullable `brand` column on products if missing",
        "SET @col_exists := (SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS",
        "  WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'products' AND COLUMN_NAME = 'brand');",
        "SET @sql := IF(@col_exists = 0, 'ALTER TABLE products ADD COLUMN brand VARCHAR(100) NULL AFTER subcategory', 'SELECT \"brand already exists\"');",
        "PREPARE stmt FROM @sql; EXECUTE stmt; DEALLOCATE PREPARE stmt;",
        "",
        "-- 3. Create wishlist_items table if not exists (persisted user wishlist)",
        "CREATE TABLE IF NOT EXISTS wishlist_items (",
        "  wishlist_id INT NOT NULL AUTO_INCREMENT,",
        "  user_id INT NOT NULL,",
        "  product_id INT NOT NULL,",
        "  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,",
        "  PRIMARY KEY (wishlist_id),",
        "  UNIQUE KEY uk_wishlist_user_product (user_id, product_id),",
        "  CONSTRAINT fk_wishlist_user FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,",
        "  CONSTRAINT fk_wishlist_product FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE",
        ") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;",
        "",
        "-- 4. Safe performance indexes on products",
        "SET @idx := (SELECT COUNT(*) FROM INFORMATION_SCHEMA.STATISTICS WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'products' AND INDEX_NAME = 'idx_products_price');",
        "SET @sql := IF(@idx = 0, 'CREATE INDEX idx_products_price ON products (price)', 'SELECT \"idx_products_price exists\"');",
        "PREPARE stmt FROM @sql; EXECUTE stmt; DEALLOCATE PREPARE stmt;",
        "",
        "SET @idx := (SELECT COUNT(*) FROM INFORMATION_SCHEMA.STATISTICS WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'products' AND INDEX_NAME = 'idx_products_brand');",
        "SET @sql := IF(@idx = 0, 'CREATE INDEX idx_products_brand ON products (brand)', 'SELECT \"idx_products_brand exists\"');",
        "PREPARE stmt FROM @sql; EXECUTE stmt; DEALLOCATE PREPARE stmt;",
        "",
        "-- 5. Backfill brand & subcategory on existing 250 products (IDs/prices untouched)",
        "START TRANSACTION;",
    ]

    for row in existing_products:
        pid = int(row["product_id"])
        name = row["name"]
        cat = row["category_name"]
        brand, sub = infer_existing_meta(name, cat)
        if brand or sub:
            sets = []
            if sub:
                sets.append(f"subcategory = '{esc(sub)}'")
            if brand:
                sets.append(f"brand = '{esc(brand)}'")
            mig.append(
                f"UPDATE products SET {', '.join(sets)} "
                f"WHERE product_id = {pid} AND name = '{esc(name)}';"
            )

    mig.extend([
        "COMMIT;",
        "",
        "-- Verify schema & backfill",
        "SELECT COUNT(*) AS total_existing_products FROM products;",
        "SELECT COUNT(*) AS products_with_subcategory FROM products WHERE subcategory IS NOT NULL;",
    ])
    (DB_DIR / "01_nexora_schema_migration.sql").write_text("\n".join(mig) + "\n", encoding="utf-8")

    # ---- Write 02_nexora_categories_and_products_seed.sql ----
    seed = [
        "-- =====================================================================",
        "-- Nexora Safe Idempotent Categories & Expanded Product Seed Script",
        "-- Adds 25 multi-category departments + 290+ diverse realistic products",
        "-- Preserves all existing categories, product IDs, users, carts & orders.",
        "-- Safe to re-run (uses INSERT IGNORE / WHERE NOT EXISTS guards).",
        "-- DO NOT execute automatically; review and run manually after backup.",
        "-- =====================================================================",
        "USE salessavvy;",
        "START TRANSACTION;",
        "",
        "-- 1. Insert new Nexora categories (existing categories untouched)",
    ]
    for cat in NEW_CATEGORIES:
        seed.append(f"INSERT IGNORE INTO categories (category_name) VALUES ('{esc(cat)}');")

    seed.append("")
    seed.append("-- 2. Insert diverse Nexora demo products across all categories")

    audit_rows = []
    img_usage = Counter()

    # Audit existing 250 first
    for row in existing_products:
        pid = int(row["product_id"])
        name = row["name"]
        cat = row["category_name"]
        brand, sub = infer_existing_meta(name, cat)
        v = existing_img_map.get(pid, {})
        local_path = v.get("local_image_path", "")
        status = v.get("status", "UNMATCHED")
        if local_path:
            img_usage[local_path] += 1
        audit_rows.append([
            "EXISTING", pid, name, cat, sub, brand, "", status, local_path,
            v.get("notes", "")
        ])

    new_count = 0
    new_with_image = 0
    cat_counts = Counter()

    for cat_name, items in CATALOG.items():
        seed.append("")
        seed.append(f"-- Category: {cat_name} ({len(items)} products)")
        for (name, brand, sub, price, stock, desc, img_file) in items:
            if img_file and not (IMG_DIR / img_file).is_file():
                raise RuntimeError(f"Referenced local image missing on disk: {img_file}")
            seed.append(
                "INSERT INTO products (name, description, price, stock, category_id, subcategory, brand, created_at, updated_at) "
                f"SELECT '{esc(name)}', '{esc(desc)}', {price:.2f}, {stock}, c.category_id, '{esc(sub)}', '{esc(brand)}', NOW(), NOW() "
                f"FROM categories c WHERE c.category_name = '{esc(cat_name)}' "
                f"AND NOT EXISTS (SELECT 1 FROM products p WHERE p.name = '{esc(name)}');"
            )
            local_path = f"/product-images/{img_file}" if img_file else ""
            if img_file:
                new_with_image += 1
                img_usage[local_path] += 1
                seed.append(
                    "INSERT INTO productimages (product_id, image_url) "
                    f"SELECT p.product_id, '{local_path}' FROM products p "
                    f"WHERE p.name = '{esc(name)}' "
                    "AND NOT EXISTS (SELECT 1 FROM productimages pi WHERE pi.product_id = p.product_id);"
                )
            audit_rows.append([
                "NEW_NEXORA", "", name, cat_name, sub, brand, price,
                "MATCHED" if img_file else "PENDING_PHOTO",
                local_path,
                "Verified local studio photo" if img_file else "Needs exact verified product photo (left blank rather than using wrong image)"
            ])
            new_count += 1
            cat_counts[cat_name] += 1

    seed.extend([
        "",
        "COMMIT;",
        "",
        "-- Verification queries:",
        "SELECT c.category_name, COUNT(p.product_id) AS product_count",
        "  FROM categories c LEFT JOIN products p ON p.category_id = c.category_id",
        "  GROUP BY c.category_id, c.category_name ORDER BY c.category_name;",
        "SELECT COUNT(*) AS total_products FROM products;",
    ])
    (DB_DIR / "02_nexora_categories_and_products_seed.sql").write_text("\n".join(seed) + "\n", encoding="utf-8")

    # ---- Write 03_nexora_image_audit_report.csv ----
    with (DB_DIR / "03_nexora_image_audit_report.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "source_catalog", "product_id", "name", "category", "subcategory", "brand",
            "price_inr", "image_status", "local_image_path", "image_share_count", "notes"
        ])
        for r in audit_rows:
            share_cnt = img_usage[r[8]] if r[8] else 0
            w.writerow(r[:9] + [share_cnt, r[9]])

    total_products = len(existing_products) + new_count
    matched_total = sum(1 for r in audit_rows if r[7] in ("MATCHED", "PRESERVED"))
    unmatched_total = total_products - matched_total
    dup_images = {k: v for k, v in img_usage.items() if v > 1}

    print(f"Existing products:       {len(existing_products)}")
    print(f"New Nexora products:     {new_count}")
    print(f"GRAND TOTAL products:    {total_products}")
    print(f"New categories added:    {len(NEW_CATEGORIES)}")
    print(f"Matched/Preserved imgs:  {matched_total} ({new_with_image} on new products)")
    print(f"Pending/Unmatched imgs:  {unmatched_total}")
    print(f"Shared/Reused image URLs: {len(dup_images)}")
    print("Files written:")
    print("  - database/01_nexora_schema_migration.sql")
    print("  - database/02_nexora_categories_and_products_seed.sql")
    print("  - database/03_nexora_image_audit_report.csv")

if __name__ == "__main__":
    main()
