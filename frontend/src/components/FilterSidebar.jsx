import React from 'react';
import { SlidersHorizontal, RotateCcw, X } from 'lucide-react';
import { POPULAR_NAV_CATEGORIES, formatINR } from '../utils/categoryConfig';
import '../assets/styles.css';

export function FilterSidebar({
  filters,
  onChange,
  onClear,
  categories = [],
  subcategories = [],
  brands = [],
  priceBounds = { min: 0, max: 150000 },
  totalMatching = 0,
  isDrawer = false,
  onCloseDrawer,
}) {
  const minBound = Math.max(0, Math.floor(Number(priceBounds.min) || 0));
  const maxBound = Math.max(minBound + 100, Math.ceil(Number(priceBounds.max) || 150000));

  const currentMin = filters.minPrice !== '' ? Number(filters.minPrice) : minBound;
  const currentMax = filters.maxPrice !== '' ? Number(filters.maxPrice) : maxBound;

  const minPercent = Math.min(100, Math.max(0, ((currentMin - minBound) / (maxBound - minBound)) * 100));
  const maxPercent = Math.min(100, Math.max(0, ((currentMax - minBound) / (maxBound - minBound)) * 100));

  const handleSliderMin = (e) => {
    const val = Math.min(Number(e.target.value), currentMax - 1);
    onChange({ minPrice: val <= minBound ? '' : String(val) });
  };

  const handleSliderMax = (e) => {
    const val = Math.max(Number(e.target.value), currentMin + 1);
    onChange({ maxPrice: val >= maxBound ? '' : String(val) });
  };

  const activeCount = [
    filters.category,
    filters.subcategory,
    filters.brand,
    filters.minPrice,
    filters.maxPrice,
    filters.inStock ? '1' : '',
  ].filter(Boolean).length;

  return (
    <aside className={`filter-sidebar${isDrawer ? ' is-drawer' : ''}`} aria-label="Product filters">
      <div className="filter-sidebar-header">
        <div className="filter-title-wrap">
          <SlidersHorizontal size={17} />
          <h3>Filters</h3>
          {activeCount > 0 && <span className="filter-active-count">{activeCount}</span>}
        </div>
        <div className="filter-header-actions">
          {activeCount > 0 && (
            <button type="button" className="filter-clear-link" onClick={onClear}>
              <RotateCcw size={13} />
              <span>Clear all</span>
            </button>
          )}
          {isDrawer && (
            <button
              type="button"
              className="filter-close-btn"
              onClick={onCloseDrawer}
              aria-label="Close filters"
            >
              <X size={20} />
            </button>
          )}
        </div>
      </div>

      {/* Category Filter */}
      <div className="filter-group">
        <label className="filter-group-label" htmlFor="filter-category">
          Category
        </label>
        <select
          id="filter-category"
          className="filter-select"
          value={filters.category}
          onChange={(e) => onChange({ category: e.target.value, subcategory: '', brand: '' })}
        >
          <option value="">All Categories</option>
          <optgroup label="Popular Groups">
            {POPULAR_NAV_CATEGORIES.map((c) => (
              <option key={c.key} value={c.key}>
                {c.label}
              </option>
            ))}
          </optgroup>
          {categories.length > 0 && (
            <optgroup label="Specific Categories">
              {categories.map((c) => (
                <option key={c.name} value={c.name}>
                  {c.name} {c.productCount !== undefined ? `(${c.productCount})` : ''}
                </option>
              ))}
            </optgroup>
          )}
        </select>
      </div>

      {/* Subcategory Filter */}
      {subcategories.length > 0 && (
        <div className="filter-group">
          <label className="filter-group-label" htmlFor="filter-subcategory">
            Subcategory
          </label>
          <select
            id="filter-subcategory"
            className="filter-select"
            value={filters.subcategory}
            onChange={(e) => onChange({ subcategory: e.target.value })}
          >
            <option value="">All Subcategories</option>
            {subcategories.map((sub) => (
              <option key={sub} value={sub}>
                {sub}
              </option>
            ))}
          </select>
        </div>
      )}

      {/* Dual-Handle Price Range Slider + Min/Max Inputs */}
      <div className="filter-group">
        <span className="filter-group-label">Price Range (₹)</span>
        <div className="price-inputs-row">
          <input
            type="number"
            className="price-input"
            placeholder={`Min (${formatINR(minBound)})`}
            min={0}
            value={filters.minPrice}
            onChange={(e) => onChange({ minPrice: e.target.value })}
            aria-label="Minimum price"
          />
          <span className="price-dash">–</span>
          <input
            type="number"
            className="price-input"
            placeholder={`Max (${formatINR(maxBound)})`}
            min={0}
            value={filters.maxPrice}
            onChange={(e) => onChange({ maxPrice: e.target.value })}
            aria-label="Maximum price"
          />
        </div>

        <div className="dual-range-wrap" aria-label="Price range slider">
          <div className="dual-range-track" />
          <div
            className="dual-range-progress"
            style={{ left: `${minPercent}%`, right: `${100 - maxPercent}%` }}
          />
          <input
            type="range"
            min={minBound}
            max={maxBound}
            value={Math.min(currentMin, maxBound)}
            onChange={handleSliderMin}
            className="dual-range-input"
            aria-label="Minimum price slider"
          />
          <input
            type="range"
            min={minBound}
            max={maxBound}
            value={Math.max(currentMax, minBound)}
            onChange={handleSliderMax}
            className="dual-range-input"
            aria-label="Maximum price slider"
          />
        </div>
        <div className="price-bounds-labels">
          <span>₹{formatINR(currentMin)}</span>
          <span>₹{formatINR(currentMax)}</span>
        </div>
      </div>

      {/* Brand Filter */}
      {brands.length > 0 && (
        <div className="filter-group">
          <span className="filter-group-label">Brand</span>
          <div className="filter-brand-list">
            <button
              type="button"
              className={`filter-brand-option${!filters.brand ? ' active' : ''}`}
              onClick={() => onChange({ brand: '' })}
            >
              All Brands
            </button>
            {brands.map((br) => (
              <button
                key={br}
                type="button"
                className={`filter-brand-option${filters.brand === br ? ' active' : ''}`}
                onClick={() => onChange({ brand: filters.brand === br ? '' : br })}
              >
                {br}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Availability Filter */}
      <div className="filter-group">
        <span className="filter-group-label">Availability</span>
        <label className="filter-checkbox-label">
          <input
            type="checkbox"
            checked={Boolean(filters.inStock)}
            onChange={(e) => onChange({ inStock: e.target.checked })}
          />
          <span>In stock only</span>
        </label>
      </div>

      {isDrawer && (
        <button type="button" className="filter-drawer-apply-btn" onClick={onCloseDrawer}>
          Show {totalMatching} {totalMatching === 1 ? 'Product' : 'Products'}
        </button>
      )}
    </aside>
  );
}
