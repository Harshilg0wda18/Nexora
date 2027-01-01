import React, { useState, useEffect, useRef } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import {
  Home,
  Menu,
  User,
  ShoppingCart,
  MoreHorizontal,
  Package,
  Heart,
  LogOut,
  Grid,
  Shield,
  ArrowUp,
  ChevronRight,
  Headphones,
  ShoppingBasket,
  X,
} from 'lucide-react';
import { ALL_DEFAULT_CATEGORIES, getCategoryIcon } from '../utils/categoryConfig';
import '../assets/styles.css';

export function BottomNav({
  cartCount = 0,
  username = '',
  wishlistCount = 0,
  dynamicCategories = [],
  onOpenCategories,
  onSelectCategory,
}) {
  const navigate = useNavigate();
  const location = useLocation();
  const [openSheet, setOpenSheet] = useState(null); // 'account' | 'more' | null
  const [fetchedCategories, setFetchedCategories] = useState([]);
  const sheetRef = useRef(null);

  // Dynamically load backend categories when More drawer opens if parent didn't pass them
  useEffect(() => {
    if (openSheet === 'more' && dynamicCategories.length === 0 && fetchedCategories.length === 0) {
      fetch('http://localhost:9090/api/categories', { credentials: 'include' })
        .then((r) => (r.ok ? r.json() : null))
        .then((d) => d?.categories && setFetchedCategories(d.categories))
        .catch(() => {});
    }
  }, [openSheet, dynamicCategories.length, fetchedCategories.length]);

  useEffect(() => {
    const handleEsc = (e) => {
      if (e.key === 'Escape') setOpenSheet(null);
    };
    const handleClickOutside = (e) => {
      if (sheetRef.current && !sheetRef.current.contains(e.target)) {
        setOpenSheet(null);
      }
    };
    document.addEventListener('keydown', handleEsc);
    document.addEventListener('mousedown', handleClickOutside);
    return () => {
      document.removeEventListener('keydown', handleEsc);
      document.removeEventListener('mousedown', handleClickOutside);
    };
  }, []);

  // Merge dynamic DB categories with defaults so every department is always listed
  const sourceCats = dynamicCategories.length > 0 ? dynamicCategories : fetchedCategories;
  const catMap = new Map();
  sourceCats.forEach((c) => {
    const name = c.name || c.categoryName;
    if (name) {
      catMap.set(name.toLowerCase(), { name, productCount: c.productCount });
    }
  });
  ALL_DEFAULT_CATEGORIES.forEach((name) => {
    if (!catMap.has(name.toLowerCase())) {
      catMap.set(name.toLowerCase(), { name, productCount: undefined });
    }
  });
  const drawerCategories = Array.from(catMap.values());

  const displayCount =
    cartCount === '...' || cartCount === 'Error' ? cartCount : Number(cartCount) || 0;

  const isHomeActive = location.pathname === '/customerhome' && !openSheet;
  const isCartActive = location.pathname === '/UserCartPage' && !openSheet;
  const isAccountActive =
    openSheet === 'account' ||
    location.pathname === '/orders' ||
    location.pathname === '/wishlist';
  const isMoreActive = openSheet === 'more';

  const handleHome = () => {
    setOpenSheet(null);
    navigate('/customerhome');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleCategories = () => {
    setOpenSheet(null);
    if (onOpenCategories) {
      onOpenCategories();
    } else {
      window.dispatchEvent(new CustomEvent('nexora:open-categories'));
    }
  };

  const goCategory = (catName, search = '') => {
    setOpenSheet(null);
    if (onSelectCategory) {
      onSelectCategory(catName, '', search);
    } else {
      const params = new URLSearchParams();
      if (catName && catName !== 'ALL') params.set('category', catName);
      if (search) params.set('search', search);
      navigate(`/customerhome${params.toString() ? `?${params.toString()}` : ''}`);
    }
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleLogout = async () => {
    setOpenSheet(null);
    try {
      const response = await fetch('http://localhost:9090/api/auth/logout', {
        method: 'POST',
        credentials: 'include',
      });
      if (response.ok) {
        navigate('/');
      }
    } catch (error) {
      console.error('Logout error:', error);
    }
  };

  return (
    <div ref={sheetRef}>
      {/* Account Sheet */}
      {openSheet === 'account' && (
        <div className="bottom-nav-sheet" role="menu" aria-label="Account menu">
          <div className="bottom-nav-sheet-header">
            <span>Hello, {username || 'Guest'}</span>
            <button
              type="button"
              className="bottom-nav-sheet-close"
              onClick={() => setOpenSheet(null)}
              aria-label="Close account menu"
            >
              <X size={16} />
            </button>
          </div>
          <div className="bottom-nav-sheet-list">
            <button type="button" onClick={handleHome} role="menuitem">
              <User size={16} />
              <span>Account &amp; Storefront</span>
            </button>
            <button
              type="button"
              onClick={() => {
                setOpenSheet(null);
                navigate('/orders');
              }}
              role="menuitem"
            >
              <Package size={16} />
              <span>Your Orders</span>
            </button>
            <button
              type="button"
              onClick={() => {
                setOpenSheet(null);
                navigate('/wishlist');
              }}
              role="menuitem"
            >
              <Heart size={16} />
              <span>Wishlist</span>
              {wishlistCount > 0 && <span className="dropdown-pill">{wishlistCount}</span>}
            </button>
            <button type="button" className="sheet-danger" onClick={handleLogout} role="menuitem">
              <LogOut size={16} />
              <span>Logout</span>
            </button>
          </div>
        </div>
      )}

      {/* Modern Expandable "More" Drawer with All Categories */}
      {openSheet === 'more' && (
        <div
          className="bottom-more-backdrop"
          onClick={() => setOpenSheet(null)}
          role="presentation"
        >
          <aside
            className="bottom-more-drawer"
            onClick={(e) => e.stopPropagation()}
            aria-label="More categories and options"
          >
            <div className="bottom-nav-sheet-header">
              <div>
                <strong>More on Nexora</strong>
                <span className="more-drawer-subtitle">Explore all departments &amp; shortcuts</span>
              </div>
              <button
                type="button"
                className="bottom-nav-sheet-close"
                onClick={() => setOpenSheet(null)}
                aria-label="Close more menu"
              >
                <X size={18} />
              </button>
            </div>

            <div className="bottom-more-drawer-body">
              <div className="more-quick-grid">
                <button type="button" onClick={() => goCategory('ALL')}>
                  <Grid size={17} />
                  <span>All Products</span>
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setOpenSheet(null);
                    navigate('/orders');
                  }}
                >
                  <Package size={17} />
                  <span>Orders</span>
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setOpenSheet(null);
                    navigate('/wishlist');
                  }}
                >
                  <Heart size={17} />
                  <span>Wishlist</span>
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setOpenSheet(null);
                    navigate('/admin');
                  }}
                >
                  <Shield size={17} />
                  <span>Admin</span>
                </button>
              </div>

              <div className="drawer-section-label">Shop by Department</div>

              <button
                type="button"
                className="drawer-cat-link"
                onClick={() => goCategory('Mobile Accessories', 'headphones')}
              >
                <span className="drawer-cat-left">
                  <Headphones size={16} />
                  <span>Headphones and Earphones</span>
                </span>
                <ChevronRight size={15} />
              </button>

              <button
                type="button"
                className="drawer-cat-link"
                onClick={() => goCategory('Grocery')}
              >
                <span className="drawer-cat-left">
                  <ShoppingBasket size={16} />
                  <span>Grocery and Daily Essentials</span>
                </span>
                <ChevronRight size={15} />
              </button>

              <div className="more-drawer-divider" />

              {drawerCategories.map((cat) => {
                const Icon = getCategoryIcon(cat.name);
                return (
                  <button
                    key={cat.name}
                    type="button"
                    className="drawer-cat-link"
                    onClick={() => goCategory(cat.name)}
                  >
                    <span className="drawer-cat-left">
                      <Icon size={16} />
                      <span>{cat.name}</span>
                    </span>
                    <span className="drawer-cat-right">
                      {typeof cat.productCount === 'number' && cat.productCount > 0 && (
                        <span className="drawer-cat-count">{cat.productCount}</span>
                      )}
                      <ChevronRight size={15} />
                    </span>
                  </button>
                );
              })}

              <button
                type="button"
                className="more-back-top-row"
                onClick={() => {
                  setOpenSheet(null);
                  window.scrollTo({ top: 0, behavior: 'smooth' });
                }}
              >
                <ArrowUp size={15} />
                <span>Back to Top</span>
              </button>
            </div>
          </aside>
        </div>
      )}

      {/* Fixed Bottom Navigation Bar (Desktop & Mobile) */}
      <nav className="bottom-nav" aria-label="Primary bottom navigation">
        <div className="bottom-nav-inner">
          <button
            type="button"
            className={`bottom-nav-item${isHomeActive ? ' active' : ''}`}
            onClick={handleHome}
            aria-current={isHomeActive ? 'page' : undefined}
          >
            <Home size={20} strokeWidth={isHomeActive ? 2.4 : 2} />
            <span>Home</span>
          </button>

          <button type="button" className="bottom-nav-item" onClick={handleCategories}>
            <Menu size={20} strokeWidth={2} />
            <span>Categories</span>
          </button>

          <button
            type="button"
            className={`bottom-nav-item${isAccountActive ? ' active' : ''}`}
            onClick={() => setOpenSheet((prev) => (prev === 'account' ? null : 'account'))}
            aria-expanded={openSheet === 'account'}
          >
            <User size={20} strokeWidth={isAccountActive ? 2.4 : 2} />
            <span>Account</span>
          </button>

          <button
            type="button"
            className={`bottom-nav-item${isCartActive ? ' active' : ''}`}
            onClick={() => {
              setOpenSheet(null);
              navigate('/UserCartPage');
            }}
            aria-current={isCartActive ? 'page' : undefined}
          >
            <span className="bottom-nav-cart-icon">
              <ShoppingCart size={20} strokeWidth={isCartActive ? 2.4 : 2} />
              <span className="bottom-nav-badge">{displayCount}</span>
            </span>
            <span>Cart</span>
          </button>

          <button
            type="button"
            className={`bottom-nav-item${isMoreActive ? ' active' : ''}`}
            onClick={() => setOpenSheet((prev) => (prev === 'more' ? null : 'more'))}
            aria-expanded={openSheet === 'more'}
          >
            <MoreHorizontal size={20} strokeWidth={isMoreActive ? 2.4 : 2} />
            <span>More</span>
          </button>
        </div>
      </nav>
    </div>
  );
}
