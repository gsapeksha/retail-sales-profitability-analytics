-- ============================================================================
-- Script      : SQL/05_business_analysis.sql
-- Phase       : Phase 3 - Retail Business Analysis Queries (MySQL 8.0+)
-- Project     : Retail Sales, Revenue & Profitability Analytics
-- Table       : retail_analytics.orders (9,994 line items; 5,009 distinct orders)
--
-- IMPORTANT ANALYTICAL RULES APPLIED THROUGHOUT:
--   1. Distinct orders are counted with COUNT(DISTINCT `Order ID`), never COUNT(*).
--   2. Average Order Value (AOV) = SUM(`Sales`) / COUNT(DISTINCT `Order ID`).
--      (AVG(`Sales`) is average line-item value, NOT average order value.)
--   3. Negative `Profit` values represent genuine unprofitable transactions
--      and are never excluded as invalid data.
--   4. Both flagged business-duplicate rows (Row ID 3406 & 3407) remain
--      included pending business validation.
-- ============================================================================

USE retail_analytics;

-- ----------------------------------------------------------------------------
-- Query 1: Overall Sales and Profit
-- Business Question: What is the overall revenue, profitability, order volume,
--                    unit volume, profit margin, and average order value?
-- SQL Concepts: SELECT, Aggregate Functions (SUM, COUNT DISTINCT, AVG),
--               Arithmetic KPI Ratios, NULLIF
-- ----------------------------------------------------------------------------
SELECT
    COUNT(*)                                                    AS total_line_items,
    COUNT(DISTINCT `Order ID`)                                  AS total_orders,
    COUNT(DISTINCT `Customer ID`)                               AS total_customers,
    SUM(`Quantity`)                                             AS total_units_sold,
    ROUND(SUM(`Sales`), 2)                                      AS total_sales,
    ROUND(SUM(`Profit`), 2)                                     AS total_profit,
    ROUND((SUM(`Profit`) / NULLIF(SUM(`Sales`), 0)) * 100, 2)   AS profit_margin_pct,
    ROUND(SUM(`Sales`) / NULLIF(COUNT(DISTINCT `Order ID`), 0), 2) AS avg_order_value,
    ROUND(AVG(`Sales`), 2)                                      AS avg_line_item_sales,
    ROUND(AVG(`Discount`) * 100, 2)                             AS avg_discount_pct
FROM orders;


-- ----------------------------------------------------------------------------
-- Query 2: Sales and Profit by Category
-- Business Question: How do revenue, profit, profit margin, and share of total
--                    sales compare across product categories?
-- SQL Concepts: SELECT, GROUP BY, ORDER BY, Aggregate Functions, Scalar Subquery
-- ----------------------------------------------------------------------------
SELECT
    `Category`,
    COUNT(*)                                                    AS line_items,
    COUNT(DISTINCT `Order ID`)                                  AS distinct_orders,
    SUM(`Quantity`)                                             AS units_sold,
    ROUND(SUM(`Sales`), 2)                                      AS total_sales,
    ROUND(
        (SUM(`Sales`) / NULLIF((SELECT SUM(`Sales`) FROM orders), 0)) * 100,
        2
    )                                                           AS sales_share_pct,
    ROUND(SUM(`Profit`), 2)                                     AS total_profit,
    ROUND((SUM(`Profit`) / NULLIF(SUM(`Sales`), 0)) * 100, 2)   AS profit_margin_pct,
    ROUND(AVG(`Discount`) * 100, 2)                             AS avg_discount_pct
FROM orders
GROUP BY `Category`
ORDER BY total_sales DESC;


-- ----------------------------------------------------------------------------
-- Query 3: Sales and Profit by Sub-Category
-- Business Question: Which sub-categories drive profitability and which ones
--                    erode margins or generate net losses?
-- SQL Concepts: SELECT, GROUP BY, ORDER BY, Aggregate Functions, CASE
-- ----------------------------------------------------------------------------
SELECT
    `Category`,
    `Sub-Category`,
    COUNT(*)                                                    AS line_items,
    COUNT(DISTINCT `Order ID`)                                  AS distinct_orders,
    SUM(`Quantity`)                                             AS units_sold,
    ROUND(SUM(`Sales`), 2)                                      AS total_sales,
    ROUND(SUM(`Profit`), 2)                                     AS total_profit,
    ROUND((SUM(`Profit`) / NULLIF(SUM(`Sales`), 0)) * 100, 2)   AS profit_margin_pct,
    ROUND(AVG(`Discount`) * 100, 2)                             AS avg_discount_pct,
    SUM(CASE WHEN `Profit` < 0 THEN 1 ELSE 0 END)               AS loss_making_lines
FROM orders
GROUP BY `Category`, `Sub-Category`
ORDER BY total_profit DESC;


-- ----------------------------------------------------------------------------
-- Query 4: Regional Sales Performance
-- Business Question: How do sales, profit, margin, customer reach, and order
--                    size vary across the 4 US sales regions?
-- SQL Concepts: SELECT, GROUP BY, ORDER BY, Aggregate Functions, Scalar Subquery
-- ----------------------------------------------------------------------------
SELECT
    `Region`,
    COUNT(DISTINCT `State`)                                     AS states_covered,
    COUNT(DISTINCT `Customer ID`)                               AS distinct_customers,
    COUNT(DISTINCT `Order ID`)                                  AS distinct_orders,
    ROUND(SUM(`Sales`), 2)                                      AS total_sales,
    ROUND(
        (SUM(`Sales`) / NULLIF((SELECT SUM(`Sales`) FROM orders), 0)) * 100,
        2
    )                                                           AS sales_share_pct,
    ROUND(SUM(`Profit`), 2)                                     AS total_profit,
    ROUND((SUM(`Profit`) / NULLIF(SUM(`Sales`), 0)) * 100, 2)   AS profit_margin_pct,
    ROUND(SUM(`Sales`) / NULLIF(COUNT(DISTINCT `Order ID`), 0), 2) AS avg_order_value
FROM orders
GROUP BY `Region`
ORDER BY total_sales DESC;


-- ----------------------------------------------------------------------------
-- Query 5: Monthly and Yearly Sales Trends
-- Business Question: How have sales, profit, and order volume evolved by year
--                    and month, and what seasonal peaks occur?
-- SQL Concepts: SELECT, Date Functions (YEAR, MONTH, DATE_FORMAT), GROUP BY,
--               ORDER BY, Aggregate Functions
-- ----------------------------------------------------------------------------
-- 5a. Yearly summary
SELECT
    YEAR(`Order Date`)                                          AS order_year,
    COUNT(DISTINCT `Order ID`)                                  AS distinct_orders,
    SUM(`Quantity`)                                             AS units_sold,
    ROUND(SUM(`Sales`), 2)                                      AS total_sales,
    ROUND(SUM(`Profit`), 2)                                     AS total_profit,
    ROUND((SUM(`Profit`) / NULLIF(SUM(`Sales`), 0)) * 100, 2)   AS profit_margin_pct
FROM orders
GROUP BY YEAR(`Order Date`)
ORDER BY order_year;

-- 5b. Monthly granularity across all years
SELECT
    YEAR(`Order Date`)                                          AS order_year,
    MONTH(`Order Date`)                                         AS order_month,
    DATE_FORMAT(`Order Date`, '%Y-%m')                          AS year_month_label,
    COUNT(DISTINCT `Order ID`)                                  AS distinct_orders,
    ROUND(SUM(`Sales`), 2)                                      AS total_sales,
    ROUND(SUM(`Profit`), 2)                                     AS total_profit,
    ROUND((SUM(`Profit`) / NULLIF(SUM(`Sales`), 0)) * 100, 2)   AS profit_margin_pct
FROM orders
GROUP BY
    YEAR(`Order Date`),
    MONTH(`Order Date`),
    DATE_FORMAT(`Order Date`, '%Y-%m')
ORDER BY order_year, order_month;


-- ----------------------------------------------------------------------------
-- Query 6: Top 10 Products by Revenue
-- Business Question: Which 10 products generate the highest total sales
--                    revenue, and are those top sellers also profitable?
-- SQL Concepts: SELECT, GROUP BY, ORDER BY, LIMIT, Aggregate Functions
-- Note: Grouped by (`Product ID`, `Product Name`) because Phase 1 observed
--       non-unique 1:many mappings between Product ID and Product Name.
-- ----------------------------------------------------------------------------
SELECT
    `Product ID`,
    `Product Name`,
    `Category`,
    `Sub-Category`,
    COUNT(DISTINCT `Order ID`)                                  AS distinct_orders,
    SUM(`Quantity`)                                             AS units_sold,
    ROUND(SUM(`Sales`), 2)                                      AS total_sales,
    ROUND(SUM(`Profit`), 2)                                     AS total_profit,
    ROUND((SUM(`Profit`) / NULLIF(SUM(`Sales`), 0)) * 100, 2)   AS profit_margin_pct
FROM orders
GROUP BY `Product ID`, `Product Name`, `Category`, `Sub-Category`
ORDER BY total_sales DESC
LIMIT 10;


-- ----------------------------------------------------------------------------
-- Query 7: Top 10 Products by Profit
-- Business Question: Which 10 products contribute the most net profit?
-- SQL Concepts: SELECT, GROUP BY, ORDER BY, LIMIT, Aggregate Functions
-- ----------------------------------------------------------------------------
SELECT
    `Product ID`,
    `Product Name`,
    `Category`,
    `Sub-Category`,
    COUNT(DISTINCT `Order ID`)                                  AS distinct_orders,
    SUM(`Quantity`)                                             AS units_sold,
    ROUND(SUM(`Sales`), 2)                                      AS total_sales,
    ROUND(SUM(`Profit`), 2)                                     AS total_profit,
    ROUND((SUM(`Profit`) / NULLIF(SUM(`Sales`), 0)) * 100, 2)   AS profit_margin_pct
FROM orders
GROUP BY `Product ID`, `Product Name`, `Category`, `Sub-Category`
ORDER BY total_profit DESC
LIMIT 10;


-- ----------------------------------------------------------------------------
-- Query 8: Loss-Making Products
-- Business Question: Which products lose money overall (net profit < 0), and
--                    how severely are they discounted?
-- SQL Concepts: SELECT, GROUP BY, HAVING, ORDER BY, Aggregate Functions, CASE
-- ----------------------------------------------------------------------------
SELECT
    `Product ID`,
    `Product Name`,
    `Category`,
    `Sub-Category`,
    COUNT(*)                                                    AS line_items,
    COUNT(DISTINCT `Order ID`)                                  AS distinct_orders,
    SUM(`Quantity`)                                             AS units_sold,
    ROUND(SUM(`Sales`), 2)                                      AS total_sales,
    ROUND(SUM(`Profit`), 2)                                     AS total_profit,
    ROUND((SUM(`Profit`) / NULLIF(SUM(`Sales`), 0)) * 100, 2)   AS profit_margin_pct,
    ROUND(AVG(`Discount`) * 100, 2)                             AS avg_discount_pct,
    SUM(CASE WHEN `Profit` < 0 THEN 1 ELSE 0 END)               AS loss_line_items
FROM orders
GROUP BY `Product ID`, `Product Name`, `Category`, `Sub-Category`
HAVING SUM(`Profit`) < 0
ORDER BY total_profit ASC;


-- ----------------------------------------------------------------------------
-- Query 9: Sales by Customer Segment
-- Business Question: How do Consumer, Corporate, and Home Office segments
--                    compare in revenue, profitability, and order value?
-- SQL Concepts: SELECT, GROUP BY, ORDER BY, Aggregate Functions, Scalar Subquery
-- ----------------------------------------------------------------------------
SELECT
    `Segment`,
    COUNT(DISTINCT `Customer ID`)                               AS distinct_customers,
    COUNT(DISTINCT `Order ID`)                                  AS distinct_orders,
    SUM(`Quantity`)                                             AS units_sold,
    ROUND(SUM(`Sales`), 2)                                      AS total_sales,
    ROUND(
        (SUM(`Sales`) / NULLIF((SELECT SUM(`Sales`) FROM orders), 0)) * 100,
        2
    )                                                           AS sales_share_pct,
    ROUND(SUM(`Profit`), 2)                                     AS total_profit,
    ROUND((SUM(`Profit`) / NULLIF(SUM(`Sales`), 0)) * 100, 2)   AS profit_margin_pct,
    ROUND(SUM(`Sales`) / NULLIF(COUNT(DISTINCT `Order ID`), 0), 2) AS avg_order_value
FROM orders
GROUP BY `Segment`
ORDER BY total_sales DESC;


-- ----------------------------------------------------------------------------
-- Query 10: Top 10 Customers by Revenue
-- Business Question: Who are the top 10 revenue-generating customers, and are
--                    their accounts profitable?
-- SQL Concepts: SELECT, GROUP BY, ORDER BY, LIMIT, Aggregate Functions
-- ----------------------------------------------------------------------------
SELECT
    `Customer ID`,
    `Customer Name`,
    `Segment`,
    COUNT(DISTINCT `Order ID`)                                  AS distinct_orders,
    SUM(`Quantity`)                                             AS units_sold,
    ROUND(SUM(`Sales`), 2)                                      AS total_sales,
    ROUND(SUM(`Profit`), 2)                                     AS total_profit,
    ROUND((SUM(`Profit`) / NULLIF(SUM(`Sales`), 0)) * 100, 2)   AS profit_margin_pct,
    ROUND(SUM(`Sales`) / NULLIF(COUNT(DISTINCT `Order ID`), 0), 2) AS avg_order_value
FROM orders
GROUP BY `Customer ID`, `Customer Name`, `Segment`
ORDER BY total_sales DESC
LIMIT 10;


-- ----------------------------------------------------------------------------
-- Query 11: Discount versus Profitability Analysis
-- Business Question: At what discount thresholds does profitability turn
--                    negative, and how much revenue comes from heavy discounts?
-- SQL Concepts: CASE, GROUP BY, ORDER BY, Aggregate Functions, Derived Buckets
-- ----------------------------------------------------------------------------
SELECT
    CASE
        WHEN `Discount` = 0.00                         THEN '1. No Discount (0%)'
        WHEN `Discount` > 0.00 AND `Discount` <= 0.20  THEN '2. Low (1% - 20%)'
        WHEN `Discount` > 0.20 AND `Discount` <= 0.40  THEN '3. Moderate (21% - 40%)'
        WHEN `Discount` > 0.40 AND `Discount` <= 0.60  THEN '4. High (41% - 60%)'
        ELSE                                                '5. Very High (> 60%)'
    END                                                         AS discount_tier,
    COUNT(*)                                                    AS line_items,
    COUNT(DISTINCT `Order ID`)                                  AS distinct_orders,
    ROUND(SUM(`Sales`), 2)                                      AS total_sales,
    ROUND(SUM(`Profit`), 2)                                     AS total_profit,
    ROUND((SUM(`Profit`) / NULLIF(SUM(`Sales`), 0)) * 100, 2)   AS profit_margin_pct,
    SUM(CASE WHEN `Profit` < 0 THEN 1 ELSE 0 END)               AS unprofitable_lines,
    ROUND(
        (SUM(CASE WHEN `Profit` < 0 THEN 1 ELSE 0 END) / COUNT(*)) * 100,
        2
    )                                                           AS pct_lines_unprofitable
FROM orders
GROUP BY discount_tier
ORDER BY discount_tier;


-- ----------------------------------------------------------------------------
-- Query 12: Shipping Mode Analysis
-- Business Question: How do shipping modes compare in order volume, delivery
--                    lead time, sales, and profitability?
-- SQL Concepts: SELECT, DATEDIFF, GROUP BY, ORDER BY, Aggregate Functions
-- ----------------------------------------------------------------------------
SELECT
    `Ship Mode`,
    COUNT(*)                                                    AS line_items,
    COUNT(DISTINCT `Order ID`)                                  AS distinct_orders,
    ROUND(AVG(DATEDIFF(`Ship Date`, `Order Date`)), 2)          AS avg_shipping_days,
    MIN(DATEDIFF(`Ship Date`, `Order Date`))                    AS min_shipping_days,
    MAX(DATEDIFF(`Ship Date`, `Order Date`))                    AS max_shipping_days,
    ROUND(SUM(`Sales`), 2)                                      AS total_sales,
    ROUND(SUM(`Profit`), 2)                                     AS total_profit,
    ROUND((SUM(`Profit`) / NULLIF(SUM(`Sales`), 0)) * 100, 2)   AS profit_margin_pct
FROM orders
GROUP BY `Ship Mode`
ORDER BY distinct_orders DESC;


-- ----------------------------------------------------------------------------
-- Query 13: Average Order Value (Order-Level vs. Line-Item-Level Comparison)
-- Business Question: What is the true Average Order Value (AOV) overall and by
--                    year/segment, and how does it differ from line-item avg?
-- SQL Concepts: CTE (WITH), Two-Stage Aggregation, COUNT(DISTINCT), AVG, MAX
-- Note: Demonstrates why summing to order grain first (or dividing by
--       COUNT(DISTINCT `Order ID`)) is required instead of AVG(`Sales`).
-- ----------------------------------------------------------------------------
WITH order_level_summary AS (
    SELECT
        `Order ID`,
        YEAR(`Order Date`)  AS order_year,
        `Segment`,
        COUNT(*)            AS items_in_order,
        SUM(`Quantity`)     AS units_in_order,
        SUM(`Sales`)        AS order_sales,
        SUM(`Profit`)       AS order_profit
    FROM orders
    GROUP BY `Order ID`, YEAR(`Order Date`), `Segment`
)
SELECT
    order_year,
    COUNT(*)                                AS distinct_orders,
    ROUND(AVG(items_in_order), 2)           AS avg_line_items_per_order,
    ROUND(AVG(units_in_order), 2)           AS avg_units_per_order,
    ROUND(SUM(order_sales), 2)              AS total_sales,
    ROUND(AVG(order_sales), 2)              AS avg_order_value,
    ROUND(MIN(order_sales), 2)              AS min_order_value,
    ROUND(MAX(order_sales), 2)              AS max_order_value,
    ROUND(AVG(order_profit), 2)             AS avg_order_profit
FROM order_level_summary
GROUP BY order_year
ORDER BY order_year;


-- ----------------------------------------------------------------------------
-- Query 14: Year-over-Year (YoY) Sales Comparison
-- Business Question: What is the year-over-year revenue and profit growth in
--                    both dollar and percentage terms?
-- SQL Concepts: CTE (WITH), Self-JOIN (LEFT JOIN on previous year),
--               Arithmetic Growth Calculations, NULLIF
-- ----------------------------------------------------------------------------
WITH yearly_sales AS (
    SELECT
        YEAR(`Order Date`)          AS sales_year,
        COUNT(DISTINCT `Order ID`)  AS distinct_orders,
        SUM(`Sales`)                AS total_sales,
        SUM(`Profit`)               AS total_profit
    FROM orders
    GROUP BY YEAR(`Order Date`)
)
SELECT
    curr.sales_year                                             AS order_year,
    curr.distinct_orders,
    ROUND(curr.total_sales, 2)                                  AS current_year_sales,
    ROUND(prev.total_sales, 2)                                  AS prior_year_sales,
    ROUND(curr.total_sales - prev.total_sales, 2)               AS yoy_sales_change,
    ROUND(
        ((curr.total_sales - prev.total_sales) / NULLIF(prev.total_sales, 0)) * 100,
        2
    )                                                           AS yoy_sales_growth_pct,
    ROUND(curr.total_profit, 2)                                 AS current_year_profit,
    ROUND(
        ((curr.total_profit - prev.total_profit) / NULLIF(prev.total_profit, 0)) * 100,
        2
    )                                                           AS yoy_profit_growth_pct
FROM yearly_sales AS curr
LEFT JOIN yearly_sales AS prev
    ON curr.sales_year = prev.sales_year + 1
ORDER BY curr.sales_year;


-- ----------------------------------------------------------------------------
-- Query 15: Running Monthly Sales Total
-- Business Question: How does cumulative (running) revenue accumulate month by
--                    month across the dataset and within each calendar year?
-- SQL Concepts: CTE (WITH), Window Functions (SUM() OVER, LAG() OVER),
--               PARTITION BY, ORDER BY
-- ----------------------------------------------------------------------------
WITH monthly_sales AS (
    SELECT
        YEAR(`Order Date`)                  AS sales_year,
        MONTH(`Order Date`)                 AS sales_month,
        DATE_FORMAT(`Order Date`, '%Y-%m')  AS year_month_label,
        COUNT(DISTINCT `Order ID`)          AS distinct_orders,
        SUM(`Sales`)                        AS monthly_sales,
        SUM(`Profit`)                       AS monthly_profit
    FROM orders
    GROUP BY
        YEAR(`Order Date`),
        MONTH(`Order Date`),
        DATE_FORMAT(`Order Date`, '%Y-%m')
)
SELECT
    sales_year,
    sales_month,
    year_month_label,
    distinct_orders,
    ROUND(monthly_sales, 2)                                     AS monthly_sales,
    ROUND(monthly_profit, 2)                                    AS monthly_profit,
    ROUND(
        SUM(monthly_sales) OVER (
            PARTITION BY sales_year
            ORDER BY sales_month
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ),
        2
    )                                                           AS ytd_running_sales,
    ROUND(
        SUM(monthly_sales) OVER (
            ORDER BY sales_year, sales_month
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ),
        2
    )                                                           AS cumulative_total_sales
FROM monthly_sales
ORDER BY sales_year, sales_month;


-- ----------------------------------------------------------------------------
-- Query 16: Ranking Products by Profit Within Each Category
-- Business Question: Which are the top 5 most profitable products within each
--                    category (Furniture, Office Supplies, Technology)?
-- SQL Concepts: Chained CTEs, Window Function (DENSE_RANK() OVER PARTITION BY),
--               WHERE filter on ranked results
-- ----------------------------------------------------------------------------
WITH product_profit_by_category AS (
    SELECT
        `Category`,
        `Sub-Category`,
        `Product ID`,
        `Product Name`,
        COUNT(DISTINCT `Order ID`)                              AS distinct_orders,
        SUM(`Quantity`)                                         AS units_sold,
        SUM(`Sales`)                                            AS total_sales,
        SUM(`Profit`)                                           AS total_profit
    FROM orders
    GROUP BY `Category`, `Sub-Category`, `Product ID`, `Product Name`
),
ranked_products AS (
    SELECT
        `Category`,
        `Sub-Category`,
        `Product ID`,
        `Product Name`,
        distinct_orders,
        units_sold,
        ROUND(total_sales, 2)                                   AS total_sales,
        ROUND(total_profit, 2)                                  AS total_profit,
        ROUND((total_profit / NULLIF(total_sales, 0)) * 100, 2) AS profit_margin_pct,
        DENSE_RANK() OVER (
            PARTITION BY `Category`
            ORDER BY total_profit DESC
        )                                                       AS profit_rank_in_category
    FROM product_profit_by_category
)
SELECT
    `Category`,
    profit_rank_in_category,
    `Sub-Category`,
    `Product ID`,
    `Product Name`,
    distinct_orders,
    units_sold,
    total_sales,
    total_profit,
    profit_margin_pct
FROM ranked_products
WHERE profit_rank_in_category <= 5
ORDER BY `Category`, profit_rank_in_category, total_profit DESC;
