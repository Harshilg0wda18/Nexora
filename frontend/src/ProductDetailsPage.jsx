import React, { useEffect, useState, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  ChevronRight,
  ShoppingCart,
  Heart,
  Minus,
  Plus,
  Check,
  ShieldCheck,
  Truck,
  ArrowLeft,
} from 'lucide-react';
import { Header } from './Header';
import { CategoryNavigation } from './CategoryNavigation';
import { Footer } from './Footer';
import { FloatingControls } from './components/FloatingControls';
import { BottomNav } from './components/BottomNav';
import { ProductCarousel } from './components/ProductCarousel';
import { FALLBACK_IMG } from './ProductList';
import { formatINR } from './utils/categoryConfig';
import './assets/styles.css';

export default function ProductDetailsPage() {
  const { productId } = useParams();
  const navigate = useNavigate();

  const [product, setProduct] = useState(null);
  const [related, setRelated] = useState([]);
  const [selectedImage, setSelectedImage] = useState('');
  const [quantity, setQuantity] = useState(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [username, setUsername] = useState('');
  const [cartCount, setCartCount] = useState(0);
  const [wishlistIds, setWishlistIds] = useState(new Set());
  const [categories, setCategories] = useState([]);
  const [addedFeedback, setAddedFeedback] = useState(false);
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
      if (res.ok) {
        const count = await res.json();
        setCartCount(count);
      }
    } catch (err) {
      console.error('Cart count fetch failed:', err);
    }
  }, []);

  useEffect(() => {
    const loadPage = async () => {
      setLoading(true);
      setError('');
      setQuantity(1);
      try {
        // Fetch product details (supports new /api/products/:id with fallback to list scan)
        let loadedProduct = null;
        let loadedRelated = [];

        const detailRes = await fetch(`http://localhost:9090/api/products/${productId}`, {
          credentials: 'include',
        });

        if (detailRes.ok) {
          const detailData = await detailRes.json();
          loadedProduct = detailData.product;
          loadedRelated = detailData.relatedProducts || [];
        }

        // Also fetch user context (via /api/products)
        const allRes = await fetch('http://localhost:9090/api/products', {
          credentials: 'include',
        });
        if (allRes.ok) {
          const allData = await allRes.json();
          const u = allData.user?.name || 'Guest';
          setUsername(u);
          fetchCartCount(u);
          if (!loadedProduct) {
            const list = allData.products || [];
            loadedProduct = list.find((p) => String(p.product_id) === String(productId)) || null;
            if (loadedProduct) {
              loadedRelated = list
                .filter((p) => p.product_id !== loadedProduct.product_id && p.category === loadedProduct.category)
                .slice(0, 8);
            }
          }
        }

        if (!loadedProduct) {
          setError('Product not found.');
        } else {
          setProduct(loadedProduct);
          setRelated(loadedRelated);
          setSelectedImage(
            loadedProduct.images && loadedProduct.images[0] ? loadedProduct.images[0] : FALLBACK_IMG
          );
        }

        // Dynamic categories + wishlist (gracefully optional)
        fetch('http://localhost:9090/api/categories', { credentials: 'include' })
          .then((r) => (r.ok ? r.json() : null))
          .then((d) => d?.categories && setCategories(d.categories))
          .catch(() => {});

        fetch('http://localhost:9090/api/wishlist', { credentials: 'include' })
          .then((r) => (r.ok ? r.json() : null))
          .then((d) => d?.productIds && setWishlistIds(new Set(d.productIds)))
          .catch(() => {});
      } catch (err) {
        console.error('Failed loading product details:', err);
        setError('Unable to load product details.');
      } finally {
        setLoading(false);
      }
    };

    loadPage();
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }, [productId, fetchCartCount]);

  const handleAddToCart = async (targetId, qty = 1) => {
    if (!username) {
      navigate('/');
      return;
    }
    try {
      const res = await fetch('http://localhost:9090/api/cart/add', {
        method: 'POST',
        credentials: 'include',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, productId: targetId, quantity: qty }),
      });
      if (res.ok) {
        fetchCartCount(username);
        if (targetId === product?.product_id) {
          setAddedFeedback(true);
          setTimeout(() => setAddedFeedback(false), 1800);
        }
        showToast(qty > 1 ? `Added ${qty} items to your cart` : 'Added to your cart');
      }
    } catch (err) {
      console.error('Error adding to cart:', err);
    }
  };

  const handleToggleWishlist = async (targetId) => {
    const isSaved = wishlistIds.has(targetId);
    try {
      const res = await fetch(`http://localhost:9090/api/wishlist/${targetId}`, {
        method: isSaved ? 'DELETE' : 'POST',
        credentials: 'include',
      });
      if (res.ok) {
        const data = await res.json();
        setWishlistIds(new Set(data.productIds || []));
        showToast(isSaved ? 'Removed from wishlist' : 'Saved to wishlist');
      }
    } catch (err) {
      console.error('Wishlist update failed:', err);
    }
  };

  const images =
    product?.images && product.images.length > 0 ? product.images : [FALLBACK_IMG];
  const stock = typeof product?.stock === 'number' ? product.stock : 0;
  const outOfStock = stock <= 0;
  const isWishlisted = product ? wishlistIds.has(product.product_id) : false;

  return (
    <div className="customer-homepage">
      <Header
        cartCount={cartCount}
        username={username}
        wishlistCount={wishlistIds.size}
      />
      <CategoryNavigation
        activeCategory={product?.category || ''}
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

      <main className="main-content details-main">
        <button
          type="button"
          className="back-button"
          onClick={() => navigate(-1)}
        >
          <ArrowLeft size={16} />
          <span>Back</span>
        </button>

        {loading && (
          <div className="details-loading-card">
            <p>Loading product details...</p>
          </div>
        )}

        {!loading && error && (
          <div className="no-products-card">
            <h3>{error}</h3>
            <button
              type="button"
              className="add-to-cart-btn no-products-btn"
              onClick={() => navigate('/customerhome')}
            >
              Return to Nexora Store
            </button>
          </div>
        )}

        {!loading && product && (
          <>
            <nav className="details-breadcrumb" aria-label="Breadcrumb">
              <button type="button" onClick={() => navigate('/customerhome')}>
                Home
              </button>
              {product.category && (
                <>
                  <ChevronRight size={14} />
                  <button
                    type="button"
                    onClick={() =>
                      navigate(`/customerhome?category=${encodeURIComponent(product.category)}`)
                    }
                  >
                    {product.category}
                  </button>
                </>
              )}
              <ChevronRight size={14} />
              <span className="breadcrumb-current">{product.name}</span>
            </nav>

            <section className="details-card">
              <div className="details-gallery">
                <div className="details-main-image-wrap">
                  <img
                    src={selectedImage || FALLBACK_IMG}
                    alt={product.name}
                    className="details-main-image"
                    onError={(e) => {
                      e.currentTarget.onerror = null;
                      e.currentTarget.src = FALLBACK_IMG;
                    }}
                  />
                </div>
                {images.length > 1 && (
                  <div className="details-thumbs">
                    {images.map((img, idx) => (
                      <button
                        key={idx}
                        type="button"
                        className={`details-thumb-btn${selectedImage === img ? ' active' : ''}`}
                        onClick={() => setSelectedImage(img)}
                      >
                        <img
                          src={img}
                          alt={`${product.name} view ${idx + 1}`}
                          onError={(e) => {
                            e.currentTarget.onerror = null;
                            e.currentTarget.src = FALLBACK_IMG;
                          }}
                        />
                      </button>
                    ))}
                  </div>
                )}
              </div>

              <div className="details-info">
                <div className="details-meta-tags">
                  {product.brand && <span className="details-brand-pill">{product.brand}</span>}
                  {product.subcategory && (
                    <span className="details-subcat-pill">{product.subcategory}</span>
                  )}
                </div>

                <h1 className="details-title">{product.name}</h1>

                <div className="details-price-block">
                  <span className="details-currency">₹</span>
                  <span className="details-price">{formatINR(product.price)}</span>
                </div>

                <div className="details-stock-line">
                  <span
                    className={`product-stock-badge${
                      outOfStock ? ' out' : stock <= 10 ? ' low' : ' in'
                    }`}
                  >
                    {outOfStock
                      ? 'Out of stock'
                      : stock <= 10
                      ? `Only ${stock} left in stock`
                      : `In stock (${stock} available)`}
                  </span>
                </div>

                <div className="details-description-block">
                  <h3>About this item</h3>
                  <p>{product.description}</p>
                </div>

                <div className="details-actions">
                  <div className="details-qty-row">
                    <span className="details-qty-label">Quantity</span>
                    <div className="quantity-controls">
                      <button
                        type="button"
                        onClick={() => setQuantity((q) => Math.max(1, q - 1))}
                        disabled={quantity <= 1 || outOfStock}
                        aria-label="Decrease quantity"
                      >
                        <Minus size={14} />
                      </button>
                      <span className="quantity-display">{quantity}</span>
                      <button
                        type="button"
                        onClick={() => setQuantity((q) => Math.min(Math.max(1, stock), q + 1))}
                        disabled={outOfStock || quantity >= stock}
                        aria-label="Increase quantity"
                      >
                        <Plus size={14} />
                      </button>
                    </div>
                  </div>

                  <div className="details-btn-row">
                    <button
                      type="button"
                      className={`add-to-cart-btn details-add-btn${addedFeedback ? ' added' : ''}`}
                      disabled={outOfStock}
                      onClick={() => handleAddToCart(product.product_id, quantity)}
                    >
                      {outOfStock ? (
                        <span>Out of Stock</span>
                      ) : addedFeedback ? (
                        <>
                          <Check size={18} />
                          <span>Added to Cart</span>
                        </>
                      ) : (
                        <>
                          <ShoppingCart size={18} />
                          <span>Add to Cart</span>
                        </>
                      )}
                    </button>

                    <button
                      type="button"
                      className={`details-wishlist-btn${isWishlisted ? ' active' : ''}`}
                      onClick={() => handleToggleWishlist(product.product_id)}
                    >
                      <Heart size={18} fill={isWishlisted ? 'currentColor' : 'none'} />
                      <span>{isWishlisted ? 'Wishlisted' : 'Add to Wishlist'}</span>
                    </button>
                  </div>
                </div>

                <div className="details-service-notes">
                  <div className="service-note-item">
                    <Truck size={18} />
                    <span>Standard doorstep delivery across India</span>
                  </div>
                  <div className="service-note-item">
                    <ShieldCheck size={18} />
                    <span>Secure checkout powered by Razorpay</span>
                  </div>
                </div>
              </div>
            </section>

            {related.length > 0 && (
              <ProductCarousel
                title="Related Products"
                subtitle={`More from ${product.category}`}
                products={related}
                onAddToCart={(pid) => handleAddToCart(pid, 1)}
                wishlistIds={wishlistIds}
                onToggleWishlist={handleToggleWishlist}
                onViewAll={() =>
                  navigate(`/customerhome?category=${encodeURIComponent(product.category)}`)
                }
              />
            )}
          </>
        )}
      </main>

      <FloatingControls />
      <Footer />
      <BottomNav cartCount={cartCount} username={username} wishlistCount={wishlistIds.size} />
    </div>
  );
}
