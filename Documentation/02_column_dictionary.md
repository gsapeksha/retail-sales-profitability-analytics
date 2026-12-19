# Column Dictionary — Sample Superstore Dataset

**Project:** Retail Sales, Revenue & Profitability Analytics  
**Source File:** `Dataset/raw/Sample - Superstore.csv`  
**Granularity:** One row represents a single product line item within a customer order (`9,994` line items across `5,009` orders).

| # | Column Name | Observed Dtype | Business Meaning & Analytical Role |
|---:|---|---|---|
| 1 | `Row ID` | `int64` | Sequential row identifier (`1` to `9,994`) acting as the unique record key for each line item in the raw CSV. |
| 2 | `Order ID` | `str` | Transaction/order identifier (e.g., `CA-2016-152156`, `US-2015-108966`). Multiple line items share the same `Order ID` when a customer buys multiple products in one order (`5,009` unique orders). |
| 3 | `Order Date` | `str` | Date the customer placed the order (raw `M/D/YYYY` text format; spans `2014-01-03` to `2017-12-30`). Primary time dimension for revenue trends, seasonality, and YoY growth. |
| 4 | `Ship Date` | `str` | Date the order shipped (raw `M/D/YYYY` text format; spans `2014-01-07` to `2018-01-05`). Used with `Order Date` to compute order-to-ship lead time (`0`–`7` days). |
| 5 | `Ship Mode` | `str` | Fulfillment service tier selected for the order (`Standard Class`, `Second Class`, `First Class`, `Same Day`). Used for logistics and fulfillment mix analysis. |
| 6 | `Customer ID` | `str` | Unique identifier assigned to each customer (`793` unique customers). Essential for customer retention, frequency, lifetime value, and Pareto/cohort analysis. |
| 7 | `Customer Name` | `str` | Full name of the customer (`793` unique names; 1-to-1 with `Customer ID`). Used for readable customer reporting. |
| 8 | `Segment` | `str` | Customer market segment (`Consumer`, `Corporate`, `Home Office`). Used to compare revenue and margin across buyer types. |
| 9 | `Country` | `str` | Country of the shipping destination (`United States` across all `9,994` records). Provides geographic context; constant across the dataset. |
| 10 | `City` | `str` | Destination city (`531` unique cities). Supports granular local market performance analysis. |
| 11 | `State` | `str` | Destination US state (`49` unique states). Key geographic dimension for state-level revenue, discount, and loss analysis. |
| 12 | `Postal Code` | `int64` | Destination 5-digit US ZIP code (`631` unique values). Currently stored as an integer, stripping leading zeros on `449` records; should be converted to 5-character text for mapping. |
| 13 | `Region` | `str` | US sales territory (`West`, `East`, `Central`, `South`). Top-level regional grouping for executive KPI scorecards. |
| 14 | `Product ID` | `str` | SKU/product code (`1,862` unique IDs, prefixed by category/sub-category such as `FUR-BO-...`). Used for product-level tracking, though `32` IDs map to multiple `Product Name` strings. |
| 15 | `Category` | `str` | High-level product hierarchy (`Office Supplies`, `Furniture`, `Technology`). Primary merchandising grouping for revenue and margin comparison. |
| 16 | `Sub-Category` | `str` | Mid-level product grouping (`17` sub-categories such as `Binders`, `Chairs`, `Phones`, `Tables`). Crucial for identifying profit drivers vs. loss-making product lines. |
| 17 | `Product Name` | `str` | Descriptive name of the product (`1,850` unique values). Note: `16` rows contain leading/trailing whitespace and `16` product names map to multiple `Product ID`s. |
| 18 | `Sales` | `float64` | Line-item net sales revenue (in USD, post-discount). Primary top-line revenue metric (`$2,297,200.86` total). |
| 19 | `Quantity` | `int64` | Number of units sold on the line item (`1` to `14` units; `37,873` total units). Used for volume and implied unit-price analysis. |
| 20 | `Discount` | `float64` | Fractional discount rate applied to the line item (`0.00` to `0.80`, i.e., 0% to 80%). Key variable for analyzing margin erosion and pricing policy impact. |
| 21 | `Profit` | `float64` | Net profit or loss earned on the line item in USD (`-$6,599.98` to `+$8,399.98`; `$286,397.02` total). Primary bottom-line profitability metric. |
