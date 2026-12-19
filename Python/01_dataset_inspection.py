"""
Phase 1: Dataset Inspection Script
Project: Retail Sales, Revenue & Profitability Analytics
Purpose: Read-only inspection of Dataset/raw/Sample - Superstore.csv.
         Generates Reports/01_dataset_summary.csv and prints detailed findings.
"""

from pathlib import Path
import sys
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA_PATH = Path("Dataset/raw/Sample - Superstore.csv")
SUMMARY_OUTPUT_PATH = Path("Reports/01_dataset_summary.csv")


def load_raw_dataset(relative_path: Path) -> tuple[pd.DataFrame, str]:
    """Load the raw CSV without modifying any values, testing common encodings."""
    full_path = PROJECT_ROOT / relative_path
    if not full_path.exists():
        raise FileNotFoundError(f"Dataset not found at: {full_path}")

    for encoding in ("utf-8", "utf-8-sig", "cp1252", "latin1"):
        try:
            df = pd.read_csv(full_path, encoding=encoding)
            return df, encoding
        except UnicodeDecodeError:
            continue

    raise UnicodeDecodeError(
        "encoding", b"", 0, 1, "Could not decode CSV with utf-8, cp1252, or latin1."
    )


def build_column_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Create a column-wise summary DataFrame with dtype, nulls, and unique counts."""
    total_rows = len(df)
    records = []
    for idx, col in enumerate(df.columns, start=1):
        null_count = int(df[col].isna().sum())
        non_null_count = int(df[col].notna().sum())
        unique_count = int(df[col].nunique(dropna=True))
        null_pct = round((null_count / total_rows) * 100, 4) if total_rows else 0.0
        sample_val = df[col].dropna().iloc[0] if non_null_count > 0 else None
        records.append(
            {
                "column_index": idx,
                "column_name": col,
                "dtype": str(df[col].dtype),
                "non_null_count": non_null_count,
                "missing_count": null_count,
                "missing_pct": null_pct,
                "unique_count": unique_count,
                "sample_value": sample_val,
            }
        )
    return pd.DataFrame(records)


def inspect_dates(df: pd.DataFrame, date_cols: list[str]) -> dict[str, dict]:
    """Inspect raw string formats and parsed date ranges for date columns."""
    results = {}
    for col in date_cols:
        series = df[col].astype("string")
        sample_raw = series.dropna().head(5).tolist()
        has_slash = int(series.str.contains("/", regex=False, na=False).sum())
        has_dash = int(series.str.contains("-", regex=False, na=False).sum())
        lengths = series.dropna().str.len().value_counts().to_dict()

        parsed_mdy = pd.to_datetime(series, format="%m/%d/%Y", errors="coerce")
        unparsed_mdy = int(parsed_mdy.isna().sum() - df[col].isna().sum())

        results[col] = {
            "raw_dtype": str(df[col].dtype),
            "sample_values": sample_raw,
            "slash_count": has_slash,
            "dash_count": has_dash,
            "string_lengths": {int(k): int(v) for k, v in lengths.items()},
            "unparsed_with_mm_dd_yyyy": unparsed_mdy,
            "min_date": str(parsed_mdy.min().date()) if parsed_mdy.notna().any() else None,
            "max_date": str(parsed_mdy.max().date()) if parsed_mdy.notna().any() else None,
            "parsed_series": parsed_mdy,
        }
    return results


def inspect_data_quality(df: pd.DataFrame, date_info: dict[str, dict]) -> dict:
    """Run read-only data quality diagnostics relevant to retail analytics."""
    issues = {}

    # 1. Exact duplicate rows and key-level duplicates
    issues["exact_duplicate_rows"] = int(df.duplicated().sum())
    if "Row ID" in df.columns:
        non_id_cols = [c for c in df.columns if c != "Row ID"]
        dup_excl_id = df[df.duplicated(subset=non_id_cols, keep=False)]
        issues["duplicate_rows_excluding_row_id"] = int(
            df.duplicated(subset=non_id_cols).sum()
        )
        issues["duplicate_rows_excluding_row_id_row_ids"] = (
            dup_excl_id["Row ID"].tolist() if not dup_excl_id.empty else []
        )
        issues["duplicate_row_id"] = int(df["Row ID"].duplicated().sum())
        issues["row_id_min"] = int(df["Row ID"].min())
        issues["row_id_max"] = int(df["Row ID"].max())
        issues["row_id_contiguous"] = (
            issues["row_id_min"] == 1
            and issues["row_id_max"] == len(df)
            and issues["duplicate_row_id"] == 0
        )

    if {"Order ID", "Product ID"}.issubset(df.columns):
        dup_order_product = df[df.duplicated(subset=["Order ID", "Product ID"], keep=False)]
        issues["duplicate_order_product_rows"] = int(len(dup_order_product))
        issues["duplicate_order_product_pairs"] = int(
            df.duplicated(subset=["Order ID", "Product ID"]).sum()
        )
        issues["duplicate_order_product_examples"] = dup_order_product[
            ["Row ID", "Order ID", "Product ID", "Product Name", "Sales", "Quantity", "Discount", "Profit"]
        ].to_dict(orient="records")

    if "Order ID" in df.columns:
        issues["unique_orders"] = int(df["Order ID"].nunique())

    # 2. Ship Date < Order Date check
    if "Order Date" in date_info and "Ship Date" in date_info:
        od = date_info["Order Date"]["parsed_series"]
        sd = date_info["Ship Date"]["parsed_series"]
        valid_both = od.notna() & sd.notna()
        ship_before_order = int((sd[valid_both] < od[valid_both]).sum())
        ship_days = (sd[valid_both] - od[valid_both]).dt.days
        issues["ship_before_order_count"] = ship_before_order
        issues["shipping_days_min"] = int(ship_days.min())
        issues["shipping_days_max"] = int(ship_days.max())
        issues["shipping_days_mean"] = round(float(ship_days.mean()), 2)

    # 3. Postal Code formatting (leading zeros lost when stored as numeric)
    if "Postal Code" in df.columns:
        pc_str = df["Postal Code"].dropna().astype(int).astype(str)
        issues["postal_code_under_5_digits"] = int((pc_str.str.len() < 5).sum())
        issues["postal_code_lengths"] = {
            int(k): int(v) for k, v in pc_str.str.len().value_counts().to_dict().items()
        }

    # 4. Leading/trailing whitespace in object/string columns
    whitespace_cols = {}
    for col in df.select_dtypes(include=["object", "string"]).columns:
        s = df[col].dropna().astype(str)
        ws_count = int((s != s.str.strip()).sum())
        if ws_count > 0:
            whitespace_cols[col] = ws_count
    issues["whitespace_issues"] = whitespace_cols

    # 5. Numeric anomalies (negative profit, non-positive sales/quantity, discount bounds)
    issues["negative_profit_rows"] = int((df["Profit"] < 0).sum())
    issues["zero_profit_rows"] = int((df["Profit"] == 0).sum())
    issues["non_positive_sales_rows"] = int((df["Sales"] <= 0).sum())
    issues["non_positive_quantity_rows"] = int((df["Quantity"] <= 0).sum())
    issues["discount_gt_0_rows"] = int((df["Discount"] > 0).sum())
    issues["discount_min"] = float(df["Discount"].min())
    issues["discount_max"] = float(df["Discount"].max())

    # 6. Product ID -> Product Name mapping ambiguity
    if {"Product ID", "Product Name"}.issubset(df.columns):
        pid_to_names = df.groupby("Product ID")["Product Name"].nunique()
        multi_name_pids = pid_to_names[pid_to_names > 1]
        issues["product_ids_with_multiple_names"] = int(len(multi_name_pids))

        pname_to_pids = df.groupby("Product Name")["Product ID"].nunique()
        multi_pid_names = pname_to_pids[pname_pid := pname_to_pids > 1]
        issues["product_names_with_multiple_ids"] = int(len(multi_pid_names))

    # 7. Customer ID -> Customer Name mapping check
    if {"Customer ID", "Customer Name"}.issubset(df.columns):
        cid_to_names = df.groupby("Customer ID")["Customer Name"].nunique()
        issues["customer_ids_with_multiple_names"] = int((cid_to_names > 1).sum())

    return issues


def main() -> None:
    pd.set_option("display.max_columns", None)
    pd.set_option("display.width", 140)

    print("=" * 80)
    print("PHASE 1: RETAIL DATASET INSPECTION (READ-ONLY)")
    print("=" * 80)
    print(f"Project Root : {PROJECT_ROOT}")
    print(f"Input Dataset: {RAW_DATA_PATH}")

    df, detected_encoding = load_raw_dataset(RAW_DATA_PATH)
    print(f"Encoding Used: {detected_encoding}")

    # 2. Total rows and columns
    rows, cols = df.shape
    print(f"\n[1] Dataset Dimensions: {rows:,} rows x {cols} columns")

    # 3 & 5. Column names, data types, missing values, unique counts
    summary_df = build_column_summary(df)
    summary_full_path = PROJECT_ROOT / SUMMARY_OUTPUT_PATH
    summary_full_path.parent.mkdir(parents=True, exist_ok=True)
    summary_df.to_csv(summary_full_path, index=False)

    print("\n[2] Column Summary (saved to Reports/01_dataset_summary.csv):")
    print(summary_df.to_string(index=False))

    # 4. First 5 and Last 5 records
    print("\n[3] First 5 Records:")
    print(df.head(5).to_string())

    print("\n[4] Last 5 Records:")
    print(df.tail(5).to_string())

    # 6. Exact duplicate rows
    exact_dups = int(df.duplicated().sum())
    print(f"\n[5] Exact Duplicate Rows: {exact_dups}")

    # 7. Unique values in important categorical columns
    categorical_cols = ["Ship Mode", "Segment", "Country", "Region", "Category", "Sub-Category"]
    print("\n[6] Unique Values in Key Categorical Columns:")
    for col in categorical_cols:
        if col in df.columns:
            vc = df[col].value_counts(dropna=False)
            print(f"\n--- {col} (unique: {len(vc)}) ---")
            for val, cnt in vc.items():
                pct = cnt / rows * 100
                print(f"  {val}: {cnt:,} ({pct:.2f}%)")

    # 8. Order Date & Ship Date inspection
    date_cols = [c for c in ["Order Date", "Ship Date"] if c in df.columns]
    date_info = inspect_dates(df, date_cols)
    print("\n[7] Date Columns Inspection:")
    for col, info in date_info.items():
        print(f"  {col}:")
        print(f"    Raw dtype              : {info['raw_dtype']}")
        print(f"    Sample raw values      : {info['sample_values']}")
        print(f"    Slash '/' count        : {info['slash_count']:,}")
        print(f"    Dash '-' count         : {info['dash_count']:,}")
        print(f"    Raw string lengths     : {info['string_lengths']}")
        print(f"    Unparsed (%m/%d/%Y)    : {info['unparsed_with_mm_dd_yyyy']}")
        print(f"    Min -> Max parsed date : {info['min_date']} -> {info['max_date']}")

    # 9. Descriptive statistics for Sales, Profit, Quantity, Discount
    numeric_cols = ["Sales", "Profit", "Quantity", "Discount"]
    print("\n[8] Descriptive Statistics (Sales, Profit, Quantity, Discount):")
    desc = df[numeric_cols].describe(percentiles=[0.25, 0.5, 0.75, 0.95, 0.99]).T
    desc["sum"] = df[numeric_cols].sum()
    print(desc.to_string(float_format=lambda x: f"{x:,.4f}"))

    # 10. Data quality diagnostics
    dq = inspect_data_quality(df, date_info)
    print("\n[9] Data-Quality Diagnostics:")
    for key, val in dq.items():
        if key == "duplicate_order_product_examples":
            print(f"  {key} ({len(val)} rows):")
            for row in val:
                print(f"    {row}")
        else:
            print(f"  {key}: {val}")

    print("\n[10] Output Generated:")
    print(f"  - {SUMMARY_OUTPUT_PATH}")
    print("\nInspection completed successfully (raw dataset untouched).")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
