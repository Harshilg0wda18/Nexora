-- =====================================================================
-- Nexora Safe Idempotent Schema Migration
-- Database: salessavvy (preserved — NO DROP/TRUNCATE/TABLE RECREATION)
-- Run manually AFTER taking a mysqldump backup.
-- =====================================================================
USE salessavvy;

-- 1. Add nullable `subcategory` column on products if missing
SET @col_exists := (SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS
  WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'products' AND COLUMN_NAME = 'subcategory');
SET @sql := IF(@col_exists = 0, 'ALTER TABLE products ADD COLUMN subcategory VARCHAR(100) NULL AFTER category_id', 'SELECT "subcategory already exists"');
PREPARE stmt FROM @sql; EXECUTE stmt; DEALLOCATE PREPARE stmt;

-- 2. Add nullable `brand` column on products if missing
SET @col_exists := (SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS
  WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'products' AND COLUMN_NAME = 'brand');
SET @sql := IF(@col_exists = 0, 'ALTER TABLE products ADD COLUMN brand VARCHAR(100) NULL AFTER subcategory', 'SELECT "brand already exists"');
PREPARE stmt FROM @sql; EXECUTE stmt; DEALLOCATE PREPARE stmt;

-- 3. Create wishlist_items table if not exists (persisted user wishlist)
CREATE TABLE IF NOT EXISTS wishlist_items (
  wishlist_id INT NOT NULL AUTO_INCREMENT,
  user_id INT NOT NULL,
  product_id INT NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (wishlist_id),
  UNIQUE KEY uk_wishlist_user_product (user_id, product_id),
  CONSTRAINT fk_wishlist_user FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
  CONSTRAINT fk_wishlist_product FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 4. Safe performance indexes on products
SET @idx := (SELECT COUNT(*) FROM INFORMATION_SCHEMA.STATISTICS WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'products' AND INDEX_NAME = 'idx_products_price');
SET @sql := IF(@idx = 0, 'CREATE INDEX idx_products_price ON products (price)', 'SELECT "idx_products_price exists"');
PREPARE stmt FROM @sql; EXECUTE stmt; DEALLOCATE PREPARE stmt;

SET @idx := (SELECT COUNT(*) FROM INFORMATION_SCHEMA.STATISTICS WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'products' AND INDEX_NAME = 'idx_products_brand');
SET @sql := IF(@idx = 0, 'CREATE INDEX idx_products_brand ON products (brand)', 'SELECT "idx_products_brand exists"');
PREPARE stmt FROM @sql; EXECUTE stmt; DEALLOCATE PREPARE stmt;

-- 5. Backfill brand & subcategory on existing 250 products (IDs/prices untouched)
START TRANSACTION;
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Peter England' WHERE product_id = 1 AND name = 'Peter England Maroon Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Peter England' WHERE product_id = 2 AND name = 'Peter England Green Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Peter England' WHERE product_id = 3 AND name = 'Peter England Blue Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Peter England' WHERE product_id = 4 AND name = 'Peter England White Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Peter England' WHERE product_id = 5 AND name = 'Peter England Black Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Allen Solly' WHERE product_id = 6 AND name = 'Allen Solly Maroon Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Allen Solly' WHERE product_id = 7 AND name = 'Allen Solly Green Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Allen Solly' WHERE product_id = 8 AND name = 'Allen Solly Blue Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Allen Solly' WHERE product_id = 9 AND name = 'Allen Solly White Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Allen Solly' WHERE product_id = 10 AND name = 'Allen Solly Black Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Van Heusen' WHERE product_id = 11 AND name = 'Van Heusen Maroon Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Van Heusen' WHERE product_id = 12 AND name = 'Van Heusen Green Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Van Heusen' WHERE product_id = 13 AND name = 'Van Heusen Blue Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Van Heusen' WHERE product_id = 14 AND name = 'Van Heusen White Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Van Heusen' WHERE product_id = 15 AND name = 'Van Heusen Black Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Louis Philippe' WHERE product_id = 16 AND name = 'Louis Philippe Maroon Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Louis Philippe' WHERE product_id = 17 AND name = 'Louis Philippe Green Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Louis Philippe' WHERE product_id = 18 AND name = 'Louis Philippe Blue Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Louis Philippe' WHERE product_id = 19 AND name = 'Louis Philippe White Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Louis Philippe' WHERE product_id = 20 AND name = 'Louis Philippe Black Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Roadster' WHERE product_id = 21 AND name = 'Roadster Maroon Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Roadster' WHERE product_id = 22 AND name = 'Roadster Green Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Roadster' WHERE product_id = 23 AND name = 'Roadster Blue Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Roadster' WHERE product_id = 24 AND name = 'Roadster White Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Roadster' WHERE product_id = 25 AND name = 'Roadster Black Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'US Polo' WHERE product_id = 26 AND name = 'US Polo Maroon Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'US Polo' WHERE product_id = 27 AND name = 'US Polo Green Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'US Polo' WHERE product_id = 28 AND name = 'US Polo Blue Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'US Polo' WHERE product_id = 29 AND name = 'US Polo White Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'US Polo' WHERE product_id = 30 AND name = 'US Polo Black Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Levis' WHERE product_id = 31 AND name = 'Levis Maroon Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Levis' WHERE product_id = 32 AND name = 'Levis Green Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Levis' WHERE product_id = 33 AND name = 'Levis Blue Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Levis' WHERE product_id = 34 AND name = 'Levis White Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Levis' WHERE product_id = 35 AND name = 'Levis Black Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Wrangler' WHERE product_id = 36 AND name = 'Wrangler Maroon Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Wrangler' WHERE product_id = 37 AND name = 'Wrangler Green Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Wrangler' WHERE product_id = 38 AND name = 'Wrangler Blue Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Wrangler' WHERE product_id = 39 AND name = 'Wrangler White Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Wrangler' WHERE product_id = 40 AND name = 'Wrangler Black Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Raymond' WHERE product_id = 41 AND name = 'Raymond Maroon Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Raymond' WHERE product_id = 42 AND name = 'Raymond Green Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Raymond' WHERE product_id = 43 AND name = 'Raymond Blue Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Raymond' WHERE product_id = 44 AND name = 'Raymond White Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Raymond' WHERE product_id = 45 AND name = 'Raymond Black Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Mufti' WHERE product_id = 46 AND name = 'Mufti Maroon Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Mufti' WHERE product_id = 47 AND name = 'Mufti Green Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Mufti' WHERE product_id = 48 AND name = 'Mufti Blue Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Mufti' WHERE product_id = 49 AND name = 'Mufti White Shirt';
UPDATE products SET subcategory = 'Formal Shirts', brand = 'Mufti' WHERE product_id = 50 AND name = 'Mufti Black Shirt';
UPDATE products SET subcategory = 'Relaxed Fit Pants', brand = 'Levis' WHERE product_id = 64 AND name = 'Levis Relaxed Fit Pants';
UPDATE products SET subcategory = 'Formal Trousers', brand = 'Levis' WHERE product_id = 65 AND name = 'Levis Formal Trousers';
UPDATE products SET subcategory = 'Cotton Chinos', brand = 'Levis' WHERE product_id = 66 AND name = 'Levis Cotton Chinos';
UPDATE products SET subcategory = 'Cargo Pants', brand = 'Levis' WHERE product_id = 67 AND name = 'Levis Cargo Pants';
UPDATE products SET subcategory = 'Slim Fit Jeans', brand = 'Levis' WHERE product_id = 68 AND name = 'Levis Slim Fit Jeans';
UPDATE products SET subcategory = 'Relaxed Fit Pants', brand = 'Wrangler' WHERE product_id = 69 AND name = 'Wrangler Relaxed Fit Pants';
UPDATE products SET subcategory = 'Formal Trousers', brand = 'Wrangler' WHERE product_id = 70 AND name = 'Wrangler Formal Trousers';
UPDATE products SET subcategory = 'Cotton Chinos', brand = 'Wrangler' WHERE product_id = 71 AND name = 'Wrangler Cotton Chinos';
UPDATE products SET subcategory = 'Cargo Pants', brand = 'Wrangler' WHERE product_id = 72 AND name = 'Wrangler Cargo Pants';
UPDATE products SET subcategory = 'Slim Fit Jeans', brand = 'Wrangler' WHERE product_id = 73 AND name = 'Wrangler Slim Fit Jeans';
UPDATE products SET subcategory = 'Relaxed Fit Pants', brand = 'Lee' WHERE product_id = 74 AND name = 'Lee Relaxed Fit Pants';
UPDATE products SET subcategory = 'Formal Trousers', brand = 'Lee' WHERE product_id = 75 AND name = 'Lee Formal Trousers';
UPDATE products SET subcategory = 'Cotton Chinos', brand = 'Lee' WHERE product_id = 76 AND name = 'Lee Cotton Chinos';
UPDATE products SET subcategory = 'Cargo Pants', brand = 'Lee' WHERE product_id = 77 AND name = 'Lee Cargo Pants';
UPDATE products SET subcategory = 'Slim Fit Jeans', brand = 'Lee' WHERE product_id = 78 AND name = 'Lee Slim Fit Jeans';
UPDATE products SET subcategory = 'Relaxed Fit Pants', brand = 'Roadster' WHERE product_id = 79 AND name = 'Roadster Relaxed Fit Pants';
UPDATE products SET subcategory = 'Formal Trousers', brand = 'Roadster' WHERE product_id = 80 AND name = 'Roadster Formal Trousers';
UPDATE products SET subcategory = 'Cotton Chinos', brand = 'Roadster' WHERE product_id = 81 AND name = 'Roadster Cotton Chinos';
UPDATE products SET subcategory = 'Cargo Pants', brand = 'Roadster' WHERE product_id = 82 AND name = 'Roadster Cargo Pants';
UPDATE products SET subcategory = 'Slim Fit Jeans', brand = 'Roadster' WHERE product_id = 83 AND name = 'Roadster Slim Fit Jeans';
UPDATE products SET subcategory = 'Relaxed Fit Pants', brand = 'Pepe Jeans' WHERE product_id = 84 AND name = 'Pepe Jeans Relaxed Fit Pants';
UPDATE products SET subcategory = 'Formal Trousers', brand = 'Pepe Jeans' WHERE product_id = 85 AND name = 'Pepe Jeans Formal Trousers';
UPDATE products SET subcategory = 'Cotton Chinos', brand = 'Pepe Jeans' WHERE product_id = 86 AND name = 'Pepe Jeans Cotton Chinos';
UPDATE products SET subcategory = 'Cargo Pants', brand = 'Pepe Jeans' WHERE product_id = 87 AND name = 'Pepe Jeans Cargo Pants';
UPDATE products SET subcategory = 'Slim Fit Jeans', brand = 'Pepe Jeans' WHERE product_id = 88 AND name = 'Pepe Jeans Slim Fit Jeans';
UPDATE products SET subcategory = 'Relaxed Fit Pants', brand = 'Flying Machine' WHERE product_id = 89 AND name = 'Flying Machine Relaxed Fit Pants';
UPDATE products SET subcategory = 'Formal Trousers', brand = 'Flying Machine' WHERE product_id = 90 AND name = 'Flying Machine Formal Trousers';
UPDATE products SET subcategory = 'Cotton Chinos', brand = 'Flying Machine' WHERE product_id = 91 AND name = 'Flying Machine Cotton Chinos';
UPDATE products SET subcategory = 'Cargo Pants', brand = 'Flying Machine' WHERE product_id = 92 AND name = 'Flying Machine Cargo Pants';
UPDATE products SET subcategory = 'Slim Fit Jeans', brand = 'Flying Machine' WHERE product_id = 93 AND name = 'Flying Machine Slim Fit Jeans';
UPDATE products SET subcategory = 'Relaxed Fit Pants', brand = 'Allen Solly' WHERE product_id = 94 AND name = 'Allen Solly Relaxed Fit Pants';
UPDATE products SET subcategory = 'Formal Trousers', brand = 'Allen Solly' WHERE product_id = 95 AND name = 'Allen Solly Formal Trousers';
UPDATE products SET subcategory = 'Cotton Chinos', brand = 'Allen Solly' WHERE product_id = 96 AND name = 'Allen Solly Cotton Chinos';
UPDATE products SET subcategory = 'Cargo Pants', brand = 'Allen Solly' WHERE product_id = 97 AND name = 'Allen Solly Cargo Pants';
UPDATE products SET subcategory = 'Slim Fit Jeans', brand = 'Allen Solly' WHERE product_id = 98 AND name = 'Allen Solly Slim Fit Jeans';
UPDATE products SET subcategory = 'Relaxed Fit Pants', brand = 'Peter England' WHERE product_id = 99 AND name = 'Peter England Relaxed Fit Pants';
UPDATE products SET subcategory = 'Formal Trousers', brand = 'Peter England' WHERE product_id = 100 AND name = 'Peter England Formal Trousers';
UPDATE products SET subcategory = 'Cotton Chinos', brand = 'Peter England' WHERE product_id = 101 AND name = 'Peter England Cotton Chinos';
UPDATE products SET subcategory = 'Cargo Pants', brand = 'Peter England' WHERE product_id = 102 AND name = 'Peter England Cargo Pants';
UPDATE products SET subcategory = 'Slim Fit Jeans', brand = 'Peter England' WHERE product_id = 103 AND name = 'Peter England Slim Fit Jeans';
UPDATE products SET subcategory = 'Relaxed Fit Pants', brand = 'Mufti' WHERE product_id = 104 AND name = 'Mufti Relaxed Fit Pants';
UPDATE products SET subcategory = 'Formal Trousers', brand = 'Mufti' WHERE product_id = 105 AND name = 'Mufti Formal Trousers';
UPDATE products SET subcategory = 'Cotton Chinos', brand = 'Mufti' WHERE product_id = 106 AND name = 'Mufti Cotton Chinos';
UPDATE products SET subcategory = 'Cargo Pants', brand = 'Mufti' WHERE product_id = 107 AND name = 'Mufti Cargo Pants';
UPDATE products SET subcategory = 'Slim Fit Jeans', brand = 'Mufti' WHERE product_id = 108 AND name = 'Mufti Slim Fit Jeans';
UPDATE products SET subcategory = 'Relaxed Fit Pants', brand = 'US Polo' WHERE product_id = 109 AND name = 'US Polo Relaxed Fit Pants';
UPDATE products SET subcategory = 'Formal Trousers', brand = 'US Polo' WHERE product_id = 110 AND name = 'US Polo Formal Trousers';
UPDATE products SET subcategory = 'Cotton Chinos', brand = 'US Polo' WHERE product_id = 111 AND name = 'US Polo Cotton Chinos';
UPDATE products SET subcategory = 'Cargo Pants', brand = 'US Polo' WHERE product_id = 112 AND name = 'US Polo Cargo Pants';
UPDATE products SET subcategory = 'Slim Fit Jeans', brand = 'US Polo' WHERE product_id = 113 AND name = 'US Polo Slim Fit Jeans';
UPDATE products SET subcategory = 'Wallet' WHERE product_id = 127 AND name = 'Wallet - Modern';
UPDATE products SET subcategory = 'Wallet' WHERE product_id = 128 AND name = 'Wallet - Luxury';
UPDATE products SET subcategory = 'Wallet' WHERE product_id = 129 AND name = 'Wallet - Sport';
UPDATE products SET subcategory = 'Wallet' WHERE product_id = 130 AND name = 'Wallet - Premium';
UPDATE products SET subcategory = 'Wallet' WHERE product_id = 131 AND name = 'Wallet - Classic';
UPDATE products SET subcategory = 'Sunglasses' WHERE product_id = 132 AND name = 'Sunglasses - Modern';
UPDATE products SET subcategory = 'Sunglasses' WHERE product_id = 133 AND name = 'Sunglasses - Luxury';
UPDATE products SET subcategory = 'Sunglasses' WHERE product_id = 134 AND name = 'Sunglasses - Sport';
UPDATE products SET subcategory = 'Sunglasses' WHERE product_id = 135 AND name = 'Sunglasses - Premium';
UPDATE products SET subcategory = 'Sunglasses' WHERE product_id = 136 AND name = 'Sunglasses - Classic';
UPDATE products SET subcategory = 'Wrist Watch' WHERE product_id = 137 AND name = 'Wrist Watch - Modern';
UPDATE products SET subcategory = 'Wrist Watch' WHERE product_id = 138 AND name = 'Wrist Watch - Luxury';
UPDATE products SET subcategory = 'Wrist Watch' WHERE product_id = 139 AND name = 'Wrist Watch - Sport';
UPDATE products SET subcategory = 'Wrist Watch' WHERE product_id = 140 AND name = 'Wrist Watch - Premium';
UPDATE products SET subcategory = 'Wrist Watch' WHERE product_id = 141 AND name = 'Wrist Watch - Classic';
UPDATE products SET subcategory = 'Backpack' WHERE product_id = 142 AND name = 'Backpack - Modern';
UPDATE products SET subcategory = 'Backpack' WHERE product_id = 143 AND name = 'Backpack - Luxury';
UPDATE products SET subcategory = 'Backpack' WHERE product_id = 144 AND name = 'Backpack - Sport';
UPDATE products SET subcategory = 'Backpack' WHERE product_id = 145 AND name = 'Backpack - Premium';
UPDATE products SET subcategory = 'Backpack' WHERE product_id = 146 AND name = 'Backpack - Classic';
UPDATE products SET subcategory = 'Belt' WHERE product_id = 147 AND name = 'Belt - Modern';
UPDATE products SET subcategory = 'Belt' WHERE product_id = 148 AND name = 'Belt - Luxury';
UPDATE products SET subcategory = 'Belt' WHERE product_id = 149 AND name = 'Belt - Sport';
UPDATE products SET subcategory = 'Belt' WHERE product_id = 150 AND name = 'Belt - Premium';
UPDATE products SET subcategory = 'Belt' WHERE product_id = 151 AND name = 'Belt - Classic';
UPDATE products SET subcategory = 'Cap' WHERE product_id = 152 AND name = 'Cap - Modern';
UPDATE products SET subcategory = 'Cap' WHERE product_id = 153 AND name = 'Cap - Luxury';
UPDATE products SET subcategory = 'Cap' WHERE product_id = 154 AND name = 'Cap - Sport';
UPDATE products SET subcategory = 'Cap' WHERE product_id = 155 AND name = 'Cap - Premium';
UPDATE products SET subcategory = 'Cap' WHERE product_id = 156 AND name = 'Cap - Classic';
UPDATE products SET subcategory = 'Bracelet' WHERE product_id = 157 AND name = 'Bracelet - Modern';
UPDATE products SET subcategory = 'Bracelet' WHERE product_id = 158 AND name = 'Bracelet - Luxury';
UPDATE products SET subcategory = 'Bracelet' WHERE product_id = 159 AND name = 'Bracelet - Sport';
UPDATE products SET subcategory = 'Bracelet' WHERE product_id = 160 AND name = 'Bracelet - Premium';
UPDATE products SET subcategory = 'Bracelet' WHERE product_id = 161 AND name = 'Bracelet - Classic';
UPDATE products SET subcategory = 'Perfume' WHERE product_id = 162 AND name = 'Perfume - Modern';
UPDATE products SET subcategory = 'Perfume' WHERE product_id = 163 AND name = 'Perfume - Luxury';
UPDATE products SET subcategory = 'Perfume' WHERE product_id = 164 AND name = 'Perfume - Sport';
UPDATE products SET subcategory = 'Perfume' WHERE product_id = 165 AND name = 'Perfume - Premium';
UPDATE products SET subcategory = 'Perfume' WHERE product_id = 166 AND name = 'Perfume - Classic';
UPDATE products SET subcategory = 'Travel Bag' WHERE product_id = 167 AND name = 'Travel Bag - Modern';
UPDATE products SET subcategory = 'Travel Bag' WHERE product_id = 168 AND name = 'Travel Bag - Luxury';
UPDATE products SET subcategory = 'Travel Bag' WHERE product_id = 169 AND name = 'Travel Bag - Sport';
UPDATE products SET subcategory = 'Travel Bag' WHERE product_id = 170 AND name = 'Travel Bag - Premium';
UPDATE products SET subcategory = 'Travel Bag' WHERE product_id = 171 AND name = 'Travel Bag - Classic';
UPDATE products SET subcategory = 'Keychain' WHERE product_id = 172 AND name = 'Keychain - Modern';
UPDATE products SET subcategory = 'Keychain' WHERE product_id = 173 AND name = 'Keychain - Luxury';
UPDATE products SET subcategory = 'Keychain' WHERE product_id = 174 AND name = 'Keychain - Sport';
UPDATE products SET subcategory = 'Keychain' WHERE product_id = 175 AND name = 'Keychain - Premium';
UPDATE products SET subcategory = 'Keychain' WHERE product_id = 176 AND name = 'Keychain - Classic';
UPDATE products SET subcategory = 'Smartphones', brand = 'Apple' WHERE product_id = 190 AND name = 'iPhone 16 Pro - Green';
UPDATE products SET subcategory = 'Smartphones', brand = 'Apple' WHERE product_id = 191 AND name = 'iPhone 16 Pro - Silver';
UPDATE products SET subcategory = 'Smartphones', brand = 'Apple' WHERE product_id = 192 AND name = 'iPhone 16 Pro - Blue';
UPDATE products SET subcategory = 'Smartphones', brand = 'Apple' WHERE product_id = 193 AND name = 'iPhone 16 Pro - White';
UPDATE products SET subcategory = 'Smartphones', brand = 'Apple' WHERE product_id = 194 AND name = 'iPhone 16 Pro - Black';
UPDATE products SET subcategory = 'Smartphones', brand = 'Samsung' WHERE product_id = 195 AND name = 'Samsung Galaxy S25 - Green';
UPDATE products SET subcategory = 'Smartphones', brand = 'Samsung' WHERE product_id = 196 AND name = 'Samsung Galaxy S25 - Silver';
UPDATE products SET subcategory = 'Smartphones', brand = 'Samsung' WHERE product_id = 197 AND name = 'Samsung Galaxy S25 - Blue';
UPDATE products SET subcategory = 'Smartphones', brand = 'Samsung' WHERE product_id = 198 AND name = 'Samsung Galaxy S25 - White';
UPDATE products SET subcategory = 'Smartphones', brand = 'Samsung' WHERE product_id = 199 AND name = 'Samsung Galaxy S25 - Black';
UPDATE products SET subcategory = 'Smartphones', brand = 'OnePlus' WHERE product_id = 200 AND name = 'OnePlus 13R - Green';
UPDATE products SET subcategory = 'Smartphones', brand = 'OnePlus' WHERE product_id = 201 AND name = 'OnePlus 13R - Silver';
UPDATE products SET subcategory = 'Smartphones', brand = 'OnePlus' WHERE product_id = 202 AND name = 'OnePlus 13R - Blue';
UPDATE products SET subcategory = 'Smartphones', brand = 'OnePlus' WHERE product_id = 203 AND name = 'OnePlus 13R - White';
UPDATE products SET subcategory = 'Smartphones', brand = 'OnePlus' WHERE product_id = 204 AND name = 'OnePlus 13R - Black';
UPDATE products SET subcategory = 'Smartphones', brand = 'Google' WHERE product_id = 205 AND name = 'Google Pixel 9 Pro - Green';
UPDATE products SET subcategory = 'Smartphones', brand = 'Google' WHERE product_id = 206 AND name = 'Google Pixel 9 Pro - Silver';
UPDATE products SET subcategory = 'Smartphones', brand = 'Google' WHERE product_id = 207 AND name = 'Google Pixel 9 Pro - Blue';
UPDATE products SET subcategory = 'Smartphones', brand = 'Google' WHERE product_id = 208 AND name = 'Google Pixel 9 Pro - White';
UPDATE products SET subcategory = 'Smartphones', brand = 'Google' WHERE product_id = 209 AND name = 'Google Pixel 9 Pro - Black';
UPDATE products SET subcategory = 'Smartphones', brand = 'Redmi' WHERE product_id = 210 AND name = 'Redmi Note 14 Pro - Green';
UPDATE products SET subcategory = 'Smartphones', brand = 'Redmi' WHERE product_id = 211 AND name = 'Redmi Note 14 Pro - Silver';
UPDATE products SET subcategory = 'Smartphones', brand = 'Redmi' WHERE product_id = 212 AND name = 'Redmi Note 14 Pro - Blue';
UPDATE products SET subcategory = 'Smartphones', brand = 'Redmi' WHERE product_id = 213 AND name = 'Redmi Note 14 Pro - White';
UPDATE products SET subcategory = 'Smartphones', brand = 'Redmi' WHERE product_id = 214 AND name = 'Redmi Note 14 Pro - Black';
UPDATE products SET subcategory = 'Smartphones', brand = 'Vivo' WHERE product_id = 215 AND name = 'Vivo V50 Pro - Green';
UPDATE products SET subcategory = 'Smartphones', brand = 'Vivo' WHERE product_id = 216 AND name = 'Vivo V50 Pro - Silver';
UPDATE products SET subcategory = 'Smartphones', brand = 'Vivo' WHERE product_id = 217 AND name = 'Vivo V50 Pro - Blue';
UPDATE products SET subcategory = 'Smartphones', brand = 'Vivo' WHERE product_id = 218 AND name = 'Vivo V50 Pro - White';
UPDATE products SET subcategory = 'Smartphones', brand = 'Vivo' WHERE product_id = 219 AND name = 'Vivo V50 Pro - Black';
UPDATE products SET subcategory = 'Smartphones', brand = 'OPPO' WHERE product_id = 220 AND name = 'OPPO Find X8 - Green';
UPDATE products SET subcategory = 'Smartphones', brand = 'OPPO' WHERE product_id = 221 AND name = 'OPPO Find X8 - Silver';
UPDATE products SET subcategory = 'Smartphones', brand = 'OPPO' WHERE product_id = 222 AND name = 'OPPO Find X8 - Blue';
UPDATE products SET subcategory = 'Smartphones', brand = 'OPPO' WHERE product_id = 223 AND name = 'OPPO Find X8 - White';
UPDATE products SET subcategory = 'Smartphones', brand = 'OPPO' WHERE product_id = 224 AND name = 'OPPO Find X8 - Black';
UPDATE products SET subcategory = 'Smartphones', brand = 'Realme' WHERE product_id = 225 AND name = 'Realme GT 7 Pro - Green';
UPDATE products SET subcategory = 'Smartphones', brand = 'Realme' WHERE product_id = 226 AND name = 'Realme GT 7 Pro - Silver';
UPDATE products SET subcategory = 'Smartphones', brand = 'Realme' WHERE product_id = 227 AND name = 'Realme GT 7 Pro - Blue';
UPDATE products SET subcategory = 'Smartphones', brand = 'Realme' WHERE product_id = 228 AND name = 'Realme GT 7 Pro - White';
UPDATE products SET subcategory = 'Smartphones', brand = 'Realme' WHERE product_id = 229 AND name = 'Realme GT 7 Pro - Black';
UPDATE products SET subcategory = 'Smartphones', brand = 'Motorola' WHERE product_id = 230 AND name = 'Motorola Edge 50 Pro - Green';
UPDATE products SET subcategory = 'Smartphones', brand = 'Motorola' WHERE product_id = 231 AND name = 'Motorola Edge 50 Pro - Silver';
UPDATE products SET subcategory = 'Smartphones', brand = 'Motorola' WHERE product_id = 232 AND name = 'Motorola Edge 50 Pro - Blue';
UPDATE products SET subcategory = 'Smartphones', brand = 'Motorola' WHERE product_id = 233 AND name = 'Motorola Edge 50 Pro - White';
UPDATE products SET subcategory = 'Smartphones', brand = 'Motorola' WHERE product_id = 234 AND name = 'Motorola Edge 50 Pro - Black';
UPDATE products SET subcategory = 'Smartphones', brand = 'Nothing' WHERE product_id = 235 AND name = 'Nothing Phone 2a - Green';
UPDATE products SET subcategory = 'Smartphones', brand = 'Nothing' WHERE product_id = 236 AND name = 'Nothing Phone 2a - Silver';
UPDATE products SET subcategory = 'Smartphones', brand = 'Nothing' WHERE product_id = 237 AND name = 'Nothing Phone 2a - Blue';
UPDATE products SET subcategory = 'Smartphones', brand = 'Nothing' WHERE product_id = 238 AND name = 'Nothing Phone 2a - White';
UPDATE products SET subcategory = 'Smartphones', brand = 'Nothing' WHERE product_id = 239 AND name = 'Nothing Phone 2a - Black';
UPDATE products SET subcategory = 'Fast Charger' WHERE product_id = 253 AND name = 'Fast Charger - Ultra';
UPDATE products SET subcategory = 'Fast Charger' WHERE product_id = 254 AND name = 'Fast Charger - Premium';
UPDATE products SET subcategory = 'Fast Charger' WHERE product_id = 255 AND name = 'Fast Charger - Pro';
UPDATE products SET subcategory = 'Fast Charger' WHERE product_id = 256 AND name = 'Fast Charger - Standard';
UPDATE products SET subcategory = 'Fast Charger' WHERE product_id = 257 AND name = 'Fast Charger - Basic';
UPDATE products SET subcategory = 'USB Cable' WHERE product_id = 258 AND name = 'USB Cable - Ultra';
UPDATE products SET subcategory = 'USB Cable' WHERE product_id = 259 AND name = 'USB Cable - Premium';
UPDATE products SET subcategory = 'USB Cable' WHERE product_id = 260 AND name = 'USB Cable - Pro';
UPDATE products SET subcategory = 'USB Cable' WHERE product_id = 261 AND name = 'USB Cable - Standard';
UPDATE products SET subcategory = 'USB Cable' WHERE product_id = 262 AND name = 'USB Cable - Basic';
UPDATE products SET subcategory = 'Power Bank' WHERE product_id = 263 AND name = 'Power Bank - Ultra';
UPDATE products SET subcategory = 'Power Bank' WHERE product_id = 264 AND name = 'Power Bank - Premium';
UPDATE products SET subcategory = 'Power Bank' WHERE product_id = 265 AND name = 'Power Bank - Pro';
UPDATE products SET subcategory = 'Power Bank' WHERE product_id = 266 AND name = 'Power Bank - Standard';
UPDATE products SET subcategory = 'Power Bank' WHERE product_id = 267 AND name = 'Power Bank - Basic';
UPDATE products SET subcategory = 'Wireless Earbuds' WHERE product_id = 268 AND name = 'Wireless Earbuds - Ultra';
UPDATE products SET subcategory = 'Wireless Earbuds' WHERE product_id = 269 AND name = 'Wireless Earbuds - Premium';
UPDATE products SET subcategory = 'Wireless Earbuds' WHERE product_id = 270 AND name = 'Wireless Earbuds - Pro';
UPDATE products SET subcategory = 'Wireless Earbuds' WHERE product_id = 271 AND name = 'Wireless Earbuds - Standard';
UPDATE products SET subcategory = 'Wireless Earbuds' WHERE product_id = 272 AND name = 'Wireless Earbuds - Basic';
UPDATE products SET subcategory = 'Bluetooth Headphones' WHERE product_id = 273 AND name = 'Bluetooth Headphones - Ultra';
UPDATE products SET subcategory = 'Bluetooth Headphones' WHERE product_id = 274 AND name = 'Bluetooth Headphones - Premium';
UPDATE products SET subcategory = 'Bluetooth Headphones' WHERE product_id = 275 AND name = 'Bluetooth Headphones - Pro';
UPDATE products SET subcategory = 'Bluetooth Headphones' WHERE product_id = 276 AND name = 'Bluetooth Headphones - Standard';
UPDATE products SET subcategory = 'Bluetooth Headphones' WHERE product_id = 277 AND name = 'Bluetooth Headphones - Basic';
UPDATE products SET subcategory = 'Mobile Case' WHERE product_id = 278 AND name = 'Mobile Case - Ultra';
UPDATE products SET subcategory = 'Mobile Case' WHERE product_id = 279 AND name = 'Mobile Case - Premium';
UPDATE products SET subcategory = 'Mobile Case' WHERE product_id = 280 AND name = 'Mobile Case - Pro';
UPDATE products SET subcategory = 'Mobile Case' WHERE product_id = 281 AND name = 'Mobile Case - Standard';
UPDATE products SET subcategory = 'Mobile Case' WHERE product_id = 282 AND name = 'Mobile Case - Basic';
UPDATE products SET subcategory = 'Screen Protector' WHERE product_id = 283 AND name = 'Screen Protector - Ultra';
UPDATE products SET subcategory = 'Screen Protector' WHERE product_id = 284 AND name = 'Screen Protector - Premium';
UPDATE products SET subcategory = 'Screen Protector' WHERE product_id = 285 AND name = 'Screen Protector - Pro';
UPDATE products SET subcategory = 'Screen Protector' WHERE product_id = 286 AND name = 'Screen Protector - Standard';
UPDATE products SET subcategory = 'Screen Protector' WHERE product_id = 287 AND name = 'Screen Protector - Basic';
UPDATE products SET subcategory = 'Bluetooth Speaker' WHERE product_id = 288 AND name = 'Bluetooth Speaker - Ultra';
UPDATE products SET subcategory = 'Bluetooth Speaker' WHERE product_id = 289 AND name = 'Bluetooth Speaker - Premium';
UPDATE products SET subcategory = 'Bluetooth Speaker' WHERE product_id = 290 AND name = 'Bluetooth Speaker - Pro';
UPDATE products SET subcategory = 'Bluetooth Speaker' WHERE product_id = 291 AND name = 'Bluetooth Speaker - Standard';
UPDATE products SET subcategory = 'Bluetooth Speaker' WHERE product_id = 292 AND name = 'Bluetooth Speaker - Basic';
UPDATE products SET subcategory = 'Mobile Stand' WHERE product_id = 293 AND name = 'Mobile Stand - Ultra';
UPDATE products SET subcategory = 'Mobile Stand' WHERE product_id = 294 AND name = 'Mobile Stand - Premium';
UPDATE products SET subcategory = 'Mobile Stand' WHERE product_id = 295 AND name = 'Mobile Stand - Pro';
UPDATE products SET subcategory = 'Mobile Stand' WHERE product_id = 296 AND name = 'Mobile Stand - Standard';
UPDATE products SET subcategory = 'Mobile Stand' WHERE product_id = 297 AND name = 'Mobile Stand - Basic';
UPDATE products SET subcategory = 'Wireless Charging Pad' WHERE product_id = 298 AND name = 'Wireless Charging Pad - Ultra';
UPDATE products SET subcategory = 'Wireless Charging Pad' WHERE product_id = 299 AND name = 'Wireless Charging Pad - Premium';
UPDATE products SET subcategory = 'Wireless Charging Pad' WHERE product_id = 300 AND name = 'Wireless Charging Pad - Pro';
UPDATE products SET subcategory = 'Wireless Charging Pad' WHERE product_id = 301 AND name = 'Wireless Charging Pad - Standard';
UPDATE products SET subcategory = 'Wireless Charging Pad' WHERE product_id = 302 AND name = 'Wireless Charging Pad - Basic';
COMMIT;

-- Verify schema & backfill
SELECT COUNT(*) AS total_existing_products FROM products;
SELECT COUNT(*) AS products_with_subcategory FROM products WHERE subcategory IS NOT NULL;
