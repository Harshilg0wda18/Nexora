# Nexora Upgrade Guide & Final Report

> **Brand:** Nexora — *"Discover more. Shop smarter."*
> **Database & Java Packages:** Preserved (`salessavvy` database, `com.example.demo` package, original workspace directories).
> **Safety:** No existing tables were dropped, truncated, or recreated. No SQL files were executed automatically.

---

## 1. Summary of Changes

### Frontend (`frontend/`)
- **Brand Identity & SVG Logo**:
  - `frontend/public/nexora-favicon.svg` — Custom stylized **N** + shopping bag SVG favicon.
  - `frontend/index.html` — Title updated to `Nexora | Online Shopping`, favicon linked.
  - `frontend/src/Logo.jsx` — Custom inline Nexora SVG logo (`dark` & `light` variants) with tagline `"Discover more. Shop smarter."`.
  - Replaced all visible `SalesSavvy` branding across Login, Registration, Admin Login, Admin Dashboard, Header, Footer, Cart, Orders, Profile Dropdown, and Wishlist pages.
- **Sticky Navigation & Floating Controls**:
  - `frontend/src/Header.jsx` — Sticky `#131921` header with logo, centered search bar (name, category, brand), Account dropdown, and live Cart icon.
  - `frontend/src/CategoryNavigation.jsx` — Sticky `#232f3e` bar below header with **All Categories** hamburger menu (slide-out sidebar drawer with dynamic categories & subcategories from `/api/categories`), 6 popular categories (`Mobiles`, `Fashion`, `Electronics`, `Grocery`, `Beauty`, `Home`), and **More** dropdown.
  - `frontend/src/components/FloatingControls.jsx` — Compact floating Cart shortcut (with live badge) + Back-to-Top button.
  - `frontend/src/ProfileDropdown.jsx` — Modern account menu with Profile & Home, Your Orders, Wishlist (with item count pill), and Logout.
- **Homepage, Filters, Product Details & Wishlist**:
  - `frontend/src/CustomerHomePage.jsx` — Promotional hero carousel (3 slides, auto-advance, pause on hover, arrows, dots), Shop by Category cards, horizontal carousels (Trending, Mobiles, Fashion, Electronics, Grocery, Home & Kitchen, Featured) with `View All` buttons, sticky desktop **Filter Sidebar**, mobile **Filter Drawer**, active filter chips, sorting (`Featured`, `Price: Low to High`, `Price: High to Low`, `Newest Arrivals`), and **Load More** pagination (`20` per batch).
  - `frontend/src/components/FilterSidebar.jsx` — Min/Max price inputs, **dual-handle price range slider**, Category, Subcategory, Brand, Availability (`In stock only`), Clear All button.
  - `frontend/src/components/ProductCarousel.jsx` — Horizontal carousel with smooth left/right arrows & `View All`.
  - `frontend/src/ProductList.jsx` — Exports `ProductCard` & `ProductList` with consistent dimensions, `220px` image height, `object-fit: contain`, `loading="lazy"`, Wishlist heart toggle, brand label, bold Indian-formatted `₹` prices, real stock status badge, aligned yellow `Add to Cart` buttons, and NO fake ratings/discounts/reviews.
  - `frontend/src/ProductDetailsPage.jsx` (`/product/:productId`) — Breadcrumb, large image gallery, brand/subcategory tags, full description, stock indicator, quantity selector, Add to Cart, Wishlist toggle, and Related Products carousel.
  - `frontend/src/WishlistPage.jsx` (`/wishlist`) — Persisted wishlist page with `Move to Cart` and `Remove` actions.
  - `frontend/src/Routes.jsx` — Added `/product/:productId` and `/wishlist` while preserving every existing route.
  - `frontend/src/utils/categoryConfig.js` — Icons, popular nav groups, fallback category/subcategory maps, Shop by Category cards, INR formatter.
  - `frontend/src/assets/styles.css` — Full responsive Nexora design system (`#131921`, `#232f3e`, `#f5b301`/`#ffd814`, `#ffffff`, `#eaeded`).
  - `frontend/src/assets/modalStyles.css` — Scoped modal button styles so they don't override app-wide buttons.

### Backend (`backend/src/main/java/com/example/demo/`)
- `entity/Product.java` — Added nullable `subcategory` and `brand` columns (backward-compatible).
- `entity/WishlistItem.java` — New entity mapped to `wishlist_items`.
- `repository/WishlistRepository.java` — Persistence for user wishlists.
- `service/WishlistService.java` & `controller/WishlistController.java` — `GET /api/wishlist`, `POST /api/wishlist/{productId}`, `DELETE /api/wishlist/{productId}`.
- `service/ProductService.java` — Restored Mobiles & legacy categories via case-insensitive matching + smart group aliases (`Mobiles` matches `Mobiles` + `Mobiles and Tablets`; `Fashion` matches `Shirts`, `Pants`, `Accessories`, `Footwear`, `Fashion and Clothing`; etc.). Added full dynamic filtering (`category`, `subcategory`, `brand`, `search`, `minPrice`, `maxPrice`, `inStock`, `sort`), pagination support, product details with related items, filter metadata, and legacy `brand`/`subcategory` inference.
- `controller/ProductController.java` — Backward-compatible `GET /api/products` plus new filter params, `GET /api/products/filters`, and `GET /api/products/{productId}`.
- `controller/CategoryController.java` — Dynamic `GET /api/categories` returning categories with product counts & subcategories.
- `src/test/java/com/example/demo/ProductServiceTest.java` — Unit tests for Mobiles restoration, filtering, brand/subcategory inference, sorting, and safe unknown-category handling.

---

## 2. Root Cause: Why Mobiles Disappeared & Images Were Wrong
1. **Stale / Incorrect `productimages` URLs**: Earlier scripts mapped `iPhone 16 Pro`, `OnePlus 13R`, `Google Pixel 9 Pro`, `Redmi Note 14 Pro`, `Motorola Edge 50 Pro`, and `Nothing Phone 2a` to `demo-121.webp` (an **iPhone 5s**), `Samsung Galaxy S25` to `demo-131.webp` (**Galaxy S7**), `Vivo V50 Pro` to **Vivo S1**, `OPPO Find X8` to **Oppo A57**, and `Realme GT 7 Pro` to **Realme C35**. Those incorrect files were deleted during cleanup, causing 404 images for existing DB rows still pointing to `/product-images/demo-121.webp` etc. (The frontend now renders a clean neutral `"Image Coming Soon"` SVG placeholder instead of a broken image icon.)
2. **Strict Category Lookup**: Previously `ProductService.getProductsByCategory()` threw `RuntimeException("Category not found")` on any case mismatch or category alias difference, causing the frontend to catch the error and display an empty list. It now resolves aliases case-insensitively and returns `[]` gracefully for unseeded categories.

---

## 3. Product Catalogue & Image Audit Counts
| Metric | Count |
| --- | ---: |
| Existing products preserved | 250 |
| New diverse Nexora products (25 categories) | 284 |
| **Grand total products (after running seed SQL)** | **534** |
| Verified local studio images on disk (`frontend/public/product-images/`) | 39 |
| Products matched/preserved with verified local images | 207 |
| Products marked `UNMATCHED` / `PENDING_PHOTO` (no wrong photos used) | 327 |

Generated files:
- `database/01_nexora_schema_migration.sql` — Safe idempotent column/table/index migration + backfill for existing 250 products.
- `database/02_nexora_categories_and_products_seed.sql` — Safe idempotent seed for 25 new categories + 284 diverse products (no artificial Modern/Luxury/Sport/Premium/Classic filler).
- `database/03_nexora_image_audit_report.csv` — Complete 534-row audit showing `image_status`, `local_image_path`, `image_share_count`, and notes.
- `generate_nexora_catalog_sql.py` — Reproducible generator script.
- `update_product_images_verified.sql` — Earlier verified image update script for existing 175 matched products.

---

## 4. Backup & Manual SQL Execution Instructions
**Never run migrations without backing up first.** From a terminal where MySQL CLI is available:

```powershell
# 1. Back up the existing database
mysqldump -u root -p salessavvy > salessavvy_backup_before_nexora.sql

# 2. Apply schema migration (safe & repeatable — adds brand, subcategory, wishlist_items, indexes)
mysql -u root -p salessavvy < database/01_nexora_schema_migration.sql

# 3. Seed 25 categories + 284 new diverse products (safe & repeatable)
mysql -u root -p salessavvy < database/02_nexora_categories_and_products_seed.sql

# 4. Update verified local images for existing 175 products
mysql -u root -p salessavvy < update_product_images_verified.sql
```

*(Note: `spring.jpa.hibernate.ddl-auto=update` is already enabled in `application.properties`, so starting Spring Boot will also safely add nullable columns/tables if not yet migrated.)*

---

## 5. How to Run Nexora
```powershell
# Terminal 1 — Spring Boot backend (port 9090)
cd backend
.\mvnw.cmd spring-boot:run

# Terminal 2 — React frontend (port 5174)
cd frontend
npm run dev
```
Open **http://localhost:5174** in your browser.

---

## 6. Unresolved Items Requiring Follow-Up
1. **Exact-model smartphone photos (50 legacy Mobiles + 12 new Mobiles & Tablets)**: Wikimedia Commons rate-limited API queries (`HTTP 429`) and DummyJSON only contains older smartphone models (`iPhone 5s`, `Galaxy S7`, etc.). Outdated photos were intentionally NOT assigned to newer models. Supply verified, licensed press/product photos into `frontend/public/product-images/` and map them in the audit report + SQL.
2. **Remaining category product photography (new Grocery, Footwear, Electronics, Laptops, Appliances, Furniture, Decor, Toys, Baby, Books, Sports, Tools, Automotive, Pet products + Slim Fit Jeans, Belt, Screen Protector, Mobile Stand)**: Image generation quota reached its ~5-hour capacity window during the previous batch. Add verified licensed photos (or generate non-branded generic studio photos after quota resets) into `frontend/public/product-images/` and re-run `generate_nexora_catalog_sql.py`.
3. **Existing `productimages` sharing**: Generic variant groups (e.g., 10 brands of `"Maroon Shirt"`, 5 tiers of `"Wallet"`) still share a single matching category photo until individual brand-specific photography is supplied.
4. **Admin Login Route Note**: `LoginPage.jsx` keeps its original `navigate("/adminhome")` redirect intact as requested; admin users should continue signing in via `/admin` (which navigates to `/admindashboard`).
