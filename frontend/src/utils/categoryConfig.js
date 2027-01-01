import {
  Smartphone,
  Shirt,
  Cpu,
  ShoppingBasket,
  Sparkles,
  Home,
  Footprints,
  Headphones,
  Wheat,
  Cookie,
  PackageCheck,
  SprayCan,
  Wind,
  Refrigerator,
  UtensilsCrossed,
  Armchair,
  Gamepad2,
  BookOpen,
  Dumbbell,
  Wrench,
  Watch,
  HeartPulse,
  Tag,
} from 'lucide-react';

export const POPULAR_NAV_CATEGORIES = [
  { key: 'Mobiles and tablets', label: 'Mobiles', icon: Smartphone },
  { key: "Men's and women's fashion", label: 'Fashion', icon: Shirt },
  { key: 'Electronics and laptops', label: 'Electronics', icon: Cpu },
  { key: 'Grocery, rice and pulses', label: 'Grocery', icon: ShoppingBasket },
  { key: 'Beauty and skincare', label: 'Beauty', icon: Sparkles },
  { key: 'Home and kitchen', label: 'Home', icon: Home },
];

export const ALL_DEFAULT_CATEGORIES = [
  'Mobiles and tablets',
  "Men's and women's fashion",
  'Electronics and laptops',
  'Mobile accessories',
  'Grocery, rice and pulses',
  'Snacks, chocolates and beverages',
  'Detergents and cleaning supplies',
  'Beauty and skincare',
  'Perfumes and personal care',
  'Home and kitchen',
  'Home appliances',
  'Furniture',
  'Hardware and power tools',
  'Kids and toys',
  'Books and stationery',
  'Sports and fitness',
  'Footwear',
  'Watches and accessories',
  'Daily essentials',
  'Health and hygiene',
];

export const CATEGORY_GROUPS_CLIENT = {
  mobiles: ['mobiles', 'mobiles and tablets'],
  'mobiles and tablets': ['mobiles', 'mobiles and tablets'],
  fashion: ["men's and women's fashion", 'shirts', 'pants', 'footwear', 'accessories', 'watches and accessories'],
  "men's and women's fashion": ["men's and women's fashion", 'shirts', 'pants'],
  electronics: ['electronics and laptops', 'mobile accessories'],
  'electronics and laptops': ['electronics and laptops'],
  'mobile accessories': ['mobile accessories'],
  grocery: ['grocery, rice and pulses', 'snacks, chocolates and beverages', 'daily essentials', 'detergents and cleaning supplies'],
  beauty: ['beauty and skincare', 'perfumes and personal care', 'health and hygiene'],
  home: ['home and kitchen', 'home appliances', 'furniture', 'hardware and power tools'],
  'watches and accessories': ['watches and accessories', 'accessories'],
};

export const CATEGORY_SUBCATEGORIES_FALLBACK = {
  'Mobiles and tablets': ['Smartphones', 'Tablets', 'Feature Phones', 'E-Readers'],
  "Men's and women's fashion": ['Formal Shirts', 'Casual Shirts', 'Trousers', 'Jeans', 'Kurtas & Ethnic', 'T-Shirts', 'Winter Wear', 'Sarees & Kurtis'],
  'Electronics and laptops': ['Laptops', 'Smart TVs', 'Monitors', 'Audio Systems', 'Cameras', 'Keyboards & Mice', 'Storage Drives', 'Printers', 'Routers'],
  'Mobile accessories': ['Fast Charger', 'USB Cable', 'Power Bank', 'Wireless Earbuds', 'Bluetooth Headphones', 'Mobile Case', 'Screen Protector', 'Bluetooth Speaker', 'Mobile Stand', 'Wireless Charging Pad'],
  'Grocery, rice and pulses': ['Basmati Rice', 'Everyday Rice', 'Atta & Flour', 'Dal & Pulses', 'Cooking Oil', 'Spices & Masala', 'Dry Fruits'],
  'Snacks, chocolates and beverages': ['Tea & Coffee', 'Biscuits & Cookies', 'Chips & Namkeen', 'Chocolates', 'Juices & Drinks', 'Health Drinks'],
  'Detergents and cleaning supplies': ['Laundry Detergent', 'Fabric Care', 'Dishwash', 'Floor Cleaners', 'Bathroom Cleaners', 'Surface Sprays', 'Cleaning Tools'],
  'Beauty and skincare': ['Cleansers', 'Serums', 'Moisturizers', 'Sunscreens', 'Haircare', 'Makeup', 'Face Masks'],
  'Perfumes and personal care': ['Eau de Parfum', 'Eau de Toilette', 'Deodorants', 'Body Mists', 'Grooming', 'Bath & Body'],
  'Home and kitchen': ['Air Fryers', 'Mixer Grinders', 'Cookware', 'Electric Kettles', 'Induction Cooktops', 'Toasters', 'Storage & Flasks', 'Home Decor'],
  'Home appliances': ['Vacuum Cleaners', 'Irons', 'Air Purifiers', 'Water Purifiers', 'Fans', 'Air Coolers', 'Washing Machines', 'Refrigerators', 'Water Heaters', 'Microwaves'],
  'Furniture': ['Office Chairs', 'Study Desks', 'Mattresses', 'Bookshelves', 'Coffee Tables', 'Storage Racks', 'TV Units', 'Wardrobes', 'Beds'],
  'Hardware and power tools': ['Drill Machines', 'Hand Tool Kits', 'Wrenches', 'Screwdrivers', 'Measuring Tools', 'Adhesives', 'Safety Gear'],
  'Kids and toys': ['Building Blocks', 'Die-Cast Cars', 'Board Games', 'Card Games', 'Puzzles', 'Educational Toys', 'Dolls', 'Soft Toys', 'Outdoor Toys'],
  'Books and stationery': ['Non-Fiction', 'Fiction', 'Notebooks', 'Pens & Markers', 'Desk Organizers', 'Calculators', 'Art Supplies'],
  'Sports and fitness': ['Yoga & Mats', 'Dumbbells & Weights', 'Badminton', 'Football', 'Cricket', 'Cardio Gear', 'Strength Bands', 'Cycling', 'Nutrition'],
  'Footwear': ['Running Shoes', 'Casual Sneakers', 'Formal Shoes', 'Loafers', 'Outdoor Boots', 'Sandals & Floaters', 'Clogs', "Women's Footwear"],
  'Watches and accessories': ['Wrist Watches', 'Sunglasses', 'Wallets', 'Belts', 'Caps', 'Bracelets', 'Backpacks', 'Travel Bags', 'Keychains'],
  'Daily essentials': ['Oral Care', 'Bath & Soaps', 'Paper Products', 'Batteries', 'LED Bulbs', 'Kitchen Wrap', 'Waste Bags'],
  'Health and hygiene': ['Hand Sanitizers', 'First Aid', 'Thermometers', 'BP Monitors', 'Supplements', 'Masks', 'Disinfectants', 'Feminine Hygiene'],
};

export function getCategoryIcon(name = '') {
  const n = name.toLowerCase();
  if (n.includes('mobile') && n.includes('accessor')) return Headphones;
  if (n.includes('mobile') || n.includes('tablet')) return Smartphone;
  if (n.includes('fashion') || n.includes('shirt') || n.includes('pant')) return Shirt;
  if (n.includes('footwear')) return Footprints;
  if (n.includes('electronic') || n.includes('laptop')) return Cpu;
  if (n.includes('rice') || n.includes('grocery')) return Wheat;
  if (n.includes('snack') || n.includes('chocolate') || n.includes('beverage')) return Cookie;
  if (n.includes('detergent') || n.includes('cleaning')) return SprayCan;
  if (n.includes('health') || n.includes('hygiene')) return HeartPulse;
  if (n.includes('daily')) return PackageCheck;
  if (n.includes('perfume') || n.includes('personal')) return Wind;
  if (n.includes('beauty') || n.includes('skincare')) return Sparkles;
  if (n.includes('kitchen')) return UtensilsCrossed;
  if (n.includes('appliance')) return Refrigerator;
  if (n.includes('furniture')) return Armchair;
  if (n.includes('hardware') || n.includes('tool')) return Wrench;
  if (n.includes('kid') || n.includes('toy')) return Gamepad2;
  if (n.includes('book') || n.includes('stationery')) return BookOpen;
  if (n.includes('sport') || n.includes('fitness')) return Dumbbell;
  if (n.includes('watch') || n.includes('accessor')) return Watch;
  if (n.includes('home')) return Home;
  return Tag;
}

export const SHOP_BY_CATEGORY_CARDS = [
  {
    key: 'Mobiles and tablets',
    title: 'Mobiles & Tablets',
    subtitle: 'Smartphones, tablets & more',
    image: '/product-images/demo-104.webp',
  },
  {
    key: "Men's and women's fashion",
    title: "Men's & Women's Fashion",
    subtitle: 'Shirts, trousers, chinos & ethnic wear',
    image: '/product-images/shirt-blue.jpg',
  },
  {
    key: 'Electronics and laptops',
    title: 'Electronics & Laptops',
    subtitle: 'Laptops, TVs, audio & monitors',
    image: '/product-images/demo-101.webp',
  },
  {
    key: 'Mobile accessories',
    title: 'Mobile Accessories',
    subtitle: 'Chargers, cables, earbuds & cases',
    image: '/product-images/macc-usb-cable.jpg',
  },
  {
    key: 'Watches and accessories',
    title: 'Watches & Accessories',
    subtitle: 'Watches, wallets, bags & sunglasses',
    image: '/product-images/demo-94.webp',
  },
  {
    key: 'Perfumes and personal care',
    title: 'Perfumes & Care',
    subtitle: 'Fragrances, grooming & essentials',
    image: '/product-images/demo-7.webp',
  },
];

export const formatINR = (value) => {
  const num = Number(value);
  if (Number.isNaN(num)) return value;
  return num.toLocaleString('en-IN', {
    maximumFractionDigits: num % 1 === 0 ? 0 : 2,
  });
};
