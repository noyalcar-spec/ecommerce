-- Day 1: Core table definitions (loaded from CSV via python/setup_database.py)
-- Raw CSVs live in the project root folder.

-- Tables created by import:
--   orders, order_items, products, customers, payments, category_translation

-- Verify row counts after import:
SELECT 'orders' AS table_name, COUNT(*) AS row_count FROM orders
UNION ALL SELECT 'order_items', COUNT(*) FROM order_items
UNION ALL SELECT 'products', COUNT(*) FROM products
UNION ALL SELECT 'customers', COUNT(*) FROM customers
UNION ALL SELECT 'payments', COUNT(*) FROM payments
UNION ALL SELECT 'category_translation', COUNT(*) FROM category_translation;
