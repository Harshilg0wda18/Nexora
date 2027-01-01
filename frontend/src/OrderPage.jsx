import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Package, ArrowLeft, ShoppingBag } from 'lucide-react';
import { CategoryNavigation } from './CategoryNavigation';
import { FloatingControls } from './components/FloatingControls';
import { BottomNav } from './components/BottomNav';
import { Header } from './Header';
import { Footer } from './Footer';
import './assets/styles.css';

export default function OrdersPage() {
  const navigate = useNavigate();
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [cartCount, setCartCount] = useState(0);
  const [username, setUsername] = useState('');
  const [cartError, setCartError] = useState(false);
  const [isCartLoading, setIsCartLoading] = useState(true);

  useEffect(() => {
    fetchOrders();
  }, []);

  useEffect(() => {
    if (username) {
      fetchCartCount();
    }
  }, [username]);

  const fetchOrders = async () => {
    try {
      const response = await fetch('http://localhost:9090/api/orders', {
        credentials: 'include',
      });
      if (!response.ok) throw new Error('Failed to fetch orders');
      const data = await response.json();
      setOrders(data.products || []);
      setUsername(data.username || 'Guest');
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const fetchCartCount = async () => {
    setIsCartLoading(true);
    try {
      const response = await fetch(
        `http://localhost:9090/api/cart/items/count?username=${encodeURIComponent(username)}`,
        { credentials: 'include' }
      );
      const count = await response.json();
      setCartCount(count);
      setCartError(false);
    } catch (error) {
      console.error('Error fetching cart count:', error);
      setCartError(true);
    } finally {
      setIsCartLoading(false);
    }
  };

  return (
    <div className="customer-homepage">
      <Header
        cartCount={isCartLoading ? '...' : cartError ? 'Error' : cartCount}
        username={username}
      />
      <CategoryNavigation
        activeCategory=""
        onCategoryClick={(cat, sub, search) => {
          const params = new URLSearchParams();
          if (cat && cat !== 'ALL') params.set('category', cat);
          if (sub) params.set('subcategory', sub);
          if (search) params.set('search', search);
          navigate(`/customerhome${params.toString() ? `?${params.toString()}` : ''}`);
        }}
      />

      <main className="orders-main">
        <div className="orders-page-header">
          <button
            type="button"
            className="back-button"
            onClick={() => navigate('/customerhome')}
          >
            <ArrowLeft size={16} />
            <span>Back to Shopping</span>
          </button>
          <div className="orders-title-row">
            <h1 className="orders-title">Your Orders</h1>
            {!loading && !error && (
              <span className="catalog-count">
                {orders.length} {orders.length === 1 ? 'order' : 'orders'}
              </span>
            )}
          </div>
        </div>

        {loading && (
          <div className="orders-state-card">
            <p>Loading your orders...</p>
          </div>
        )}

        {error && (
          <div className="orders-state-card orders-error-card">
            <p className="error-message">{error}</p>
            <button
              type="button"
              className="cart-continue-cta"
              onClick={() => navigate('/')}
            >
              Sign In
            </button>
          </div>
        )}

        {!loading && !error && orders.length === 0 && (
          <div className="orders-state-card">
            <div className="cart-empty-icon-wrap">
              <ShoppingBag size={38} />
            </div>
            <h2>No orders found</h2>
            <p>Looks like you haven&apos;t placed an order yet. Start exploring our catalogue!</p>
            <button
              type="button"
              className="cart-continue-cta"
              onClick={() => navigate('/customerhome')}
            >
              Start Shopping
            </button>
          </div>
        )}

        {!loading && !error && orders.length > 0 && (
          <div className="orders-list">
            {orders.map((order, index) => (
              <article key={index} className="order-card">
                <div className="order-card-header">
                  <div className="order-meta-group">
                    <span className="order-meta-label">Order ID</span>
                    <span className="order-meta-value">#{order.order_id}</span>
                  </div>
                  <div className="order-meta-group">
                    <span className="order-meta-label">Quantity</span>
                    <span className="order-meta-value">{order.quantity}</span>
                  </div>
                  <div className="order-meta-group">
                    <span className="order-meta-label">Total</span>
                    <span className="order-meta-value order-total-value">
                      ₹{order.total_price.toFixed(2)}
                    </span>
                  </div>
                  <span className="order-status-pill">
                    <Package size={14} />
                    <span>Ordered</span>
                  </span>
                </div>

                <div className="order-card-body">
                  <div className="order-image-wrap">
                    <img
                      src={order.image_url || 'https://via.placeholder.com/160?text=No+Image'}
                      alt={order.name}
                      className="order-product-image"
                      onError={(e) => {
                        e.currentTarget.onerror = null;
                        e.currentTarget.src = 'https://via.placeholder.com/160?text=No+Image';
                      }}
                    />
                  </div>
                  <div className="order-details">
                    <h3 className="order-product-name">{order.name}</h3>
                    <p className="order-product-desc">{order.description}</p>
                    <div className="order-pricing-row">
                      <span>
                        Price per unit: <strong>₹{order.price_per_unit.toFixed(2)}</strong>
                      </span>
                      <span>
                        Qty: <strong>{order.quantity}</strong>
                      </span>
                      <span className="order-line-total">
                        Total: <strong>₹{order.total_price.toFixed(2)}</strong>
                      </span>
                    </div>
                  </div>
                </div>
              </article>
            ))}
          </div>
        )}
      </main>

      <FloatingControls />
      <Footer />
      <BottomNav
        cartCount={isCartLoading ? '...' : cartError ? 'Error' : cartCount}
        username={username}
      />
    </div>
  );
}
