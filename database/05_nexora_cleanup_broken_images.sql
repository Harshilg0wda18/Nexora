-- =====================================================================
-- Nexora Safe Cleanup of Broken / Outdated / Placeholder Legacy Images
-- Clears ONLY confirmed-broken, wrong-model, or placehold.co image URLs
-- so the frontend displays a clean SVG placeholder instead of 404/wrong photo.
-- Preserves all product records, IDs, prices, carts, and orders.
-- =====================================================================
USE salessavvy;
START TRANSACTION;

-- Clear deleted outdated mobile images (iPhone 5s, S7, S1, A57, C35)
UPDATE productimages SET image_url = '' WHERE image_url IN (
  '/product-images/demo-121.webp',
  '/product-images/demo-125.webp',
  '/product-images/demo-128.webp',
  '/product-images/demo-131.webp',
  '/product-images/demo-134.webp'
);

-- Clear deleted avatar jeans URL
UPDATE productimages SET image_url = '' WHERE image_url LIKE '%product-68.jpg';

-- Clear wrong watch image assigned to Belt products (IDs 147-151)
UPDATE productimages SET image_url = '' WHERE product_id BETWEEN 147 AND 151 AND image_url = '/product-images/demo-93.webp';

-- Clear external placehold.co URLs (Screen Protector & Mobile Stand)
UPDATE productimages SET image_url = '' WHERE image_url LIKE 'https://placehold.co/%';

COMMIT;
