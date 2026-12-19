-- ============================================================================
-- Script      : SQL/03_import_data.sql
-- Phase       : Phase 3 - MySQL Data Import
-- Project     : Retail Sales, Revenue & Profitability Analytics
-- Purpose     : Reproducible SQL import for Dataset/cleaned/superstore_cleaned.csv
--               into `retail_analytics.orders`.
--
-- IMPORTANT PRE-REQUISITES:
--   1. Do NOT run this script blindly if `orders` already has rows, or you will
--      hit duplicate primary key errors (`Row ID`). Check COUNT(*) first.
--   2. MySQL Server and client must allow LOCAL INFILE if using LOAD DATA LOCAL:
--        - On the MySQL server (as admin): SET GLOBAL local_infile = 1;
--        - In MySQL CLI: connect with `--local-infile=1`
--        - In MySQL Workbench connection Advanced tab: add `OPT_LOCAL_INFILE=1`
--   3. Alternatively, use MySQL Workbench's Table Data Import Wizard (see
--      Documentation/04_mysql_database_design.md for step-by-step instructions).
--   4. Update the file path below ONLY if your project folder is located at a
--      different path; keep forward slashes `/` even on Windows.
-- ============================================================================

USE retail_analytics;

-- Pre-import check: confirm table is empty (expected: 0)
SELECT COUNT(*) AS existing_row_count FROM orders;

-- Load cleaned UTF-8 CSV (CRLF line endings, RFC 4180 "" quote escaping)
LOAD DATA LOCAL INFILE 'E:/data analytics/projects/Retail_Sales_Analytics/Dataset/cleaned/superstore_cleaned.csv'
INTO TABLE orders
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ','
OPTIONALLY ENCLOSED BY '"'
ESCAPED BY '"'
LINES TERMINATED BY '\r\n'
IGNORE 1 LINES
(
    `Row ID`,
    `Order ID`,
    @order_date_str,
    @ship_date_str,
    `Ship Mode`,
    `Customer ID`,
    `Customer Name`,
    `Segment`,
    `Country`,
    `City`,
    `State`,
    @postal_code_str,
    `Region`,
    `Product ID`,
    `Category`,
    `Sub-Category`,
    `Product Name`,
    `Sales`,
    `Quantity`,
    `Discount`,
    `Profit`
)
SET
    `Order Date`  = STR_TO_DATE(@order_date_str, '%Y-%m-%d'),
    `Ship Date`   = STR_TO_DATE(@ship_date_str, '%Y-%m-%d'),
    `Postal Code` = LPAD(TRIM(@postal_code_str), 5, '0');

-- Check for any import warnings (expected: 0 warnings)
SHOW WARNINGS;

-- Quick post-import row count check (expected: 9,994)
SELECT COUNT(*) AS imported_row_count FROM orders;
