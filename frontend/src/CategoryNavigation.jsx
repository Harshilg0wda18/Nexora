import React, { useState, useRef, useEffect, useCallback } from 'react';
import { Menu, X, ChevronDown, ChevronRight, Headphones, ShoppingBasket } from 'lucide-react';
import {
  POPULAR_NAV_CATEGORIES,
  ALL_DEFAULT_CATEGORIES,
  CATEGORY_SUBCATEGORIES_FALLBACK,
  getCategoryIcon,
} from './utils/categoryConfig';
import './assets/styles.css';

// Curated requested shortcuts merged cleanly with dynamic DB categories
const EXTRA_SHORTCUTS = [
  { label: 'Headphones and Earphones', category: 'Mobile Accessories', search: 'headphones', icon: Headphones },
  { label: 'Grocery and Daily Essentials', category: 'Grocery', search: '', icon: ShoppingBasket },
];

export function CategoryNavigation({
  onCategoryClick,
  activeCategory,
  dynamicCategories = [],
}) {
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [moreOpen, setMoreOpen] = useState(false);
  const [morePos, setMorePos] = useState({ top: 108, left: 0 });
  const moreBtnRef = useRef(null);
  const moreMenuRef = useRef(null);

  const updateMorePos = useCallback(() => {
    if (!moreBtnRef.current) return;
    const rect = moreBtnRef.current.getBoundingClientRect();
    const menuWidth = 280;
    const maxLeft = Math.max(12, window.innerWidth - menuWidth - 12);
    setMorePos({
      top: Math.round(rect.bottom + 6),
      left: Math.round(Math.min(Math.max(12, rect.left), maxLeft)),
    });
  }, []);

  useEffect(() => {
    const handleOutside = (e) => {
      if (
        moreMenuRef.current &&
        !moreMenuRef.current.contains(e.target) &&
        moreBtnRef.current &&
        !moreBtnRef.current.contains(e.target)
      ) {
        setMoreOpen(false);
      }
    };
    const handleEsc = (e) => {
      if (e.key === 'Escape') {
        setDrawerOpen(false);
        setMoreOpen(false);
      }
    };
    const handleReposition = () => {
      if (moreOpen) updateMorePos();
    };
    const handleOpenDrawerEvent = () => {
      setMoreOpen(false);
      setDrawerOpen(true);
    };

    document.addEventListener('mousedown', handleOutside);
    document.addEventListener('keydown', handleEsc);
    window.addEventListener('resize', handleReposition);
    window.addEventListener('scroll', handleReposition, { passive: true });
    window.addEventListener('nexora:open-categories', handleOpenDrawerEvent);
    return () => {
      document.removeEventListener('mousedown', handleOutside);
      document.removeEventListener('keydown', handleEsc);
      window.removeEventListener('resize', handleReposition);
      window.removeEventListener('scroll', handleReposition);
      window.removeEventListener('nexora:open-categories', handleOpenDrawerEvent);
    };
  }, [moreOpen, updateMorePos]);

  useEffect(() => {
    document.body.style.overflow = drawerOpen ? 'hidden' : '';
    return () => {
      document.body.style.overflow = '';
    };
  }, [drawerOpen]);

  // Merge dynamic DB categories with fallback list so every DB category is always clickable
  const mergedMap = new Map();
  dynamicCategories.forEach((cat) => {
    const name = cat.name || cat.categoryName;
    if (name) {
      mergedMap.set(name.toLowerCase(), {
        name,
        productCount: cat.productCount,
        subcategories:
          cat.subcategories && cat.subcategories.length > 0
            ? cat.subcategories
            : CATEGORY_SUBCATEGORIES_FALLBACK[name] || [],
      });
    }
  });
  ALL_DEFAULT_CATEGORIES.forEach((name) => {
    if (!mergedMap.has(name.toLowerCase())) {
      mergedMap.set(name.toLowerCase(), {
        name,
        productCount: undefined,
        subcategories: CATEGORY_SUBCATEGORIES_FALLBACK[name] || [],
      });
    }
  });
  const allCategories = Array.from(mergedMap.values());

  const popularKeys = new Set(POPULAR_NAV_CATEGORIES.map((p) => p.key.toLowerCase()));
  const moreCategories = allCategories.filter((c) => !popularKeys.has(c.name.toLowerCase()));

  const toggleMore = () => {
    if (!moreOpen) {
      updateMorePos();
      setMoreOpen(true);
    } else {
      setMoreOpen(false);
    }
  };

  const selectCategory = (catName, subcategory = '', search = '') => {
    setDrawerOpen(false);
    setMoreOpen(false);
    onCategoryClick(catName, subcategory, search);
  };

  return (
    <>
      <nav className="category-navigation" aria-label="Product categories">
        <div className="category-nav-inner">
          <button
            type="button"
            className="all-categories-trigger"
            onClick={() => {
              setMoreOpen(false);
              setDrawerOpen(true);
            }}
            aria-expanded={drawerOpen}
          >
            <Menu size={18} />
            <span>All Categories</span>
          </button>

          <ul className="category-list">
            {POPULAR_NAV_CATEGORIES.map((cat) => {
              const Icon = cat.icon;
              const isActive =
                activeCategory && activeCategory.toLowerCase() === cat.key.toLowerCase();
              return (
                <li key={cat.key}>
                  <button
                    type="button"
                    className={`category-item${isActive ? ' active' : ''}`}
                    onClick={() => selectCategory(cat.key)}
                  >
                    <Icon size={15} />
                    <span>{cat.label}</span>
                  </button>
                </li>
              );
            })}

            <li>
              <button
                ref={moreBtnRef}
                type="button"
                className={`category-item more-trigger${moreOpen ? ' active' : ''}`}
                onClick={toggleMore}
                aria-expanded={moreOpen}
                aria-haspopup="menu"
              >
                <span>More</span>
                <ChevronDown size={14} className={`more-chevron${moreOpen ? ' open' : ''}`} />
              </button>
            </li>
          </ul>
        </div>
      </nav>

      {/* Fixed-positioned More Dropdown (never clipped by overflow-x: auto!) */}
      {moreOpen && (
        <div
          ref={moreMenuRef}
          className="more-dropdown-menu more-dropdown-fixed"
          style={{ top: `${morePos.top}px`, left: `${morePos.left}px` }}
          role="menu"
          aria-label="More categories"
        >
          <div className="more-dropdown-heading">More Departments</div>

          {EXTRA_SHORTCUTS.map((sc) => {
            const Icon = sc.icon;
            return (
              <button
                key={sc.label}
                type="button"
                className="more-dropdown-item"
                onClick={() => selectCategory(sc.category, '', sc.search)}
                role="menuitem"
              >
                <Icon size={15} />
                <span>{sc.label}</span>
              </button>
            );
          })}

          <div className="more-dropdown-divider" />

          {moreCategories.map((cat) => {
            const Icon = getCategoryIcon(cat.name);
            return (
              <button
                key={cat.name}
                type="button"
                className="more-dropdown-item"
                onClick={() => selectCategory(cat.name)}
                role="menuitem"
              >
                <Icon size={15} />
                <span>{cat.name}</span>
                {typeof cat.productCount === 'number' && cat.productCount > 0 && (
                  <span className="more-count">{cat.productCount}</span>
                )}
              </button>
            );
          })}
        </div>
      )}

      {/* Slide-out All Categories Sidebar Drawer */}
      {drawerOpen && (
        <div className="category-drawer-backdrop" onClick={() => setDrawerOpen(false)}>
          <aside
            className="category-drawer"
            onClick={(e) => e.stopPropagation()}
            aria-label="All categories menu"
          >
            <div className="category-drawer-header">
              <div>
                <h2>Shop by Category</h2>
                <p>Nexora full department directory</p>
              </div>
              <button
                type="button"
                className="drawer-close-btn"
                onClick={() => setDrawerOpen(false)}
                aria-label="Close categories menu"
              >
                <X size={22} />
              </button>
            </div>

            <div className="category-drawer-body">
              <button
                type="button"
                className="drawer-cat-link drawer-all-btn"
                onClick={() => selectCategory('ALL')}
              >
                <span>Browse All Products</span>
                <ChevronRight size={16} />
              </button>

              <div className="drawer-section-label">Popular Departments</div>
              <div className="drawer-popular-grid">
                {POPULAR_NAV_CATEGORIES.map((cat) => {
                  const Icon = cat.icon;
                  return (
                    <button
                      key={cat.key}
                      type="button"
                      className="drawer-popular-chip"
                      onClick={() => selectCategory(cat.key)}
                    >
                      <Icon size={16} />
                      <span>{cat.label}</span>
                    </button>
                  );
                })}
              </div>

              <div className="drawer-section-label">All Categories &amp; Subcategories</div>
              <ul className="drawer-category-list">
                {allCategories.map((cat) => {
                  const Icon = getCategoryIcon(cat.name);
                  return (
                    <li key={cat.name} className="drawer-category-block">
                      <button
                        type="button"
                        className="drawer-cat-link"
                        onClick={() => selectCategory(cat.name)}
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

                      {cat.subcategories && cat.subcategories.length > 0 && (
                        <div className="drawer-subcat-list">
                          {cat.subcategories.slice(0, 6).map((sub) => (
                            <button
                              key={sub}
                              type="button"
                              className="drawer-subcat-chip"
                              onClick={() => selectCategory(cat.name, sub)}
                            >
                              {sub}
                            </button>
                          ))}
                        </div>
                      )}
                    </li>
                  );
                })}
              </ul>
            </div>
          </aside>
        </div>
      )}
    </>
  );
}
