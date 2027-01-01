package com.example.demo;

import com.example.demo.entity.Category;
import com.example.demo.entity.Product;
import com.example.demo.repository.CategoryRepository;
import com.example.demo.repository.ProductImageRepository;
import com.example.demo.repository.ProductRepository;
import com.example.demo.service.ProductService;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.util.List;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.when;

@ExtendWith(MockitoExtension.class)
class ProductServiceTest {

    @Mock
    private ProductRepository productRepository;

    @Mock
    private ProductImageRepository productImageRepository;

    @Mock
    private CategoryRepository categoryRepository;

    @InjectMocks
    private ProductService productService;

    private Category legacyMobiles;
    private Category mobilesAndTablets;
    private Category shirts;
    private Product iphone;
    private Product tablet;
    private Product shirt;

    @BeforeEach
    void setUp() {
        legacyMobiles = new Category(4, "Mobiles");
        mobilesAndTablets = new Category(12, "Mobiles and Tablets");
        shirts = new Category(1, "Shirts");

        iphone = new Product(
                190, "iPhone 16 Pro - Black", "Flagship smartphone",
                new BigDecimal("119900.00"), 10, legacyMobiles,
                LocalDateTime.of(2026, 1, 10, 10, 0),
                LocalDateTime.of(2026, 1, 10, 10, 0)
        );
        tablet = new Product(
                401, "Apple iPad 10th Gen", "10.9-inch tablet",
                new BigDecimal("33900.00"), 0, mobilesAndTablets,
                LocalDateTime.of(2026, 5, 1, 10, 0),
                LocalDateTime.of(2026, 5, 1, 10, 0)
        );
        shirt = new Product(
                1, "Peter England Maroon Shirt", "Cotton formal shirt",
                new BigDecimal("1499.00"), 25, shirts,
                LocalDateTime.of(2025, 12, 1, 10, 0),
                LocalDateTime.of(2025, 12, 1, 10, 0)
        );
    }

    @Test
    void mobilesGroupRestoresLegacyAndExpandedProducts() {
        when(productRepository.findAll()).thenReturn(List.of(iphone, tablet, shirt));
        List<Product> result = productService.getProductsByCategory("Mobiles");
        assertEquals(2, result.size());
        assertTrue(result.contains(iphone));
        assertTrue(result.contains(tablet));
    }

    @Test
    void filtersBySearchBrandPriceAndAvailability() {
        when(productRepository.findAll()).thenReturn(List.of(iphone, tablet, shirt));

        List<Product> byBrand = productService.filterProducts(null, null, "Apple", null, null, null, false, "price_asc");
        assertEquals(2, byBrand.size());
        assertEquals(tablet.getProductId(), byBrand.get(0).getProductId());

        List<Product> inStockOnly = productService.filterProducts("Mobiles", null, null, null, null, null, true, "default");
        assertEquals(1, inStockOnly.size());
        assertEquals(iphone.getProductId(), inStockOnly.get(0).getProductId());

        List<Product> byPriceRange = productService.filterProducts(null, null, null, null,
                new BigDecimal("1000"), new BigDecimal("5000"), false, "default");
        assertEquals(1, byPriceRange.size());
        assertEquals(shirt.getProductId(), byPriceRange.get(0).getProductId());
    }

    @Test
    void infersBrandAndSubcategoryForLegacyRows() {
        assertEquals("Apple", productService.resolveBrand(iphone));
        assertEquals("Smartphones", productService.resolveSubcategory(iphone));
        assertEquals("Peter England", productService.resolveBrand(shirt));
        assertEquals("Formal Shirts", productService.resolveSubcategory(shirt));
    }

    @Test
    void sortByNewestOrdersMostRecentFirst() {
        when(productRepository.findAll()).thenReturn(List.of(shirt, iphone, tablet));
        List<Product> sorted = productService.filterProducts(null, null, null, null, null, null, false, "newest");
        assertEquals(tablet.getProductId(), sorted.get(0).getProductId());
        assertEquals(iphone.getProductId(), sorted.get(1).getProductId());
        assertEquals(shirt.getProductId(), sorted.get(2).getProductId());
    }

    @Test
    void unknownCategoryReturnsEmptyListSafely() {
        when(productRepository.findAll()).thenReturn(List.of(iphone, shirt));
        when(categoryRepository.findAll()).thenReturn(List.of(legacyMobiles, shirts));
        List<Product> result = productService.getProductsByCategory("NonExistentCategory");
        assertTrue(result.isEmpty());
    }
}
