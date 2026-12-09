-- 1. Reconciliation Check
SELECT COUNT(*) AS oracle_row_count,
       ROUND(SUM(sales_amount), 2) AS oracle_total_sales
FROM fact_sales;

-- 2. Regional & Category Performance (JOIN + GROUP BY + Window Functions)
SELECT
    r.region_name,
    p.category,
    COUNT(DISTINCT f.order_id) AS total_orders,
    ROUND(SUM(f.sales_amount), 2) AS total_sales,
    RANK() OVER (ORDER BY SUM(f.sales_amount) DESC) AS sales_rank,
    ROUND(100 * SUM(f.sales_amount) / SUM(SUM(f.sales_amount)) OVER (), 2) AS pct_of_total
FROM fact_sales f
JOIN dim_regions r  ON f.region_id = r.region_id
JOIN dim_products p ON f.product_id = p.product_id
GROUP BY r.region_name, p.category;

-- 3. Monthly Sales Trend & Month-over-Month (MoM) Growth
WITH monthly_sales AS (
    SELECT
        TRUNC(order_date, 'MM') AS sales_month,
        ROUND(SUM(sales_amount), 2) AS monthly_total
    FROM fact_sales
    GROUP BY TRUNC(order_date, 'MM')
)
SELECT
    sales_month,
    monthly_total,
    LAG(monthly_total) OVER (ORDER BY sales_month) AS prev_month_total,
    ROUND(
        (monthly_total - LAG(monthly_total) OVER (ORDER BY sales_month))
        / NULLIF(LAG(monthly_total) OVER (ORDER BY sales_month), 0) * 100, 2
    ) AS mom_growth_pct
FROM monthly_sales
ORDER BY sales_month;

-- 4. Top 3 Customers per Region (PARTITION BY Window Function)
SELECT *
FROM (
    SELECT
        r.region_name,
        c.customer_name,
        ROUND(SUM(f.sales_amount), 2) AS customer_sales,
        DENSE_RANK() OVER (PARTITION BY r.region_name ORDER BY SUM(f.sales_amount) DESC) AS rnk
    FROM fact_sales f
    JOIN dim_regions r   ON f.region_id = r.region_id
    JOIN dim_customers c ON f.customer_id = c.customer_id
    GROUP BY r.region_name, c.customer_name
)
WHERE rnk <= 3;

-- 5. Power BI View
CREATE OR REPLACE VIEW vw_sales_dashboard AS
SELECT
    f.sales_id,
    f.order_id,
    f.order_date,
    f.ship_date,
    f.ship_mode,
    c.customer_id,
    c.customer_name,
    c.segment,
    r.region_name,
    f.state,
    f.city,
    p.product_id,
    p.category,
    p.sub_category,
    p.product_name,
    f.sales_amount
FROM fact_sales f
JOIN dim_regions r   ON f.region_id = r.region_id
JOIN dim_customers c ON f.customer_id = c.customer_id
JOIN dim_products p  ON f.product_id = p.product_id;