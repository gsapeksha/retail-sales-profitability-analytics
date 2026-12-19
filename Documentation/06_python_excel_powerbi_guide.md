# Python EDA, Excel & Power BI Dashboard Guide

**Project:** Retail Sales, Revenue & Profitability Analytics  
**Audited Artifacts:**
- `Python/03_retail_analysis.py`
- `Excel/Retail_Sales_Profitability_Analytics.xlsx`
- `PowerBI/Retail_Sales_Profitability_Analytics.pbix`

---

## 1. Python Exploratory Data Analysis (`Python/03_retail_analysis.py`)

Built with `pandas`, `numpy`, and `matplotlib` (`Agg` backend), reusing `Dataset/cleaned/superstore_cleaned.csv` (`encoding="utf-8"`, `dtype={"Postal Code": str}`, parsed `Order Date` & `Ship Date`) and aligned with `SQL/05_business_analysis.sql`.

### Analytical Modules Implemented
- **Executive KPIs:** Counts orders via `Order ID.nunique()` (`5,009`) rather than row count (`9,994`), and calculates order-level AOV (`Total Sales / 5,009 = \$458.61`).
- **Time-Series Trends:** Yearly Sales/Profit/Margin with YoY % growth (`pct_change()`) and 48-month (`2014-01` to `2017-12`) revenue trajectory.
- **Merchandising & Geography:** Category share & margin, all 17 Sub-Categories (including loss-making line counts), and Regional sales, profit, AOV, and average discount.
- **Product Winners & Loss-Makers:** Top 10 profitable and Top 10 loss-making SKUs grouped by `(Product ID, Product Name, Category, Sub-Category)`.
- **Discount Impact:** Buckets transactions into the 5 SQL discount tiers (`0%`, `1%–20%`, `21%–40%`, `41%–60%`, `>60%`) using `np.select` and computes Pearson correlation (`r = -0.2195`).
- **Benchmark Cross-Check:** Automatically validates row, order, customer, unit, sales, and profit totals against `Reports/05_sql_validation_checklist.md`.

### Generated Charts (`Reports/charts/`)
1. `01_yearly_sales_profit_trend.png`
2. `02_monthly_sales_trend.png`
3. `03_category_performance.png`
4. `04_subcategory_profitability.png`
5. `05_regional_performance.png`
6. `06_top10_profitable_products.png`
7. `07_top10_loss_making_products.png`
8. `08_discount_vs_profitability.png`

---

## 2. Excel Workbook Features (`Excel/Retail_Sales_Profitability_Analytics.xlsx`)

Inspection of the workbook structure confirms two worksheets (`Sales_Data` and `Pivot_Analysis`) containing the full cleaned dataset, KPI summary cards, 5 PivotTables, and 5 PivotCharts:

- **Data Worksheet (`Sales_Data`):**
  - Stores the Excel Table `superstore_cleaned` spanning `A1:U9995` (`9,994` records × `21` original columns).
- **Dashboard Worksheet (`Pivot_Analysis`):**
  - **Title Banner:** `Retail Sales & Profitability Dashboard`
  - **5 KPI Summary Cards:**
    - `TOTAL SALES`: `\$2,297,200.86`
    - `TOTAL PROFIT`: `\$286,397.02`
    - `TOTAL ORDERS`: `5,009`
    - `TOTAL CUSTOMERS`: `793`
    - `PROFIT MARGIN`: `12.47%`
  - **5 PivotTables:**
    1. `Sales & Profit by Category`
    2. `Sub-Category`
    3. `Customer Segment`
    4. `Monthly Sales Trend`
    5. `Regional Sales Performance`
  - **5 PivotCharts:** 4 bar charts and 1 line chart (`Monthly Sales Trend`).
  - **Audit Note:** No interactive Excel slicers or timelines are embedded in the workbook (`xl/slicers/` and `xl/timelines/` are absent).

---

## 3. Power BI Dashboard Features (`PowerBI/Retail_Sales_Profitability_Analytics.pbix`)

Inspection of the PBIR report definition (`Report/definition/pages/`) confirms a single `1920 × 1080` interactive executive dashboard page (`Page 1`) styled with Power BI's `Frontier` / `Fluent2` theme and backed by the `superstore_cleaned` data model (`17` visual containers total):

- **Header & Insight Callout (2 Textboxes):**
  - Title: `RETAIL SALES & PROFITABILITY ANALYTICS`
  - Key Takeaway Callout: *"Consumer contributes the largest share of revenue, while Home Office delivers the strongest profit margin."*
- **5 KPI Cards (`cardVisual`):**
  - `Total Sales` (`\$2.30M` / `\$2,297,200.86`)
  - `Total Profit` (`\$286.40K` / `\$286,397.02`)
  - `Total Orders` (`5,009`)
  - `Total Customers` (`793`)
  - `Profit Margin %` (`12.47%`)
- **5 Analytical Visuals:**
  1. `Monthly Sales Trend (2014–2017)` — Line chart (`Order Date` Year/Month hierarchy vs. `Sales`)
  2. `Sales by Product Category` — Clustered bar chart (`Category` vs. `Sales`)
  3. `Profitability by Sub-Category` — Clustered bar chart (`Sub-Category` vs. `Profit`)
  4. `Regional Sales Performance` — Clustered column chart (`Region` vs. `Sales` and `Profit`)
  5. `Sales Performance by Customer Segment` — Clustered bar chart (`Segment` vs. `Sales` and `Profit`)
  6. `Top 10 Products:` — Clustered bar chart (`Product Name` vs. `Total Profit`)
  *(Note: 6 analytical charts + 5 KPI cards + 4 slicers + 2 textboxes = 17 visual containers total.)*
- **4 Interactive Slicers (`slicer`):**
  - `Order Date` hierarchy (`Year` / `Quarter` / `Month` / `Day`)
  - `Region`
  - `Category`
  - `Segment`

---

## 4. Project Conclusions

1. **Top-Line Health vs. Margin Concentration:** The business generated `\$2,297,200.86` in sales and `\$286,397.02` in net profit (`12.47%` overall margin) across `5,009` orders, with strong multi-year growth (`+51.41%` sales and `+88.60%` profit from 2014 to 2017). However, `93.56%` of profit comes from **Technology** (`17.40%` margin) and **Office Supplies** (`17.04%` margin), while **Furniture** contributes `32.30%` of sales at only a `2.49%` margin.
2. **Discounting Is the Primary Profit Leak:** Transactions with `0%` discount yield `\$320,987.60` in profit (`29.51%` margin, `0%` loss rate). In contrast, `96.77%` of line items discounted above `20%` (`1,348` of `1,393` rows) are unprofitable, destroying `\$135,376.06` in profit.
3. **Targeted Turnaround Priorities:** Repricing or capping discounts in the **Central** region (`24.04%` avg discount, `7.92%` margin), on **Tables** (`-\$17,725.48`) and **Bookcases** (`-\$3,472.56`), and on high-ticket loss-making machines (led by Cubify CubeX 3D Printers) offers the fastest path to margin expansion without sacrificing core revenue.
