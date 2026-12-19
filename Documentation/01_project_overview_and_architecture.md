# Project Overview, Architecture & Reproduction Guide

**Project:** Retail Sales, Revenue & Profitability Analytics  
**Dataset:** US Superstore Retail Transactions (`Dataset/raw/Sample - Superstore.csv` → `Dataset/cleaned/superstore_cleaned.csv`)  
**Scope:** End-to-end analytics pipeline spanning Python (inspection, cleaning, EDA), MySQL (schema design, import, SQL business analysis), Microsoft Excel (PivotTables & KPI dashboard), and Microsoft Power BI (interactive executive dashboard).

---

## 1. Business Objectives

1. **Audit & Clean Raw Retail Data:** Identify encoding, formatting, postal code, whitespace, and duplicate anomalies in raw transactional data while preserving financial integrity.
2. **Establish a Single Source of Truth in MySQL:** Model `retail_analytics.orders` with accurate data types, primary key constraints, and standardized SQL KPIs (`COUNT(DISTINCT Order ID)`, order-level AOV).
3. **Diagnose Revenue & Profitability Drivers:** Quantify category, sub-category, regional, product, customer-segment, and seasonal performance using SQL and Python.
4. **Evaluate Discount Margin Erosion:** Determine the discount thresholds where transactions flip from profitable to net loss-making.
5. **Deliver Executive BI Dashboards:** Present verified KPIs and interactive filtering in both Excel and Power BI for business decision-makers.

---

## 2. Dataset Summary

| Attribute | Value |
|---|---|
| **Raw Source** | `Dataset/raw/Sample - Superstore.csv` (`cp1252`, `2,287,806` bytes) |
| **Cleaned Dataset** | `Dataset/cleaned/superstore_cleaned.csv` (`utf-8`, `2,317,087` bytes) |
| **Granularity** | One row = one product line item within an order |
| **Dimensions** | `9,994` rows × `21` columns |
| **Distinct Orders** | `5,009` (`Order ID`) |
| **Distinct Customers** | `793` (`Customer ID`) |
| **Unique Products** | `1,862` `Product ID`s / `1,850` `Product Name`s |
| **Order Date Span** | `2014-01-03` to `2017-12-30` (`48` months) |
| **Ship Date Span** | `2014-01-07` to `2018-01-05` (`0`–`7` days lead time; mean `3.96` days) |
| **Geographic Coverage** | `United States` — `4` Regions, `49` States, `531` Cities, `631` Postal Codes |

For column-by-column definitions, see [02_column_dictionary.md](02_column_dictionary.md).

---

## 3. End-to-End Architecture & Workflow

```text
Dataset/raw/Sample - Superstore.csv (cp1252)
   │
   ├──► Python/01_dataset_inspection.py   ──► Reports/01_dataset_summary.csv & 01_data_quality_report.md
   │
   ├──► Python/02_data_cleaning.py        ──► Dataset/cleaned/superstore_cleaned.csv (utf-8)
   │                                           Reports/02_cleaning_report.md, 03_duplicate_review.csv,
   │                                           04_before_after_validation.md
   │
   └──► Dataset/cleaned/superstore_cleaned.csv
           ├──► SQL/01..05_*.sql          ──► MySQL (`retail_analytics.orders`) & 16 SQL Business Queries
           ├──► Python/03_retail_analysis.py ──► Reports/charts/*.png (8 charts) & 06_business_insights_report.md
           ├──► Excel/Retail_Sales_Profitability_Analytics.xlsx
           └──► PowerBI/Retail_Sales_Profitability_Analytics.pbix
```

---

## 4. Tools & Technologies Used

- **Python (`3.14.7`):** `pandas` (`3.1.2`), `numpy` (`2.5.5`), `matplotlib` (`3.11.2`)
- **Database:** MySQL (`8.0`) — DDL, `LOAD DATA LOCAL INFILE`, CTEs, self-`JOIN`, `CASE`, window functions (`SUM() OVER`, `DENSE_RANK() OVER`)
- **Spreadsheets:** Microsoft Excel (`.xlsx` Table, 5 PivotTables, 5 PivotCharts, KPI summary cards)
- **Business Intelligence:** Microsoft Power BI Desktop (`.pbix` PBIR report layout, DAX measures, interactive slicers)

---

## 5. How to Reproduce the Analysis

### Step 1: Python Inspection, Cleaning & EDA
Run from the project root (`E:\data analytics\projects\Retail_Sales_Analytics`):

```powershell
# Phase 1: Read-only raw dataset inspection
python Python/01_dataset_inspection.py

# Phase 2: Data cleaning & before/after validation (exports superstore_cleaned.csv)
python Python/02_data_cleaning.py

# Phase 4: Exploratory data analysis & chart generation (exports Reports/charts/*.png)
python Python/03_retail_analysis.py
```

*(Note: On systems where the Windows Store alias shadows `python`, invoke your installed Python executable directly, e.g., `py <script>` or `& '<path-to-python.exe>' <script>`.)*

### Step 2: MySQL Database Setup & Queries
Execute the scripts in `SQL/` in order via MySQL Workbench or `mysql` CLI:
1. `SQL/01_create_database.sql`
2. `SQL/02_create_orders_table.sql`
3. `SQL/03_import_data.sql` *(or MySQL Workbench Table Data Import Wizard on `Dataset/cleaned/superstore_cleaned.csv`)*
4. `SQL/04_data_validation.sql`
5. `SQL/05_business_analysis.sql`

*(See [04_mysql_database_design.md](04_mysql_database_design.md) for `local_infile` and `utf8mb4` import settings.)*

### Step 3: BI Workbooks
- **Excel:** Open `Excel/Retail_Sales_Profitability_Analytics.xlsx` and use **Data → Refresh All** if re-linking to an updated `superstore_cleaned.csv`.
- **Power BI:** Open `PowerBI/Retail_Sales_Profitability_Analytics.pbix` in Power BI Desktop and click **Refresh** to reload the data model.

---

## 6. Documentation Index (`Documentation/`)

| File | Scope |
|---|---|
| `01_project_overview_and_architecture.md` | Project overview, objectives, workflow, tech stack, and reproduction steps |
| [02_column_dictionary.md](02_column_dictionary.md) | Business definitions and data types for all 21 columns |
| [03_cleaning_decisions.md](03_cleaning_decisions.md) | Cleaning rationale, duplicate-retention decision, and downstream import notes |
| [04_mysql_database_design.md](04_mysql_database_design.md) | MySQL schema design, indexing strategy, and Workbench/CLI import procedures |
| [05_sql_analysis_guide.md](05_sql_analysis_guide.md) | Detailed guide to all 16 SQL business queries and interview patterns |
| [06_python_excel_powerbi_guide.md](06_python_excel_powerbi_guide.md) | Python EDA architecture, audited Excel & Power BI features, and conclusions |
