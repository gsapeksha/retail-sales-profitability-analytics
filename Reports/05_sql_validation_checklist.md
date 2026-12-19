# Phase 3: SQL Post-Import Validation Checklist

**Project:** Retail Sales, Revenue & Profitability Analytics  
**Validation Script:** `SQL/04_data_validation.sql`  
**Target Table:** `retail_analytics.orders`  
**Execution Status:** `PENDING EXECUTION` *(Awaiting user approval to connect to MySQL, import `Dataset/cleaned/superstore_cleaned.csv`, and run validation queries.)*

---

## Validation Comparison Matrix (Phase 1 & 2 vs. MySQL)

After executing `SQL/01_create_database.sql`, `SQL/02_create_orders_table.sql`, `SQL/03_import_data.sql` (or Workbench import), and `SQL/04_data_validation.sql`, verify every MySQL result matches the Phase 2 benchmark below:

| # | Validation Check | SQL Query Reference | Expected Benchmark (Phase 1 & 2) | Observed MySQL Result | Status |
|---:|---|---|---|---|---|
| 1 | **Total Row Count** | `04_data_validation.sql` (#1) | `9,994` | *Not yet executed* | `PENDING` |
| 2 | **Distinct Orders (`Order ID`)** | `04_data_validation.sql` (#2) | `5,009` | *Not yet executed* | `PENDING` |
| 3 | **Distinct Customers (`Customer ID`)** | `04_data_validation.sql` (#3) | `793` | *Not yet executed* | `PENDING` |
| 4 | **Missing / NULL / Blank Values** | `04_data_validation.sql` (#4) | `0` across all 21 columns | *Not yet executed* | `PENDING` |
| 5a | **Duplicate `Row ID`s** | `04_data_validation.sql` (#5a) | `0` rows returned | *Not yet executed* | `PENDING` |
| 5b | **Retained Duplicate Pair (`3406`, `3407`)** | `04_data_validation.sql` (#5b) | `2` rows returned (`US-2014-150119` / `FUR-CH-10002965`) | *Not yet executed* | `PENDING` |
| 6 | **Financial & Unit Totals** | `04_data_validation.sql` (#6) | `Sales = 2297200.8603`, `Profit = 286397.0217`, `Quantity = 37873`, `AVG(Discount) ≈ 0.156203` | *Not yet executed* | `PENDING` |
| 7 | **Date Ranges & Ship >= Order** | `04_data_validation.sql` (#7) | `Order Date`: `2014-01-03` .. `2017-12-30`; `Ship Date`: `2014-01-07` .. `2018-01-05`; `invalid_ship_dates = 0` | *Not yet executed* | `PENDING` |
| 8 | **Postal Code 5-Char Format** | `04_data_validation.sql` (#8) | `valid_5_digit_count = 9,994`, `invalid_postal_code_count = 0`, `leading_zero_count = 449` | *Not yet executed* | `PENDING` |

---

## Pass Criteria

- All 9 checks must match the Phase 2 benchmarks **with zero discrepancies** before proceeding to Phase 4 / Power BI modeling or reporting business insights from `SQL/05_business_analysis.sql`.
- If `total_rows < 9,994` or `invalid_postal_code_count > 0` or `SUM(Sales)` differs, check `SHOW WARNINGS;` immediately after `LOAD DATA LOCAL INFILE` for quote-escaping (`ESCAPED BY '"'`), line-ending (`\r\n`), or character-set (`utf8mb4`) issues.
