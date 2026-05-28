-- Day 1: Analytics queries (minimum 6; expand to 12+ on Day 4)
-- Run in DB Browser or via python/setup_database.py exports

-- 1) Daily sales (forecast input)
SELECT
    order_date AS sale_date,
    COUNT(DISTINCT order_id) AS order_count,
    SUM(price) AS daily_revenue,
    SUM(freight_value) AS daily_freight
FROM sales_fact
GROUP BY order_date
ORDER BY order_date;

-- 2) Monthly revenue
SELECT
    strftime('%Y-%m', order_date) AS year_month,
    COUNT(DISTINCT order_id) AS order_count,
    SUM(price) AS monthly_revenue
FROM sales_fact
GROUP BY strftime('%Y-%m', order_date)
ORDER BY year_month;

-- 3) Revenue by category
SELECT
    product_category,
    COUNT(*) AS line_items,
    SUM(price) AS revenue
FROM sales_fact
GROUP BY product_category
ORDER BY revenue DESC;

-- 4) Revenue by region (customer state)
SELECT
    customer_state,
    COUNT(DISTINCT order_id) AS orders,
    SUM(price) AS revenue
FROM sales_fact
GROUP BY customer_state
ORDER BY revenue DESC;

-- 5) Average order value (overall and by month)
SELECT
    strftime('%Y-%m', order_date) AS year_month,
    SUM(price) * 1.0 / COUNT(DISTINCT order_id) AS avg_order_value
FROM sales_fact
GROUP BY strftime('%Y-%m', order_date)
ORDER BY year_month;

-- 6) Top 10 products by revenue
SELECT
    product_id,
    COUNT(*) AS times_sold,
    SUM(price) AS revenue
FROM sales_fact
GROUP BY product_id
ORDER BY revenue DESC
LIMIT 10;

-- 7) Customer repeat rate
SELECT
    COUNT(DISTINCT customer_unique_id) AS total_customers,
    SUM(CASE WHEN order_count > 1 THEN 1 ELSE 0 END) AS repeat_customers,
    ROUND(
        100.0 * SUM(CASE WHEN order_count > 1 THEN 1 ELSE 0 END)
        / COUNT(DISTINCT customer_unique_id),
        2
    ) AS repeat_rate_pct
FROM (
    SELECT customer_unique_id, COUNT(DISTINCT order_id) AS order_count
    FROM sales_fact
    GROUP BY customer_unique_id
);

-- 8) Revenue by payment type
SELECT
    payment_type,
    COUNT(DISTINCT order_id) AS orders,
    SUM(price) AS revenue
FROM sales_fact
GROUP BY payment_type
ORDER BY revenue DESC;

-- 9) Average delivery time by state
SELECT
    customer_state,
    ROUND(AVG(delivery_time_days), 1) AS avg_delivery_days,
    COUNT(*) AS line_items
FROM sales_fact
WHERE delivery_time_days IS NOT NULL
GROUP BY customer_state
ORDER BY avg_delivery_days DESC;

-- 10) Month-over-month revenue growth %
WITH monthly AS (
    SELECT
        strftime('%Y-%m', order_date) AS year_month,
        SUM(price) AS revenue
    FROM sales_fact
    GROUP BY strftime('%Y-%m', order_date)
)
SELECT
    year_month,
    revenue,
    ROUND(
        100.0 * (revenue - LAG(revenue) OVER (ORDER BY year_month))
        / LAG(revenue) OVER (ORDER BY year_month),
        2
    ) AS mom_growth_pct
FROM monthly
ORDER BY year_month;

-- 11) Weekend vs weekday sales
SELECT
    CASE
        WHEN CAST(strftime('%w', order_date) AS INTEGER) IN (0, 6) THEN 'weekend'
        ELSE 'weekday'
    END AS day_type,
    COUNT(DISTINCT order_id) AS orders,
    SUM(price) AS revenue
FROM sales_fact
GROUP BY day_type;

-- 12) Top category by state (top 5 state-category pairs)
SELECT
    customer_state,
    product_category,
    SUM(price) AS revenue
FROM sales_fact
GROUP BY customer_state, product_category
ORDER BY revenue DESC
LIMIT 5;
