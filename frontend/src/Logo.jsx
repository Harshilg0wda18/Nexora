import React from 'react';
import { useNavigate } from 'react-router-dom';
import './assets/styles.css';

export default function Logo({ variant = 'auto', showTagline = true }) {
  const navigate = useNavigate();

  // variant:
  //  'dark'  -> white monochrome (for dark headers/footers/admin login)
  //  'light' -> dark monochrome (for light surfaces)
  //  'auto'  -> follows active data-theme (dark monochrome in light mode, white in dark mode)
  return (
    <button
      type="button"
      className={`logo-container logo-mono logo-variant-${variant}`}
      onClick={() => navigate('/customerhome')}
      aria-label="Nexora Home"
    >
      <svg
        xmlns="http://www.w3.org/2000/svg"
        viewBox="0 0 64 64"
        className="nexora-logo-svg"
        aria-hidden="true"
      >
        {/* Minimalist shopping bag handle */}
        <path
          d="M22 21v-3.5a10 10 0 0 1 20 0V21"
          fill="none"
          stroke="currentColor"
          strokeWidth="4"
          strokeLinecap="round"
        />
        {/* Minimalist shopping bag outline */}
        <rect
          x="11"
          y="20"
          width="42"
          height="36"
          rx="7"
          fill="none"
          stroke="currentColor"
          strokeWidth="4"
        />
        {/* Stylized integrated N */}
        <path
          d="M22.5 47V29.5L41.5 47V29.5"
          fill="none"
          stroke="currentColor"
          strokeWidth="4.6"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      </svg>

      <span className="logo-wordmark">
        <span className="logo-text">NEXORA</span>
        {showTagline && (
          <span className="logo-subtext">Discover more. Shop smarter.</span>
        )}
      </span>
    </button>
  );
}
