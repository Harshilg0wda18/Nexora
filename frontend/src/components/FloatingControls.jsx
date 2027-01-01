import React, { useState, useEffect } from 'react';
import { ArrowUp } from 'lucide-react';
import '../assets/styles.css';

// Separate floating cart button removed to avoid duplication with the fixed BottomNav.
// Keeps a subtle Back-to-Top button positioned safely above the bottom navigation bar.
export function FloatingControls() {
  const [showTop, setShowTop] = useState(false);

  useEffect(() => {
    const onScroll = () => {
      setShowTop(window.scrollY > 360);
    };
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
    return () => window.removeEventListener('scroll', onScroll);
  }, []);

  if (!showTop) return null;

  return (
    <div className="floating-controls" aria-label="Scroll controls">
      <button
        type="button"
        className="floating-btn floating-top-btn"
        onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}
        aria-label="Back to top"
        title="Back to top"
      >
        <ArrowUp size={20} />
      </button>
    </div>
  );
}
