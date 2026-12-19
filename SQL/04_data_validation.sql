-- ============================================================================
-- Script      : SQL/04_data_validation.sql
-- Phase       : Phase 3 - MySQL Post-Import Data Validation
-- Project     : Retail Sales, Revenue & Profitability Analytics
-- Purpose     : Verify data completeness, key integrity, date ranges, postal
--               code formatting, and financial totals against Phase 1 & 2.
-- Expected Benchmarks (from Phase 2 Validation):
--   - Total rows          : 9,994
--   - Distinct Order IDs  : 5,009
--   - Distinct Customers  : 793
--   - Missing / NULLs     : 0 across all 21 columns
--   - Duplicate Row IDs   : 0
--   - Duplicate excl. ID  : 1 pair (Row ID 3406 & 3407 retained intentionally)
--   - Total Sales         : 2297200.8603
--   - Total Profit        : 286397.0217
--   - Total Quantity      : 37,873
--   - Order Date Min/Max  : 2014-01-03 / 2017-12-30
--   - Ship Date Min/Max   : 2014-01-07 / 2018-01-05
--   - Postal Code 5-char  : 9,994 rows length=5; 449 rows starting with '0'
-- ============================================================================

USE retail_analytics;

-- 1. Total row count (Expected: 9,994)
SELECT COUNT(*) AS total_rows
FROM orders;

-- 2. Total distinct orders (Expected: 5,009)
SELECT COUNT(DISTINCT `Order ID`) AS distinct_orders
FROM orders;

-- 3. Total distinct customers (Expected: 793)
SELECT COUNT(DISTINCT `Customer ID`) AS distinct_customers
FROM orders;

-- 4. Missing or NULL values check across all 21 columns (Expected: all 0)
SELECT
    SUM(CASE WHEN `Row ID`        IS NULL THEN 1 ELSE 0 END) AS null_row_id,
    SUM(CASE WHEN `Order ID`      IS NULL OR TRIM(`Order ID`) = '' THEN 1 ELSE 0 END) AS missing_order_id,
    SUM(CASE WHEN `Order Date`    IS NULL THEN 1 ELSE 0 END) AS null_order_date,
    SUM(CASE WHEN `Ship Date`     IS NULL THEN 1 ELSE 0 END) AS null_ship_date,
    SUM(CASE WHEN `Ship Mode`     IS NULL OR TRIM(`Ship Mode`) = '' THEN 1 ELSE 0 END) AS missing_ship_mode,
    SUM(CASE WHEN `Customer ID`   IS NULL OR TRIM(`Customer ID`) = '' THEN 1 ELSE 0 END) AS missing_customer_id,
    SUM(CASE WHEN `Customer Name` IS NULL OR TRIM(`Customer Name`) = '' THEN 1 ELSE 0 END) AS missing_customer_name,
    SUM(CASE WHEN `Segment`       IS NULL OR TRIM(`Segment`) = '' THEN 1 ELSE 0 END) AS missing_segment,
    SUM(CASE WHEN `Country`       IS NULL OR TRIM(`Country`) = '' THEN 1 ELSE 0 END) AS missing_country,
    SUM(CASE WHEN `City`          IS NULL OR TRIM(`City`) = '' THEN 1 ELSE 0 END) AS missing_city,
    SUM(CASE WHEN `State`         IS NULL OR TRIM(`State`) = '' THEN 1 ELSE 0 END) AS missing_state,
    SUM(CASE WHEN `Postal Code`   IS NULL OR TRIM(`Postal Code`) = '' THEN 1 ELSE 0 END) AS missing_postal_code,
    SUM(CASE WHEN `Region`        IS NULL OR TRIM(`Region`) = '' THEN 1 ELSE 0 END) AS missing_region,
    SUM(CASE WHEN `Product ID`    IS NULL OR TRIM(`Product ID`) = '' THEN 1 ELSE 0 END) AS missing_product_id,
    SUM(CASE WHEN `Category`      IS NULL OR TRIM(`Category`) = '' THEN 1 ELSE 0 END) AS missing_category,
    SUM(CASE WHEN `Sub-Category`  IS NULL OR TRIM(`Sub-Category`) = '' THEN 1 ELSE 0 END) AS missing_sub_category,
    SUM(CASE WHEN `Product Name`  IS NULL OR TRIM(`Product Name`) = '' THEN 1 ELSE 0 END) AS missing_product_name,
    SUM(CASE WHEN `Sales`         IS NULL THEN 1 ELSE 0 END) AS null_sales,
    SUM(CASE WHEN `Quantity`      IS NULL THEN 1 ELSE 0 END) AS null_quantity,
    SUM(CASE WHEN `Discount`      IS NULL THEN 1 ELSE 0 END) AS null_discount,
    SUM(CASE WHEN `Profit`        IS NULL THEN 1 ELSE 0 END) AS null_profit
FROM orders;

-- 5a. Duplicate Row IDs check (Expected: 0 rows returned)
SELECT
    `Row ID`,
    COUNT(*) AS occurrences
FROM orders
GROUP BY `Row ID`
HAVING COUNT(*) > 1;

-- 5b. Verify both flagged business-duplicate records (Row ID 3406 & 3407) were imported
SELECT
    `Row ID`,
    `Order ID`,
    `Order Date`,
    `Product ID`,
    `Product Name`,
    `Sales`,
    `Quantity`,
    `Discount`,
    `Profit`
FROM orders
WHERE `Row ID` IN (3406, 3407)
ORDER BY `Row ID`;

-- 6. Total sales, profit, quantity, and mean discount
--    Expected: Sales = 2297200.8603, Profit = 286397.0217, Quantity = 37873
SELECT
    SUM(`Sales`)       AS total_sales,
    SUM(`Profit`)      AS total_profit,
    SUM(`Quantity`)    AS total_quantity,
    AVG(`Discount`)    AS avg_discount
FROM orders;

-- 7. Minimum and maximum order dates & ship dates, plus chronological check
--    Expected: Order Date 2014-01-03..2017-12-30, Ship Date 2014-01-07..2018-01-05, invalid_ship_dates = 0
SELECT
    MIN(`Order Date`) AS min_order_date,
    MAX(`Order Date`) AS max_order_date,
    MIN(`Ship Date`)  AS min_ship_date,
    MAX(`Ship Date`)  AS max_ship_date,
    SUM(CASE WHEN `Ship Date` < `Order Date` THEN 1 ELSE 0 END) AS invalid_ship_dates
FROM orders;

-- 8. Postal code formatting check (Expected: non_5_digit_count = 0, leading_zero_count = 449)
SELECT
    COUNT(*) AS total_rows,
    SUM(CASE WHEN CHAR_LENGTH(`Postal Code`) = 5 AND `Postal Code` REGEXP '^[0-9]{5}$' THEN 1 ELSE 0 END) AS valid_5_digit_count,
    SUM(CASE WHEN CHAR_LENGTH(`Postal Code`) <> 5 OR `Postal Code` NOT REGEXP '^[0-9]{5}$' THEN 1 ELSE 0 END) AS invalid_postal_code_count,
    SUM(CASE WHEN `Postal Code` LIKE '0%' THEN 1 ELSE 0 END) AS leading_zero_count
FROM orders;
