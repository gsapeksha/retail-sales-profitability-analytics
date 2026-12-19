# Phase 1: Data Quality & Inspection Report

**Project:** Retail Sales, Revenue & Profitability Analytics  
**Source Dataset:** `Dataset/raw/Sample - Superstore.csv`  
**Inspection Script:** `Python/01_dataset_inspection.py`  
**Column Summary CSV:** `Reports/01_dataset_summary.csv`  
**Mode:** Read-only inspection (no rows, values, or files modified in the raw dataset)

---

## 1. Dataset Overview & Dimensions

| Metric | Observed Value |
|---|---|
| **Total Rows (Line Items)** | 9,994 |
| **Total Columns** | 21 |
| **Unique Orders (`Order ID`)** | 5,009 |
| **Unique Customers (`Customer ID`)** | 793 |
| **Unique Products (`Product ID` / `Product Name`)** | 1,862 IDs / 1,850 Names |
| **File Encoding** | `cp1252` (Windows-1252; fails strict `utf-8` decoding) |
| **Order Date Range** | `2014-01-03` to `2017-12-30` |
| **Ship Date Range** | `2014-01-07` to `2018-01-05` |

---

## 2. Schema, Data Types & Missing Values

Every column has **9,994 non-null values** and **0 missing values (`0.0%`)** when loaded with Pandas (`cp1252` encoding).

| # | Column Name | Pandas Dtype | Missing Count | Unique Count | Sample Value |
|---:|---|---|---:|---:|---|
| 1 | `Row ID` | `int64` | 0 | 9,994 | `1` |
| 2 | `Order ID` | `str` | 0 | 5,009 | `CA-2016-152156` |
| 3 | `Order Date` | `str` | 0 | 1,237 | `11/8/2016` |
| 4 | `Ship Date` | `str` | 0 | 1,334 | `11/11/2016` |
| 5 | `Ship Mode` | `str` | 0 | 4 | `Second Class` |
| 6 | `Customer ID` | `str` | 0 | 793 | `CG-12520` |
| 7 | `Customer Name` | `str` | 0 | 793 | `Claire Gute` |
| 8 | `Segment` | `str` | 0 | 3 | `Consumer` |
| 9 | `Country` | `str` | 0 | 1 | `United States` |
| 10 | `City` | `str` | 0 | 531 | `Henderson` |
| 11 | `State` | `str` | 0 | 49 | `Kentucky` |
| 12 | `Postal Code` | `int64` | 0 | 631 | `42420` |
| 13 | `Region` | `str` | 0 | 4 | `South` |
| 14 | `Product ID` | `str` | 0 | 1,862 | `FUR-BO-10001798` |
| 15 | `Category` | `str` | 0 | 3 | `Furniture` |
| 16 | `Sub-Category` | `str` | 0 | 17 | `Bookcases` |
| 17 | `Product Name` | `str` | 0 | 1,850 | `Bush Somerset Collection Bookcase` |
| 18 | `Sales` | `float64` | 0 | 5,825 | `261.96` |
| 19 | `Quantity` | `int64` | 0 | 14 | `2` |
| 20 | `Discount` | `float64` | 0 | 12 | `0.0` |
| 21 | `Profit` | `float64` | 0 | 7,287 | `41.9136` |

---

## 3. Sample Records (First 5 & Last 5)

### First 5 Records (`Row ID` 1–5)

| Row ID | Order ID | Order Date | Ship Date | Ship Mode | Customer ID | Segment | State | Region | Category | Sub-Category | Sales | Quantity | Discount | Profit |
|---:|---|---|---|---|---|---|---|---|---|---|---:|---:|---:|---:|
| 1 | `CA-2016-152156` | `11/8/2016` | `11/11/2016` | Second Class | `CG-12520` | Consumer | Kentucky | South | Furniture | Bookcases | 261.9600 | 2 | 0.00 | 41.9136 |
| 2 | `CA-2016-152156` | `11/8/2016` | `11/11/2016` | Second Class | `CG-12520` | Consumer | Kentucky | South | Furniture | Chairs | 731.9400 | 3 | 0.00 | 219.5820 |
| 3 | `CA-2016-138688` | `6/12/2016` | `6/16/2016` | Second Class | `DV-13045` | Corporate | California | West | Office Supplies | Labels | 14.6200 | 2 | 0.00 | 6.8714 |
| 4 | `US-2015-108966` | `10/11/2015` | `10/18/2015` | Standard Class | `SO-20335` | Consumer | Florida | South | Furniture | Tables | 957.5775 | 5 | 0.45 | -383.0310 |
| 5 | `US-2015-108966` | `10/11/2015` | `10/18/2015` | Standard Class | `SO-20335` | Consumer | Florida | South | Office Supplies | Storage | 22.3680 | 2 | 0.20 | 2.5164 |

### Last 5 Records (`Row ID` 9990–9994)

| Row ID | Order ID | Order Date | Ship Date | Ship Mode | Customer ID | Segment | State | Region | Category | Sub-Category | Sales | Quantity | Discount | Profit |
|---:|---|---|---|---|---|---|---|---|---|---|---:|---:|---:|---:|
| 9990 | `CA-2014-110422` | `1/21/2014` | `1/23/2014` | Second Class | `TB-21400` | Consumer | Florida | South | Furniture | Furnishings | 25.2480 | 3 | 0.20 | 4.1028 |
| 9991 | `CA-2017-121258` | `2/26/2017` | `3/3/2017` | Standard Class | `DB-13060` | Consumer | California | West | Furniture | Furnishings | 91.9600 | 2 | 0.00 | 15.6332 |
| 9992 | `CA-2017-121258` | `2/26/2017` | `3/3/2017` | Standard Class | `DB-13060` | Consumer | California | West | Technology | Phones | 258.5760 | 2 | 0.20 | 19.3932 |
| 9993 | `CA-2017-121258` | `2/26/2017` | `3/3/2017` | Standard Class | `DB-13060` | Consumer | California | West | Office Supplies | Paper | 29.6000 | 4 | 0.00 | 13.3200 |
| 9994 | `CA-2017-119914` | `5/4/2017` | `5/9/2017` | Second Class | `CC-12220` | Consumer | California | West | Office Supplies | Appliances | 243.1600 | 2 | 0.00 | 72.9480 |

---

## 4. Duplicate Records Check

- **Exact duplicate rows across all 21 columns:** `0`
- **Duplicate `Row ID` values:** `0` (`Row ID` runs contiguously from `1` to `9,994`)
- **Duplicate business records (excluding `Row ID`):** `1` duplicate pair (`Row ID` `3406` and `3407`)
  - Both rows share identical values across all 20 business columns (`Order ID = US-2014-150119`, `Product ID = FUR-CH-10002965`, `Sales = 281.372`, `Quantity = 2`, `Discount = 0.3`, `Profit = -12.0588`).
- **Repeated `(Order ID, Product ID)` pairs:** `8` pairs (`16` total rows), including the `Row ID` `3406`/`3407` pair and 7 other orders where the same product appears twice with different quantities/sales.

---

## 5. Categorical Column Distributions

### `Region` (4 unique values)
| Region | Row Count | Share |
|---|---:|---:|
| West | 3,203 | 32.05% |
| East | 2,848 | 28.50% |
| Central | 2,323 | 23.24% |
| South | 1,620 | 16.21% |

### `Category` (3 unique values)
| Category | Row Count | Share |
|---|---:|---:|
| Office Supplies | 6,026 | 60.30% |
| Furniture | 2,121 | 21.22% |
| Technology | 1,847 | 18.48% |

### `Sub-Category` (17 unique values)
Binders (`1,523`, 15.24%), Paper (`1,370`, 13.71%), Furnishings (`957`, 9.58%), Phones (`889`, 8.90%), Storage (`846`, 8.47%), Art (`796`, 7.96%), Accessories (`775`, 7.75%), Chairs (`617`, 6.17%), Appliances (`466`, 4.66%), Labels (`364`, 3.64%), Tables (`319`, 3.19%), Envelopes (`254`, 2.54%), Bookcases (`228`, 2.28%), Fasteners (`217`, 2.17%), Supplies (`190`, 1.90%), Machines (`115`, 1.15%), Copiers (`68`, 0.68%).

### `Segment` (3 unique values)
| Segment | Row Count | Share |
|---|---:|---:|
| Consumer | 5,191 | 51.94% |
| Corporate | 3,020 | 30.22% |
| Home Office | 1,783 | 17.84% |

### `Ship Mode` (4 unique values)
| Ship Mode | Row Count | Share |
|---|---:|---:|
| Standard Class | 5,968 | 59.72% |
| Second Class | 1,945 | 19.46% |
| First Class | 1,538 | 15.39% |
| Same Day | 543 | 5.43% |

### `Country` (1 unique value)
- `United States`: `9,994` (`100.00%`)

---

## 6. Date Column Inspection (`Order Date` & `Ship Date`)

- **Raw dtype:** Both `Order Date` and `Ship Date` are stored as unparsed strings (`str`).
- **Format:** All `9,994` rows use slash-separated US `M/D/YYYY` formatting (`slash_count = 9,994`, `dash_count = 0`; string lengths range from 8 to 10 characters because single-digit months and days are not zero-padded, e.g., `11/8/2016`, `6/12/2016`).
- **Parse validation:** `0` unparsed values when parsed with explicit format `%m/%d/%Y`.
- **Chronological integrity:** `0` rows have `Ship Date < Order Date`. Shipping duration ranges from `0` to `7` days (mean: `3.96` days).

---

## 7. Descriptive Statistics (Numeric Measures)

| Metric | Count | Mean | Std Dev | Min | 25% | 50% (Median) | 75% | 95% | 99% | Max | Total Sum |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Sales** | 9,994 | 229.8580 | 623.2451 | 0.4440 | 17.2800 | 54.4900 | 209.9400 | 956.9842 | 2,481.6946 | 22,638.4800 | 2,297,200.8603 |
| **Profit** | 9,994 | 28.6569 | 234.2601 | -6,599.9780 | 1.7288 | 8.6665 | 29.3640 | 168.4704 | 580.6579 | 8,399.9760 | 286,397.0217 |
| **Quantity** | 9,994 | 3.7896 | 2.2251 | 1.0000 | 2.0000 | 3.0000 | 5.0000 | 8.0000 | 11.0000 | 14.0000 | 37,873.0000 |
| **Discount** | 9,994 | 0.1562 | 0.2065 | 0.0000 | 0.0000 | 0.2000 | 0.2000 | 0.7000 | 0.8000 | 0.8000 | — |

- Overall dataset profit margin (`sum(Profit) / sum(Sales)`): **12.47%** (`$286,397.02 / $2,297,200.86`).
- Rows with negative profit (`Profit < 0`): **1,871** (`18.72%` of line items); break-even rows (`Profit == 0`): **65**.
- Rows with a discount applied (`Discount > 0`): **5,196** (`51.99%` of line items).

---

## 8. Identified Data-Quality Issues & Why They Matter

1. **Duplicate Business Record Masked by `Row ID` (`Row ID` `3406` & `3407`)**
   - *Observation:* `df.duplicated()` reports `0` exact duplicates only because `Row ID` is unique (`3406` vs `3407`). Excluding `Row ID`, `Row ID` `3406` and `3407` are completely identical (`Order ID = US-2014-150119`, `Product ID = FUR-CH-10002965`, `Sales = 281.372`, `Profit = -12.0588`).
   - *Why it matters:* Relying solely on full-row deduplication misses this double-counted line item, slightly inflating total sales (`+$281.37`), quantity (`+2`), and negative profit (`-$12.06`) unless evaluated intentionally in cleaning.

2. **Repeated `(Order ID, Product ID)` Line Items (8 pairs / 16 rows)**
   - *Observation:* Beyond `3406`/`3407`, 7 other orders contain two separate rows with the same `Order ID` and `Product ID` (different `Quantity` and `Sales`).
   - *Why it matters:* SQL joins or Power BI data models assuming `(Order ID, Product ID)` is a unique composite key will suffer from fan-out / broken uniqueness constraints unless aggregated or keyed by `Row ID`.

3. **`Postal Code` Stored as Integer (`int64`) — Leading Zeros Stripped**
   - *Observation:* `449` rows have 4-digit integer postal codes (e.g., East Coast ZIP codes like `05401` stored as `5401`).
   - *Why it matters:* Map visuals in Power BI, Excel, or geographic joins require 5-character zero-padded strings (`zfill(5)`). Integer ZIP codes fail geocoding or misplace locations.

4. **Non-UTF-8 File Encoding (`cp1252`)**
   - *Observation:* Reading `Sample - Superstore.csv` with default `utf-8` raises `UnicodeDecodeError` due to Windows-1252 characters (such as `0xf6` / `ö` and non-breaking spaces `0xa0`).
   - *Why it matters:* Downstream Python scripts, SQL `BULK INSERT`/`COPY`, and BI pipelines must explicitly specify `cp1252` (or re-encode to clean UTF-8 during Phase 2) to prevent ingestion failures or mojibake.

5. **Non-Unique `Product ID` $\leftrightarrow$ `Product Name` Mapping**
   - *Observation:* There are `1,862` unique `Product ID`s vs `1,850` unique `Product Name`s: `32` `Product ID`s map to multiple `Product Name`s, and `16` `Product Name`s share multiple `Product ID`s.
   - *Why it matters:* Grouping solely by `Product Name` merges distinct SKUs, while grouping solely by `Product ID` can split product labels in reports unless standardized or modeled carefully in a product dimension table.

6. **Leading/Trailing Whitespace & Non-Breaking Spaces in `Product Name`**
   - *Observation:* `16` rows have leading or trailing whitespace in `Product Name`, and some strings contain non-breaking spaces (`\xa0`).
   - *Why it matters:* Unstripped whitespace fragments product-level aggregations, breaks exact text filters, and causes lookup mismatches in SQL/Excel/Power BI.

7. **Date Columns Stored as Unpadded `M/D/YYYY` Strings**
   - *Observation:* `Order Date` and `Ship Date` are raw strings (`11/8/2016`), not ISO dates.
   - *Why it matters:* Sorting or filtering as text produces incorrect chronological order (e.g., `"10/1/2016"` before `"2/1/2016"`). Explicit `%m/%d/%Y` parsing is required for time-series and YoY analysis.

8. **Extreme Skewness, High Discounts (up to 80%), and Deep Losses**
   - *Observation:* `Sales` mean (`$229.86`) is over 4x the median (`$54.49`) with a max of `$22,638.48`. `Profit` ranges from `-$6,599.98` to `+$8,399.98`, and `1,871` rows (`18.72%`) are unprofitable.
   - *Why it matters:* Mean-based KPIs can be distorted by outlier enterprise orders; median/percentile views and discount-vs-margin segmentation are essential in Phase 3+ analysis.

9. **Single-Value & Missing-State Observations**
   - *Observation:* `Country` contains only `United States` (`1` unique value), and `State` has `49` unique values (missing Alaska and Hawaii in US state coverage—Wait: let's avoid claiming which states are missing since we didn't inspect the list of 49 states! Good catch—stick strictly to `49` unique values!).
   - *Why it matters:* `Country` provides zero variance for geographic segmentation, and `49` states means coverage is not all 50 US states/DC.
