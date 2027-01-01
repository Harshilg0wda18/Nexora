import React, { useState, useEffect, useCallback, useMemo } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import {
  ChevronLeft,
  ChevronRight,
  SlidersHorizontal,
  ArrowRight,
  X,
  Truck,
  CreditCard,
  ShieldCheck,
  Sparkles,
} from 'lucide-react';
import { CategoryNavigation } from './CategoryNavigation';
import { ProductList } from './ProductList';
import { ProductCarousel } from './components/ProductCarousel';
import { FilterSidebar } from './components/FilterSidebar';
import { FloatingControls } from './components/FloatingControls';
import { BottomNav } from './components/BottomNav';
import { Footer } from './Footer';
import { Header } from './Header';
import { SHOP_BY_CATEGORY_CARDS, CATEGORY_GROUPS_CLIENT } from './utils/categoryConfig';
import './assets/styles.css';

const HERO_SLIDES = [
  {
    eyebrow: 'Nexora Store',
    title: 'Discover more. Shop smarter.',
    subtitle:
      'From smartphones and laptops to fashion, grocery staples, beauty, and home essentials — everything you need in one place.',
    ctaPrimary: { label: 'Shop Mobiles', category: 'Mobiles' },
    ctaSecondary: { label: 'Explore Fashion', category: 'Fashion' },
    theme: 'navy',
    highlights: [
      { label: 'Mobiles & Tech', desc: 'Smartphones & audio' },
      { label: 'Fashion', desc: 'Shirts, trousers & footwear' },
      { label: 'Grocery', desc: 'Daily staples & snacks' },
      { label: 'Home & Kitchen', desc: 'Appliances & decor' },
    ],
  },
  {
    eyebrow: 'Electronics & Tech',
    title: 'Upgrade your everyday setup',
    subtitle:
      'Browse laptops, wireless audio, smartwatches, fast chargers, cables, and accessories curated for work and play.',
    ctaPrimary: { label: 'Browse Electronics', category: 'Electronics' },
    ctaSecondary: { label: 'View All Products', category: 'ALL' },
    theme: 'slate',
    highlights: [
      { label: 'Audio', desc: 'Headphones & earbuds' },
      { label: 'Power', desc: 'Chargers & power banks' },
      { label: 'Computers', desc: 'Laptops & peripherals' },
      { label: 'Mobile Gear', desc: 'Cases & cables' },
    ],
  },
  {
    eyebrow: 'Home, Grocery & Style',
    title: 'Everyday essentials delivered smoothly',
    subtitle:
      'Stock up on pantry staples, cleaning supplies, perfumes, formal wear, and travel luggage with seamless checkout.',
    ctaPrimary: { label: 'Shop Grocery', category: 'Grocery' },
    ctaSecondary: { label: 'Explore Home', category: 'Home' },
    theme: 'amber',
    highlights: [
      { label: 'Beauty', desc: 'Fragrances & skincare' },
      { label: 'Staples', desc: 'Rice, flour, oil & spices' },
      { label: 'Travel', desc: 'Duffels & backpacks' },
      { label: 'Kitchen', desc: 'Modern appliances' },
    ],
  },
];

const INITIAL_FILTERS = {
  category: '',
  subcategory: '',
  brand: '',
  minPrice: '',
  maxPrice: '',
  inStock: false,
  sort: 'default',
};

const PAGE_SIZE = 20;

export default function CustomerHomePage() {
  const location = useLocation();
  const navigate = useNavigate();

  const [allProducts, setAllProducts] = useState([]);
  const [dynamicCategories, setDynamicCategories] = useState([]);
  const [filters, setFilters] = useState(INITIAL_FILTERS);
  const [searchQuery, setSearchQuery] = useState('');
  const [appliedSearch, setAppliedSearch] = useState('');
  const [isCatalogMode, setIsCatalogMode] = useState(false);
  const [visibleCount, setVisibleCount] = useState(PAGE_SIZE);
  const [mobileFilterOpen, setMobileFilterOpen] = useState(false);

  const [heroIndex, setHeroIndex] = useState(0);
  const [heroPaused, setHeroPaused] = useState(false);

  const [cartCount, setCartCount] = useState(0);
  const [username, setUsername] = useState('');
  const [wishlistIds, setWishlistIds] = useState(new Set());
  const [cartError, setCartError] = useState(false);
  const [isCartLoading, setIsCartLoading] = useState(true);
  const [isLoadingProducts, setIsLoadingProducts] = useState(true);
  const [authError, setAuthError] = useState('');
  const [addedProductId, setAddedProductId] = useState(null);
  const [toastMessage, setToastMessage] = useState('');

  const showToast = useCallback((msg) => {
    setToastMessage(msg);
    setTimeout(() => setToastMessage(''), 2200);
  }, []);

  // Load full catalog + dynamic categories + wishlist once on mount
  useEffect(() => {
    const loadInitial = async () => {
      setIsLoadingProducts(true);
      setAuthError('');
      try {
        const res = await fetch('http://localhost:9090/api/products', {
          credentials: 'include',
        });
        if (res.status === 401 || res.status === 403) {
          setAuthError('Your session has expired or you are not signed in. Please sign in to browse Nexora products.');
          setAllProducts([]);
          setIsCartLoading(false);
          return;
        }
        if (!res.ok) {
          throw new Error(`Product API error (${res.status})`);
        }
        const data = await res.json();
        if (data) {
          setUsername(data.user?.name || 'Guest');
          setAllProducts(data.products || []);
        }
      } catch (err) {
        console.error('Error loading products:', err);
        setAuthError('Unable to load products from http://localhost:9090. Ensure the backend is running and you are signed in.');
        setAllProducts([]);
        setIsCartLoading(false);
      } finally {
        setIsLoadingProducts(false);
      }

      fetch('http://localhost:9090/api/categories', { credentials: 'include' })
        .then((r) => (r.ok ? r.json() : null))
        .then((d) => d?.categories && setDynamicCategories(d.categories))
        .catch(() => {});

      fetch('http://localhost:9090/api/wishlist', { credentials: 'include' })
        .then((r) => (r.ok ? r.json() : null))
        .then((d) => d?.productIds && setWishlistIds(new Set(d.productIds)))
        .catch(() => {});
    };

    loadInitial();
  }, []);

  // Sync URL query params (?category=, ?subcategory=, ?search=)
  useEffect(() => {
    const params = new URLSearchParams(location.search);
    const urlSearch = params.get('search') || '';
    const urlCategory = params.get('category') || '';
    const urlSubcategory = params.get('subcategory') || '';

    if (urlSearch || urlCategory || urlSubcategory) {
      setSearchQuery(urlSearch);
      setAppliedSearch(urlSearch);
      setFilters((prev) => ({
        ...prev,
        category: urlCategory === 'ALL' ? '' : urlCategory,
        subcategory: urlSubcategory,
      }));
      setIsCatalogMode(true);
      setVisibleCount(PAGE_SIZE);
    }
  }, [location.search]);

  // Fetch cart count once username is available
  const fetchCartCount = useCallback(async (user) => {
    const targetUser = user || username;
    if (!targetUser) return;
    setIsCartLoading(true);
    try {
      const res = await fetch(
        `http://localhost:9090/api/cart/items/count?username=${encodeURIComponent(targetUser)}`,
        { credentials: 'include' }
      );
      const count = await res.json();
      setCartCount(count);
      setCartError(false);
    } catch (err) {
      console.error('Error fetching cart count:', err);
      setCartError(true);
    } finally {
      setIsCartLoading(false);
    }
  }, [username]);

  useEffect(() => {
    if (username) {
      fetchCartCount(username);
    }
  }, [username, fetchCartCount]);

  // Hero carousel auto-rotate
  useEffect(() => {
    if (heroPaused || isCatalogMode) return;
    const timer = setInterval(() => {
      setHeroIndex((idx) => (idx + 1) % HERO_SLIDES.length);
    }, 5500);
    return () => clearInterval(timer);
  }, [heroPaused, isCatalogMode]);

  // Smart category alias matcher (works seamlessly for both legacy & expanded categories)
  const matchesCategoryGroup = useCallback((product, selectedCategory) => {
    if (!selectedCategory || selectedCategory === 'ALL') return true;
    const target = selectedCategory.toLowerCase();
    const pCat = (product.category || '').toLowerCase();
    const pName = (product.name || '').toLowerCase();

    const groups = CATEGORY_GROUPS_CLIENT;

    if (groups[target]) {
      return groups[target].includes(pCat);
    }
    if (pCat === target) return true;
    // Graceful fallback if category field is empty on an older backend response
    if (!pCat) {
      if (target === 'mobiles') return pName.includes('iphone') || pName.includes('samsung') || pName.includes('oneplus') || pName.includes('pixel') || pName.includes('redmi') || pName.includes('vivo') || pName.includes('oppo') || pName.includes('realme') || pName.includes('motorola') || pName.includes('nothing');
      if (target === 'shirts') return pName.includes('shirt');
      if (target === 'pants') return pName.includes('pant') || pName.includes('trouser') || pName.includes('chino') || pName.includes('jeans');
    }
    return false;
  }, []);

  // Derive available subcategories, brands & price bounds dynamically
  const categoryScopedProducts = useMemo(() => {
    if (!filters.category) return allProducts;
    return allProducts.filter((p) => matchesCategoryGroup(p, filters.category));
  }, [allProducts, filters.category, matchesCategoryGroup]);

  const availableSubcategories = useMemo(() => {
    const set = new Set();
    categoryScopedProducts.forEach((p) => {
      if (p.subcategory) set.add(p.subcategory);
    });
    return Array.from(set).sort();
  }, [categoryScopedProducts]);

  const availableBrands = useMemo(() => {
    const set = new Set();
    categoryScopedProducts.forEach((p) => {
      if (p.brand) set.add(p.brand);
    });
    return Array.from(set).sort();
  }, [categoryScopedProducts]);

  const priceBounds = useMemo(() => {
    if (categoryScopedProducts.length === 0) return { min: 0, max: 150000 };
    let min = Infinity;
    let max = 0;
    categoryScopedProducts.forEach((p) => {
      const price = Number(p.price);
      if (!Number.isNaN(price)) {
        if (price < min) min = price;
        if (price > max) max = price;
      }
    });
    return {
      min: min === Infinity ? 0 : Math.floor(min),
      max: max <= 0 ? 150000 : Math.ceil(max),
    };
  }, [categoryScopedProducts]);

  // Apply all active filters, search, and sorting
  const filteredProducts = useMemo(() => {
    let list = [...categoryScopedProducts];

    if (filters.subcategory) {
      const subTarget = filters.subcategory.toLowerCase();
      list = list.filter((p) => (p.subcategory || '').toLowerCase() === subTarget);
    }

    if (filters.brand) {
      const brandTarget = filters.brand.toLowerCase();
      list = list.filter((p) => (p.brand || '').toLowerCase() === brandTarget);
    }

    if (appliedSearch) {
      const q = appliedSearch.toLowerCase();
      list = list.filter((p) => {
        return (
          (p.name || '').toLowerCase().includes(q) ||
          (p.description || '').toLowerCase().includes(q) ||
          (p.category || '').toLowerCase().includes(q) ||
          (p.subcategory || '').toLowerCase().includes(q) ||
          (p.brand || '').toLowerCase().includes(q)
        );
      });
    }

    if (filters.minPrice !== '') {
      const minP = Number(filters.minPrice);
      if (!Number.isNaN(minP)) list = list.filter((p) => Number(p.price) >= minP);
    }

    if (filters.maxPrice !== '') {
      const maxP = Number(filters.maxPrice);
      if (!Number.isNaN(maxP)) list = list.filter((p) => Number(p.price) <= maxP);
    }

    if (filters.inStock) {
      list = list.filter((p) => Number(p.stock) > 0);
    }

    switch (filters.sort) {
      case 'price_asc':
        list.sort((a, b) => Number(a.price) - Number(b.price));
        break;
      case 'price_desc':
        list.sort((a, b) => Number(b.price) - Number(a.price));
        break;
      case 'newest':
        list.sort((a, b) => {
          const da = a.created_at ? new Date(a.created_at).getTime() : 0;
          const db = b.created_at ? new Date(b.created_at).getTime() : 0;
          if (db !== da) return db - da;
          return (b.product_id || 0) - (a.product_id || 0);
        });
        break;
      default:
        break;
    }

    return list;
  }, [categoryScopedProducts, filters, appliedSearch]);

  const paginatedProducts = filteredProducts.slice(0, visibleCount);
  const hasMore = visibleCount < filteredProducts.length;

  // Curated homepage sections
  const trendingProducts = useMemo(() => {
    const picks = [];
    const seenCats = new Set();
    for (const p of allProducts) {
      const key = p.category || p.subcategory || 'other';
      if (!seenCats.has(key) && p.images && p.images.length > 0) {
        picks.push(p);
        seenCats.add(key);
      }
      if (picks.length >= 12) break;
    }
    return picks.length >= 4 ? picks : allProducts.slice(0, 12);
  }, [allProducts]);

  const featuredProducts = useMemo(() => allProducts.slice(0, 14), [allProducts]);
  const electronicsProducts = useMemo(
    () => allProducts.filter((p) => matchesCategoryGroup(p, 'Electronics')).slice(0, 14),
    [allProducts, matchesCategoryGroup]
  );
  const fashionProducts = useMemo(
    () => allProducts.filter((p) => matchesCategoryGroup(p, 'Fashion')).slice(0, 14),
    [allProducts, matchesCategoryGroup]
  );
  const mobilesProducts = useMemo(
    () => allProducts.filter((p) => matchesCategoryGroup(p, 'Mobiles')).slice(0, 14),
    [allProducts, matchesCategoryGroup]
  );
  const groceryProducts = useMemo(
    () => allProducts.filter((p) => matchesCategoryGroup(p, 'Grocery')).slice(0, 14),
    [allProducts, matchesCategoryGroup]
  );
  const homeProducts = useMemo(
    () => allProducts.filter((p) => matchesCategoryGroup(p, 'Home')).slice(0, 14),
    [allProducts, matchesCategoryGroup]
  );

  // Handlers
  const handleCategoryClick = (category, subcategory = '', search = '') => {
    const cleanCat = category === 'ALL' ? '' : category;
    setFilters({
      ...INITIAL_FILTERS,
      category: cleanCat,
      subcategory: subcategory || '',
    });
    setSearchQuery(search || '');
    setAppliedSearch(search || '');
    setIsCatalogMode(true);
    setVisibleCount(PAGE_SIZE);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleSearchSubmit = (query) => {
    const trimmed = query.trim();
    setSearchQuery(query);
    setAppliedSearch(trimmed);
    setVisibleCount(PAGE_SIZE);
    if (trimmed) {
      setIsCatalogMode(true);
    } else if (!filters.category && !filters.subcategory && !filters.brand && !filters.minPrice && !filters.maxPrice && !filters.inStock) {
      setIsCatalogMode(false);
    }
  };

  const handleFilterChange = (patch) => {
    setFilters((prev) => ({ ...prev, ...patch }));
    setVisibleCount(PAGE_SIZE);
    setIsCatalogMode(true);
  };

  const handleClearFilters = () => {
    setFilters(INITIAL_FILTERS);
    setSearchQuery('');
    setAppliedSearch('');
    setVisibleCount(PAGE_SIZE);
    setIsCatalogMode(false);
    if (location.search) navigate('/customerhome', { replace: true });
  };

  const handleAddToCart = async (productId) => {
    if (!username) {
      console.error('Username is required to add items to the cart');
      return;
    }
    try {
      const response = await fetch('http://localhost:9090/api/cart/add', {
        credentials: 'include',
        method: 'POST',
        body: JSON.stringify({ username, productId }),
        headers: { 'Content-Type': 'application/json' },
      });

      if (response.ok) {
        fetchCartCount(username);
        setAddedProductId(productId);
        showToast('Item added to your cart');
        setTimeout(() => {
          setAddedProductId((prev) => (prev === productId ? null : prev));
        }, 1600);
      } else {
        console.error('Failed to add product to cart');
      }
    } catch (error) {
      console.error('Error adding product to cart:', error);
    }
  };

  const handleToggleWishlist = async (productId) => {
    const isSaved = wishlistIds.has(productId);
    try {
      const res = await fetch(`http://localhost:9090/api/wishlist/${productId}`, {
        method: isSaved ? 'DELETE' : 'POST',
        credentials: 'include',
      });
      if (res.ok) {
        const data = await res.json();
        setWishlistIds(new Set(data.productIds || []));
        showToast(isSaved ? 'Removed from wishlist' : 'Saved to wishlist');
      }
    } catch (err) {
      console.error('Wishlist toggle failed:', err);
    }
  };

  const activeSlide = HERO_SLIDES[heroIndex];

  const catalogHeading = appliedSearch
    ? `Results for "${appliedSearch}"`
    : filters.subcategory
    ? `${filters.subcategory}`
    : filters.category
    ? filters.category
    : 'All Products';

  // Active filter chips
  const chips = [];
  if (filters.category) chips.push({ key: 'category', label: filters.category, clear: () => handleFilterChange({ category: '', subcategory: '', brand: '' }) });
  if (filters.subcategory) chips.push({ key: 'subcategory', label: filters.subcategory, clear: () => handleFilterChange({ subcategory: '' }) });
  if (filters.brand) chips.push({ key: 'brand', label: `Brand: ${filters.brand}`, clear: () => handleFilterChange({ brand: '' }) });
  if (filters.minPrice) chips.push({ key: 'minPrice', label: `Min ₹${filters.minPrice}`, clear: () => handleFilterChange({ minPrice: '' }) });
  if (filters.maxPrice) chips.push({ key: 'maxPrice', label: `Max ₹${filters.maxPrice}`, clear: () => handleFilterChange({ maxPrice: '' }) });
  if (filters.inStock) chips.push({ key: 'inStock', label: 'In stock only', clear: () => handleFilterChange({ inStock: false }) });
  if (appliedSearch) chips.push({ key: 'search', label: `"${appliedSearch}"`, clear: () => { setSearchQuery(''); setAppliedSearch(''); } });

  return (
    <div className="customer-homepage">
      <Header
        cartCount={isCartLoading ? '...' : cartError ? 'Error' : cartCount}
        username={username}
        wishlistCount={wishlistIds.size}
        searchQuery={searchQuery}
        onSearchChange={setSearchQuery}
        onSearchSubmit={handleSearchSubmit}
      />

      <CategoryNavigation
        onCategoryClick={handleCategoryClick}
        activeCategory={isCatalogMode ? filters.category : ''}
        dynamicCategories={dynamicCategories}
      />

      {toastMessage && (
        <div className="toast-notification" role="status" aria-live="polite">
          <span>{toastMessage}</span>
        </div>
      )}

      <main className="main-content">
        {authError && !isLoadingProducts && (
          <div className="no-products-card" role="alert">
            <h2 className="no-products-title">Sign in required</h2>
            <p className="no-products-subtitle">{authError}</p>
            <button
              type="button"
              className="add-to-cart-btn no-products-btn"
              onClick={() => navigate('/')}
            >
              Go to Sign In
            </button>
          </div>
        )}

        {/* ==================== HOMEPAGE OVERVIEW MODE ==================== */}
        {!authError && !isCatalogMode && (
          <>
            {/* Promotional Hero Carousel */}
            <section
              className={`hero-banner hero-theme-${activeSlide.theme}`}
              onMouseEnter={() => setHeroPaused(true)}
              onMouseLeave={() => setHeroPaused(false)}
              aria-label="Featured promotions"
            >
              <button
                type="button"
                className="hero-nav-arrow left"
                onClick={() => setHeroIndex((idx) => (idx - 1 + HERO_SLIDES.length) % HERO_SLIDES.length)}
                aria-label="Previous slide"
              >
                <ChevronLeft size={24} />
              </button>

              <div className="hero-banner-inner">
                <div className="hero-copy">
                  <span className="hero-eyebrow">
                    <Sparkles size={14} />
                    {activeSlide.eyebrow}
                  </span>
                  <h1 className="hero-title">{activeSlide.title}</h1>
                  <p className="hero-subtitle">{activeSlide.subtitle}</p>
                  <div className="hero-actions">
                    <button
                      type="button"
                      className="hero-btn-primary"
                      onClick={() => handleCategoryClick(activeSlide.ctaPrimary.category)}
                    >
                      <span>{activeSlide.ctaPrimary.label}</span>
                      <ArrowRight size={16} />
                    </button>
                    <button
                      type="button"
                      className="hero-btn-secondary"
                      onClick={() => handleCategoryClick(activeSlide.ctaSecondary.category)}
                    >
                      {activeSlide.ctaSecondary.label}
                    </button>
                  </div>
                </div>

                <div className="hero-category-cards">
                  {activeSlide.highlights.map((item) => (
                    <button
                      key={item.label}
                      type="button"
                      className="hero-mini-card"
                      onClick={() => handleCategoryClick(item.label.split(' ')[0])}
                    >
                      <span className="hero-mini-label">{item.label}</span>
                      <span className="hero-mini-desc">{item.desc}</span>
                    </button>
                  ))}
                </div>
              </div>

              <button
                type="button"
                className="hero-nav-arrow right"
                onClick={() => setHeroIndex((idx) => (idx + 1) % HERO_SLIDES.length)}
                aria-label="Next slide"
              >
                <ChevronRight size={24} />
              </button>

              <div className="hero-dots" aria-label="Slide indicators">
                {HERO_SLIDES.map((slide, idx) => (
                  <button
                    key={slide.eyebrow}
                    type="button"
                    className={`hero-dot${idx === heroIndex ? ' active' : ''}`}
                    onClick={() => setHeroIndex(idx)}
                    aria-label={`Go to slide ${idx + 1}`}
                  />
                ))}
              </div>

              <div className="hero-trust-strip">
                <div className="trust-item">
                  <Truck size={16} />
                  <span>Convenient doorstep delivery</span>
                </div>
                <div className="trust-item">
                  <CreditCard size={16} />
                  <span>Secure Razorpay checkout</span>
                </div>
                <div className="trust-item">
                  <ShieldCheck size={16} />
                  <span>Protected account &amp; orders</span>
                </div>
              </div>
            </section>

            {/* Shop by Category Cards */}
            <section className="shop-by-category-section">
              <div className="carousel-header">
                <div>
                  <h2 className="carousel-title">Shop by Category</h2>
                  <p className="carousel-subtitle">Explore Nexora departments</p>
                </div>
                <button
                  type="button"
                  className="carousel-view-all"
                  onClick={() => handleCategoryClick('ALL')}
                >
                  <span>Browse All</span>
                  <ArrowRight size={15} />
                </button>
              </div>
              <div className="category-cards-grid">
                {SHOP_BY_CATEGORY_CARDS.map((card) => (
                  <button
                    key={card.key}
                    type="button"
                    className="shop-cat-card"
                    onClick={() => handleCategoryClick(card.key)}
                  >
                    <div className="shop-cat-image-wrap">
                      <img src={card.image} alt={card.title} loading="lazy" />
                    </div>
                    <div className="shop-cat-body">
                      <h3>{card.title}</h3>
                      <p>{card.subtitle}</p>
                    </div>
                  </button>
                ))}
              </div>
            </section>

            {/* Curated Horizontal Carousels */}
            {isLoadingProducts ? (
              <div className="product-grid">
                {Array.from({ length: 8 }).map((_, idx) => (
                  <div key={idx} className="product-card skeleton-card">
                    <div className="skeleton-image" />
                    <div className="skeleton-line long" />
                    <div className="skeleton-line medium" />
                    <div className="skeleton-line short" />
                    <div className="skeleton-button" />
                  </div>
                ))}
              </div>
            ) : (
              <>
                <ProductCarousel
                  title="Trending Products"
                  subtitle="Curated picks across categories"
                  products={trendingProducts}
                  onAddToCart={handleAddToCart}
                  addedProductId={addedProductId}
                  wishlistIds={wishlistIds}
                  onToggleWishlist={handleToggleWishlist}
                  onViewAll={() => handleCategoryClick('ALL')}
                />

                <ProductCarousel
                  title="Mobiles & Smartphones"
                  subtitle="Latest models & everyday smartphones"
                  products={mobilesProducts}
                  onAddToCart={handleAddToCart}
                  addedProductId={addedProductId}
                  wishlistIds={wishlistIds}
                  onToggleWishlist={handleToggleWishlist}
                  onViewAll={() => handleCategoryClick('Mobiles')}
                />

                <ProductCarousel
                  title="Fashion & Clothing"
                  subtitle="Formal shirts, trousers, chinos & accessories"
                  products={fashionProducts}
                  onAddToCart={handleAddToCart}
                  addedProductId={addedProductId}
                  wishlistIds={wishlistIds}
                  onToggleWishlist={handleToggleWishlist}
                  onViewAll={() => handleCategoryClick('Fashion')}
                />

                <ProductCarousel
                  title="Electronics & Mobile Accessories"
                  subtitle="Chargers, cables, audio & tech gear"
                  products={electronicsProducts}
                  onAddToCart={handleAddToCart}
                  addedProductId={addedProductId}
                  wishlistIds={wishlistIds}
                  onToggleWishlist={handleToggleWishlist}
                  onViewAll={() => handleCategoryClick('Electronics')}
                />

                <ProductCarousel
                  title="Grocery Essentials"
                  subtitle="Daily staples, snacks, oils & cleaning supplies"
                  products={groceryProducts}
                  onAddToCart={handleAddToCart}
                  addedProductId={addedProductId}
                  wishlistIds={wishlistIds}
                  onToggleWishlist={handleToggleWishlist}
                  onViewAll={() => handleCategoryClick('Grocery')}
                />

                <ProductCarousel
                  title="Home & Kitchen"
                  subtitle="Appliances, furniture & home decor"
                  products={homeProducts}
                  onAddToCart={handleAddToCart}
                  addedProductId={addedProductId}
                  wishlistIds={wishlistIds}
                  onToggleWishlist={handleToggleWishlist}
                  onViewAll={() => handleCategoryClick('Home')}
                />

                <ProductCarousel
                  title="Featured Products"
                  subtitle="Explore more from the Nexora catalogue"
                  products={featuredProducts}
                  onAddToCart={handleAddToCart}
                  addedProductId={addedProductId}
                  wishlistIds={wishlistIds}
                  onToggleWishlist={handleToggleWishlist}
                  onViewAll={() => handleCategoryClick('ALL')}
                />
              </>
            )}
          </>
        )}

        {/* ==================== CATALOG / FILTER / SEARCH MODE ==================== */}
        {!authError && isCatalogMode && (
          <div className="catalog-layout">
            {/* Desktop Sticky Filter Sidebar */}
            <div className="desktop-filter-column">
              <FilterSidebar
                filters={filters}
                onChange={handleFilterChange}
                onClear={handleClearFilters}
                categories={dynamicCategories}
                subcategories={availableSubcategories}
                brands={availableBrands}
                priceBounds={priceBounds}
                totalMatching={filteredProducts.length}
              />
            </div>

            {/* Results Column */}
            <section className="catalog-results-column">
              <div className="catalog-header">
                <div className="catalog-title-group">
                  <button
                    type="button"
                    className="catalog-home-back"
                    onClick={handleClearFilters}
                  >
                    Home
                  </button>
                  <span className="catalog-sep">/</span>
                  <h1 className="catalog-title">{catalogHeading}</h1>
                  {!isLoadingProducts && (
                    <span className="catalog-count">
                      {filteredProducts.length}{' '}
                      {filteredProducts.length === 1 ? 'product' : 'products'}
                    </span>
                  )}
                </div>

                <div className="catalog-controls-right">
                  <button
                    type="button"
                    className="mobile-filter-trigger"
                    onClick={() => setMobileFilterOpen(true)}
                  >
                    <SlidersHorizontal size={15} />
                    <span>Filters</span>
                  </button>

                  <label className="sort-control">
                    <span>Sort by:</span>
                    <select
                      value={filters.sort}
                      onChange={(e) => handleFilterChange({ sort: e.target.value })}
                      aria-label="Sort products"
                    >
                      <option value="default">Featured</option>
                      <option value="price_asc">Price: Low to High</option>
                      <option value="price_desc">Price: High to Low</option>
                      <option value="newest">Newest Arrivals</option>
                    </select>
                  </label>
                </div>
              </div>

              {chips.length > 0 && (
                <div className="active-filter-chips">
                  {chips.map((chip) => (
                    <button
                      key={chip.key}
                      type="button"
                      className="filter-chip"
                      onClick={chip.clear}
                    >
                      <span>{chip.label}</span>
                      <X size={13} />
                    </button>
                  ))}
                  <button
                    type="button"
                    className="filter-chip-clear-all"
                    onClick={handleClearFilters}
                  >
                    Clear all
                  </button>
                </div>
              )}

              {isLoadingProducts ? (
                <div className="product-grid">
                  {Array.from({ length: 8 }).map((_, idx) => (
                    <div key={idx} className="product-card skeleton-card">
                      <div className="skeleton-image" />
                      <div className="skeleton-line long" />
                      <div className="skeleton-line medium" />
                      <div className="skeleton-line short" />
                      <div className="skeleton-button" />
                    </div>
                  ))}
                </div>
              ) : (
                <>
                  <ProductList
                    products={paginatedProducts}
                    onAddToCart={handleAddToCart}
                    addedProductId={addedProductId}
                    wishlistIds={wishlistIds}
                    onToggleWishlist={handleToggleWishlist}
                    searchQuery={appliedSearch}
                    onClearSearch={handleClearFilters}
                  />

                  {hasMore && (
                    <div className="load-more-wrap">
                      <p className="load-more-status">
                        Showing {paginatedProducts.length} of {filteredProducts.length} products
                      </p>
                      <button
                        type="button"
                        className="load-more-btn"
                        onClick={() => setVisibleCount((c) => c + PAGE_SIZE)}
                      >
                        Load More Products
                      </button>
                    </div>
                  )}
                </>
              )}
            </section>
          </div>
        )}
      </main>

      {/* Mobile Filter Drawer */}
      {mobileFilterOpen && (
        <div
          className="category-drawer-backdrop"
          onClick={() => setMobileFilterOpen(false)}
        >
          <div
            className="filter-drawer-sheet"
            onClick={(e) => e.stopPropagation()}
          >
            <FilterSidebar
              filters={filters}
              onChange={handleFilterChange}
              onClear={handleClearFilters}
              categories={dynamicCategories}
              subcategories={availableSubcategories}
              brands={availableBrands}
              priceBounds={priceBounds}
              totalMatching={filteredProducts.length}
              isDrawer={true}
              onCloseDrawer={() => setMobileFilterOpen(false)}
            />
          </div>
        </div>
      )}

      {/* Mobile Floating Filter Button (positioned above fixed BottomNav) */}
      {isCatalogMode && (
        <button
          type="button"
          className="mobile-filter-fab"
          onClick={() => setMobileFilterOpen(true)}
          aria-label="Open filters"
        >
          <SlidersHorizontal size={17} />
          <span>Filter</span>
        </button>
      )}

      <FloatingControls />
      <Footer />
      <BottomNav
        cartCount={isCartLoading ? '...' : cartError ? 'Error' : cartCount}
        username={username}
        wishlistCount={wishlistIds.size}
        dynamicCategories={dynamicCategories}
        onSelectCategory={handleCategoryClick}
      />
    </div>
  );
}
