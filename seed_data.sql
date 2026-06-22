-- ============================================================
-- Location-Based Product Recommendation System
-- Sample Seed Data
-- ============================================================
-- Run AFTER schema.sql


-- ============================================================
-- PRODUCTS  (20 products across 5 categories)
-- ============================================================
INSERT INTO products (product_name, category, brand, price, rating) VALUES
    -- Electronics
    ('iPhone 15 Pro',               'Electronics', 'Apple',     134900.00, 4.7),
    ('Galaxy S24 Ultra',            'Electronics', 'Samsung',   129999.00, 4.6),
    ('OnePlus 12',                  'Electronics', 'OnePlus',    64999.00, 4.5),
    ('Pixel 8 Pro',                 'Electronics', 'Google',     97999.00, 4.4),

    -- Laptops
    ('MacBook Air M3',              'Laptops',     'Apple',     114900.00, 4.8),
    ('ThinkPad X1 Carbon Gen 11',   'Laptops',     'Lenovo',    154990.00, 4.5),
    ('Dell XPS 15',                 'Laptops',     'Dell',      149990.00, 4.6),
    ('HP Spectre x360',             'Laptops',     'HP',        139999.00, 4.3),

    -- Clothing
    ('Men''s Slim Fit Shirt',       'Clothing',    'Levi''s',     2499.00, 4.2),
    ('Women''s Kurta Set',          'Clothing',    'Biba',        1899.00, 4.4),
    ('Denim Jacket',                'Clothing',    'H&M',         3499.00, 4.1),
    ('Cotton Chinos',               'Clothing',    'Allen Solly', 2199.00, 4.0),

    -- Home Appliances
    ('Smart Air Purifier',          'Home Appliances', 'Dyson',    42990.00, 4.6),
    ('Instant Pot Duo 7-in-1',      'Home Appliances', 'Instant Pot', 8999.00, 4.5),
    ('Robot Vacuum Cleaner',        'Home Appliances', 'iRobot',   34999.00, 4.3),
    ('Water Purifier RO+UV',        'Home Appliances', 'Kent',     18500.00, 4.4),

    -- Books
    ('Atomic Habits',               'Books',       'Penguin',      499.00, 4.8),
    ('The Psychology of Money',     'Books',       'Harper',       399.00, 4.7),
    ('Clean Code',                  'Books',       'Pearson',      3299.00, 4.6),
    ('System Design Interview',     'Books',       'Educative',    2999.00, 4.5);


-- ============================================================
-- WAREHOUSES  (10 warehouses across major Indian cities)
-- ============================================================
INSERT INTO warehouses (warehouse_name, city, state, pincode) VALUES
    ('Mumbai Central Hub',      'Mumbai',     'Maharashtra',   '400001'),
    ('Delhi North Warehouse',   'New Delhi',  'Delhi',         '110001'),
    ('Bangalore Tech Hub',      'Bengaluru',  'Karnataka',     '560001'),
    ('Hyderabad Logistics',     'Hyderabad',  'Telangana',     '500001'),
    ('Chennai South Centre',    'Chennai',    'Tamil Nadu',    '600001'),
    ('Pune Distribution Hub',   'Pune',       'Maharashtra',   '411001'),
    ('Kolkata East Warehouse',  'Kolkata',    'West Bengal',   '700001'),
    ('Jaipur Warehouse',        'Jaipur',     'Rajasthan',     '302001'),
    ('Ahmedabad West Hub',      'Ahmedabad',  'Gujarat',       '380001'),
    ('Lucknow Central',         'Lucknow',    'Uttar Pradesh', '226001');


-- ============================================================
-- DELIVERY_SERVICE  (product ↔ warehouse deliverability map)
-- Simulates realistic partial coverage:
--   • Popular products → available at most warehouses
--   • Niche products  → available at fewer warehouses
--   • Some routes are explicitly non-deliverable (FALSE)
-- ============================================================
INSERT INTO delivery_service (product_id, warehouse_id, deliverable) VALUES
    -- iPhone 15 Pro (product 1) — wide coverage
    (1,  1, TRUE),  (1,  2, TRUE),  (1,  3, TRUE),  (1,  4, TRUE),
    (1,  5, TRUE),  (1,  6, FALSE), (1,  7, FALSE), (1,  8, FALSE),

    -- Galaxy S24 Ultra (product 2)
    (2,  1, TRUE),  (2,  2, TRUE),  (2,  3, TRUE),  (2,  5, TRUE),
    (2,  7, TRUE),  (2,  4, FALSE), (2,  6, FALSE),

    -- OnePlus 12 (product 3)
    (3,  2, TRUE),  (3,  3, TRUE),  (3,  4, TRUE),  (3,  6, TRUE),
    (3,  1, FALSE), (3,  5, FALSE),

    -- Pixel 8 Pro (product 4) — limited coverage
    (4,  3, TRUE),  (4,  2, TRUE),
    (4,  1, FALSE), (4,  4, FALSE), (4,  5, FALSE),

    -- MacBook Air M3 (product 5)
    (5,  1, TRUE),  (5,  2, TRUE),  (5,  3, TRUE),  (5,  4, TRUE),
    (5,  5, TRUE),  (5,  6, TRUE),

    -- ThinkPad X1 Carbon (product 6)
    (6,  1, TRUE),  (6,  2, TRUE),  (6,  3, TRUE),
    (6,  4, FALSE), (6,  5, FALSE),

    -- Dell XPS 15 (product 7)
    (7,  2, TRUE),  (7,  3, TRUE),  (7,  6, TRUE),  (7,  9, TRUE),
    (7,  1, FALSE),

    -- HP Spectre x360 (product 8)
    (8,  1, TRUE),  (8,  4, TRUE),  (8,  5, TRUE),
    (8,  2, FALSE), (8,  3, FALSE),

    -- Men's Slim Fit Shirt (product 9)
    (9,  1, TRUE),  (9,  2, TRUE),  (9,  3, TRUE),  (9,  4, TRUE),
    (9,  5, TRUE),  (9,  6, TRUE),  (9,  7, TRUE),  (9,  8, TRUE),

    -- Women's Kurta Set (product 10)
    (10, 1, TRUE),  (10, 2, TRUE),  (10, 4, TRUE),  (10, 8, TRUE),
    (10, 3, FALSE), (10, 5, FALSE),

    -- Denim Jacket (product 11)
    (11, 2, TRUE),  (11, 3, TRUE),  (11, 7, TRUE),
    (11, 1, FALSE), (11, 4, FALSE),

    -- Cotton Chinos (product 12)
    (12, 1, TRUE),  (12, 6, TRUE),  (12, 9, TRUE),
    (12, 2, FALSE),

    -- Smart Air Purifier (product 13) — premium, limited
    (13, 1, TRUE),  (13, 2, TRUE),  (13, 3, TRUE),
    (13, 4, FALSE), (13, 5, FALSE), (13, 6, FALSE),

    -- Instant Pot (product 14)
    (14, 1, TRUE),  (14, 2, TRUE),  (14, 3, TRUE),  (14, 4, TRUE),
    (14, 5, TRUE),  (14, 6, TRUE),  (14, 7, TRUE),

    -- Robot Vacuum Cleaner (product 15)
    (15, 1, TRUE),  (15, 3, TRUE),
    (15, 2, FALSE), (15, 4, FALSE), (15, 5, FALSE),

    -- Water Purifier (product 16)
    (16, 1, TRUE),  (16, 2, TRUE),  (16, 4, TRUE),  (16, 5, TRUE),
    (16, 7, TRUE),  (16, 8, TRUE),  (16, 10, TRUE),

    -- Atomic Habits (product 17) — books ship everywhere
    (17, 1, TRUE),  (17, 2, TRUE),  (17, 3, TRUE),  (17, 4, TRUE),
    (17, 5, TRUE),  (17, 6, TRUE),  (17, 7, TRUE),  (17, 8, TRUE),
    (17, 9, TRUE),  (17, 10, TRUE),

    -- The Psychology of Money (product 18)
    (18, 1, TRUE),  (18, 2, TRUE),  (18, 3, TRUE),  (18, 4, TRUE),
    (18, 5, TRUE),  (18, 7, TRUE),  (18, 9, TRUE),

    -- Clean Code (product 19)
    (19, 2, TRUE),  (19, 3, TRUE),  (19, 6, TRUE),
    (19, 1, FALSE), (19, 4, FALSE),

    -- System Design Interview (product 20) — very limited
    (20, 3, TRUE),  (20, 2, TRUE),
    (20, 1, FALSE), (20, 4, FALSE), (20, 5, FALSE);


-- ============================================================
-- USERS  (15 sample users across different pincodes)
-- ============================================================
INSERT INTO users (user_name, location, pincode) VALUES
    ('Aarav Sharma',     'Andheri West, Mumbai',      '400053'),
    ('Priya Patel',      'Koramangala, Bengaluru',     '560034'),
    ('Rohan Gupta',      'Connaught Place, New Delhi', '110001'),
    ('Sneha Iyer',       'T. Nagar, Chennai',          '600017'),
    ('Vikram Singh',     'Banjara Hills, Hyderabad',   '500034'),
    ('Anjali Deshmukh',  'Kothrud, Pune',              '411038'),
    ('Arjun Mehta',      'Salt Lake, Kolkata',         '700091'),
    ('Kavya Reddy',      'Madhapur, Hyderabad',        '500081'),
    ('Rahul Joshi',      'Vaishali Nagar, Jaipur',     '302021'),
    ('Meera Nair',       'Ernakulam, Kochi',           '682011'),
    ('Siddharth Verma',  'Gomti Nagar, Lucknow',       '226010'),
    ('Pooja Agarwal',    'C.G. Road, Ahmedabad',       '380006'),
    ('Karthik Rajan',    'Adyar, Chennai',             '600020'),
    ('Divya Kapoor',     'Dwarka, New Delhi',          '110075'),
    ('Amit Tiwari',      'Arera Colony, Bhopal',       '462016');
