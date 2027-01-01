import React from 'react';
import { useNavigate } from 'react-router-dom';
import { ChevronUp } from 'lucide-react';
import Logo from './Logo';
import './assets/styles.css';

export function Footer() {
  const navigate = useNavigate();

  const scrollToTop = () => {
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  return (
    <footer className="footer">
      <button type="button" className="footer-back-to-top" onClick={scrollToTop}>
        <ChevronUp size={16} />
        <span>Back to top</span>
      </button>

      <div className="footer-main">
        <div className="footer-content">
          <div className="footer-col footer-brand-col">
            <Logo variant="dark" showTagline={true} />
            <p className="footer-tagline">
              Multi-category online shopping for mobiles, fashion, electronics, grocery, beauty, home appliances and more.
            </p>
          </div>

          <div className="footer-col">
            <h4 className="footer-heading">Shop Departments</h4>
            <ul className="footer-link-list">
              <li><button type="button" onClick={() => navigate('/customerhome?category=Mobiles')}>Mobiles &amp; Tablets</button></li>
              <li><button type="button" onClick={() => navigate('/customerhome?category=Fashion')}>Fashion &amp; Clothing</button></li>
              <li><button type="button" onClick={() => navigate('/customerhome?category=Electronics')}>Electronics &amp; Laptops</button></li>
              <li><button type="button" onClick={() => navigate('/customerhome?category=Grocery')}>Grocery &amp; Essentials</button></li>
              <li><button type="button" onClick={() => navigate('/customerhome?category=Home')}>Home &amp; Kitchen</button></li>
            </ul>
          </div>

          <div className="footer-col">
            <h4 className="footer-heading">Your Account</h4>
            <ul className="footer-link-list">
              <li><button type="button" onClick={() => navigate('/UserCartPage')}>Shopping Cart</button></li>
              <li><button type="button" onClick={() => navigate('/orders')}>Your Orders</button></li>
              <li><button type="button" onClick={() => navigate('/wishlist')}>Wishlist</button></li>
              <li><button type="button" onClick={() => navigate('/register')}>Create Account</button></li>
            </ul>
          </div>

          <div className="footer-col">
            <h4 className="footer-heading">About Nexora</h4>
            <ul className="footer-link-list">
              <li><a href="#about">About Us</a></li>
              <li><a href="#contact">Help &amp; Contact</a></li>
              <li><a href="#terms">Terms of Service</a></li>
              <li><a href="#privacy">Privacy Policy</a></li>
              <li><button type="button" onClick={() => navigate('/admin')}>Admin Portal</button></li>
            </ul>
          </div>
        </div>
      </div>

      <div className="footer-bottom">
        <p>© {new Date().getFullYear()} Nexora. Discover more. Shop smarter.</p>
      </div>
    </footer>
  );
}
