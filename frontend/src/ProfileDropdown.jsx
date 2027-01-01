import React, { useState, useRef, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { ChevronDown, User, Package, Heart, LogOut } from 'lucide-react';
import useravatar from './useravatar.png';
import './assets/styles.css';

export function ProfileDropdown({ username, wishlistCount = 0 }) {
  const [isOpen, setIsOpen] = useState(false);
  const dropdownRef = useRef(null);
  const navigate = useNavigate();

  useEffect(() => {
    const handleClickOutside = (event) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target)) {
        setIsOpen(false);
      }
    };
    const handleEscape = (event) => {
      if (event.key === 'Escape') setIsOpen(false);
    };
    document.addEventListener('mousedown', handleClickOutside);
    document.addEventListener('keydown', handleEscape);
    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
      document.removeEventListener('keydown', handleEscape);
    };
  }, []);

  const handleLogout = async () => {
    setIsOpen(false);
    try {
      const response = await fetch('http://localhost:9090/api/auth/logout', {
        method: 'POST',
        credentials: 'include',
      });
      if (response.ok) {
        navigate('/');
      } else {
        console.error('Failed to log out');
      }
    } catch (error) {
      console.error('Error during logout:', error);
    }
  };

  const displayName = username || 'Guest';

  return (
    <div className="profile-dropdown" ref={dropdownRef}>
      <button
        type="button"
        className="profile-button header-action-btn"
        onClick={() => setIsOpen((prev) => !prev)}
        aria-expanded={isOpen}
        aria-haspopup="menu"
      >
        <img
          src={useravatar}
          alt={displayName}
          className="user-avatar"
          onError={(e) => {
            e.currentTarget.style.display = 'none';
          }}
        />
        <span className="account-text-group">
          <span className="account-greeting">Hello, {displayName}</span>
          <span className="account-sublabel">
            Account &amp; Lists
            <ChevronDown size={14} className={`account-chevron${isOpen ? ' open' : ''}`} />
          </span>
        </span>
      </button>

      {isOpen && (
        <div className="dropdown-menu" role="menu">
          <div className="dropdown-header">
            <span className="dropdown-user-name">{displayName}</span>
            <span className="dropdown-user-role">Nexora Account</span>
          </div>
          <div className="dropdown-divider" />
          <button
            type="button"
            className="dropdown-item"
            onClick={() => {
              setIsOpen(false);
              navigate('/customerhome');
            }}
            role="menuitem"
          >
            <User size={16} />
            <span>Profile &amp; Home</span>
          </button>
          <button
            type="button"
            className="dropdown-item"
            onClick={() => {
              setIsOpen(false);
              navigate('/orders');
            }}
            role="menuitem"
          >
            <Package size={16} />
            <span>Your Orders</span>
          </button>
          <button
            type="button"
            className="dropdown-item"
            onClick={() => {
              setIsOpen(false);
              navigate('/wishlist');
            }}
            role="menuitem"
          >
            <Heart size={16} />
            <span>Wishlist</span>
            {wishlistCount > 0 && <span className="dropdown-pill">{wishlistCount}</span>}
          </button>
          <div className="dropdown-divider" />
          <button
            type="button"
            className="dropdown-item dropdown-logout"
            onClick={handleLogout}
            role="menuitem"
          >
            <LogOut size={16} />
            <span>Logout</span>
          </button>
        </div>
      )}
    </div>
  );
}
