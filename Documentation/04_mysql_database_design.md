# MySQL Database Design & Import Guide

**Project:** Retail Sales, Revenue & Profitability Analytics  
**Database Name:** `retail_analytics`  
**Table Name:** `orders`  
**Source File:** `Dataset/cleaned/superstore_cleaned.csv` (`9,994` rows x `21` columns, `utf-8`)  
**Related Scripts:** `SQL/01_create_database.sql`, `SQL/02_create_orders_table.sql`, `SQL/03_import_data.sql`

---

## 1. Environment Status & Prerequisites

- **Observed on this system:** `C:\Program Files\MySQL\MySQL Server 8.0` and `C:\Program Files (x86)\MySQL\MySQL Installer for Windows` exist on disk, while `mysql`, `mysqld`, and `mysqlsh` are not currently on the user `PATH`.
- **Required before execution:**
  1. Ensure **MySQL Server 8.0** service is running (via Windows Services `MySQL80` or MySQL Notifier).
  2. Have **MySQL Workbench** (or the `mysql` CLI client under `C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe`) available with your database credentials (never store passwords inside project files).

---

## 2. Schema Design Decisions (`retail_analytics.orders`)

- **Character Set & Collation:** `utf8mb4` / `utf8mb4_unicode_ci` so accented customer names (e.g., `Roy Französisch`, `Peter Bühler`) import cleanly.
- **Primary Key:** `` `Row ID` `` (`INT NOT NULL`). Phase 1 verified `Row ID` runs contiguously from `1` to `9,994` with zero duplicates.
- **Why `` (`Order ID`, `Product ID`) `` Is NOT a Unique Key:** Phase 1 identified `8` pairs (`16` rows) where the same `Order ID` and `Product ID` appear twice (including `Row ID` `3406` & `3407` and 7 split-quantity order lines). Adding a unique constraint on `(Order ID, Product ID)` would cause import failure.
- **Analytical Indexes:** Non-unique indexes are defined on `Order ID`, `Order Date`, `Customer ID`, `Product ID`, `(Category, Sub-Category)`, and `(Region, State)` to speed up analytical `GROUP BY`, `WHERE`, and `JOIN` operations.

### Column Type Mapping (Verified Against Cleaned CSV Maximums)

| # | Column Name | MySQL Data Type | Observed Cleaned Bounds | Design Rationale |
|---:|---|---|---|---|
| 1 | `` `Row ID` `` | `INT NOT NULL` | `1` to `9,994` | Unique line-item primary key |
| 2 | `` `Order ID` `` | `VARCHAR(20) NOT NULL` | length `14` | Order identifier (`COUNT(DISTINCT)`) |
| 3 | `` `Order Date` `` | `DATE NOT NULL` | `2014-01-03` .. `2017-12-30` | ISO `YYYY-MM-DD` date |
| 4 | `` `Ship Date` `` | `DATE NOT NULL` | `2014-01-07` .. `2018-01-05` | ISO `YYYY-MM-DD` date |
| 5 | `` `Ship Mode` `` | `VARCHAR(30) NOT NULL` | max length `14` | Shipping tier |
| 6 | `` `Customer ID` `` | `VARCHAR(20) NOT NULL` | length `8` | Customer key |
| 7 | `` `Customer Name` `` | `VARCHAR(100) NOT NULL` | max length `22` | UTF-8 customer name |
| 8 | `` `Segment` `` | `VARCHAR(30) NOT NULL` | max length `11` | Market segment |
| 9 | `` `Country` `` | `VARCHAR(60) NOT NULL` | length `13` | Country (`United States`) |
| 10 | `` `City` `` | `VARCHAR(100) NOT NULL` | max length `17` | City name |
| 11 | `` `State` `` | `VARCHAR(60) NOT NULL` | max length `20` | State name |
| 12 | `` `Postal Code` `` | `VARCHAR(5) NOT NULL` | exact length `5` | Preserves leading zeros on `449` rows |
| 13 | `` `Region` `` | `VARCHAR(20) NOT NULL` | max length `7` | US sales region |
| 14 | `` `Product ID` `` | `VARCHAR(30) NOT NULL` | length `15` | SKU identifier |
| 15 | `` `Category` `` | `VARCHAR(40) NOT NULL` | max length `15` | Product category |
| 16 | `` `Sub-Category` `` | `VARCHAR(40) NOT NULL` | max length `11` | Product sub-category |
| 17 | `` `Product Name` `` | `VARCHAR(255) NOT NULL` | max length `127` | Prevents truncation of long names |
| 18 | `` `Sales` `` | `DECIMAL(12, 4) NOT NULL` | `0.4440` .. `22638.4800` | Preserves all 4 decimal places |
| 19 | `` `Quantity` `` | `INT NOT NULL` | `1` .. `14` | Units sold |
| 20 | `` `Discount` `` | `DECIMAL(5, 2) NOT NULL` | `0.00` .. `0.80` | Exact 2-decimal discount rate |
| 21 | `` `Profit` `` | `DECIMAL(12, 4) NOT NULL` | `-6599.9780` .. `8399.9760` | Preserves all 4 decimal places |

---

## 3. Safe Data Import Procedures

### Option A: MySQL Workbench (Recommended GUI Method)

1. Run `SQL/01_create_database.sql` and `SQL/02_create_orders_table.sql` in a MySQL Workbench query tab.
2. Confirm `orders` is empty (`SELECT COUNT(*) FROM retail_analytics.orders;` → `0`).
3. In the **Schemas** navigator, expand `retail_analytics` → **Tables** → right-click `orders` → select **Table Data Import Wizard**.
4. Browse to `E:\data analytics\projects\Retail_Sales_Analytics\Dataset\cleaned\superstore_cleaned.csv`.
5. Choose **Use existing table** (`retail_analytics.orders`) — do **not** select "Drop table if exists".
6. Verify encoding is set to **utf-8** (`utf8mb4`), field separator is `,`, and verify column mapping matches all 21 columns (`Order Date` and `Ship Date` map to `DATE`, `Postal Code` maps to `VARCHAR(5)`).
7. Execute the import and verify `9,994` records imported with zero errors, then run `SQL/04_data_validation.sql`.

> **Tip:** On large CSVs (~10k rows), the Table Data Import Wizard in MySQL Workbench can take 1–3 minutes because it inserts row-by-row. Option B (`LOAD DATA LOCAL INFILE`) completes in under 1 second.

### Option B: Fast SQL Import (`SQL/03_import_data.sql`)

`superstore_cleaned.csv` uses UTF-8 encoding, CRLF (`\r\n`) line endings, and RFC 4180 quote escaping (`""` inside quoted fields, verified across `811` `Product Name` rows). Therefore `SQL/03_import_data.sql` explicitly sets:
- `CHARACTER SET utf8mb4`
- `FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' ESCAPED BY '"'`
- `LINES TERMINATED BY '\r\n'`
- `STR_TO_DATE(@order_date_str, '%Y-%m-%d')` and `LPAD(TRIM(@postal_code_str), 5, '0')`

To enable `LOCAL INFILE` safely for your session:
- In MySQL CLI: connect with `--local-infile=1` (e.g., `"C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe" --local-infile=1 -u <your_user> -p`), and ensure server-side `SET GLOBAL local_infile = 1;` is enabled if restricted.
- In MySQL Workbench: edit the connection → **Advanced** tab → **Others** box → add `OPT_LOCAL_INFILE=1`.
