import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { Heart, ArrowLeft, ShoppingCart, Trash2 } from 'lucide-react';
import { Header } from './Header';
import { CategoryNavigation } from './CategoryNavigation';
import { Footer } from './Footer';
import { FloatingControls } from './components/FloatingControls';
import { BottomNav } from './components/BottomNav';
import { FALLBACK_IMG } from './ProductList';
import { formatINR } from './utils/categoryConfig';
import './assets/styles.css';

export default function WishlistPage() {
  const navigate = useNavigate();
  const [items, setItems] = useState([]);
  const [username, setUsername] = useState('');
  const [cartCount, setCartCount] = useState(0);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [toast, setToast] = useState('');

  const showToast = (msg) => {
    setToast(msg);
    setTimeout(() => setToast(''), 2200);
  };

  const fetchCartCount = useCallback(async (user) => {
    if (!user) return;
    try {
      const res = await fetch(
        `http://localhost:9090/api/cart/items/count?username=${encodeURIComponent(user)}`,
        { credentials: 'include' }
      );
      if (res.ok) setCartCount(await res.json());
    } catch (err) {
      console.error(err);
    }
  }, []);

  useEffect(() => {
    const loadWishlist = async () => {
      setLoading(true);
      try {
        const res = await fetch('http://localhost:9090/api/wishlist', {
          credentials: 'include',
        });
        if (!res.ok) {
          throw new Error('Please sign in to view your wishlist.');
        }
        const data = await res.json();
        setItems(data.products || []);
        setUsername(data.username || 'Guest');
        fetchCartCount(data.username);

        fetch('http://localhost:9090/api/categories', { credentials: 'include' })
          .then((r) => (r.ok ? r.json() : null))
          .then((d) => d?.categories && setCategories(d.categories))
          .catch(() => {});
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };
    loadWishlist();
  }, [fetchCartCount]);

  const handleRemove = async (productId) => {
    try {
      const res = await fetch(`http://localhost:9090/api/wishlist/${productId}`, {
        method: 'DELETE',
        credentials: 'include',
      });
      if (res.ok) {
        const data = await res.json();
        setItems(data.products || []);
        showToast('Removed from wishlist');
      }
    } catch (err) {
      console.error(err);
    }
  };

  const handleMoveToCart = async (productId) => {
    try {
      const res = await fetch('http://localhost:9090/api/cart/add', {
        method: 'POST',
        credentials: 'include',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, productId, quantity: 1 }),
      });
      if (res.ok) {
        await fetchCartCount(username);
        await handleRemove(productId);
        showToast('Moved to your cart');
      }
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="customer-homepage">
      <Header cartCount={cartCount} username={username} wishlistCount={items.length} />
      <CategoryNavigation
        activeCategory=""
        dynamicCategories={categories}
        onCategoryClick={(cat, sub, search) => {
          const params = new URLSearchParams();
          if (cat && cat !== 'ALL') params.set('category', cat);
          if (sub) params.set('subcategory', sub);
          if (search) params.set('search', search);
          navigate(`/customerhome${params.toString() ? `?${params.toString()}` : ''}`);
        }}
      />

      {toast && <div className="toast-notification">{toast}</div>}

      <main className="orders-main">
        <div className="orders-page-header">
          <button type="button" className="back-button" onClick={() => navigate('/customerhome')}>
            <ArrowLeft size={16} />
            <span>Back to Shopping</span>
          </button>
          <div className="orders-title-row">
            <h1 className="orders-title">Your Wishlist</h1>
            {!loading && !error && (
              <span className="catalog-count">
                {items.length} {items.length === 1 ? 'item' : 'items'}
              </span>
            )}
          </div>
        </div>

        {loading && (
          <div className="orders-state-card">
            <p>Loading your wishlist...</p>
          </div>
        )}

        {error && (
          <div className="orders-state-card">
            <p className="error-message">{error}</p>
            <button type="button" className="cart-continue-cta" onClick={() => navigate('/')}>
              Sign In
            </button>
          </div>
        )}

        {!loading && !error && items.length === 0 && (
          <div className="orders-state-card">
            <div className="cart-empty-icon-wrap">
              <Heart size={38} />
            </div>
            <h2>Your wishlist is empty</h2>
            <p>Tap the heart icon on any product to save it here for later.</p>
            <button
              type="button"
              className="cart-continue-cta"
              onClick={() => navigate('/customerhome')}
            >
              Explore Products
            </button>
          </div>
        )}

        {!loading && !error && items.length > 0 && (
          <div className="product-grid">
            {items.map((product) => (
              <article key={product.product_id} className="product-card">
                <div className="product-image-container">
                  <button
                    type="button"
                    className="product-image-link"
                    onClick={() => navigate(`/product/${product.product_id}`)}
                  >
                    <img
                      src={product.images?.[0] || FALLBACK_IMG}
                      alt={product.name}
                      className="product-image"
                      loading="lazy"
                      onError={(e) => {
                        e.currentTarget.onerror = null;
                        e.currentTarget.src = FALLBACK_IMG;
                      }}
                    />
                  </button>
                </div>
                <div className="product-info">
                  {product.brand && <span className="product-brand">{product.brand}</span>}
                  <button
                    type="button"
                    className="product-name-link"
                    onClick={() => navigate(`/product/${product.product_id}`)}
                  >
                    <h3 className="product-name">{product.name}</h3>
                  </button>
                  <p className="product-description">{product.description}</p>
                  <div className="product-card-footer">
                    <p className="product-price">₹{formatINR(product.price)}</p>
                    <button
                      type="button"
                      className="add-to-cart-btn"
                      onClick={() => handleMoveToCart(product.product_id)}
                    >
                      <ShoppingCart size={15} />
                      <span>Move to Cart</span>
                    </button>
                    <button
                      type="button"
                      className="wishlist-remove-inline-btn"
                      onClick={() => handleRemove(product.product_id)}
                    >
                      <Trash2 size={14} />
                      <span>Remove</span>
                    </button>
                  </div>
                </div>
              </article>
            ))}
          </div>
        )}
      </main>

      <FloatingControls />
      <Footer />
      <BottomNav cartCount={cartCount} username={username} wishlistCount={items.length} />
    </div>
  );
}
