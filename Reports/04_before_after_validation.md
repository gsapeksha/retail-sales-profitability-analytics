# Phase 2: Before-and-After Validation Report

**Project:** Retail Sales, Revenue & Profitability Analytics  
**Raw Dataset:** `Dataset/raw/Sample - Superstore.csv` (`cp1252`)  
**Cleaned Dataset:** `Dataset/cleaned/superstore_cleaned.csv` (`utf-8`)  
**Validation Method:** Automated post-export reload check in `Python/02_data_cleaning.py` (`encoding="utf-8"`, `dtype={"Postal Code": str}`).

---

## 1. Before-and-After Comparison Table

| Metric / Check | Before (Raw CSV) | After (Cleaned CSV Reloaded) | Status |
|---|---:|---:|---|
| **File Encoding** | `cp1252` (fails `utf-8`) | `utf-8` | Improved |
| **Row Count** | `9,994` | `9,994` | Preserved (`PASS`) |
| **Column Count** | `21` | `21` | Preserved (`PASS`) |
| **Total Missing Values** | `0` | `0` | Preserved (`PASS`) |
| **Exact Duplicate Rows (all 21 cols)** | `0` | `0` | Preserved (`PASS`) |
| **Duplicate Business Rows (excl. `Row ID`)** | `1` (`Row ID` `3406` & `3407`) | `1` (`Row ID` `3406` & `3407`) | Retained as required (`PASS`) |
| **Unique `Order ID` Count** | `5,009` | `5,009` | Preserved (`PASS`) |
| **Unique `Customer ID` Count** | `793` | `793` | Preserved (`PASS`) |
| **Unique `Product ID` Count** | `1,862` | `1,862` | Preserved (`PASS`) |
| **Unique `Product Name` Count** | `1,850` | `1,850` | Preserved (`PASS`) |
| **`Order Date` Format & Range** | `str` (`M/D/YYYY`), `2014-01-03` to `2017-12-30` | `str` (`YYYY-MM-DD`), `2014-01-03` to `2017-12-30` | Standardized (`PASS`) |
| **`Ship Date` Format & Range** | `str` (`M/D/YYYY`), `2014-01-07` to `2018-01-05` | `str` (`YYYY-MM-DD`), `2014-01-07` to `2018-01-05` | Standardized (`PASS`) |
| **Rows with `Ship Date < Order Date`** | `0` | `0` | Valid (`PASS`) |
| **`Postal Code` Dtype & < 5 Digits** | `int64`, `449` rows `< 5` digits | `str` (`^\d{5}$`), `0` rows `< 5` digits (`449` leading `'0'`) | Standardized (`PASS`) |
| **Leading/Trailing Whitespace (`Product Name`)** | `16` rows | `0` rows | Cleaned (`PASS`) |
| **Non-Breaking Spaces `\xa0` (`Product Name`)** | `225` rows | `0` rows | Cleaned (`PASS`) |
| **Categorical Case Inconsistencies** | `0` | `0` | Verified (`PASS`) |
| **Total `Sales` Sum** | `2,297,200.8603` | `2,297,200.8603` (diff `0.0000000000`) | Exact match (`PASS`) |
| **Total `Profit` Sum** | `286,397.0217` | `286,397.0217` (diff `0.0000000000`) | Exact match (`PASS`) |
| **Total `Quantity` Sum** | `37,873` | `37,873` | Exact match (`PASS`) |
| **Total `Discount` Sum / Mean** | `1,561.0900` / `0.156203` | `1,561.0900` / `0.156203` (diff `0.0000000000`) | Exact match (`PASS`) |

---

## 2. Schema & Data Type Verification (Reloaded Cleaned CSV)

| Column | Raw Dtype | Cleaned Reloaded Dtype | Notes |
|---|---|---|---|
| `Row ID` | `int64` | `int64` | Unique sequential key `1`–`9,994` |
| `Order ID` | `str` | `str` | Clean string key |
| `Order Date` | `str` (`M/D/YYYY`) | `str` (`YYYY-MM-DD`) | Ready for MySQL `DATE` & Power BI Date |
| `Ship Date` | `str` (`M/D/YYYY`) | `str` (`YYYY-MM-DD`) | Ready for MySQL `DATE` & Power BI Date |
| `Ship Mode` | `str` | `str` | 4 consistent categories |
| `Customer ID` | `str` | `str` | 793 unique IDs |
| `Customer Name` | `str` | `str` | UTF-8 accents preserved |
| `Segment` | `str` | `str` | 3 consistent categories |
| `Country` | `str` | `str` | Single value: `United States` |
| `City` | `str` | `str` | 531 unique cities |
| `State` | `str` | `str` | 49 unique states |
| `Postal Code` | `int64` | `str` (`dtype={"Postal Code": str}`) | 5-character zero-padded ZIP string (`VARCHAR(10)` in SQL / Text in Power BI) |
| `Region` | `str` | `str` | 4 consistent categories |
| `Product ID` | `str` | `str` | 1,862 unique IDs |
| `Category` | `str` | `str` | 3 consistent categories |
| `Sub-Category` | `str` | `str` | 17 consistent categories |
| `Product Name` | `str` | `str` | Leading/trailing whitespace & `\xa0` removed |
| `Sales` | `float64` | `float64` | Exact financial precision preserved |
| `Quantity` | `int64` | `int64` | Integer units sold (`1`–`14`) |
| `Discount` | `float64` | `float64` | Fractional discount (`0.0`–`0.8`) |
| `Profit` | `float64` | `float64` | Exact financial precision preserved |

---

## 3. Validation Outcome

All **11 automated validation checks** in `Python/02_data_cleaning.py` passed with zero discrepancies.
