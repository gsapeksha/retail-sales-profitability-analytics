# Reports & Findings Index

**Project:** Retail Sales, Revenue & Profitability Analytics  
**Purpose:** Organized directory of all data quality, validation, and business insight reports produced across Phases 1–4.

---

## 1. Report Inventory (`Reports/`)

| # | File | Phase / Source | Description |
|---:|---|---|---|
| 1 | [01_dataset_summary.csv](01_dataset_summary.csv) | Phase 1 (`01_dataset_inspection.py`) | Column-level schema summary (`21` columns: dtype, non-null, missing, unique count, sample) |
| 2 | [01_data_quality_report.md](01_data_quality_report.md) | Phase 1 (`01_dataset_inspection.py`) | Raw dataset audit: encoding (`cp1252`), sample rows, categorical distributions, numeric stats, and 9 data-quality issues |
| 3 | [02_cleaning_report.md](02_cleaning_report.md) | Phase 2 (`02_data_cleaning.py`) | Log of all standardization steps (`utf-8`, ISO dates, 5-char `Postal Code`, `Product Name` whitespace/NBSP cleanup) |
| 4 | [03_duplicate_review.csv](03_duplicate_review.csv) | Phase 2 (`02_data_cleaning.py`) | Isolated export of flagged business-duplicate pair (`Row ID` `3406` & `3407`, `US-2014-150119`) retained for stakeholder validation |
| 5 | [04_before_after_validation.md](04_before_after_validation.md) | Phase 2 (`02_data_cleaning.py`) | 11/11 automated validation checks confirming zero loss of records (`9,994`) or financial precision |
| 6 | [05_sql_validation_checklist.md](05_sql_validation_checklist.md) | Phase 3 (`04_data_validation.sql`) | MySQL post-import verification template (`PENDING EXECUTION` — no live DB query outputs saved in repo yet) |
| 7 | [06_business_insights_report.md](06_business_insights_report.md) | Phase 4 (`03_retail_analysis.py`) | Executive insights report covering KPIs, trends, categories, sub-categories, regions, top/bottom SKUs, discount impact, and recommendations |
| 8 | [charts/](charts) | Phase 4 (`03_retail_analysis.py`) | 8 publication-ready PNG visualizations (`01_yearly_sales_profit_trend.png` through `08_discount_vs_profitability.png`) |

---

## 2. Cross-Tool KPI Reconciliation

All implemented tools report identical headline KPIs on `superstore_cleaned.csv`:

| KPI | Python (`03_retail_analysis.py`) | Excel (`Pivot_Analysis` KPI Cards) | Power BI (`Page 1` Cards) | MySQL (`04_data_validation.sql` Benchmark) |
|---|---:|---:|---:|---:|
| **Total Sales** | `\$2,297,200.86` | `\$2,297,200.86` | `Total Sales` measure | `2,297,200.8603` *(pending live run)* |
| **Total Profit** | `\$286,397.02` | `\$286,397.02` | `Total Profit` measure | `286,397.0217` *(pending live run)* |
| **Total Orders** | `5,009` | `5,009` | `Total Orders` measure | `5,009` *(pending live run)* |
| **Total Customers** | `793` | `793` | `Total Customers` measure | `793` *(pending live run)* |
| **Profit Margin** | `12.47%` | `12.47%` | `Profit Margin %` measure | `12.47%` *(pending live run)* |

---

## 3. Headline Business Takeaways

- **Growth:** Sales expanded `+51.41%` (`\$484.25K` in 2014 → `\$733.22K` in 2017) and profit grew `+88.60%` (`\$49.54K` → `\$93.44K`); Nov–Dec drives `29.50%` of revenue.
- **Category & Region Mix:** **Technology** (`\$145.45K` profit, `17.40%` margin) and **Office Supplies** (`\$122.49K`, `17.04%`) anchor profits, while **Furniture** (`2.49%` margin) and **Central** region (`7.92%` margin, `24.04%` avg discount) lag due to heavy discounting.
- **Customer Segments:** **Consumer** generates `50.56%` of revenue (`\$1,161.40K`, `11.55%` margin), **Corporate** contributes `30.74%` (`\$706.15K`, `13.03%` margin), and **Home Office** achieves the highest margin (`14.03%` on `\$429.65K`) and highest AOV (`\$472.67`).
- **Discount Ceiling:** `0%` discounts earn `\$320.99K` profit (`29.51%` margin, `0%` loss lines), whereas discounts `>20%` lose money on `96.77%` of line items (`-\$135.38K` cumulative loss).
