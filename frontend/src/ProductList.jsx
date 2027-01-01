import React from 'react';
import { useNavigate } from 'react-router-dom';
import { ShoppingCart, Check, Heart, PackageSearch } from 'lucide-react';
import { formatINR } from './utils/categoryConfig';
import './assets/styles.css';

const FALLBACK_IMG =
  'data:image/svg+xml;charset=UTF-8,' +
  encodeURIComponent(
    '<svg xmlns="http://www.w3.org/2000/svg" width="300" height="300" viewBox="0 0 300 300"><rect width="300" height="300" fill="#f7f8f8"/><rect x="90" y="85" width="120" height="100" rx="10" fill="none" stroke="#cbd5e1" stroke-width="6"/><circle cx="128" cy="120" r="10" fill="#cbd5e1"/><path d="M98 175l34-34 26 24 20-18 24 28" fill="none" stroke="#cbd5e1" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/><text x="150" y="220" text-anchor="middle" font-family="Arial,sans-serif" font-size="14" fill="#94a3b8">Image Coming Soon</text></svg>'
  );

export function ProductCard({
  product,
  onAddToCart,
  isAdded = false,
  isWishlisted = false,
  onToggleWishlist,
}) {
  const navigate = useNavigate();

  const imageSrc =
    product.images && product.images.length > 0 && product.images[0]
      ? product.images[0]
      : FALLBACK_IMG;

  const stock = typeof product.stock === 'number' ? product.stock : null;
  const outOfStock = stock !== null && stock <= 0;

  const openDetails = () => {
    navigate(`/product/${product.product_id}`);
  };

  return (
    <article className="product-card">
      <div className="product-image-container">
        {onToggleWishlist && (
          <button
            type="button"
            className={`wishlist-heart-btn${isWishlisted ? ' active' : ''}`}
            onClick={(e) => {
              e.stopPropagation();
              onToggleWishlist(product.product_id);
            }}
            aria-label={isWishlisted ? 'Remove from wishlist' : 'Add to wishlist'}
            title={isWishlisted ? 'Remove from wishlist' : 'Add to wishlist'}
          >
            <Heart size={16} fill={isWishlisted ? 'currentColor' : 'none'} />
          </button>
        )}

        <button
          type="button"
          className="product-image-link"
          onClick={openDetails}
          aria-label={`View details for ${product.name}`}
        >
          <img
            src={imageSrc}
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

        <button type="button" className="product-name-link" onClick={openDetails}>
          <h3 className="product-name" title={product.name}>
            {product.name}
          </h3>
        </button>

        <p className="product-description" title={product.description}>
          {product.description}
        </p>

        <div className="product-card-footer">
          <div className="product-price-row">
            <p className="product-price">₹{formatINR(product.price)}</p>
            {stock !== null && (
              <span
                className={`product-stock-badge${
                  outOfStock ? ' out' : stock <= 10 ? ' low' : ' in'
                }`}
              >
                {outOfStock ? 'Out of stock' : stock <= 10 ? `Only ${stock} left` : 'In stock'}
              </span>
            )}
          </div>

          <button
            type="button"
            className={`add-to-cart-btn${isAdded ? ' added' : ''}`}
            disabled={outOfStock}
            onClick={() => onAddToCart(product.product_id)}
          >
            {outOfStock ? (
              <span>Unavailable</span>
            ) : isAdded ? (
              <>
                <Check size={15} />
                <span>Added to Cart</span>
              </>
            ) : (
              <>
                <ShoppingCart size={15} />
                <span>Add to Cart</span>
              </>
            )}
          </button>
        </div>
      </div>
    </article>
  );
}

export function ProductList({
  products,
  onAddToCart,
  addedProductId = null,
  wishlistIds = new Set(),
  onToggleWishlist,
  searchQuery = '',
  onClearSearch,
}) {
  if (!products || products.length === 0) {
    return (
      <div className="no-products-card">
        <PackageSearch size={44} className="no-products-icon" />
        <h3 className="no-products-title">
          {searchQuery
            ? `No products found for "${searchQuery}"`
            : 'No products match your selected filters.'}
        </h3>
        <p className="no-products-subtitle">
          Try clearing some filters, adjusting the price range, or searching another brand or category.
        </p>
        {onClearSearch && (
          <button
            type="button"
            className="add-to-cart-btn no-products-btn"
            onClick={onClearSearch}
          >
            Reset Filters &amp; Search
          </button>
        )}
      </div>
    );
  }

  return (
    <div className="product-list">
      <div className="product-grid">
        {products.map((product) => (
          <ProductCard
            key={product.product_id}
            product={product}
            onAddToCart={onAddToCart}
            isAdded={addedProductId === product.product_id}
            isWishlisted={wishlistIds.has(product.product_id)}
            onToggleWishlist={onToggleWishlist}
          />
        ))}
      </div>
    </div>
  );
}

export { FALLBACK_IMG };
