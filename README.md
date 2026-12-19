# Retail Sales, Revenue & Profitability Analytics

An end-to-end **Data Analytics portfolio project** examining 4 years of US retail transactions (`2014–2017`) across **Python**, **MySQL**, **Microsoft Excel**, and **Microsoft Power BI** to uncover revenue drivers, margin leaks, product profitability, and discount thresholds.

---

## 1. Project Overview & Objectives

- **Goal:** Transform raw retail point-of-sale data into a validated analytical database, reproducible statistical findings, and executive BI dashboards.
- **Core Objectives:**
  1. Audit and clean raw transactional records without losing financial precision or silently dropping ambiguous duplicates.
  2. Build a normalized, UTF-8 MySQL table (`retail_analytics.orders`) and answer 16 management SQL questions using proper order-grain vs. line-item-grain logic.
  3. Perform exploratory data analysis (EDA) and generate publication-ready visualizations in Python (`pandas`, `numpy`, `matplotlib`).
  4. Deliver interactive executive reporting in both **Excel** (`PivotTables` & `PivotCharts`) and **Power BI** (`DAX` KPIs & slicers).

---

## 2. Dataset Description

- **Raw Source:** `Dataset/raw/Sample - Superstore.csv` (`cp1252` encoding, `9,994` rows × `21` columns)
- **Cleaned Dataset:** `Dataset/cleaned/superstore_cleaned.csv` (`utf-8` encoding, `9,994` rows × `21` columns)
- **Granularity:** `1` row = `1` product line item (`9,994` line items across `5,009` distinct `Order ID`s and `793` `Customer ID`s)
- **Time Span:** `Order Date` from `2014-01-03` to `2017-12-30` (`48` months); `Ship Date` from `2014-01-07` to `2018-01-05`
- **Geography:** United States (`4` Regions, `49` States, `531` Cities, `631` Postal Codes)

See [Documentation/02_column_dictionary.md](Documentation/02_column_dictionary.md) for all 21 column definitions.

---

## 3. Data Cleaning & Validation (`Python/01_dataset_inspection.py`, `Python/02_data_cleaning.py`)

Phase 1 & 2 audits verified `0` missing values across all `21` columns and applied non-destructive standardization:
- **Encoding Upgrade:** Converted `cp1252` → `utf-8` so accented customer names (e.g., `Roy Französisch`, `Peter Bühler`) load cleanly into MySQL and BI tools.
- **ISO Dates:** Standardized `Order Date` and `Ship Date` from unpadded `M/D/YYYY` strings to `YYYY-MM-DD` (`0` invalid/reversed ship dates; shipping lead time `0`–`7` days, mean `3.96` days).
- **Postal Code Padding:** Converted integer ZIP codes to 5-character zero-padded strings (`VARCHAR(5)`), restoring leading zeros on `449` East Coast records (e.g., `6824` → `06824`).
- **Text Cleanup:** Normalized `225` non-breaking spaces (`\xa0`) and stripped `16` leading/trailing spaces in `Product Name` (`241` cells cleaned; `1,850` unique names preserved).
- **Duplicate Governance:** Flagged `1` exact business-duplicate pair (`Row ID` `3406` & `3407`, `Order ID = US-2014-150119`, `Sales = \$281.372`, `Profit = -\$12.0588`) in `Reports/03_duplicate_review.csv` and retained both records pending business verification. Also preserved `7` other repeated `(Order ID, Product ID)` pairs with differing quantities.
- **Validation Result:** `11/11` automated checks passed (`Total Sales = \$2,297,200.8603`, `Total Profit = \$286,397.0217`, `Quantity = 37,873`, zero variance before vs. after cleaning).

---

## 4. MySQL Database Design, Import & SQL Analysis (`SQL/`)

- **Database & Table:** `retail_analytics.orders` (`SQL/01_create_database.sql`, `SQL/02_create_orders_table.sql`) using `utf8mb4`, `` `Row ID` `` (`INT`) as `PRIMARY KEY`, `Postal Code` as `VARCHAR(5)`, `Product Name` as `VARCHAR(255)` (observed max `127`), `Sales`/`Profit` as `DECIMAL(12, 4)`, and non-unique analytical indexes. `(Order ID, Product ID)` is intentionally **not** a unique key due to the 8 repeated pairs.
- **Reproducible Import:** `SQL/03_import_data.sql` (`LOAD DATA LOCAL INFILE` with `CHARACTER SET utf8mb4`, `ESCAPED BY '"'`, `LINES TERMINATED BY '\r\n'`, `STR_TO_DATE`, and `LPAD`) plus step-by-step MySQL Workbench wizard instructions in [Documentation/04_mysql_database_design.md](Documentation/04_mysql_database_design.md).
- **Validation & Business Queries:**
  - `SQL/04_data_validation.sql`: 8 post-import verification checks mapped in `Reports/05_sql_validation_checklist.md` *(currently `PENDING EXECUTION`—no live MySQL query export files are stored in this repository yet)*.
  - `SQL/05_business_analysis.sql`: 16 business queries covering overall KPIs, category/sub-category/regional performance, monthly & yearly trends, top 10 profitable vs. loss-making products, customer segments, top 10 customers, discount tiers (`CASE`), shipping modes (`DATEDIFF`), order-level AOV (`CTE`), YoY growth (`CTE` + self-`LEFT JOIN`), running monthly totals (`SUM() OVER`), and within-category product ranking (`DENSE_RANK() OVER`).

---

## 5. Python Exploratory Data Analysis (`Python/03_retail_analysis.py`)

Uses `pandas`, `numpy`, and `matplotlib` to replicate the SQL business KPIs, validate totals against `Reports/05_sql_validation_checklist.md` (`6/6` benchmark checks passed), and generate `8` charts in `Reports/charts/`:
- `01_yearly_sales_profit_trend.png` — Yearly Sales, Profit & Margin % (`2014–2017`)
- `02_monthly_sales_trend.png` — 48-month revenue trajectory (`2014-01` to `2017-12`)
- `03_category_performance.png` — Sales share vs. profit margin across Categories
- `04_subcategory_profitability.png` — Net profit across all 17 Sub-Categories
- `05_regional_performance.png` — Sales, profit, and margin across 4 US Regions
- `06_top10_profitable_products.png` — Top 10 profit-generating SKUs
- `07_top10_loss_making_products.png` — Top 10 loss-making SKUs with average discounts
- `08_discount_vs_profitability.png` — Profit margin by discount tier & line-item scatter (`r = -0.2195`)

---

## 6. Key Business Insights & Findings

| Headline KPI | Value |
|---|---:|
| **Total Sales** | `\$2,297,200.86` |
| **Total Profit** | `\$286,397.02` |
| **Overall Profit Margin** | `12.47%` |
| **Distinct Orders (`Order ID`)** | `5,009` |
| **Distinct Customers (`Customer ID`)** | `793` |
| **Total Units Sold** | `37,873` |
| **Average Order Value (AOV)** | `\$458.61` |

- **Strong Growth with Q4 Concentration:** Annual sales rose `+51.41%` (`\$484.25K` in 2014 → `\$733.22K` in 2017) and profit grew `+88.60%` (`\$49.54K` → `\$93.44K`). **Nov + Dec account for `29.50%`** of total revenue, peaking in `2017-11` (`\$118,447.82` sales, `\$9,690.10` profit).
- **Category Imbalance:** **Technology** (`\$836.15K` sales, `\$145.45K` profit, `17.40%` margin) and **Office Supplies** (`\$719.05K` sales, `\$122.49K` profit, `17.04%` margin) deliver `93.56%` of profit, while **Furniture** (`\$742.00K` sales, `32.30%` share) earns only `\$18.45K` (`2.49%` margin).
- **Sub-Category Winners & Losers:** **Copiers** (`\$55,617.82`, `37.20%` margin) and **Phones** (`\$44,515.73`) lead profits, whereas **Tables** (`-\$17,725.48`, `-8.56%` margin), **Bookcases** (`-\$3,472.56`), and **Supplies** (`-\$1,189.10`) post net losses.
- **Regional Margin Gap:** **West** leads (`\$725.46K` sales, `\$108.42K` profit, `14.94%` margin, `10.93%` avg discount), while **Central** (`\$501.24K` sales) trails **South** (`\$391.72K` sales) in profit (`\$39.71K` vs. `\$46.75K`) due to a `24.04%` average discount.
- **Customer Segments:** **Consumer** drives `50.56%` of revenue (`\$1,161.40K`, `11.55%` margin), **Corporate** `30.74%` (`\$706.15K`, `13.03%`), and **Home Office** achieves the strongest margin (`14.03%` on `\$429.65K`) and highest AOV (`\$472.67`).
- **The 20% Discount Cliff:** Full-price sales (`0%` discount, `4,798` lines) earn `\$320,987.60` (`29.51%` margin, `0%` loss rate). Above **`20%` discount**, `96.77%` of transactions (`1,348` of `1,393` lines) lose money, erasing **`\$135,376.06`** in profit; above `40%`, `100%` of lines are unprofitable.

![Discount Impact on Profitability](Reports/charts/08_discount_vs_profitability.png)

---

## 7. Excel & Power BI Dashboards

### Excel Workbook (`Excel/Retail_Sales_Profitability_Analytics.xlsx`)
- **`Sales_Data` Sheet:** Structured Excel Table `superstore_cleaned` (`A1:U9995`, `9,994` rows × `21` columns).
- **`Pivot_Analysis` Sheet:** `Retail Sales & Profitability Dashboard` featuring `5` KPI summary cards (`\$2,297,200.86` Sales, `\$286,397.02` Profit, `5,009` Orders, `793` Customers, `12.47%` Margin), `5` PivotTables (`Sales & Profit by Category`, `Sub-Category`, `Customer Segment`, `Monthly Sales Trend`, `Regional Sales Performance`), and `5` PivotCharts (`4` bar charts, `1` line chart). *(No interactive Excel slicers/timelines are present.)*

### Power BI Dashboard (`PowerBI/Retail_Sales_Profitability_Analytics.pbix`)
- **Single `1920 × 1080` Executive Page (`Page 1`, `Frontier` / `Fluent2` theme, `17` visuals):**
  - **5 KPI Cards:** `Total Sales`, `Total Profit`, `Total Orders`, `Total Customers`, `Profit Margin %`
  - **6 Analytical Charts:** `Monthly Sales Trend (2014–2017)` (line), `Sales by Product Category` (bar), `Profitability by Sub-Category` (bar), `Regional Sales Performance` (clustered column), `Sales Performance by Customer Segment` (bar), and `Top 10 Products:` by `Total Profit` (bar)
  - **4 Interactive Slicers:** `Order Date` hierarchy (`Year`/`Quarter`/`Month`/`Day`), `Region`, `Category`, `Segment`
  - **2 Textboxes:** Dashboard header and segment margin insight callout

---

## 8. Tools & Technologies Used

- **Python `3.14.7`:** `pandas` (`3.1.2`), `numpy` (`2.5.5`), `matplotlib` (`3.11.2`)
- **MySQL `8.0`:** Schema DDL, `LOAD DATA LOCAL INFILE`, CTEs, self-`JOIN`, `CASE`, window functions
- **Microsoft Excel:** Structured Tables, PivotTables, PivotCharts, KPI summary cards
- **Microsoft Power BI Desktop:** PBIR report layout, DAX measures, interactive slicers

---

## 9. Project Conclusions & Recommendations

1. **Enforce a 20% Discount Guardrail:** Discounts above `20%` destroy `\$135.38K` in profit (`96.77%` loss rate). Requiring manager approval above `20%` directly protects net margins.
2. **Fix Central Region & Furniture Pricing:** Prioritize discount caps in **Central** (`24.04%` avg discount) and repricing/vendor-cost review for **Tables** (`-\$17.73K`) and **Bookcases** (`-\$3.47K`).
3. **Restrict Deep Discounts on High-Ticket Machines:** Halt `40%`–`53%` discounting on loss-making hardware such as Cubify CubeX 3D Printers and Lexmark MX611dhe.
4. **Protect Q4 Peak Margins:** Because Nov–Dec generates `29.50%` of revenue, shift holiday promotions toward high-margin `Copiers`, `Accessories`, and `Paper` bundles.

---

## 10. How to Reproduce

```powershell
# 1. Python Pipeline (from project root)
python Python/01_dataset_inspection.py   # Phase 1: Raw inspection
python Python/02_data_cleaning.py         # Phase 2: Clean CSV & validation
python Python/03_retail_analysis.py       # Phase 4: EDA metrics & 8 PNG charts
```

```sql
-- 2. MySQL Pipeline (run sequentially in MySQL Workbench or mysql CLI)
-- SQL/01_create_database.sql
-- SQL/02_create_orders_table.sql
-- SQL/03_import_data.sql (or Workbench Table Data Import Wizard)
-- SQL/04_data_validation.sql
-- SQL/05_business_analysis.sql
```

*(Full setup details: [Documentation/01_project_overview_and_architecture.md](Documentation/01_project_overview_and_architecture.md) and [Documentation/04_mysql_database_design.md](Documentation/04_mysql_database_design.md).)*

---

## 11. Repository Structure

```text
Retail_Sales_Analytics/
├── README.md
├── Dataset/
│   ├── raw/Sample - Superstore.csv
│   └── cleaned/superstore_cleaned.csv
├── Python/
│   ├── 01_dataset_inspection.py
│   ├── 02_data_cleaning.py
│   └── 03_retail_analysis.py
├── SQL/
│   ├── 01_create_database.sql
│   ├── 02_create_orders_table.sql
│   ├── 03_import_data.sql
│   ├── 04_data_validation.sql
│   └── 05_business_analysis.sql
├── Excel/
│   └── Retail_Sales_Profitability_Analytics.xlsx
├── PowerBI/
│   └── Retail_Sales_Profitability_Analytics.pbix
├── Documentation/
│   ├── 01_project_overview_and_architecture.md
│   ├── 02_column_dictionary.md
│   ├── 03_cleaning_decisions.md
│   ├── 04_mysql_database_design.md
│   ├── 05_sql_analysis_guide.md
│   └── 06_python_excel_powerbi_guide.md
└── Reports/
    ├── 00_reports_index.md
    ├── 01_dataset_summary.csv
    ├── 01_data_quality_report.md
    ├── 02_cleaning_report.md
    ├── 03_duplicate_review.csv
    ├── 04_before_after_validation.md
    ├── 05_sql_validation_checklist.md
    ├── 06_business_insights_report.md
    └── charts/
        ├── 01_yearly_sales_profit_trend.png
        ├── 02_monthly_sales_trend.png
        ├── 03_category_performance.png
        ├── 04_subcategory_profitability.png
        ├── 05_regional_performance.png
        ├── 06_top10_profitable_products.png
        ├── 07_top10_loss_making_products.png
        └── 08_discount_vs_profitability.png
```
