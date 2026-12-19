# Retail Sales, Revenue & Profitability — Business Insights Report

**Project:** Retail Sales, Revenue & Profitability Analytics  
**Source Dataset:** `Dataset/cleaned/superstore_cleaned.csv` (`9,994` line items, `2014-01-03` to `2017-12-30`)  
**Analysis Script:** `Python/03_retail_analysis.py`  
**Visualizations:** `Reports/charts/` (`01` through `08`)  
**SQL Alignment:** Logic aligned with `SQL/05_business_analysis.sql` and cross-checked against `Reports/05_sql_validation_checklist.md`

---

## 1. Executive KPI Summary

| KPI | Calculated Result | Notes |
|---|---:|---|
| **Total Sales** | `\$2,297,200.86` | Exact sum: `2,297,200.8603` |
| **Total Profit** | `\$286,397.02` | Exact sum: `286,397.0217` |
| **Overall Profit Margin** | `12.47%` | `Total Profit / Total Sales` |
| **Distinct Orders** | `5,009` | Counted via `Order ID.nunique()`, not `len(df)` |
| **Distinct Customers** | `793` | Across `49` US states and `4` regions |
| **Total Units Sold** | `37,873` | Across `9,994` line items |
| **Average Order Value (AOV)** | `\$458.61` | `Total Sales / 5,009` distinct orders (vs. `\$229.86` line-item avg) |
| **Average Discount Rate** | `15.62%` | `51.99%` of line items carry a discount |

> **Methodology Note:** All `9,994` records—including `1,871` negative-profit line items and the flagged business-duplicate pair (`Row ID` `3406` & `3407`)—are retained to match Phase 2 and `SQL/05_business_analysis.sql`.

---

## 2. Yearly & Monthly Revenue Trends

![Yearly Sales & Profit Trend](charts/01_yearly_sales_profit_trend.png)

| Order Year | Distinct Orders | Units Sold | Total Sales | Total Profit | Margin % | YoY Sales Growth | YoY Profit Growth |
|---:|---:|---:|---:|---:|---:|---:|---:|
| **2014** | 969 | 7,581 | `\$484,247.50` | `\$49,543.97` | 10.23% | — | — |
| **2015** | 1,038 | 7,979 | `\$470,532.51` | `\$61,618.60` | 13.10% | -2.83% | +24.37% |
| **2016** | 1,315 | 9,837 | `\$609,205.60` | `\$81,795.17` | 13.43% | +29.47% | +32.74% |
| **2017** | 1,687 | 12,476 | `\$733,215.26` | `\$93,439.27` | 12.74% | +20.36% | +14.24% |

- **Strong Multi-Year Expansion:** Revenue grew `+51.41%` from 2014 (`\$484.25K`) to 2017 (`\$733.22K`), while annual profit nearly doubled (`+88.60%`, from `\$49.54K` to `\$93.44K`).
- **2015 Margin Recovery:** Despite a slight `-2.83%` dip in 2015 revenue, net profit jumped `+24.37%` as profit margin improved from `10.23%` to `13.10%`.
- **2017 Watchpoint:** In 2017, sales grew `+20.36%`, but profit growth slowed to `+14.24%` and margin slipped from `13.43%` (2016) to `12.74%`.

![Monthly Sales Trend](charts/02_monthly_sales_trend.png)

- **Sharp Q4 Seasonality:** Across the `48` months (`2014-01` to `2017-12`), **November + December alone generated `29.50%` of all-time revenue**.
- **Peak vs. Trough:** Peak monthly revenue occurred in **`2017-11` (`\$118,447.82` sales, `\$9,690.10` profit)**, while the lowest month was **`2014-02` (`\$4,519.89` sales, `\$862.31` profit)**. Notice that `2017-11` delivered an `8.18%` margin—well below the `12.47%` overall average—suggesting heavy promotional discounting during peak holiday volume.

---

## 3. Category & Sub-Category Performance

![Category Performance](charts/03_category_performance.png)

| Category | Line Items | Distinct Orders | Total Sales | Sales Share | Total Profit | Margin % | Avg Discount |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Technology** | 1,847 | 1,544 | `\$836,154.03` | 36.40% | `\$145,454.95` | 17.40% | 13.23% |
| **Furniture** | 2,121 | 1,764 | `\$741,999.80` | 32.30% | `\$18,451.27` | 2.49% | 17.39% |
| **Office Supplies** | 6,026 | 3,742 | `\$719,047.03` | 31.30% | `\$122,490.80` | 17.04% | 15.73% |

- **Balanced Revenue, Skewed Profit:** All three categories contribute roughly one-third of revenue (`31.30%` to `36.40%`), yet **Technology (`50.79%` of total profit)** and **Office Supplies (`42.77%` of total profit)** generate `93.56%` of company profit.
- **Furniture Margin Crisis:** Furniture produces `\$742.00K` in sales (`32.30%` share) but only `\$18.45K` in profit (**`2.49%` margin**), dragged down by high average discounts (`17.39%`) and loss-making sub-categories.

![Sub-Category Profitability](charts/04_subcategory_profitability.png)

- **Top Profit Engines:** **Copiers** (`\$55,617.82` profit, `37.20%` margin, `0` loss lines), **Phones** (`\$44,515.73`, `13.49%`), **Accessories** (`\$41,936.64`, `25.05%`), **Paper** (`\$34,053.57`, `43.39%`), and **Binders** (`\$30,221.76`, `14.86%`).
- **Three Net Loss-Making Sub-Categories:**
  - **Tables:** `-\$17,725.48` net loss (`-8.56%` margin; `203` of `319` lines unprofitable; `26.13%` avg discount)
  - **Bookcases:** `-\$3,472.56` net loss (`-3.02%` margin; `109` of `228` lines unprofitable; `21.11%` avg discount)
  - **Supplies:** `-\$1,189.10` net loss (`-2.55%` margin; `33` of `190` lines unprofitable)
- **Watchlist Sub-Category:** **Machines** generated `\$189,238.63` in sales but only `\$3,384.76` in profit (`1.79%` margin) due to a `30.61%` average discount. Similarly, **Binders** suffered `613` loss-making lines (`37.23%` avg discount) despite ending net positive.

---

## 4. Regional Performance

![Regional Performance](charts/05_regional_performance.png)

| Region | States | Customers | Distinct Orders | Total Sales | Sales Share | Total Profit | Margin % | Avg Order Value | Avg Discount |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **West** | 11 | 686 | 1,611 | `\$725,457.82` | 31.58% | `\$108,418.45` | 14.94% | `\$450.32` | 10.93% |
| **East** | 14 | 674 | 1,401 | `\$678,781.24` | 29.55% | `\$91,522.78` | 13.48% | `\$484.50` | 14.54% |
| **Central** | 13 | 629 | 1,175 | `\$501,239.89` | 21.82% | `\$39,706.36` | 7.92% | `\$426.59` | 24.04% |
| **South** | 11 | 512 | 822 | `\$391,721.91` | 17.05% | `\$46,749.43` | 11.93% | `\$476.55` | 14.73% |

- **West Leads in Volume & Margin:** West delivers `31.58%` of revenue and `37.86%` of total profit (`14.94%` margin) while keeping discounts lowest (`10.93%`).
- **Central Underperforms South in Profit Despite Higher Sales:** Central sells `\$109.52K` more than South (`\$501.24K` vs. `\$391.72K`) yet earns **`\$7,043.07` less profit** (`\$39.71K` vs. `\$46.75K`), directly tied to Central's **`24.04%` average discount**—more than double West's `10.93%`.

---

## 5. Product Winners & Loss-Makers

![Top 10 Profitable Products](charts/06_top10_profitable_products.png)

- **Hero SKU Concentration:** `Canon imageCLASS 2200 Advanced Copier` (`TEC-CO-10004722`) alone earned **`\$25,199.93` in profit** (`40.91%` margin on `\$61,599.82` sales)—representing `8.80%` of the entire company's profit.
- **Tech Dominance in Top 10:** `8` of the top 10 most profitable products are **Technology** items (mostly Copiers and Printers/Shredders), and `3` of them (`Ativa V4110MDD`, `3D Systems Cube Printer`, `Zebra ZM400`) achieved `0.00%` average discount with `26%`–`49%` margins.

![Top 10 Loss-Making Products](charts/07_top10_loss_making_products.png)

- **Severe SKU Losses Driven by Heavy Discounting:**
  1. `Cubify CubeX 3D Printer Double Head Print` (`TEC-MA-10000418`): **`-\$8,879.97` loss** (`-80.00%` margin, `53.33%` avg discount)
  2. `Lexmark MX611dhe Monochrome Laser Printer` (`TEC-MA-10000822`): **`-\$4,589.97` loss** (`-27.27%` margin, `40.00%` avg discount)
  3. `Cubify CubeX 3D Printer Triple Head Print` (`TEC-MA-10004125`): **`-\$3,839.99` loss** (`-48.00%` margin, `50.00%` avg discount)
- **Mix of Machines & Conference Tables:** `4` of the top 10 loss-making products are **Tables** (`Furniture`), and `4` are **Machines** (`Technology`), showing that high-ticket items with `28%`–`53%` discounts cause massive dollar losses.

---

## 6. Discount vs. Profitability Analysis

![Discount vs. Profitability](charts/08_discount_vs_profitability.png)

| Discount Tier | Line Items | Distinct Orders | Total Sales | Total Profit | Profit Margin % | Unprofitable Lines | % Unprofitable |
|---|---:|---:|---:|---:|---:|---:|---:|
| **1. No Discount (0%)** | 4,798 | 2,644 | `\$1,087,908.47` | `\$320,987.60` | **+29.51%** | 0 | **0.00%** |
| **2. Low (1% - 20%)** | 3,803 | 2,507 | `\$846,522.24` | `\$100,785.47` | **+11.91%** | 523 | **13.75%** |
| **3. Moderate (21% - 40%)** | 460 | 400 | `\$234,137.90` | `-\$35,817.47` | **-15.30%** | 415 | **90.22%** |
| **4. High (41% - 60%)** | 215 | 195 | `\$71,048.21` | `-\$28,944.19` | **-40.74%** | 215 | **100.00%** |
| **5. Very High (> 60%)** | 718 | 594 | `\$57,584.04` | `-\$70,614.40` | **-122.63%** | 718 | **100.00%** |

- **Clear Break-Even Threshold at 20%:**
  - At **0% discount**, `0` of `4,798` transactions lost money, generating **`\$320,987.60` in profit**—`\$34,590.58` *more* than the company's total net profit!
  - Above **20% discount**, **`1,348` out of `1,393` line items (`96.77%`) lost money**, wiping out **`\$135,376.06` in cumulative profit** (`-\$35,817.47` + `-\$28,944.19` + `-\$70,614.40`).
  - Above **40% discount** (`933` lines), **100% of transactions were unprofitable**.
- **Linear Correlation:** `r = -0.2195` (negative relationship across individual line items; dollar profit variance also scales with order size).

---

## 7. Python vs. SQL Verification & Discrepancy Check

- **Cross-Check Against Project Benchmarks (`Reports/05_sql_validation_checklist.md`):**
  - `Total Rows`: `9,994` vs. `9,994` (**PASS**)
  - `Distinct Orders`: `5,009` vs. `5,009` (**PASS**)
  - `Distinct Customers`: `793` vs. `793` (**PASS**)
  - `Total Quantity`: `37,873` vs. `37,873` (**PASS**)
  - `Total Sales`: `2,297,200.8603` vs. `2,297,200.8603` (**PASS**)
  - `Total Profit`: `286,397.0217` vs. `286,397.0217` (**PASS**)
- **Alignment with `SQL/05_business_analysis.sql`:**
  - Checked discount boundary precision (`0.0, 0.1, 0.15, 0.2, 0.3, 0.32, 0.4, 0.45, 0.5, 0.6, 0.7, 0.8`) and confirmed `float64` vs. MySQL `DECIMAL(5, 2)` yields identical tier assignments.
  - Checked product grouping `(Product ID, Product Name)` vs. `Product Name` alone and confirmed identical Top 10 Profitable and Top 10 Loss-Making rankings.
- **Remaining Gap:** `SQL/04_data_validation.sql` and `SQL/05_business_analysis.sql` have **not yet been executed against a live MySQL database** (`Reports/05_sql_validation_checklist.md` remains `PENDING EXECUTION`). Once approved and imported into MySQL, run `04_data_validation.sql` and `05_business_analysis.sql` to verify live database parity.

---

## 8. Actionable Business Recommendations

1. **Cap Standard Discounts at 20%:** Require manager sign-off for any discount `> 20%`, as `96.77%` of line items above `20%` lose money and erase `\$135.38K` of profit.
2. **Audit Central Region & Furniture Pricing:** Prioritize discount governance in **Central** (`24.04%` avg discount, `7.92%` margin) and in **Tables** (`-\$17.73K` loss) and **Bookcases** (`-\$3.47K` loss).
3. **Reprice or Restrict Top Loss-Making SKUs:** Immediately halt `40%`–`53%` discounting on Cubify CubeX 3D Printers, Lexmark MX611dhe, and Cisco TelePresence EX90, which together account for over `\$19.1K` in losses.
4. **Protect Holiday Margin (`Nov`–`Dec`):** Because `29.50%` of revenue occurs in Nov–Dec, shift holiday promotions from deep blanket discounts toward bundle offers on high-margin `Copiers`, `Accessories`, and `Paper`.
