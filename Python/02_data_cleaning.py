"""
Phase 2: Data Cleaning and Preparation Script
Project: Retail Sales, Revenue & Profitability Analytics
Purpose: Load Dataset/raw/Sample - Superstore.csv (cp1252), apply non-destructive
         standardization for MySQL & Power BI, export UTF-8 cleaned CSV, flag
         potential duplicate business records without deleting them, and validate
         before-and-after data integrity.
"""

from pathlib import Path
import sys
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA_PATH = Path("Dataset/raw/Sample - Superstore.csv")
CLEANED_DATA_PATH = Path("Dataset/cleaned/superstore_cleaned.csv")
DUPLICATE_REVIEW_PATH = Path("Reports/03_duplicate_review.csv")

DATE_COLUMNS = ["Order Date", "Ship Date"]
CATEGORICAL_COLUMNS = [
    "Ship Mode",
    "Segment",
    "Country",
    "Region",
    "Category",
    "Sub-Category",
    "State",
    "City",
]
NUMERIC_INT_COLUMNS = ["Row ID", "Quantity"]
NUMERIC_FLOAT_COLUMNS = ["Sales", "Discount", "Profit"]


def load_raw_dataset(relative_path: Path) -> pd.DataFrame:
    """Load the original CSV using cp1252 encoding without modifying it."""
    full_path = PROJECT_ROOT / relative_path
    if not full_path.exists():
        raise FileNotFoundError(f"Raw dataset not found: {full_path}")
    return pd.read_csv(full_path, encoding="cp1252")


def compute_metrics(df: pd.DataFrame, date_fmt: str) -> dict:
    """Compute comparable quality and financial metrics for validation."""
    non_id_cols = [c for c in df.columns if c != "Row ID"]
    pc_str = df["Postal Code"].astype(str)
    od = pd.to_datetime(df["Order Date"], format=date_fmt, errors="raise")
    sd = pd.to_datetime(df["Ship Date"], format=date_fmt, errors="raise")

    lead_trail_ws = {}
    nbsp_counts = {}
    for col in df.select_dtypes(include=["object", "string"]).columns:
        s = df[col].astype(str)
        ws = int((s != s.str.strip()).sum())
        nb = int(s.str.contains("\xa0", regex=False).sum())
        if ws > 0:
            lead_trail_ws[col] = ws
        if nb > 0:
            nbsp_counts[col] = nb

    return {
        "rows": int(len(df)),
        "columns": int(len(df.columns)),
        "missing_total": int(df.isna().sum().sum()),
        "exact_duplicate_rows": int(df.duplicated().sum()),
        "business_duplicate_rows_excl_row_id": int(df.duplicated(subset=non_id_cols).sum()),
        "unique_orders": int(df["Order ID"].nunique()),
        "unique_customers": int(df["Customer ID"].nunique()),
        "unique_products_id": int(df["Product ID"].nunique()),
        "unique_products_name": int(df["Product Name"].nunique()),
        "postal_code_dtype": str(df["Postal Code"].dtype),
        "postal_code_under_5_digits": int((pc_str.str.len() < 5).sum()),
        "postal_code_leading_zero": int(pc_str.str.startswith("0").sum()),
        "order_date_min": str(od.min().date()),
        "order_date_max": str(od.max().date()),
        "ship_date_min": str(sd.min().date()),
        "ship_date_max": str(sd.max().date()),
        "ship_before_order": int((sd < od).sum()),
        "sales_sum": float(df["Sales"].sum()),
        "profit_sum": float(df["Profit"].sum()),
        "quantity_sum": int(df["Quantity"].sum()),
        "discount_sum": float(df["Discount"].sum()),
        "discount_mean": float(df["Discount"].mean()),
        "lead_trail_whitespace": lead_trail_ws,
        "nbsp_counts": nbsp_counts,
    }


def clean_dataset(raw_df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Apply reproducible, meaning-preserving cleaning transformations."""
    df = raw_df.copy()
    transform_stats = {}

    # 1. Clean text columns: replace non-breaking spaces (\xa0) with normal space
    #    and strip leading/trailing whitespace.
    text_cols = df.select_dtypes(include=["object", "string"]).columns.tolist()
    # Order Date and Ship Date are formatted separately below; still safe to strip first.
    cleaned_text_changes = {}
    for col in text_cols:
        before_series = df[col].astype(str)
        after_series = before_series.str.replace("\xa0", " ", regex=False).str.strip()
        changed = int((before_series != after_series).sum())
        if changed > 0:
            cleaned_text_changes[col] = changed
        df[col] = after_series
    transform_stats["text_cells_normalized"] = cleaned_text_changes

    # 2. Check categorical columns for case inconsistencies after stripping
    cat_case_issues = {}
    for col in CATEGORICAL_COLUMNS:
        if col in df.columns:
            unique_raw = int(df[col].nunique())
            unique_lower = int(df[col].str.lower().nunique())
            if unique_raw != unique_lower:
                cat_case_issues[col] = unique_raw - unique_lower
    transform_stats["categorical_case_inconsistencies"] = cat_case_issues

    # 3. Standardize Order Date and Ship Date from M/D/YYYY to YYYY-MM-DD
    for col in DATE_COLUMNS:
        parsed = pd.to_datetime(df[col], format="%m/%d/%Y", errors="raise")
        df[col] = parsed.dt.strftime("%Y-%m-%d")

    # 4. Convert Postal Code to 5-character zero-padded text
    if df["Postal Code"].isna().any():
        raise ValueError("Postal Code contains null values; cannot zero-pad safely.")
    postal_int = pd.to_numeric(df["Postal Code"], errors="raise").astype("int64")
    df["Postal Code"] = postal_int.astype(str).str.zfill(5)

    # 5. Enforce appropriate numeric dtypes
    for col in NUMERIC_INT_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="raise").astype("int64")
    for col in NUMERIC_FLOAT_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="raise").astype("float64")

    return df, transform_stats


def build_duplicate_review(df: pd.DataFrame) -> pd.DataFrame:
    """Identify potential duplicate business records (excluding Row ID) for review."""
    non_id_cols = [c for c in df.columns if c != "Row ID"]
    dup_mask = df.duplicated(subset=non_id_cols, keep=False)
    review_df = df.loc[dup_mask].copy().sort_values(["Order ID", "Product ID", "Row ID"])
    review_df["flag_reason"] = (
        "Identical across all 20 business columns (only Row ID differs)"
    )
    review_df["retained_in_cleaned_csv"] = True
    review_df["business_validation_needed"] = (
        "Confirm with source/finance records whether Row ID 3406 and 3407 represent "
        "a double-entered line item or two separate identical chairs on the same order."
    )
    return review_df


def validate_outputs(
    raw_df: pd.DataFrame,
    raw_metrics: dict,
    cleaned_path: Path,
) -> tuple[bool, list[str], dict]:
    """Reload cleaned CSV from disk and validate every transformation requirement."""
    full_cleaned_path = PROJECT_ROOT / cleaned_path
    reloaded_df = pd.read_csv(
        full_cleaned_path,
        encoding="utf-8",
        dtype={"Postal Code": str},
    )
    cleaned_metrics = compute_metrics(reloaded_df, date_fmt="%Y-%m-%d")

    checks = []
    passed = True

    def record(name: str, condition: bool, detail: str) -> None:
        nonlocal passed
        status = "PASS" if condition else "FAIL"
        if not condition:
            passed = False
        checks.append(f"[{status}] {name}: {detail}")

    record(
        "Row count preserved",
        cleaned_metrics["rows"] == raw_metrics["rows"] == 9994,
        f"raw={raw_metrics['rows']}, cleaned={cleaned_metrics['rows']}",
    )
    record(
        "Column count & order preserved",
        list(reloaded_df.columns) == list(raw_df.columns) and cleaned_metrics["columns"] == 21,
        f"raw={raw_metrics['columns']}, cleaned={cleaned_metrics['columns']}",
    )
    record(
        "Zero missing values",
        cleaned_metrics["missing_total"] == 0,
        f"cleaned missing_total={cleaned_metrics['missing_total']}",
    )
    record(
        "Flagged duplicate pair retained (Row ID 3406 & 3407)",
        {3406, 3407}.issubset(set(reloaded_df["Row ID"].tolist()))
        and cleaned_metrics["business_duplicate_rows_excl_row_id"] == 1,
        f"business_duplicate_rows_excl_row_id={cleaned_metrics['business_duplicate_rows_excl_row_id']}",
    )
    record(
        "Postal Code 5-character string with leading zeros",
        bool(reloaded_df["Postal Code"].str.match(r"^\d{5}$").all())
        and cleaned_metrics["postal_code_under_5_digits"] == 0
        and cleaned_metrics["postal_code_leading_zero"] == 449,
        f"under_5_digits={cleaned_metrics['postal_code_under_5_digits']}, "
        f"leading_zero_count={cleaned_metrics['postal_code_leading_zero']}, "
        f"dtype={cleaned_metrics['postal_code_dtype']}",
    )
    record(
        "Dates formatted strictly as YYYY-MM-DD",
        bool(reloaded_df["Order Date"].str.match(r"^\d{4}-\d{2}-\d{2}$").all())
        and bool(reloaded_df["Ship Date"].str.match(r"^\d{4}-\d{2}-\d{2}$").all())
        and cleaned_metrics["order_date_min"] == raw_metrics["order_date_min"]
        and cleaned_metrics["order_date_max"] == raw_metrics["order_date_max"]
        and cleaned_metrics["ship_date_min"] == raw_metrics["ship_date_min"]
        and cleaned_metrics["ship_date_max"] == raw_metrics["ship_date_max"]
        and cleaned_metrics["ship_before_order"] == 0,
        f"Order Date={cleaned_metrics['order_date_min']}..{cleaned_metrics['order_date_max']}, "
        f"Ship Date={cleaned_metrics['ship_date_min']}..{cleaned_metrics['ship_date_max']}",
    )
    record(
        "Zero whitespace or NBSP issues remaining",
        len(cleaned_metrics["lead_trail_whitespace"]) == 0
        and len(cleaned_metrics["nbsp_counts"]) == 0,
        f"lead_trail={cleaned_metrics['lead_trail_whitespace']}, nbsp={cleaned_metrics['nbsp_counts']}",
    )

    sales_diff = abs(cleaned_metrics["sales_sum"] - raw_metrics["sales_sum"])
    profit_diff = abs(cleaned_metrics["profit_sum"] - raw_metrics["profit_sum"])
    discount_diff = abs(cleaned_metrics["discount_sum"] - raw_metrics["discount_sum"])

    record(
        "Total Sales unchanged",
        sales_diff < 1e-6,
        f"raw={raw_metrics['sales_sum']:.4f}, cleaned={cleaned_metrics['sales_sum']:.4f}, diff={sales_diff:.10f}",
    )
    record(
        "Total Profit unchanged",
        profit_diff < 1e-6,
        f"raw={raw_metrics['profit_sum']:.4f}, cleaned={cleaned_metrics['profit_sum']:.4f}, diff={profit_diff:.10f}",
    )
    record(
        "Total Quantity unchanged",
        cleaned_metrics["quantity_sum"] == raw_metrics["quantity_sum"],
        f"raw={raw_metrics['quantity_sum']}, cleaned={cleaned_metrics['quantity_sum']}",
    )
    record(
        "Total Discount unchanged",
        discount_diff < 1e-6,
        f"raw={raw_metrics['discount_sum']:.4f}, cleaned={cleaned_metrics['discount_sum']:.4f}, diff={discount_diff:.10f}",
    )

    return passed, checks, cleaned_metrics


def main() -> None:
    print("=" * 80)
    print("PHASE 2: DATA CLEANING & VALIDATION")
    print("=" * 80)
    print(f"Project Root  : {PROJECT_ROOT}")
    print(f"Input Dataset : {RAW_DATA_PATH} (encoding=cp1252)")

    raw_df = load_raw_dataset(RAW_DATA_PATH)
    raw_metrics = compute_metrics(raw_df, date_fmt="%m/%d/%Y")

    cleaned_df, transform_stats = clean_dataset(raw_df)
    duplicate_review_df = build_duplicate_review(cleaned_df)

    cleaned_full_path = PROJECT_ROOT / CLEANED_DATA_PATH
    cleaned_full_path.parent.mkdir(parents=True, exist_ok=True)
    cleaned_df.to_csv(cleaned_full_path, index=False, encoding="utf-8")

    dup_full_path = PROJECT_ROOT / DUPLICATE_REVIEW_PATH
    dup_full_path.parent.mkdir(parents=True, exist_ok=True)
    duplicate_review_df.to_csv(dup_full_path, index=False, encoding="utf-8")

    passed, checks, cleaned_metrics = validate_outputs(
        raw_df, raw_metrics, CLEANED_DATA_PATH
    )

    print("\n[1] Transformations Applied:")
    print(f"  Text cells normalized (NBSP->space + strip): {transform_stats['text_cells_normalized']}")
    print(f"  Categorical case inconsistencies found    : {transform_stats['categorical_case_inconsistencies']}")
    print("  Date format standardized                  : M/D/YYYY -> YYYY-MM-DD (Order Date, Ship Date)")
    print("  Postal Code standardized                  : int64 -> 5-char zero-padded string")
    print("  Output encoding                           : cp1252 -> utf-8")

    print("\n[2] Before vs After Summary:")
    print(f"  Rows                          : {raw_metrics['rows']} -> {cleaned_metrics['rows']}")
    print(f"  Columns                       : {raw_metrics['columns']} -> {cleaned_metrics['columns']}")
    print(f"  Missing Values                : {raw_metrics['missing_total']} -> {cleaned_metrics['missing_total']}")
    print(f"  Exact Duplicates (all cols)   : {raw_metrics['exact_duplicate_rows']} -> {cleaned_metrics['exact_duplicate_rows']}")
    print(f"  Duplicates (excl. Row ID)     : {raw_metrics['business_duplicate_rows_excl_row_id']} -> {cleaned_metrics['business_duplicate_rows_excl_row_id']}")
    print(f"  Postal Code < 5 digits        : {raw_metrics['postal_code_under_5_digits']} -> {cleaned_metrics['postal_code_under_5_digits']}")
    print(f"  Postal Code leading zeros     : {raw_metrics['postal_code_leading_zero']} -> {cleaned_metrics['postal_code_leading_zero']}")
    print(f"  Total Sales                   : {raw_metrics['sales_sum']:,.4f} -> {cleaned_metrics['sales_sum']:,.4f}")
    print(f"  Total Profit                  : {raw_metrics['profit_sum']:,.4f} -> {cleaned_metrics['profit_sum']:,.4f}")
    print(f"  Total Quantity                : {raw_metrics['quantity_sum']:,} -> {cleaned_metrics['quantity_sum']:,}")
    print(f"  Mean Discount                 : {raw_metrics['discount_mean']:.6f} -> {cleaned_metrics['discount_mean']:.6f}")

    print("\n[3] Reloaded Dtypes (superstore_cleaned.csv):")
    reloaded_preview = pd.read_csv(
        cleaned_full_path, encoding="utf-8", dtype={"Postal Code": str}
    )
    for col, dt in reloaded_preview.dtypes.items():
        print(f"  {col:<15}: {dt}")

    print("\n[4] Validation Checks:")
    for line in checks:
        print(f"  {line}")

    print("\n[5] Generated Data Files:")
    print(f"  - {CLEANED_DATA_PATH} ({len(cleaned_df):,} rows)")
    print(f"  - {DUPLICATE_REVIEW_PATH} ({len(duplicate_review_df)} flagged rows)")

    if not passed:
        print("\nVALIDATION FAILED! Check [4] above.", file=sys.stderr)
        sys.exit(1)

    print("\nALL VALIDATION CHECKS PASSED.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
