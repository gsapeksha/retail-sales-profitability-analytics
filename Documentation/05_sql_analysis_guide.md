# SQL Business Analysis Guide (`SQL/05_business_analysis.sql`)

**Project:** Retail Sales, Revenue & Profitability Analytics  
**Target Table:** `retail_analytics.orders`  
**Status:** Scripts prepared and ready for execution after MySQL import and validation.

---

## Key Analytical Distinctions Before Running Queries

1. **Order-Level vs. Line-Item-Level Calculations:**
   - Each row in `orders` is a **product line item** (`9,994` rows), NOT an order (`5,009` distinct `Order ID`s).
   - `COUNT(*)` counts **line items**; `COUNT(DISTINCT \`Order ID\`)` counts **orders**.
   - `AVG(\`Sales\`)` calculates average **line-item** revenue, whereas **Average Order Value (AOV)** must be calculated as `SUM(\`Sales\`) / COUNT(DISTINCT \`Order ID\`)` (or by aggregating to `Order ID` first in a CTE and then taking `AVG(order_sales)`).
2. **Negative Profit Is Valid Business Signal:** `1,871` line items have `Profit < 0`. Never filter them out as bad data; they pinpoint discount-driven margin erosion and unprofitable SKUs.
3. **Retained Duplicate Pair (`Row ID` `3406` & `3407`):** Both rows remain in `orders` pending stakeholder sign-off.

---

## Query-by-Query Reference (All 16 Queries)

### Query 1: Overall Sales and Profit
- **Business Question:** What is the overall revenue, profitability, order volume, unit volume, profit margin, and average order value?
- **SQL Concepts Used:** `SELECT`, Aggregate Functions (`COUNT`, `COUNT(DISTINCT)`, `SUM`, `AVG`), `ROUND`, `NULLIF`.
- **SQL Query:**
```sql
SELECT
    COUNT(*)                                                      AS total_line_items,
    COUNT(DISTINCT `Order ID`)                                    AS total_orders,
    COUNT(DISTINCT `Customer ID`)                                 AS total_customers,
    SUM(`Quantity`)                                               AS total_units_sold,
    ROUND(SUM(`Sales`), 2)                                        AS total_sales,
    ROUND(SUM(`Profit`), 2)                                       AS total_profit,
    ROUND((SUM(`Profit`) / NULLIF(SUM(`Sales`), 0)) * 100, 2)     AS profit_margin_pct,
    ROUND(SUM(`Sales`) / NULLIF(COUNT(DISTINCT `Order ID`), 0), 2) AS avg_order_value,
    ROUND(AVG(`Sales`), 2)                                        AS avg_line_item_sales,
    ROUND(AVG(`Discount`) * 100, 2)                               AS avg_discount_pct
FROM orders;
```
- **How It Works:** Aggregates the entire `orders` table into a single executive KPI row while guarding division with `NULLIF(..., 0)` and contrasting order-level AOV against line-item average sales.
- **What It Tells Management:** Provides the headline financial scorecard (total revenue, net profit, margin %, customer base, order volume, and average basket size) for executive benchmarking.

---

### Query 2: Sales and Profit by Category
- **Business Question:** How do revenue, profit, profit margin, and share of total sales compare across product categories?
- **SQL Concepts Used:** `SELECT`, `GROUP BY`, `ORDER BY`, Aggregate Functions, Scalar Subquery.
- **SQL Query:**
```sql
SELECT
    `Category`,
    COUNT(*)                                                      AS line_items,
    COUNT(DISTINCT `Order ID`)                                    AS distinct_orders,
    SUM(`Quantity`)                                               AS units_sold,
    ROUND(SUM(`Sales`), 2)                                        AS total_sales,
    ROUND((SUM(`Sales`) / NULLIF((SELECT SUM(`Sales`) FROM orders), 0)) * 100, 2) AS sales_share_pct,
    ROUND(SUM(`Profit`), 2)                                       AS total_profit,
    ROUND((SUM(`Profit`) / NULLIF(SUM(`Sales`), 0)) * 100, 2)     AS profit_margin_pct,
    ROUND(AVG(`Discount`) * 100, 2)                               AS avg_discount_pct
FROM orders
GROUP BY `Category`
ORDER BY total_sales DESC;
```
- **How It Works:** Groups line items by `Category` and divides each category's `SUM(Sales)` by a scalar subquery of total company sales to compute revenue mix (`sales_share_pct`), alongside margin and average discount.
- **What It Tells Management:** Reveals which high-level merchandise categories generate top-line revenue versus which actually deliver bottom-line profit margin (e.g., spotting high-volume/low-margin categories).

---

### Query 3: Sales and Profit by Sub-Category
- **Business Question:** Which sub-categories drive profitability and which ones erode margins or generate net losses?
- **SQL Concepts Used:** `SELECT`, `GROUP BY`, `ORDER BY`, Aggregate Functions, `CASE` conditional counting.
- **SQL Query:**
```sql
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
```
- **How It Works:** Groups by `(Category, Sub-Category)` and counts how many line items lost money (`Profit < 0`) using `SUM(CASE WHEN ...)`, sorted from highest to lowest total profit.
- **What It Tells Management:** Pinpoints exact sub-category profit engines and loss-makers so merchandising teams can adjust pricing, vendor costs, or promotional caps.

---

### Query 4: Regional Sales Performance
- **Business Question:** How do sales, profit, margin, customer reach, and order size vary across the 4 US sales regions?
- **SQL Concepts Used:** `SELECT`, `GROUP BY`, `ORDER BY`, `COUNT(DISTINCT)`, Scalar Subquery.
- **SQL Query:**
```sql
SELECT
    `Region`,
    COUNT(DISTINCT `State`)                                       AS states_covered,
    COUNT(DISTINCT `Customer ID`)                                 AS distinct_customers,
    COUNT(DISTINCT `Order ID`)                                    AS distinct_orders,
    ROUND(SUM(`Sales`), 2)                                        AS total_sales,
    ROUND((SUM(`Sales`) / NULLIF((SELECT SUM(`Sales`) FROM orders), 0)) * 100, 2) AS sales_share_pct,
    ROUND(SUM(`Profit`), 2)                                       AS total_profit,
    ROUND((SUM(`Profit`) / NULLIF(SUM(`Sales`), 0)) * 100, 2)     AS profit_margin_pct,
    ROUND(SUM(`Sales`) / NULLIF(COUNT(DISTINCT `Order ID`), 0), 2) AS avg_order_value
FROM orders
GROUP BY `Region`
ORDER BY total_sales DESC;
```
- **How It Works:** Aggregates geographic footprint (`states_covered`, `distinct_customers`), order volume, revenue share, margin, and AOV for each `Region`.
- **What It Tells Management:** Identifies strong vs. underperforming sales territories and highlights whether regional profit gaps stem from low order volume, lower AOV, or margin compression.

---

### Query 5: Monthly and Yearly Sales Trends
- **Business Question:** How have sales, profit, and order volume evolved by year and month, and what seasonal peaks occur?
- **SQL Concepts Used:** `YEAR()`, `MONTH()`, `DATE_FORMAT()`, `GROUP BY`, `ORDER BY`.
- **SQL Query:** *(See `SQL/05_business_analysis.sql` Queries 5a and 5b for yearly and `YYYY-MM` monthly queries.)*
- **How It Works:** Extracts calendar year and month from `Order Date` (stored as `DATE`) and aggregates distinct orders, revenue, profit, and margin chronologically.
- **What It Tells Management:** Exposes multi-year growth trajectory and recurring seasonal spikes (e.g., Q4 holiday demand) for inventory, staffing, and budget forecasting.

---

### Query 6: Top 10 Products by Revenue
- **Business Question:** Which 10 products generate the highest total sales revenue, and are those top sellers also profitable?
- **SQL Concepts Used:** `SELECT`, `GROUP BY`, `ORDER BY`, `LIMIT`, Aggregate Functions.
- **SQL Query:**
```sql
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
```
- **How It Works:** Groups by `Product ID` and `Product Name` (preventing accidental merging of distinct SKUs that share a name) and sorts descending by `total_sales`, returning the top 10.
- **What It Tells Management:** Shows flagship revenue-generating SKUs and reveals whether any top-selling hero products actually suffer thin or negative margins.

---

### Query 7: Top 10 Products by Profit
- **Business Question:** Which 10 products contribute the most net profit?
- **SQL Concepts Used:** `SELECT`, `GROUP BY`, `ORDER BY`, `LIMIT`, Aggregate Functions.
- **SQL Query:** *(Same grouping as Query 6, ordered by `total_profit DESC LIMIT 10` in `SQL/05_business_analysis.sql`.)*
- **How It Works:** Ranks products by cumulative net profit rather than gross sales.
- **What It Tells Management:** Highlights the highest-margin profit anchors to prioritize for stock availability, cross-selling, and bundling.

---

### Query 8: Loss-Making Products
- **Business Question:** Which products lose money overall (net profit < 0), and how severely are they discounted?
- **SQL Concepts Used:** `GROUP BY`, `HAVING`, `ORDER BY`, `CASE`, Aggregate Functions.
- **SQL Query:**
```sql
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
```
- **How It Works:** `HAVING SUM(Profit) < 0` filters *after* grouping by SKU so only net loss-making products appear, sorted from largest total loss upward, with `avg_discount_pct` alongside for root-cause diagnosis.
- **What It Tells Management:** Gives category managers a prioritized action list of money-losing SKUs for repricing, discount limits, or SKU rationalization.

---

### Query 9: Sales by Customer Segment
- **Business Question:** How do Consumer, Corporate, and Home Office segments compare in revenue, profitability, and order value?
- **SQL Concepts Used:** `GROUP BY`, `ORDER BY`, `COUNT(DISTINCT)`, Scalar Subquery.
- **SQL Query:** *(See `SQL/05_business_analysis.sql` Query 9.)*
- **How It Works:** Aggregates customer counts, order counts, sales mix, profit margin, and AOV for each `Segment`.
- **What It Tells Management:** Guides B2C vs. B2B marketing allocation and reveals whether higher-volume segments also yield superior margins or larger orders.

---

### Query 10: Top 10 Customers by Revenue
- **Business Question:** Who are the top 10 revenue-generating customers, and are their accounts profitable?
- **SQL Concepts Used:** `GROUP BY`, `ORDER BY`, `LIMIT`, `COUNT(DISTINCT)`.
- **SQL Query:** *(See `SQL/05_business_analysis.sql` Query 10.)*
- **How It Works:** Groups by `(Customer ID, Customer Name, Segment)` and computes each customer's distinct orders, total sales, net profit, margin %, and AOV.
- **What It Tells Management:** Identifies VIP accounts for retention programs while flagging high-revenue customers whose heavy discounting makes their accounts unprofitable.

---

### Query 11: Discount versus Profitability Analysis
- **Business Question:** At what discount thresholds does profitability turn negative, and how much revenue comes from heavy discounts?
- **SQL Concepts Used:** `CASE`, `GROUP BY`, `ORDER BY`, Conditional Aggregation.
- **SQL Query:**
```sql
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
    ROUND((SUM(CASE WHEN `Profit` < 0 THEN 1 ELSE 0 END) / COUNT(*)) * 100, 2) AS pct_lines_unprofitable
FROM orders
GROUP BY discount_tier
ORDER BY discount_tier;
```
- **How It Works:** Buckets line-item `Discount` values into 5 ordered tiers using `CASE`, then compares profit margin and percentage of unprofitable lines across tiers.
- **What It Tells Management:** Establishes the empirical "break-even discount ceiling" so sales teams can enforce discount approval guardrails.

---

### Query 12: Shipping Mode Analysis
- **Business Question:** How do shipping modes compare in order volume, delivery lead time, sales, and profitability?
- **SQL Concepts Used:** `DATEDIFF()`, `GROUP BY`, `ORDER BY`, `COUNT(DISTINCT)`, `MIN`/`MAX`/`AVG`.
- **SQL Query:** *(See `SQL/05_business_analysis.sql` Query 12.)*
- **How It Works:** Calculates actual fulfillment speed per line item (`DATEDIFF(Ship Date, Order Date)`) alongside order counts and profit margins by `Ship Mode`.
- **What It Tells Management:** Shows whether expedited tiers (`Same Day`, `First Class`) deliver promised lead times and whether shipping preferences correlate with higher-margin orders.

---

### Query 13: Average Order Value (Order-Level CTE)
- **Business Question:** What is the true Average Order Value (AOV) overall and by year, and how does two-stage aggregation work?
- **SQL Concepts Used:** CTE (`WITH`), Two-Stage Aggregation, `COUNT(DISTINCT)`, `AVG`, `MIN`, `MAX`.
- **SQL Query:** *(See `SQL/05_business_analysis.sql` Query 13.)*
- **How It Works:** The CTE `order_level_summary` first collapses `9,994` line items into `5,009` order-level rows (`GROUP BY Order ID, YEAR(Order Date), Segment`), summing `Sales` and `Profit` per order. The outer query then averages `order_sales` by year to compute true AOV (`AVG(order_sales)`), plus min/max order size and average items per order.
- **What It Tells Management:** Tracks true customer basket value over time without line-item distortion, helping separate order-volume growth from basket-size growth.

---

### Query 14: Year-over-Year (YoY) Sales Comparison
- **Business Question:** What is the year-over-year revenue and profit growth in both dollar and percentage terms?
- **SQL Concepts Used:** CTE (`WITH`), Self-`JOIN` (`LEFT JOIN` on `curr.sales_year = prev.sales_year + 1`), `NULLIF`.
- **SQL Query:** *(See `SQL/05_business_analysis.sql` Query 14.)*
- **How It Works:** Summarizes annual orders, sales, and profit in `yearly_sales`, then left-joins each year (`curr`) to its prior year (`prev`) so the first year stays visible (`NULL` prior year) and subsequent years compute exact YoY dollar and `%` changes.
- **What It Tells Management:** Measures whether revenue expansion is accelerating or slowing and whether profit growth is keeping pace with top-line sales growth.

---

### Query 15: Running Monthly Sales Total
- **Business Question:** How does cumulative (running) revenue accumulate month by month across the dataset and within each calendar year?
- **SQL Concepts Used:** CTE (`WITH`), Window Functions (`SUM() OVER (PARTITION BY ...)` and `SUM() OVER (ORDER BY ...)`), Frame Clauses (`ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`).
- **SQL Query:** *(See `SQL/05_business_analysis.sql` Query 15.)*
- **How It Works:** Computes monthly sales first in `monthly_sales`, then uses two window functions: one partitioned by `sales_year` for Year-to-Date (YTD) running sales, and one unpartitioned for cumulative multi-year revenue.
- **What It Tells Management:** Supports pacing against annual revenue targets (YTD trajectory) and visualizes long-term cumulative revenue momentum.

---

### Query 16: Ranking Products by Profit Within Each Category
- **Business Question:** Which are the top 5 most profitable products within each category (`Furniture`, `Office Supplies`, `Technology`)?
- **SQL Concepts Used:** Chained CTEs, Window Function (`DENSE_RANK() OVER (PARTITION BY Category ORDER BY total_profit DESC)`), Outer `WHERE` Filtering.
- **SQL Query:** *(See `SQL/05_business_analysis.sql` Query 16.)*
- **How It Works:** The first CTE aggregates sales and profit per `(Category, Sub-Category, Product ID, Product Name)`. The second CTE ranks products independently inside each `Category` using `DENSE_RANK()`. The outer query filters `WHERE profit_rank_in_category <= 5`.
- **What It Tells Management:** Identifies the top 5 profit champions inside every product line—ensuring high-profit Furniture or Office Supplies items aren't hidden behind high-ticket Technology items.

---

## Interview Practice Recommendations

Focus on practising these high-yield SQL queries from scratch without notes:
1. **Query 13 (Order-Level CTE for AOV):** Demonstrates understanding of **data granularity** (line-item vs. order grain), one of the most common analytics interview traps.
2. **Query 11 (Discount Tiers with `CASE`):** Tests business-metric bucketing and conditional aggregation (`SUM(CASE WHEN ...)`).
3. **Query 14 (YoY Growth via Self-`JOIN` / `LAG`):** Classic time-series comparison question for data analyst interviews.
4. **Query 15 (Running Monthly Total via `SUM() OVER`):** Tests window frames (`ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`) and `PARTITION BY` for YTD resets.
5. **Query 16 (Top-N per Group via `DENSE_RANK() OVER`):** One of the single most frequently asked SQL interview patterns ("Top 5 products per category").
6. **Query 8 (Loss-Making Products with `HAVING`):** Tests `WHERE` vs. `HAVING` execution order.
