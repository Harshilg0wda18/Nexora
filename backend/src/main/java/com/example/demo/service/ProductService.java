package com.example.demo.service;

import com.example.demo.entity.Category;
import com.example.demo.entity.Product;
import com.example.demo.entity.ProductImage;
import com.example.demo.repository.CategoryRepository;
import com.example.demo.repository.ProductImageRepository;
import com.example.demo.repository.ProductRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.math.BigDecimal;
import java.util.*;
import java.util.stream.Collectors;

@Service
public class ProductService {

    @Autowired
    private ProductRepository productRepository;

    @Autowired
    private ProductImageRepository productImageRepository;

    @Autowired
    private CategoryRepository categoryRepository;

    // Group aliases keep legacy SalesSavvy categories and all 20 Nexora categories seamlessly visible
    private static final Map<String, List<String>> CATEGORY_GROUPS = Map.ofEntries(
        Map.entry("mobiles", List.of("Mobiles", "Mobiles and tablets")),
        Map.entry("mobiles and tablets", List.of("Mobiles", "Mobiles and tablets")),
        Map.entry("fashion", List.of("Men's and women's fashion", "Shirts", "Pants", "Footwear", "Accessories", "Watches and accessories")),
        Map.entry("men's and women's fashion", List.of("Men's and women's fashion", "Shirts", "Pants")),
        Map.entry("electronics", List.of("Electronics and laptops", "Mobile accessories", "Mobile Accessories")),
        Map.entry("electronics and laptops", List.of("Electronics and laptops")),
        Map.entry("mobile accessories", List.of("Mobile accessories", "Mobile Accessories")),
        Map.entry("grocery", List.of("Grocery, rice and pulses", "Snacks, chocolates and beverages", "Daily essentials", "Detergents and cleaning supplies")),
        Map.entry("beauty", List.of("Beauty and skincare", "Perfumes and personal care", "Health and hygiene")),
        Map.entry("home", List.of("Home and kitchen", "Home appliances", "Furniture", "Hardware and power tools")),
        Map.entry("watches and accessories", List.of("Watches and accessories", "Accessories"))
    );

    public List<Product> getProductsByCategory(String categoryName) {
        if (categoryName == null || categoryName.trim().isEmpty() || categoryName.equalsIgnoreCase("all")) {
            return productRepository.findAll();
        }
        String normalized = categoryName.trim().toLowerCase(Locale.ROOT);
        List<Product> all = productRepository.findAll();

        // Group alias match (e.g., "Mobiles" -> "Mobiles" + "Mobiles and Tablets")
        if (CATEGORY_GROUPS.containsKey(normalized)) {
            Set<String> groupNames = CATEGORY_GROUPS.get(normalized).stream()
                    .map(s -> s.toLowerCase(Locale.ROOT))
                    .collect(Collectors.toSet());
            return all.stream()
                    .filter(p -> p.getCategory() != null &&
                            groupNames.contains(p.getCategory().getCategoryName().toLowerCase(Locale.ROOT)))
                    .collect(Collectors.toList());
        }

        // Exact case-insensitive category match
        Optional<Category> categoryOpt = categoryRepository.findAll().stream()
                .filter(c -> c.getCategoryName() != null && c.getCategoryName().equalsIgnoreCase(categoryName.trim()))
                .findFirst();
        if (categoryOpt.isPresent()) {
            return productRepository.findByCategory_CategoryId(categoryOpt.get().getCategoryId());
        }

        // Return empty list rather than crashing frontend when a category is not yet seeded
        return Collections.emptyList();
    }

    public List<Product> filterProducts(
            String category,
            String subcategory,
            String brand,
            String search,
            BigDecimal minPrice,
            BigDecimal maxPrice,
            Boolean inStock,
            String sort
    ) {
        List<Product> products = new ArrayList<>(getProductsByCategory(category));

        if (subcategory != null && !subcategory.trim().isEmpty()) {
            String targetSub = subcategory.trim().toLowerCase(Locale.ROOT);
            products = products.stream()
                    .filter(p -> resolveSubcategory(p).toLowerCase(Locale.ROOT).equals(targetSub))
                    .collect(Collectors.toList());
        }

        if (brand != null && !brand.trim().isEmpty()) {
            String targetBrand = brand.trim().toLowerCase(Locale.ROOT);
            products = products.stream()
                    .filter(p -> resolveBrand(p).toLowerCase(Locale.ROOT).equals(targetBrand))
                    .collect(Collectors.toList());
        }

        if (search != null && !search.trim().isEmpty()) {
            String q = search.trim().toLowerCase(Locale.ROOT);
            products = products.stream()
                    .filter(p -> {
                        String name = safeLower(p.getName());
                        String desc = safeLower(p.getDescription());
                        String cat = p.getCategory() != null ? safeLower(p.getCategory().getCategoryName()) : "";
                        String sub = safeLower(resolveSubcategory(p));
                        String br = safeLower(resolveBrand(p));
                        return name.contains(q) || desc.contains(q) || cat.contains(q) || sub.contains(q) || br.contains(q);
                    })
                    .collect(Collectors.toList());
        }

        if (minPrice != null) {
            products = products.stream()
                    .filter(p -> p.getPrice() != null && p.getPrice().compareTo(minPrice) >= 0)
                    .collect(Collectors.toList());
        }

        if (maxPrice != null) {
            products = products.stream()
                    .filter(p -> p.getPrice() != null && p.getPrice().compareTo(maxPrice) <= 0)
                    .collect(Collectors.toList());
        }

        if (Boolean.TRUE.equals(inStock)) {
            products = products.stream()
                    .filter(p -> p.getStock() != null && p.getStock() > 0)
                    .collect(Collectors.toList());
        }

        String sortKey = sort == null ? "default" : sort.trim().toLowerCase(Locale.ROOT);
        switch (sortKey) {
            case "price_asc":
                products.sort(Comparator.comparing(Product::getPrice, Comparator.nullsLast(BigDecimal::compareTo)));
                break;
            case "price_desc":
                products.sort(Comparator.comparing(Product::getPrice, Comparator.nullsLast(BigDecimal::compareTo)).reversed());
                break;
            case "newest":
                products.sort(Comparator.comparing(
                        Product::getCreatedAt,
                        Comparator.nullsLast(Comparator.naturalOrder())
                ).reversed().thenComparing(Product::getProductId, Comparator.nullsLast(Comparator.reverseOrder())));
                break;
            default:
                break;
        }

        return products;
    }

    public List<String> getProductImages(Integer productId) {
        List<ProductImage> productImages = productImageRepository.findByProduct_ProductId(productId);
        List<String> imageUrls = new ArrayList<>();
        for (ProductImage image : productImages) {
            if (image.getImageUrl() != null && !image.getImageUrl().trim().isEmpty()) {
                imageUrls.add(image.getImageUrl().trim());
            }
        }
        return imageUrls;
    }

    public Map<String, Object> toProductMap(Product product) {
        Map<String, Object> productDetails = new HashMap<>();
        productDetails.put("product_id", product.getProductId());
        productDetails.put("name", product.getName());
        productDetails.put("description", product.getDescription());
        productDetails.put("price", product.getPrice());
        productDetails.put("stock", product.getStock());
        productDetails.put("category", product.getCategory() != null ? product.getCategory().getCategoryName() : "");
        productDetails.put("subcategory", resolveSubcategory(product));
        productDetails.put("brand", resolveBrand(product));
        productDetails.put("created_at", product.getCreatedAt() != null ? product.getCreatedAt().toString() : null);
        productDetails.put("images", getProductImages(product.getProductId()));
        return productDetails;
    }

    public Map<String, Object> getProductDetails(Integer productId) {
        Product product = productRepository.findById(productId)
                .orElseThrow(() -> new IllegalArgumentException("Product not found with ID: " + productId));

        Map<String, Object> response = new HashMap<>();
        response.put("product", toProductMap(product));

        List<Map<String, Object>> related = new ArrayList<>();
        if (product.getCategory() != null) {
            List<Product> siblings = productRepository.findByCategory_CategoryId(product.getCategory().getCategoryId());
            for (Product sib : siblings) {
                if (!sib.getProductId().equals(productId)) {
                    related.add(toProductMap(sib));
                    if (related.size() >= 8) break;
                }
            }
        }
        response.put("relatedProducts", related);
        return response;
    }

    public Map<String, Object> getFilterMetadata(String category) {
        List<Product> products = new ArrayList<>(getProductsByCategory(category));
        Set<String> subcategories = new TreeSet<>();
        Set<String> brands = new TreeSet<>();
        BigDecimal minPrice = null;
        BigDecimal maxPrice = null;

        for (Product p : products) {
            String sub = resolveSubcategory(p);
            if (!sub.isEmpty()) subcategories.add(sub);
            String br = resolveBrand(p);
            if (!br.isEmpty()) brands.add(br);
            if (p.getPrice() != null) {
                if (minPrice == null || p.getPrice().compareTo(minPrice) < 0) minPrice = p.getPrice();
                if (maxPrice == null || p.getPrice().compareTo(maxPrice) > 0) maxPrice = p.getPrice();
            }
        }

        Map<String, Object> meta = new HashMap<>();
        meta.put("categories", getAllCategoriesWithCounts());
        meta.put("subcategories", new ArrayList<>(subcategories));
        meta.put("brands", new ArrayList<>(brands));
        meta.put("minPrice", minPrice != null ? minPrice : BigDecimal.ZERO);
        meta.put("maxPrice", maxPrice != null ? maxPrice : BigDecimal.valueOf(200000));
        meta.put("totalProducts", products.size());
        return meta;
    }

    public List<Map<String, Object>> getAllCategoriesWithCounts() {
        List<Category> categories = categoryRepository.findAll();
        List<Product> allProducts = productRepository.findAll();

        Map<Integer, List<Product>> byCat = allProducts.stream()
                .filter(p -> p.getCategory() != null)
                .collect(Collectors.groupingBy(p -> p.getCategory().getCategoryId()));

        List<Map<String, Object>> result = new ArrayList<>();
        for (Category cat : categories) {
            List<Product> catProducts = byCat.getOrDefault(cat.getCategoryId(), Collections.emptyList());
            Set<String> subs = catProducts.stream()
                    .map(this::resolveSubcategory)
                    .filter(s -> !s.isEmpty())
                    .collect(Collectors.toCollection(TreeSet::new));

            Map<String, Object> entry = new HashMap<>();
            entry.put("category_id", cat.getCategoryId());
            entry.put("name", cat.getCategoryName());
            entry.put("productCount", catProducts.size());
            entry.put("subcategories", new ArrayList<>(subs));
            result.add(entry);
        }
        return result;
    }

    public String resolveBrand(Product p) {
        if (p.getBrand() != null && !p.getBrand().trim().isEmpty()) {
            return p.getBrand().trim();
        }
        String name = p.getName() == null ? "" : p.getName().trim();
        String[] knownBrands = {
            "Peter England", "Allen Solly", "Van Heusen", "Louis Philippe", "Roadster",
            "US Polo", "Levis", "Wrangler", "Raymond", "Mufti", "Pepe Jeans", "Flying Machine",
            "Lee", "iPhone", "Samsung", "OnePlus", "Google Pixel", "Redmi", "Vivo", "OPPO",
            "Realme", "Motorola", "Nothing", "Apple"
        };
        for (String kb : knownBrands) {
            if (name.toLowerCase(Locale.ROOT).startsWith(kb.toLowerCase(Locale.ROOT))) {
                return kb.equals("iPhone") ? "Apple" : kb.equals("Google Pixel") ? "Google" : kb;
            }
        }
        return "";
    }

    public String resolveSubcategory(Product p) {
        if (p.getSubcategory() != null && !p.getSubcategory().trim().isEmpty()) {
            return p.getSubcategory().trim();
        }
        String cat = p.getCategory() != null ? p.getCategory().getCategoryName() : "";
        String name = p.getName() == null ? "" : p.getName();
        if (cat.equalsIgnoreCase("Shirts")) return "Formal Shirts";
        if (cat.equalsIgnoreCase("Pants")) {
            for (String kind : List.of("Relaxed Fit Pants", "Formal Trousers", "Cotton Chinos", "Cargo Pants", "Slim Fit Jeans")) {
                if (name.endsWith(kind)) return kind;
            }
            return "Trousers";
        }
        if (cat.equalsIgnoreCase("Mobiles")) return "Smartphones";
        if (cat.equalsIgnoreCase("Accessories") || cat.equalsIgnoreCase("Mobile Accessories")) {
            return name.contains(" - ") ? name.split(" - ")[0].trim() : cat;
        }
        return "";
    }

    private String safeLower(String s) {
        return s == null ? "" : s.toLowerCase(Locale.ROOT);
    }
}
