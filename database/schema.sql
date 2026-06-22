-- ============================================================
-- Location-Based Product Recommendation System
-- PostgreSQL Database Schema
-- ============================================================

-- Clean slate (drop in reverse dependency order)
DROP TABLE IF EXISTS delivery_service CASCADE;
DROP TABLE IF EXISTS users CASCADE;
DROP TABLE IF EXISTS products CASCADE;
DROP TABLE IF EXISTS warehouses CASCADE;


-- ============================================================
-- 1. PRODUCTS
-- Master product catalog
-- ============================================================
CREATE TABLE products (
    product_id    SERIAL       PRIMARY KEY,
    product_name  VARCHAR(200) NOT NULL,
    category      VARCHAR(100) NOT NULL,
    brand         VARCHAR(100) NOT NULL,
    price         DECIMAL(10,2) NOT NULL CHECK (price > 0),
    rating        DECIMAL(2,1)  NOT NULL CHECK (rating >= 0 AND rating <= 5)
);

-- Index for fast category & brand filtering
CREATE INDEX idx_products_category ON products (category);
CREATE INDEX idx_products_brand    ON products (brand);


-- ============================================================
-- 2. WAREHOUSES
-- Physical fulfillment locations
-- ============================================================
CREATE TABLE warehouses (
    warehouse_id   SERIAL       PRIMARY KEY,
    warehouse_name VARCHAR(200) NOT NULL,
    city           VARCHAR(100) NOT NULL,
    state          VARCHAR(100) NOT NULL,
    pincode        VARCHAR(10)  NOT NULL
);

-- Index for pincode-based proximity queries
CREATE INDEX idx_warehouses_pincode ON warehouses (pincode);
CREATE INDEX idx_warehouses_city    ON warehouses (city);
CREATE INDEX idx_warehouses_state   ON warehouses (state);


-- ============================================================
-- 3. DELIVERY_SERVICE
-- Maps which product is deliverable from which warehouse
-- ============================================================
CREATE TABLE delivery_service (
    id           SERIAL  PRIMARY KEY,
    product_id   INT     NOT NULL REFERENCES products(product_id)   ON DELETE CASCADE,
    warehouse_id INT     NOT NULL REFERENCES warehouses(warehouse_id) ON DELETE CASCADE,
    deliverable  BOOLEAN NOT NULL DEFAULT FALSE,

    -- Each product-warehouse pair must be unique
    CONSTRAINT uq_product_warehouse UNIQUE (product_id, warehouse_id)
);

-- Indexes for the two most common query patterns
CREATE INDEX idx_delivery_product   ON delivery_service (product_id);
CREATE INDEX idx_delivery_warehouse ON delivery_service (warehouse_id);
-- Partial index: quickly find deliverable entries
CREATE INDEX idx_delivery_active    ON delivery_service (product_id, warehouse_id) WHERE deliverable = TRUE;


-- ============================================================
-- 4. USERS
-- Customer profiles with location info
-- ============================================================
CREATE TABLE users (
    user_id   SERIAL       PRIMARY KEY,
    user_name VARCHAR(150) NOT NULL,
    location  VARCHAR(200) NOT NULL,
    pincode   VARCHAR(10)  NOT NULL
);

CREATE INDEX idx_users_pincode ON users (pincode);
