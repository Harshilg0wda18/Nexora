import React, { useRef } from 'react';
import { ChevronLeft, ChevronRight, ArrowRight } from 'lucide-react';
import { ProductCard } from '../ProductList';
import '../assets/styles.css';

export function ProductCarousel({
  title,
  subtitle,
  products = [],
  onAddToCart,
  addedProductId,
  wishlistIds = new Set(),
  onToggleWishlist,
  onViewAll,
}) {
  const trackRef = useRef(null);

  if (!products || products.length === 0) {
    return null;
  }

  const scrollByAmount = (direction) => {
    if (!trackRef.current) return;
    trackRef.current.scrollBy({
      left: direction * Math.max(trackRef.current.clientWidth * 0.8, 300),
      behavior: 'smooth',
    });
  };

  return (
    <section className="carousel-section">
      <div className="carousel-header">
        <div>
          <h2 className="carousel-title">{title}</h2>
          {subtitle && <p className="carousel-subtitle">{subtitle}</p>}
        </div>
        {onViewAll && (
          <button type="button" className="carousel-view-all" onClick={onViewAll}>
            <span>View All</span>
            <ArrowRight size={15} />
          </button>
        )}
      </div>

      <div className="carousel-viewport">
        <button
          type="button"
          className="carousel-arrow left"
          onClick={() => scrollByAmount(-1)}
          aria-label={`Scroll ${title} left`}
        >
          <ChevronLeft size={22} />
        </button>

        <div className="carousel-track" ref={trackRef}>
          {products.map((product) => (
            <div key={product.product_id} className="carousel-item">
              <ProductCard
                product={product}
                onAddToCart={onAddToCart}
                isAdded={addedProductId === product.product_id}
                isWishlisted={wishlistIds.has(product.product_id)}
                onToggleWishlist={onToggleWishlist}
              />
            </div>
          ))}
        </div>

        <button
          type="button"
          className="carousel-arrow right"
          onClick={() => scrollByAmount(1)}
          aria-label={`Scroll ${title} right`}
        >
          <ChevronRight size={22} />
        </button>
      </div>
    </section>
  );
}
