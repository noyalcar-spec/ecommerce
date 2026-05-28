-- Day 1: Sales fact view (one row per delivered order line item)
-- Run after CSV import. Recreated by python/setup_database.py

DROP VIEW IF EXISTS sales_fact;

CREATE VIEW sales_fact AS
SELECT
    o.order_id,
    DATE(o.order_purchase_timestamp) AS order_date,
    o.order_status,
    c.customer_id,
    c.customer_unique_id,
    c.customer_city,
    c.customer_state,
    c.customer_zip_code_prefix,
    oi.order_item_id,
    oi.product_id,
    oi.seller_id,
    COALESCE(ct.product_category_name_english, p.product_category_name, 'unknown') AS product_category,
    p.product_category_name AS product_category_pt,
    oi.price,
    1 AS quantity,
    oi.price AS total_revenue,
    oi.freight_value,
    pay.payment_type,
    CASE
        WHEN o.order_delivered_customer_date IS NOT NULL
             AND TRIM(o.order_delivered_customer_date) != ''
        THEN CAST(
            julianday(o.order_delivered_customer_date)
            - julianday(o.order_purchase_timestamp) AS INTEGER
        )
        ELSE NULL
    END AS delivery_time_days
FROM order_items oi
INNER JOIN orders o ON oi.order_id = o.order_id
INNER JOIN products p ON oi.product_id = p.product_id
LEFT JOIN category_translation ct
    ON p.product_category_name = ct.product_category_name
INNER JOIN customers c ON o.customer_id = c.customer_id
LEFT JOIN (
    SELECT p.order_id, p.payment_type
    FROM payments p
    INNER JOIN (
        SELECT order_id, MIN(payment_sequential) AS min_seq
        FROM payments
        GROUP BY order_id
    ) first_pay
        ON p.order_id = first_pay.order_id
        AND p.payment_sequential = first_pay.min_seq
) pay ON o.order_id = pay.order_id
WHERE o.order_status = 'delivered';

-- Quick validation
SELECT COUNT(*) AS sales_fact_rows FROM sales_fact;
