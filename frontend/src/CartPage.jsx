import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  ArrowLeft,
  Minus,
  Plus,
  Trash2,
  ShoppingBag,
  ShieldCheck,
  Lock,
} from "lucide-react";
import { FloatingControls } from "./components/FloatingControls";
import { BottomNav } from "./components/BottomNav";
import { CategoryNavigation } from "./CategoryNavigation";
import "./CartPage.css";
import { Header } from "./Header";
import { Footer } from "./Footer";

const CartPage = () => {
  const [cartItems, setCartItems] = useState([]);
  const [overallPrice, setOverallPrice] = useState(0);
  const [username, setUsername] = useState("");
  const [subtotal, setSubtotal] = useState(0);
  const [isLoading, setIsLoading] = useState(true);
  const navigate = useNavigate();

  // Fetch cart items on component load
  useEffect(() => {
    const fetchCartItems = async () => {
      try {
        const response = await fetch("http://localhost:9090/api/cart/items", {
          credentials: "include",
        });
        if (!response.ok) throw new Error("Failed to fetch cart items");
        const data = await response.json();

        setCartItems(
          data?.cart?.products.map((item) => ({
            ...item,
            total_price: parseFloat(item.total_price).toFixed(2),
            price_per_unit: parseFloat(item.price_per_unit).toFixed(2),
          })) || []
        );
        setOverallPrice(parseFloat(data?.cart?.overall_total_price || 0).toFixed(2));
        setUsername(data?.username || "");
      } catch (error) {
        console.error("Error fetching cart items:", error);
      } finally {
        setIsLoading(false);
      }
    };

    fetchCartItems();
  }, []);

  // Calculate subtotal whenever cart items change
  useEffect(() => {
    const total = cartItems
      .reduce((total, item) => total + parseFloat(item.total_price), 0)
      .toFixed(2);
    setSubtotal(total);
  }, [cartItems]);

  // Remove item from the cart
  const handleRemoveItem = async (productId) => {
    try {
      const response = await fetch("http://localhost:9090/api/cart/delete", {
        method: "DELETE",
        headers: { "Content-Type": "application/json" },
        credentials: "include",
        body: JSON.stringify({ username, productId }),
      });
      if (response.status === 204) {
        setCartItems((prevItems) => prevItems.filter((item) => item.product_id !== productId));
      } else throw new Error("Failed to remove item");
    } catch (error) {
      console.error("Error removing item:", error);
    }
  };

  // Update quantity of an item
  const handleQuantityChange = async (productId, newQuantity) => {
    try {
      if (newQuantity <= 0) {
        handleRemoveItem(productId);
        return;
      }
      const response = await fetch("http://localhost:9090/api/cart/update", {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        credentials: "include",
        body: JSON.stringify({ username, productId, quantity: newQuantity }),
      });
      if (response.ok) {
        setCartItems((prevItems) =>
          prevItems.map((item) =>
            item.product_id === productId
              ? {
                  ...item,
                  quantity: newQuantity,
                  total_price: (item.price_per_unit * newQuantity).toFixed(2),
                }
              : item
          )
        );
      } else throw new Error("Failed to update quantity");
    } catch (error) {
      console.error("Error updating quantity:", error);
    }
  };

  // Razorpay integration for payment
  const handleCheckout = async () => {
    try {
      const requestBody = {
        totalAmount: subtotal,
        cartItems: cartItems.map((item) => ({
          productId: item.product_id,
          quantity: item.quantity,
          price: item.price_per_unit,
        })),
      };

      const response = await fetch("http://localhost:9090/api/payment/create", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        credentials: "include",
        body: JSON.stringify(requestBody),
      });

      if (!response.ok) throw new Error(await response.text());
      const razorpayOrderId = await response.text();

      const options = {
        key: "rzp_test_LqWBBDbgwot5lh",
        amount: subtotal * 100,
        currency: "INR",
        name: "Nexora",
        description: "Test Transaction",
        order_id: razorpayOrderId,
        handler: async function (response) {
          try {
            const verifyResponse = await fetch("http://localhost:9090/api/payment/verify", {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              credentials: "include",
              body: JSON.stringify({
                razorpayOrderId: response.razorpay_order_id,
                razorpayPaymentId: response.razorpay_payment_id,
                razorpaySignature: response.razorpay_signature,
              }),
            });
            const result = await verifyResponse.text();
            if (verifyResponse.ok) {
              alert("Payment verified successfully!");
              navigate("/customerhome");
            } else {
              alert("Payment verification failed: " + result);
            }
          } catch (error) {
            console.error("Error verifying payment:", error);
            alert("Payment verification failed. Please try again.");
          }
        },
        prefill: {
          name: username,
          email: "test@example.com",
          contact: "9999999999",
        },
        theme: {
          color: "#131921",
        },
      };

      const rzp = new window.Razorpay(options);
      rzp.open();
    } catch (error) {
      alert("Payment failed. Please try again.");
      console.error("Error during checkout:", error);
    }
  };

  const totalProducts = () => cartItems.reduce((acc, item) => acc + item.quantity, 0);
  const shipping = (5.0 * 74).toFixed(2); // Preserve existing shipping value
  const grandTotal = (parseFloat(subtotal) + parseFloat(shipping)).toFixed(2);

  return (
    <div className="cart-page-shell">
      <Header cartCount={totalProducts()} username={username} />
      <CategoryNavigation
        activeCategory=""
        onCategoryClick={(cat, sub, search) => {
          const params = new URLSearchParams();
          if (cat && cat !== "ALL") params.set("category", cat);
          if (sub) params.set("subcategory", sub);
          if (search) params.set("search", search);
          navigate(`/customerhome${params.toString() ? `?${params.toString()}` : ""}`);
        }}
      />

      <main className="cart-main">
        <div className="cart-top-bar">
          <button
            type="button"
            className="back-button"
            onClick={() => navigate("/customerhome")}
          >
            <ArrowLeft size={16} />
            <span>Continue Shopping</span>
          </button>
        </div>

        {isLoading ? (
          <div className="cart-empty-card">
            <p className="cart-loading-text">Loading your shopping cart...</p>
          </div>
        ) : cartItems.length === 0 ? (
          <div className="cart-empty-card">
            <div className="cart-empty-icon-wrap">
              <ShoppingBag size={42} />
            </div>
            <h2>Your Nexora Cart is Empty</h2>
            <p>Browse our categories and add products to get started.</p>
            <button
              type="button"
              className="cart-continue-cta"
              onClick={() => navigate("/customerhome")}
            >
              Start Shopping
            </button>
          </div>
        ) : (
          <div className="cart-container">
            <section className="cart-items-panel" aria-label="Shopping cart items">
              <div className="cart-header">
                <div>
                  <h1>Shopping Cart</h1>
                  <p>
                    {totalProducts()} {totalProducts() === 1 ? "item" : "items"} in your cart
                  </p>
                </div>
                <span className="cart-header-price-label">Price</span>
              </div>

              <div className="cart-items">
                {cartItems.map((item) => (
                  <article key={item.product_id} className="cart-item">
                    <div className="cart-item-image-wrap">
                      <img
                        src={item.image_url || "https://via.placeholder.com/140?text=No+Image"}
                        alt={item.name}
                        className="cart-item-image"
                        onError={(e) => {
                          e.currentTarget.onerror = null;
                          e.currentTarget.src = "https://via.placeholder.com/140?text=No+Image";
                        }}
                      />
                    </div>

                    <div className="cart-item-body">
                      <div className="cart-item-top">
                        <div className="item-info">
                          <h3>{item.name}</h3>
                          <p>{item.description}</p>
                          <span className="item-unit-price">
                            Unit price: ₹{item.price_per_unit}
                          </span>
                        </div>
                        <span className="cart-item-price">₹{item.total_price}</span>
                      </div>

                      <div className="item-actions">
                        <div className="quantity-controls" aria-label="Quantity selector">
                          <button
                            type="button"
                            onClick={() => handleQuantityChange(item.product_id, item.quantity - 1)}
                            aria-label="Decrease quantity"
                          >
                            <Minus size={14} />
                          </button>
                          <span className="quantity-display">{item.quantity}</span>
                          <button
                            type="button"
                            onClick={() => handleQuantityChange(item.product_id, item.quantity + 1)}
                            aria-label="Increase quantity"
                          >
                            <Plus size={14} />
                          </button>
                        </div>

                        <button
                          type="button"
                          className="remove-btn"
                          onClick={() => handleRemoveItem(item.product_id)}
                        >
                          <Trash2 size={14} />
                          <span>Remove</span>
                        </button>
                      </div>
                    </div>
                  </article>
                ))}
              </div>

              <div className="cart-panel-footer">
                Subtotal ({totalProducts()} {totalProducts() === 1 ? "item" : "items"}):{" "}
                <strong>₹{subtotal}</strong>
              </div>
            </section>

            <aside className="checkout-section" aria-label="Order summary">
              <h2>Order Summary</h2>
              <div className="checkout-summary">
                <div className="summary-row">
                  <span>Items ({totalProducts()})</span>
                  <span>₹{subtotal}</span>
                </div>
                <div className="summary-row">
                  <span>Shipping</span>
                  <span>₹{shipping}</span>
                </div>
                <div className="summary-row total">
                  <span>Order Total</span>
                  <span>₹{grandTotal}</span>
                </div>
                <button
                  type="button"
                  className="checkout-button"
                  onClick={handleCheckout}
                >
                  Proceed to Checkout
                </button>
                <div className="checkout-security-note">
                  <Lock size={14} />
                  <span>Secure payment powered by Razorpay</span>
                </div>
                <div className="checkout-trust-note">
                  <ShieldCheck size={14} />
                  <span>Safe &amp; protected order processing</span>
                </div>
              </div>
            </aside>
          </div>
        )}
      </main>

      <FloatingControls />
      <Footer />
      <BottomNav cartCount={totalProducts()} username={username} />
    </div>
  );
};

export default CartPage;
