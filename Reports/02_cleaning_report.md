# Phase 2: Data Cleaning Report

**Project:** Retail Sales, Revenue & Profitability Analytics  
**Raw Input:** `Dataset/raw/Sample - Superstore.csv` (unchanged)  
**Cleaned Output:** `Dataset/cleaned/superstore_cleaned.csv`  
**Cleaning Script:** `Python/02_data_cleaning.py`  
**Duplicate Review CSV:** `Reports/03_duplicate_review.csv`

---

## 1. Summary of Cleaning Operations

Every transformation applied in `Python/02_data_cleaning.py` was non-destructive and verified against the original dataset. All `9,994` rows and `21` columns were preserved.

| # | Operation | Scope / Affected Records | Reason & Analytical Benefit |
|---:|---|---|---|
| 1 | **Character Encoding Conversion (`cp1252` → `utf-8`)** | Entire file (`89` `Customer Name` rows and `278` `Product Name` rows contain non-ASCII characters such as `ö`, `ü`, `ä`, and `\xa0`) | Raw file fails strict `utf-8` decoding (`UnicodeDecodeError`). Converting to `utf-8` ensures compatibility with MySQL (`utf8mb4`), Power BI, and cross-platform Python scripts while preserving accented customer names (e.g., `Roy Französisch`, `Peter Bühler`). |
| 2 | **Date Standardization (`M/D/YYYY` → `YYYY-MM-DD`)** | `Order Date` (`9,994` rows) and `Ship Date` (`9,994` rows) | Raw unpadded US dates (e.g., `11/8/2016`) sort incorrectly as strings and fail MySQL `DATE` imports. Standardizing to ISO 8601 (`YYYY-MM-DD`, e.g., `2016-11-08`) guarantees chronological sorting and native SQL/Power BI date parsing. |
| 3 | **Postal Code Zero-Padding (`int64` → 5-char text)** | `Postal Code` (`449` rows padded from 4 digits to 5 digits with a leading `0`, e.g., `6824` → `06824`) | Integer storage stripped leading zeros on East Coast US ZIP codes, breaking geographic joins and map visualizations. Storing as 5-character zero-padded text preserves valid US ZIP format. |
| 4 | **Whitespace & NBSP Normalization** | `Product Name` (`241` rows modified: `225` with non-breaking space `\xa0`, `16` with leading/trailing spaces); all other text columns verified clean (`0` changes) | Non-breaking spaces (`\xa0`) and leading/trailing spaces fragment product groupings and cause text filter mismatches in SQL and Power BI. Replacing `\xa0` with regular space `' '` and stripping outer whitespace eliminated all `241` issues without altering unique product count (`1,850`). |
| 5 | **Numeric Type Enforcement** | `Row ID` (`int64`), `Quantity` (`int64`), `Sales` (`float64`), `Discount` (`float64`), `Profit` (`float64`) | Validates that every numeric measure parses cleanly with zero coercions or nulls and retains exact raw precision. |
| 6 | **Categorical Consistency Audit** | `Ship Mode`, `Segment`, `Country`, `Region`, `Category`, `Sub-Category`, `State`, `City` | Confirmed `0` leading/trailing whitespace issues and `0` case-inconsistency duplicates across all categorical columns. |
| 7 | **Non-Destructive Duplicate Flagging** | `Row ID` `3406` and `3407` (`Order ID = US-2014-150119`, `Product ID = FUR-CH-10002965`) | Both rows were retained in `superstore_cleaned.csv` and exported to `Reports/03_duplicate_review.csv` for business sign-off rather than silently deleting valid or potentially double-entered revenue. |

---

## 2. Duplicate Review Summary (`Reports/03_duplicate_review.csv`)

- **Flagged Pair:** `Row ID` `3406` and `Row ID` `3407`
- **Order Details:** `Order ID = US-2014-150119`, `Order Date = 2014-04-23`, `Ship Date = 2014-04-27`, `Customer ID = LB-16795` (`Laurel Beltran`), `Product ID = FUR-CH-10002965` (`Global Leather Highback Executive Chair with Pneumatic Height Adjustment, Black`), `Sales = 281.372`, `Quantity = 2`, `Discount = 0.3`, `Profit = -12.0588`.
- **Why Flagged:** Every business column (20 of 21 columns) is identical; only `Row ID` differs (`3406` vs `3407`).
- **Why Business Validation Is Required:** Without source ERP/invoice verification, it is impossible to tell whether this is an accidental double entry (overstating Sales by `\$281.372` and Losses by `\$12.0588`) or two separate identical line items placed on the same order. Both rows remain in the cleaned dataset pending validation.
