package com.example.demo.service;

import com.example.demo.entity.Product;
import com.example.demo.entity.User;
import com.example.demo.entity.WishlistItem;
import com.example.demo.repository.ProductRepository;
import com.example.demo.repository.WishlistRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.*;

@Service
public class WishlistService {

    @Autowired
    private WishlistRepository wishlistRepository;

    @Autowired
    private ProductRepository productRepository;

    @Autowired
    private ProductService productService;

    public Map<String, Object> getWishlistForUser(User user) {
        List<WishlistItem> items = wishlistRepository.findByUser_UserIdOrderByCreatedAtDesc(user.getUserId());
        List<Map<String, Object>> products = new ArrayList<>();
        List<Integer> productIds = new ArrayList<>();

        for (WishlistItem item : items) {
            Product product = item.getProduct();
            if (product != null) {
                productIds.add(product.getProductId());
                products.add(productService.toProductMap(product));
            }
        }

        Map<String, Object> response = new HashMap<>();
        response.put("username", user.getUsername());
        response.put("products", products);
        response.put("productIds", productIds);
        return response;
    }

    @Transactional
    public Map<String, Object> addToWishlist(User user, Integer productId) {
        Product product = productRepository.findById(productId)
                .orElseThrow(() -> new IllegalArgumentException("Product not found with ID: " + productId));

        Optional<WishlistItem> existing = wishlistRepository.findByUser_UserIdAndProduct_ProductId(user.getUserId(), productId);
        if (existing.isEmpty()) {
            wishlistRepository.save(new WishlistItem(user, product));
        }

        return getWishlistForUser(user);
    }

    @Transactional
    public Map<String, Object> removeFromWishlist(User user, Integer productId) {
        wishlistRepository.deleteByUser_UserIdAndProduct_ProductId(user.getUserId(), productId);
        return getWishlistForUser(user);
    }
}
