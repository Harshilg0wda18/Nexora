import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Search, X } from 'lucide-react';
import { CartIcon } from './CartIcon';
import { ProfileDropdown } from './ProfileDropdown';
import { ThemeToggle } from './components/ThemeToggle';
import Logo from './Logo';
import './assets/styles.css';

export function Header({
  cartCount,
  username,
  wishlistCount = 0,
  searchQuery,
  onSearchChange,
  onSearchSubmit,
}) {
  const navigate = useNavigate();
  const [localQuery, setLocalQuery] = useState(searchQuery ?? '');

  useEffect(() => {
    if (searchQuery !== undefined) {
      setLocalQuery(searchQuery);
    }
  }, [searchQuery]);

  const currentQuery = onSearchChange ? searchQuery : localQuery;

  const handleInputChange = (e) => {
    const value = e.target.value;
    if (onSearchChange) {
      onSearchChange(value);
    } else {
      setLocalQuery(value);
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    const trimmed = (currentQuery || '').trim();
    if (onSearchSubmit) {
      onSearchSubmit(trimmed);
    } else {
      navigate(trimmed ? `/customerhome?search=${encodeURIComponent(trimmed)}` : '/customerhome');
    }
  };

  const handleClear = () => {
    if (onSearchChange) {
      onSearchChange('');
    } else {
      setLocalQuery('');
    }
    if (onSearchSubmit) {
      onSearchSubmit('');
    }
  };

  return (
    <header className="header">
      <div className="header-content">
        <div className="header-left">
          <Logo variant="dark" showTagline={false} />
        </div>

        <form className="header-search-form" onSubmit={handleSubmit} role="search">
          <input
            type="text"
            className="header-search-input"
            placeholder="Search Nexora by product, category, or brand..."
            value={currentQuery}
            onChange={handleInputChange}
            aria-label="Search products"
          />
          {currentQuery && (
            <button
              type="button"
              className="header-search-clear"
              onClick={handleClear}
              aria-label="Clear search"
            >
              <X size={16} />
            </button>
          )}
          <button
            type="submit"
            className="header-search-button"
            aria-label="Search"
          >
            <Search size={20} strokeWidth={2.4} />
          </button>
        </form>

        <div className="header-actions">
          <ThemeToggle />
          <ProfileDropdown username={username} wishlistCount={wishlistCount} />
          <CartIcon count={cartCount} />
        </div>
      </div>
    </header>
  );
}
