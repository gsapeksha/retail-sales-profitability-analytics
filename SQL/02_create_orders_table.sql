-- ============================================================================
-- Script      : SQL/02_create_orders_table.sql
-- Phase       : Phase 3 - MySQL Database Setup
-- Project     : Retail Sales, Revenue & Profitability Analytics
-- Purpose     : Create the `orders` table in `retail_analytics` preserving all
--               21 column names from Dataset/cleaned/superstore_cleaned.csv.
-- Notes       :
--   - `Row ID` is the PRIMARY KEY (unique sequential key 1..9994).
--   - (`Order ID`, `Product ID`) is intentionally NOT a unique key because
--     Phase 1 identified 8 repeated (`Order ID`, `Product ID`) pairs.
--   - `Postal Code` is VARCHAR(5) to preserve leading zeros (449 rows).
--   - `Sales` and `Profit` use DECIMAL(12, 4) to preserve 4 decimal places.
-- ============================================================================

USE retail_analytics;

CREATE TABLE IF NOT EXISTS orders (
    `Row ID`        INT             NOT NULL,
    `Order ID`      VARCHAR(20)     NOT NULL,
    `Order Date`    DATE            NOT NULL,
    `Ship Date`     DATE            NOT NULL,
    `Ship Mode`     VARCHAR(30)     NOT NULL,
    `Customer ID`   VARCHAR(20)     NOT NULL,
    `Customer Name` VARCHAR(100)    NOT NULL,
    `Segment`       VARCHAR(30)     NOT NULL,
    `Country`       VARCHAR(60)     NOT NULL,
    `City`          VARCHAR(100)    NOT NULL,
    `State`         VARCHAR(60)     NOT NULL,
    `Postal Code`   VARCHAR(5)      NOT NULL,
    `Region`        VARCHAR(20)     NOT NULL,
    `Product ID`    VARCHAR(30)     NOT NULL,
    `Category`      VARCHAR(40)     NOT NULL,
    `Sub-Category`  VARCHAR(40)     NOT NULL,
    `Product Name`  VARCHAR(255)    NOT NULL,
    `Sales`         DECIMAL(12, 4)  NOT NULL,
    `Quantity`      INT             NOT NULL,
    `Discount`      DECIMAL(5, 2)   NOT NULL,
    `Profit`        DECIMAL(12, 4)  NOT NULL,

    PRIMARY KEY (`Row ID`),

    -- Non-unique analytical indexes for faster grouping, filtering, and joins
    INDEX idx_orders_order_id (`Order ID`),
    INDEX idx_orders_order_date (`Order Date`),
    INDEX idx_orders_customer_id (`Customer ID`),
    INDEX idx_orders_product_id (`Product ID`),
    INDEX idx_orders_category_sub (`Category`, `Sub-Category`),
    INDEX idx_orders_region_state (`Region`, `State`)
) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_unicode_ci;

-- Verify table structure
DESCRIBE orders;
