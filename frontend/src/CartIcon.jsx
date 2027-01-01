import React from 'react';
import { useNavigate } from 'react-router-dom';
import { ShoppingCart } from 'lucide-react';
import './assets/styles.css';

export function CartIcon({ count }) {
  const navigate = useNavigate();

  const handleCartClick = () => {
    navigate('/UserCartPage');
  };

  const isLoading = count === '...';
  const isError = count === 'Error';

  return (
    <button
      type="button"
      className="cart-icon header-action-btn"
      onClick={handleCartClick}
      aria-label={`Shopping cart with ${count} items`}
    >
      <span className="cart-icon-wrap">
        <ShoppingCart className="cart-icon-svg" strokeWidth={2} />
        <span
          className={`cart-badge${isLoading ? ' loading' : ''}${isError ? ' error' : ''}`}
        >
          {count}
        </span>
      </span>
      <span className="cart-label">Cart</span>
    </button>
  );
}
