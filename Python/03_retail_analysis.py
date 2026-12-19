"""
Phase 4: Retail Sales, Revenue & Profitability Analysis Script
Project: Retail Sales, Revenue & Profitability Analytics
Input  : Dataset/cleaned/superstore_cleaned.csv (UTF-8, read-only)
Outputs: 8 PNG charts in Reports/charts/ + detailed console summary

This script reuses the cleaned dataset and mirrors the business logic defined in
SQL/05_business_analysis.sql using pandas, numpy, and matplotlib.
"""

from pathlib import Path
import os
import tempfile
import textwrap
import numpy as np
import pandas as pd

os.environ.setdefault("MPLCONFIGDIR", tempfile.gettempdir())
import matplotlib

# Use the non-interactive 'Agg' backend so charts save cleanly without a GUI window
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick


# ---------------------------------------------------------------------------
# 1. File Paths (Relative to Project Root)
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
CLEANED_DATA_PATH = PROJECT_ROOT / "Dataset" / "cleaned" / "superstore_cleaned.csv"
CHARTS_DIR = PROJECT_ROOT / "Reports" / "charts"


def format_currency_short(value: float) -> str:
    """Format large dollar amounts cleanly (e.g., $2.30M, $450.2K, -$6.6K)."""
    abs_val = abs(value)
    sign = "-" if value < 0 else ""
    if abs_val >= 1_000_000:
        return f"{sign}${abs_val / 1_000_000:,.2f}M"
    if abs_val >= 1_000:
        return f"{sign}${abs_val / 1_000:,.1f}K"
    return f"{sign}${abs_val:,.0f}"


def shorten_label(text: str, max_len: int = 42) -> str:
    """Shorten long product names cleanly so chart y-axis labels stay readable."""
    if len(text) <= max_len:
        return text
    return textwrap.shorten(text, width=max_len, placeholder="...")


def load_cleaned_data(csv_path: Path) -> pd.DataFrame:
    """Load the cleaned CSV while preserving Postal Code leading zeros and dates."""
    if not csv_path.exists():
        raise FileNotFoundError(f"Cleaned dataset not found: {csv_path}")

    df = pd.read_csv(
        csv_path,
        encoding="utf-8",
        dtype={"Postal Code": str},
        parse_dates=["Order Date", "Ship Date"],
    )

    # Helpful time columns for yearly and monthly trend analysis
    df["Order Year"] = df["Order Date"].dt.year
    df["Order Month"] = df["Order Date"].dt.month
    df["Year-Month"] = df["Order Date"].dt.to_period("M").astype(str)
    return df


# ---------------------------------------------------------------------------
# 2. Core Analytical Functions (Aligned with SQL/05_business_analysis.sql)
# ---------------------------------------------------------------------------
def compute_overall_kpis(df: pd.DataFrame) -> dict:
    """Compute top-level KPIs (distinct Order IDs, Sales, Profit, Margin, AOV)."""
    total_line_items = int(len(df))
    total_orders = int(df["Order ID"].nunique())
    total_customers = int(df["Customer ID"].nunique())
    total_units = int(df["Quantity"].sum())
    total_sales = float(df["Sales"].sum())
    total_profit = float(df["Profit"].sum())
    profit_margin_pct = (total_profit / total_sales * 100.0) if total_sales else 0.0
    avg_order_value = (total_sales / total_orders) if total_orders else 0.0
    avg_line_item_sales = float(df["Sales"].mean())
    avg_discount_pct = float(df["Discount"].mean() * 100.0)

    return {
        "total_line_items": total_line_items,
        "total_orders": total_orders,
        "total_customers": total_customers,
        "total_units": total_units,
        "total_sales": total_sales,
        "total_profit": total_profit,
        "profit_margin_pct": profit_margin_pct,
        "avg_order_value": avg_order_value,
        "avg_line_item_sales": avg_line_item_sales,
        "avg_discount_pct": avg_discount_pct,
    }


def analyze_yearly_trends(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate Sales, Profit, Margin %, Distinct Orders, and YoY growth by year."""
    yearly = (
        df.groupby("Order Year", as_index=False)
        .agg(
            distinct_orders=("Order ID", "nunique"),
            units_sold=("Quantity", "sum"),
            total_sales=("Sales", "sum"),
            total_profit=("Profit", "sum"),
        )
        .sort_values("Order Year")
    )
    yearly["profit_margin_pct"] = (yearly["total_profit"] / yearly["total_sales"]) * 100.0
    yearly["yoy_sales_growth_pct"] = yearly["total_sales"].pct_change() * 100.0
    yearly["yoy_profit_growth_pct"] = yearly["total_profit"].pct_change() * 100.0
    return yearly


def analyze_monthly_trends(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate monthly Sales, Profit, and Distinct Orders chronologically."""
    monthly = (
        df.groupby(["Order Year", "Order Month", "Year-Month"], as_index=False)
        .agg(
            distinct_orders=("Order ID", "nunique"),
            total_sales=("Sales", "sum"),
            total_profit=("Profit", "sum"),
        )
        .sort_values(["Order Year", "Order Month"])
        .reset_index(drop=True)
    )
    monthly["profit_margin_pct"] = (monthly["total_profit"] / monthly["total_sales"]) * 100.0
    monthly["cumulative_sales"] = monthly["total_sales"].cumsum()
    return monthly


def analyze_category_performance(df: pd.DataFrame) -> pd.DataFrame:
    """Analyze Sales, Profit, Sales Share %, Margin %, and Avg Discount by Category."""
    total_company_sales = df["Sales"].sum()
    cat = (
        df.groupby("Category", as_index=False)
        .agg(
            line_items=("Row ID", "count"),
            distinct_orders=("Order ID", "nunique"),
            units_sold=("Quantity", "sum"),
            total_sales=("Sales", "sum"),
            total_profit=("Profit", "sum"),
            avg_discount_pct=("Discount", lambda s: s.mean() * 100.0),
        )
        .sort_values("total_sales", ascending=False)
        .reset_index(drop=True)
    )
    cat["sales_share_pct"] = (cat["total_sales"] / total_company_sales) * 100.0
    cat["profit_margin_pct"] = (cat["total_profit"] / cat["total_sales"]) * 100.0
    return cat


def analyze_subcategory_performance(df: pd.DataFrame) -> pd.DataFrame:
    """Analyze Sales, Profit, Margin %, and Loss-Making Lines by Sub-Category."""
    sub = (
        df.assign(is_loss=np.where(df["Profit"] < 0, 1, 0))
        .groupby(["Category", "Sub-Category"], as_index=False)
        .agg(
            line_items=("Row ID", "count"),
            distinct_orders=("Order ID", "nunique"),
            units_sold=("Quantity", "sum"),
            total_sales=("Sales", "sum"),
            total_profit=("Profit", "sum"),
            avg_discount_pct=("Discount", lambda s: s.mean() * 100.0),
            loss_making_lines=("is_loss", "sum"),
        )
        .sort_values("total_profit", ascending=False)
        .reset_index(drop=True)
    )
    sub["profit_margin_pct"] = (sub["total_profit"] / sub["total_sales"]) * 100.0
    return sub


def analyze_regional_performance(df: pd.DataFrame) -> pd.DataFrame:
    """Analyze Sales, Profit, Margin %, Distinct Orders, and AOV by Region."""
    total_company_sales = df["Sales"].sum()
    reg = (
        df.groupby("Region", as_index=False)
        .agg(
            states_covered=("State", "nunique"),
            distinct_customers=("Customer ID", "nunique"),
            distinct_orders=("Order ID", "nunique"),
            total_sales=("Sales", "sum"),
            total_profit=("Profit", "sum"),
            avg_discount_pct=("Discount", lambda s: s.mean() * 100.0),
        )
        .sort_values("total_sales", ascending=False)
        .reset_index(drop=True)
    )
    reg["sales_share_pct"] = (reg["total_sales"] / total_company_sales) * 100.0
    reg["profit_margin_pct"] = (reg["total_profit"] / reg["total_sales"]) * 100.0
    reg["avg_order_value"] = reg["total_sales"] / reg["distinct_orders"]
    return reg


def analyze_products(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return Top 10 Profitable Products and Top 10 Loss-Making Products.

    Grouped by (Product ID, Product Name, Category, Sub-Category) to match
    SQL/05_business_analysis.sql Queries 6-8.
    """
    products = (
        df.groupby(["Product ID", "Product Name", "Category", "Sub-Category"], as_index=False)
        .agg(
            distinct_orders=("Order ID", "nunique"),
            units_sold=("Quantity", "sum"),
            total_sales=("Sales", "sum"),
            total_profit=("Profit", "sum"),
            avg_discount_pct=("Discount", lambda s: s.mean() * 100.0),
        )
    )
    products["profit_margin_pct"] = (products["total_profit"] / products["total_sales"]) * 100.0

    top_profitable = products.sort_values("total_profit", ascending=False).head(10).reset_index(drop=True)
    top_losses = (
        products[products["total_profit"] < 0]
        .sort_values("total_profit", ascending=True)
        .head(10)
        .reset_index(drop=True)
    )
    return top_profitable, top_losses


def analyze_discount_vs_profit(df: pd.DataFrame) -> tuple[pd.DataFrame, float]:
    """Group line items into the same 5 discount tiers used in SQL Query 11."""
    conditions = [
        df["Discount"] == 0.0,
        (df["Discount"] > 0.0) & (df["Discount"] <= 0.20),
        (df["Discount"] > 0.20) & (df["Discount"] <= 0.40),
        (df["Discount"] > 0.40) & (df["Discount"] <= 0.60),
    ]
    choices = [
        "1. No Discount (0%)",
        "2. Low (1% - 20%)",
        "3. Moderate (21% - 40%)",
        "4. High (41% - 60%)",
    ]

    temp = df.copy()
    temp["discount_tier"] = np.select(conditions, choices, default="5. Very High (> 60%)")
    temp["is_loss"] = np.where(temp["Profit"] < 0, 1, 0)

    tiers = (
        temp.groupby("discount_tier", as_index=False)
        .agg(
            line_items=("Row ID", "count"),
            distinct_orders=("Order ID", "nunique"),
            total_sales=("Sales", "sum"),
            total_profit=("Profit", "sum"),
            unprofitable_lines=("is_loss", "sum"),
        )
        .sort_values("discount_tier")
        .reset_index(drop=True)
    )
    tiers["profit_margin_pct"] = (tiers["total_profit"] / tiers["total_sales"]) * 100.0
    tiers["pct_lines_unprofitable"] = (tiers["unprofitable_lines"] / tiers["line_items"]) * 100.0

    # Pearson correlation between Discount and Profit using NumPy
    corr_discount_profit = float(np.corrcoef(df["Discount"], df["Profit"])[0, 1])
    return tiers, corr_discount_profit


# ---------------------------------------------------------------------------
# 3. Chart Generation Functions (Saved to Reports/charts/)
# ---------------------------------------------------------------------------
def configure_plot_style() -> None:
    """Apply clean, readable matplotlib styling across all portfolio charts."""
    plt.rcParams.update(
        {
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "axes.edgecolor": "#CCCCCC",
            "axes.grid": True,
            "grid.color": "#EEEEEE",
            "grid.linestyle": "--",
            "grid.linewidth": 0.7,
            "font.size": 10,
            "axes.titlesize": 13,
            "axes.titleweight": "bold",
            "axes.labelsize": 10.5,
        }
    )


def save_yearly_chart(yearly: pd.DataFrame, out_dir: Path) -> Path:
    """Chart 1: Yearly Sales & Profit with Margin % annotations."""
    fig, ax1 = plt.subplots(figsize=(9, 5.2))
    x = np.arange(len(yearly))
    width = 0.36

    bars_sales = ax1.bar(x - width / 2, yearly["total_sales"], width, label="Total Sales ($)", color="#2B5B84")
    bars_profit = ax1.bar(x + width / 2, yearly["total_profit"], width, label="Total Profit ($)", color="#2E8B57")

    ax1.set_title("Yearly Sales & Profit Trend (2014–2017)", pad=14)
    ax1.set_xlabel("Order Year")
    ax1.set_ylabel("Amount (USD)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(yearly["Order Year"].astype(str))
    ax1.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    ax1.set_ylim(0, yearly["total_sales"].max() * 1.18)

    for bar in bars_sales:
        h = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width() / 2, h + 10000, format_currency_short(h), ha="center", va="bottom", fontsize=8.5)
    for bar, margin in zip(bars_profit, yearly["profit_margin_pct"]):
        h = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width() / 2, h + 10000, f"{format_currency_short(h)}\n({margin:.1f}%)", ha="center", va="bottom", fontsize=8)

    ax1.legend(loc="upper left", frameon=True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    fig.tight_layout()

    out_path = out_dir / "01_yearly_sales_profit_trend.png"
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    return out_path


def save_monthly_chart(monthly: pd.DataFrame, out_dir: Path) -> Path:
    """Chart 2: Monthly Sales Trend across 2014-2017 with peak month callout."""
    fig, ax = plt.subplots(figsize=(11.5, 5.2))
    x = np.arange(len(monthly))

    ax.plot(x, monthly["total_sales"], color="#1F4E79", linewidth=2.0, marker="o", markersize=4, label="Monthly Sales ($)")
    ax.fill_between(x, monthly["total_sales"], color="#1F4E79", alpha=0.10)

    # Highlight peak month
    peak_idx = int(monthly["total_sales"].idxmax())
    peak_row = monthly.loc[peak_idx]
    ax.scatter([peak_idx], [peak_row["total_sales"]], color="#D95F02", s=65, zorder=5)
    ax.annotate(
        f"Peak: {peak_row['Year-Month']}\n(${peak_row['total_sales']:,.0f})",
        xy=(peak_idx, peak_row["total_sales"]),
        xytext=(peak_idx - 7, peak_row["total_sales"] * 0.94),
        arrowprops={"arrowstyle": "->", "color": "#D95F02", "lw": 1.2},
        fontsize=9,
        fontweight="bold",
        color="#B03A00",
    )

    ax.set_title("Monthly Sales Trend (Jan 2014 – Dec 2017)", pad=14)
    ax.set_xlabel("Order Month (Year-Month)")
    ax.set_ylabel("Monthly Sales (USD)")
    ax.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))

    # Show every 3rd month on x-axis for clean spacing
    tick_positions = np.arange(0, len(monthly), 3)
    ax.set_xticks(tick_positions)
    ax.set_xticklabels(monthly["Year-Month"].iloc[tick_positions], rotation=45, ha="right")
    ax.set_ylim(0, monthly["total_sales"].max() * 1.12)
    ax.legend(loc="upper left", frameon=True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()

    out_path = out_dir / "02_monthly_sales_trend.png"
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    return out_path


def save_category_chart(cat: pd.DataFrame, out_dir: Path) -> Path:
    """Chart 3: Category Sales vs. Profit & Margin %."""
    fig, ax = plt.subplots(figsize=(9, 5.2))
    x = np.arange(len(cat))
    width = 0.36

    b1 = ax.bar(x - width / 2, cat["total_sales"], width, label="Total Sales ($)", color="#3B75AF")
    b2 = ax.bar(x + width / 2, cat["total_profit"], width, label="Total Profit ($)", color="#48A96D")

    ax.set_title("Category Performance: Sales, Profit & Margin %", pad=14)
    ax.set_xlabel("Product Category")
    ax.set_ylabel("Amount (USD)")
    ax.set_xticks(x)
    ax.set_xticklabels(cat["Category"])
    ax.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    ax.set_ylim(0, cat["total_sales"].max() * 1.18)

    for bar, share in zip(b1, cat["sales_share_pct"]):
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 12000, f"{format_currency_short(h)}\n({share:.1f}% share)", ha="center", va="bottom", fontsize=8.5)
    for bar, margin in zip(b2, cat["profit_margin_pct"]):
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 12000, f"{format_currency_short(h)}\n({margin:.1f}% margin)", ha="center", va="bottom", fontsize=8.5)

    ax.legend(loc="upper right", frameon=True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()

    out_path = out_dir / "03_category_performance.png"
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    return out_path


def save_subcategory_chart(sub: pd.DataFrame, out_dir: Path) -> Path:
    """Chart 4: Sub-Category Net Profit (highlighting loss-making sub-categories)."""
    sub_sorted = sub.sort_values("total_profit", ascending=True).reset_index(drop=True)
    colors = ["#C0392B" if p < 0 else "#2C7BB6" for p in sub_sorted["total_profit"]]

    fig, ax = plt.subplots(figsize=(10, 7.2))
    y = np.arange(len(sub_sorted))
    bars = ax.barh(y, sub_sorted["total_profit"], color=colors, height=0.68)

    ax.axvline(0, color="#333333", linewidth=1.0)
    ax.set_title("Sub-Category Profitability (Net Profit in USD)", pad=14)
    ax.set_xlabel("Total Profit (USD)")
    ax.set_yticks(y)
    ax.set_yticklabels(sub_sorted["Sub-Category"])
    ax.xaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))

    min_p = sub_sorted["total_profit"].min()
    max_p = sub_sorted["total_profit"].max()
    ax.set_xlim(min_p * 1.95, max_p * 1.24)

    for bar, margin in zip(bars, sub_sorted["profit_margin_pct"]):
        w = bar.get_width()
        offset = -1200 if w < 0 else 1200
        ha = "right" if w < 0 else "left"
        sign = "-" if w < 0 else ""
        ax.text(w + offset, bar.get_y() + bar.get_height() / 2, f"{sign}${abs(w):,.0f} ({margin:.1f}%)", va="center", ha=ha, fontsize=8.3)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()

    out_path = out_dir / "04_subcategory_profitability.png"
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    return out_path


def save_regional_chart(reg: pd.DataFrame, out_dir: Path) -> Path:
    """Chart 5: Regional Sales & Profit Comparison."""
    fig, ax = plt.subplots(figsize=(9, 5.2))
    x = np.arange(len(reg))
    width = 0.36

    b1 = ax.bar(x - width / 2, reg["total_sales"], width, label="Total Sales ($)", color="#3465A4")
    b2 = ax.bar(x + width / 2, reg["total_profit"], width, label="Total Profit ($)", color="#4E9A06")

    ax.set_title("Regional Sales & Profit Performance", pad=14)
    ax.set_xlabel("Region")
    ax.set_ylabel("Amount (USD)")
    ax.set_xticks(x)
    ax.set_xticklabels(reg["Region"])
    ax.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    ax.set_ylim(0, reg["total_sales"].max() * 1.18)

    for bar, share in zip(b1, reg["sales_share_pct"]):
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 12000, f"{format_currency_short(h)}\n({share:.1f}%)", ha="center", va="bottom", fontsize=8.5)
    for bar, margin in zip(b2, reg["profit_margin_pct"]):
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 12000, f"{format_currency_short(h)}\n({margin:.1f}%)", ha="center", va="bottom", fontsize=8.5)

    ax.legend(loc="upper right", frameon=True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()

    out_path = out_dir / "05_regional_performance.png"
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    return out_path


def save_top10_profitable_chart(top_prof: pd.DataFrame, out_dir: Path) -> Path:
    """Chart 6: Top 10 Most Profitable Products."""
    plot_df = top_prof.sort_values("total_profit", ascending=True).reset_index(drop=True)
    labels = [shorten_label(n, 42) for n in plot_df["Product Name"]]

    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    y = np.arange(len(plot_df))
    bars = ax.barh(y, plot_df["total_profit"], color="#2E8B57", height=0.65)

    ax.set_title("Top 10 Most Profitable Products", pad=14)
    ax.set_xlabel("Total Profit (USD)")
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=9)
    ax.xaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    ax.set_xlim(0, plot_df["total_profit"].max() * 1.24)

    for bar, margin in zip(bars, plot_df["profit_margin_pct"]):
        w = bar.get_width()
        ax.text(w + 350, bar.get_y() + bar.get_height() / 2, f"${w:,.0f} ({margin:.1f}%)", va="center", ha="left", fontsize=8.5)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()

    out_path = out_dir / "06_top10_profitable_products.png"
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    return out_path


def save_top10_loss_chart(top_loss: pd.DataFrame, out_dir: Path) -> Path:
    """Chart 7: Top 10 Loss-Making Products."""
    # Sort so the largest loss is at the top of the horizontal bar chart
    plot_df = top_loss.sort_values("total_profit", ascending=False).reset_index(drop=True)
    labels = [shorten_label(n, 42) for n in plot_df["Product Name"]]

    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    y = np.arange(len(plot_df))
    bars = ax.barh(y, plot_df["total_profit"], color="#C0392B", height=0.65)

    ax.axvline(0, color="#333333", linewidth=1.0)
    ax.set_title("Top 10 Loss-Making Products (Net Profit < $0)", pad=14)
    ax.set_xlabel("Total Net Loss (USD)")
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=9)
    ax.xaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    ax.set_xlim(plot_df["total_profit"].min() * 1.35, 600)

    for bar, disc in zip(bars, plot_df["avg_discount_pct"]):
        w = bar.get_width()
        ax.text(w - 150, bar.get_y() + bar.get_height() / 2, f"-${abs(w):,.0f} (avg disc {disc:.0f}%)", va="center", ha="right", fontsize=8.5)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()

    out_path = out_dir / "07_top10_loss_making_products.png"
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    return out_path


def save_discount_chart(tiers: pd.DataFrame, df: pd.DataFrame, corr: float, out_dir: Path) -> Path:
    """Chart 8: Discount Tiers vs. Profit Margin % & Line-Item Scatter."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.4))

    # Panel 1: Profit Margin % by Discount Tier
    colors = ["#2E8B57" if m >= 0 else "#C0392B" for m in tiers["profit_margin_pct"]]
    x = np.arange(len(tiers))
    bars = ax1.bar(x, tiers["profit_margin_pct"], color=colors, width=0.62)
    ax1.axhline(0, color="#333333", linewidth=1.0)
    ax1.set_title("Profit Margin % by Discount Tier", pad=12)
    ax1.set_xlabel("Discount Tier")
    ax1.set_ylabel("Profit Margin (%)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(["0%", "1–20%", "21–40%", "41–60%", ">60%"])
    ax1.yaxis.set_major_formatter(mtick.PercentFormatter())
    ax1.set_ylim(tiers["profit_margin_pct"].min() * 1.25, tiers["profit_margin_pct"].max() * 1.25)

    for bar, prof in zip(bars, tiers["total_profit"]):
        h = bar.get_height()
        va = "bottom" if h >= 0 else "top"
        offset = 2.0 if h >= 0 else -2.5
        ax1.text(bar.get_x() + bar.get_width() / 2, h + offset, f"{h:.1f}%\n({format_currency_short(prof)})", ha="center", va=va, fontsize=8.2)

    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Panel 2: Line-Item Discount vs Profit Scatter + Linear Trendline
    point_colors = np.where(df["Profit"] >= 0, "#2C7BB6", "#D7191C")
    ax2.scatter(df["Discount"] * 100.0, df["Profit"], c=point_colors, alpha=0.35, s=16, edgecolors="none")
    ax2.axhline(0, color="#333333", linewidth=1.0, linestyle="--")

    slope, intercept = np.polyfit(df["Discount"] * 100.0, df["Profit"], 1)
    x_line = np.array([0.0, 80.0])
    ax2.plot(x_line, slope * x_line + intercept, color="#111111", linewidth=1.8, label=f"Trend (r = {corr:.3f})")

    ax2.set_title("Line-Item Discount (%) vs. Profit ($)", pad=12)
    ax2.set_xlabel("Discount (%)")
    ax2.set_ylabel("Line-Item Profit (USD)")
    ax2.xaxis.set_major_formatter(mtick.PercentFormatter())
    ax2.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    ax2.legend(loc="upper right", frameon=True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.suptitle("Discount Impact on Retail Profitability", fontsize=14, fontweight="bold", y=1.01)
    fig.tight_layout()

    out_path = out_dir / "08_discount_vs_profitability.png"
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return out_path


# ---------------------------------------------------------------------------
# 4. Main Execution & Benchmark Cross-Check
# ---------------------------------------------------------------------------
def main() -> None:
    configure_plot_style()
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)

    df = load_cleaned_data(CLEANED_DATA_PATH)

    kpis = compute_overall_kpis(df)
    yearly = analyze_yearly_trends(df)
    monthly = analyze_monthly_trends(df)
    cat = analyze_category_performance(df)
    sub = analyze_subcategory_performance(df)
    reg = analyze_regional_performance(df)
    top_prof, top_loss = analyze_products(df)
    tiers, corr_disc_prof = analyze_discount_vs_profit(df)

    # Generate all 8 charts
    generated_charts = [
        save_yearly_chart(yearly, CHARTS_DIR),
        save_monthly_chart(monthly, CHARTS_DIR),
        save_category_chart(cat, CHARTS_DIR),
        save_subcategory_chart(sub, CHARTS_DIR),
        save_regional_chart(reg, CHARTS_DIR),
        save_top10_profitable_chart(top_prof, CHARTS_DIR),
        save_top10_loss_chart(top_loss, CHARTS_DIR),
        save_discount_chart(tiers, df, corr_disc_prof, CHARTS_DIR),
    ]

    # Print formatted results
    print("=" * 80)
    print("PHASE 4: RETAIL SALES, REVENUE & PROFITABILITY ANALYSIS (PYTHON)")
    print("=" * 80)
    print(f"Input Dataset : {CLEANED_DATA_PATH.relative_to(PROJECT_ROOT)}")
    print(f"Charts Folder : {CHARTS_DIR.relative_to(PROJECT_ROOT)}")

    print("\n[1] Overall KPIs:")
    print(f"  Total Line Items       : {kpis['total_line_items']:,}")
    print(f"  Distinct Orders        : {kpis['total_orders']:,}")
    print(f"  Distinct Customers     : {kpis['total_customers']:,}")
    print(f"  Total Units Sold       : {kpis['total_units']:,}")
    print(f"  Total Sales            : ${kpis['total_sales']:,.4f}")
    print(f"  Total Profit           : ${kpis['total_profit']:,.4f}")
    print(f"  Overall Profit Margin  : {kpis['profit_margin_pct']:.2f}%")
    print(f"  Average Order Value    : ${kpis['avg_order_value']:,.2f}")
    print(f"  Avg Line-Item Sales    : ${kpis['avg_line_item_sales']:,.2f}")
    print(f"  Average Discount       : {kpis['avg_discount_pct']:.2f}%")

    print("\n[2] Yearly Trends:")
    print(yearly.to_string(index=False, float_format=lambda x: f"{x:,.2f}"))

    print("\n[3] Monthly Trends Summary (Peak & Lowest Months):")
    peak_m = monthly.loc[monthly["total_sales"].idxmax()]
    low_m = monthly.loc[monthly["total_sales"].idxmin()]
    print(f"  Months covered         : {len(monthly)} ({monthly['Year-Month'].iloc[0]} .. {monthly['Year-Month'].iloc[-1]})")
    print(f"  Peak Sales Month       : {peak_m['Year-Month']} (${peak_m['total_sales']:,.2f}, Profit ${peak_m['total_profit']:,.2f})")
    print(f"  Lowest Sales Month     : {low_m['Year-Month']} (${low_m['total_sales']:,.2f}, Profit ${low_m['total_profit']:,.2f})")
    nov_dec_share = (
        monthly[monthly["Order Month"].isin([11, 12])]["total_sales"].sum()
        / kpis["total_sales"]
        * 100.0
    )
    print(f"  Nov + Dec Sales Share  : {nov_dec_share:.2f}% of all-time revenue")

    print("\n[4] Category Performance:")
    print(cat.to_string(index=False, float_format=lambda x: f"{x:,.2f}"))

    print("\n[5] Sub-Category Performance:")
    print(sub.to_string(index=False, float_format=lambda x: f"{x:,.2f}"))

    print("\n[6] Regional Performance:")
    print(reg.to_string(index=False, float_format=lambda x: f"{x:,.2f}"))

    print("\n[7] Top 10 Profitable Products:")
    print(top_prof[["Product ID", "Product Name", "Category", "total_sales", "total_profit", "profit_margin_pct", "avg_discount_pct"]].to_string(index=False, float_format=lambda x: f"{x:,.2f}"))

    print("\n[8] Top 10 Loss-Making Products:")
    print(top_loss[["Product ID", "Product Name", "Category", "total_sales", "total_profit", "profit_margin_pct", "avg_discount_pct"]].to_string(index=False, float_format=lambda x: f"{x:,.2f}"))

    print("\n[9] Discount vs. Profitability:")
    print(tiers.to_string(index=False, float_format=lambda x: f"{x:,.2f}"))
    print(f"  Pearson Correlation (Discount vs. Profit): {corr_disc_prof:.4f}")

    # Cross-check against Phase 1/2 & SQL Validation Checklist benchmarks
    print("\n[10] Benchmark Cross-Check (vs. Reports/05_sql_validation_checklist.md):")
    benchmarks = {
        "Total Rows": (kpis["total_line_items"], 9994),
        "Distinct Orders": (kpis["total_orders"], 5009),
        "Distinct Customers": (kpis["total_customers"], 793),
        "Total Quantity": (kpis["total_units"], 37873),
        "Total Sales": (round(kpis["total_sales"], 4), 2297200.8603),
        "Total Profit": (round(kpis["total_profit"], 4), 286397.0217),
    }
    all_match = True
    for label, (actual, expected) in benchmarks.items():
        ok = abs(actual - expected) < 1e-6
        all_match = all_match and ok
        print(f"  [{'PASS' if ok else 'FAIL'}] {label}: actual={actual}, benchmark={expected}")

    print("\n[11] Generated Chart Files:")
    for chart_path in generated_charts:
        print(f"  - {chart_path.relative_to(PROJECT_ROOT)}")

    if not all_match:
        raise AssertionError("One or more benchmark cross-checks failed!")


if __name__ == "__main__":
    main()
