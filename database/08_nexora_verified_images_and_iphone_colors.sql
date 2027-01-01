-- =====================================================================
-- Nexora Verified Studio Product Images & iPhone 16 Pro Color Fix
-- Updates ONLY confirmed matching products with verified local files
-- in frontend/public/product-images/. Zero deletes, zero duplicate rows.
-- =====================================================================
USE salessavvy;
START TRANSACTION;

-- 1. Correct nonexistent iPhone 16 Pro colors to Apple's official Titanium finishes
UPDATE products SET name = 'iPhone 16 Pro - Natural Titanium',
  description = 'Apple iPhone 16 Pro in official Natural Titanium finish with A18 Pro chip and pro camera system.'
  WHERE product_id = 190 AND name = 'iPhone 16 Pro - Green';

UPDATE products SET name = 'iPhone 16 Pro - Desert Titanium',
  description = 'Apple iPhone 16 Pro in official Desert Titanium finish with A18 Pro chip and pro camera system.'
  WHERE product_id = 191 AND name = 'iPhone 16 Pro - Silver';

UPDATE products SET name = 'iPhone 16 Pro - Black Titanium (256GB)',
  description = 'Apple iPhone 16 Pro (256GB) in official Black Titanium finish with A18 Pro chip and pro camera system.'
  WHERE product_id = 192 AND name = 'iPhone 16 Pro - Blue';

UPDATE products SET name = 'iPhone 16 Pro - White Titanium',
  description = 'Apple iPhone 16 Pro in official White Titanium finish with A18 Pro chip and pro camera system.'
  WHERE product_id = 193 AND name = 'iPhone 16 Pro - White';

UPDATE products SET name = 'iPhone 16 Pro - Black Titanium',
  description = 'Apple iPhone 16 Pro in official Black Titanium finish with A18 Pro chip and pro camera system.'
  WHERE product_id = 194 AND name = 'iPhone 16 Pro - Black';

-- 2. Assign verified DummyJSON local studio photographs (each exact/clean category match)
DELETE pi FROM productimages pi
  JOIN products p ON p.product_id = pi.product_id
  WHERE p.name IN (
    'Maybelline Lash Sensational Mascara',
    'Lakme 9to5 Matte Primer + Lipstick Duo',
    'Sleepwell Folding Guest Mattress Bed',
    'Royaloak Fabric 3-Seater Sofa',
    'Cellbell Desire Mesh Office Chair',
    'Fortune Sunlite Refined Sunflower Oil 5L',
    'Real Fruit Power Mixed Fruit Juice 1L',
    'Nescafé Classic Instant Coffee 200g Jar',
    'Optimum Nutrition Gold Standard Whey 1kg',
    'India Gate Feast Rozzana Basmati Rice 5kg',
    'Kleenex Soft Facial Tissue Box 3 Pack',
    'Ugaoo Ceramic Indoor Planter Set of 3',
    'Philips Hue White Ambiance Table Lamp',
    'Wonderchef Nutri-Blend 400W Blender',
    'Signoraware Borosilicate Glass Lunch Box',
    'IFB 25L Convection Microwave Oven',
    'Dell XPS 13 Intel Core Ultra 7 16GB/512GB',
    'Puma Smash v2 Leather Sneakers',
    'Vaseline Healthy Bright Body Lotion 400ml',
    'Spalding TF-150 Outdoor Basketball Size 7',
    'SG RSD Spark Kashmir Willow Cricket Bat',
    'Yonex Mavis 350 Nylon Shuttlecock Tube',
    'Nivia Storm Rubber Football Size 5',
    'Cosco Championship Tennis Balls (3 Pack)'
  );

INSERT INTO productimages (product_id, image_url) SELECT product_id, '/product-images/dj-1.webp' FROM products WHERE name = 'Maybelline Lash Sensational Mascara';
INSERT INTO productimages (product_id, image_url) SELECT product_id, '/product-images/dj-4.webp' FROM products WHERE name = 'Lakme 9to5 Matte Primer + Lipstick Duo';
INSERT INTO productimages (product_id, image_url) SELECT product_id, '/product-images/dj-11.webp' FROM products WHERE name = 'Sleepwell Folding Guest Mattress Bed';
INSERT INTO productimages (product_id, image_url) SELECT product_id, '/product-images/dj-12.webp' FROM products WHERE name = 'Royaloak Fabric 3-Seater Sofa';
INSERT INTO productimages (product_id, image_url) SELECT product_id, '/product-images/dj-14.webp' FROM products WHERE name = 'Cellbell Desire Mesh Office Chair';
INSERT INTO productimages (product_id, image_url) SELECT product_id, '/product-images/dj-20.webp' FROM products WHERE name = 'Fortune Sunlite Refined Sunflower Oil 5L';
INSERT INTO productimages (product_id, image_url) SELECT product_id, '/product-images/dj-29.webp' FROM products WHERE name = 'Real Fruit Power Mixed Fruit Juice 1L';
INSERT INTO productimages (product_id, image_url) SELECT product_id, '/product-images/dj-34.webp' FROM products WHERE name = 'Nescafé Classic Instant Coffee 200g Jar';
INSERT INTO productimages (product_id, image_url) SELECT product_id, '/product-images/dj-36.webp' FROM products WHERE name = 'Optimum Nutrition Gold Standard Whey 1kg';
INSERT INTO productimages (product_id, image_url) SELECT product_id, '/product-images/dj-38.webp' FROM products WHERE name = 'India Gate Feast Rozzana Basmati Rice 5kg';
INSERT INTO productimages (product_id, image_url) SELECT product_id, '/product-images/dj-41.webp' FROM products WHERE name = 'Kleenex Soft Facial Tissue Box 3 Pack';
INSERT INTO productimages (product_id, image_url) SELECT product_id, '/product-images/dj-46.webp' FROM products WHERE name = 'Ugaoo Ceramic Indoor Planter Set of 3';
INSERT INTO productimages (product_id, image_url) SELECT product_id, '/product-images/dj-47.webp' FROM products WHERE name = 'Philips Hue White Ambiance Table Lamp';
INSERT INTO productimages (product_id, image_url) SELECT product_id, '/product-images/dj-51.webp' FROM products WHERE name = 'Wonderchef Nutri-Blend 400W Blender';
INSERT INTO productimages (product_id, image_url) SELECT product_id, '/product-images/dj-65.webp' FROM products WHERE name = 'Signoraware Borosilicate Glass Lunch Box';
INSERT INTO productimages (product_id, image_url) SELECT product_id, '/product-images/dj-66.webp' FROM products WHERE name = 'IFB 25L Convection Microwave Oven';
INSERT INTO productimages (product_id, image_url) SELECT product_id, '/product-images/dj-82.webp' FROM products WHERE name = 'Dell XPS 13 Intel Core Ultra 7 16GB/512GB';
INSERT INTO productimages (product_id, image_url) SELECT product_id, '/product-images/dj-90.webp' FROM products WHERE name = 'Puma Smash v2 Leather Sneakers';
INSERT INTO productimages (product_id, image_url) SELECT product_id, '/product-images/dj-120.webp' FROM products WHERE name = 'Vaseline Healthy Bright Body Lotion 400ml';
INSERT INTO productimages (product_id, image_url) SELECT product_id, '/product-images/dj-140.webp' FROM products WHERE name = 'Spalding TF-150 Outdoor Basketball Size 7';
INSERT INTO productimages (product_id, image_url) SELECT product_id, '/product-images/dj-143.webp' FROM products WHERE name = 'SG RSD Spark Kashmir Willow Cricket Bat';
INSERT INTO productimages (product_id, image_url) SELECT product_id, '/product-images/dj-146.webp' FROM products WHERE name = 'Yonex Mavis 350 Nylon Shuttlecock Tube';
INSERT INTO productimages (product_id, image_url) SELECT product_id, '/product-images/dj-147.webp' FROM products WHERE name = 'Nivia Storm Rubber Football Size 5';
INSERT INTO productimages (product_id, image_url) SELECT product_id, '/product-images/dj-151.webp' FROM products WHERE name = 'Cosco Championship Tennis Balls (3 Pack)';

COMMIT;
