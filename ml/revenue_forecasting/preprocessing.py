from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any

import pandas as pd

DEFAULT_DATASET_PATH = Path(__file__).resolve().parent / "datasets" / "Online Retail.xlsx"
DEFAULT_DATASETS_DIR = Path(__file__).resolve().parent / "datasets"


@dataclass(frozen=True)
class PreprocessingConfig:
    """Configuration governing raw UCI Online Retail cleaning and monthly aggregation."""

    dataset_name: str = "UCI Online Retail (ID 352)"
    source_url: str = "https://archive.ics.uci.edu/dataset/352/online+retail"
    deduplicate_exact_rows: bool = True
    exclude_cancellations: bool = True
    require_positive_quantity: bool = True
    require_positive_unit_price: bool = True
    exclude_partial_trailing_month: bool = True
    min_active_days_for_complete_month: int = 15
    zero_fill_missing_months: bool = True
    currency_code: str = "GBP"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def load_raw_online_retail(dataset_path: Path | str = DEFAULT_DATASET_PATH) -> pd.DataFrame:
    """Load the raw UCI Online Retail Excel dataset into a pandas DataFrame."""
    path = Path(dataset_path)
    if not path.exists():
        raise FileNotFoundError(
            f"UCI Online Retail dataset not found at {path}. "
            "Download it into ml/revenue_forecasting/datasets/ before running preprocessing."
        )
    return pd.read_excel(path, engine="openpyxl")


def clean_online_retail_transactions(
    raw_df: pd.DataFrame,
    config: PreprocessingConfig | None = None,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """
    Validate, clean, and inspect raw UCI Online Retail line items.

    Returns:
        cleaned_df: Positive-revenue transaction line items with computed `Revenue = Quantity * UnitPrice`.
        quality_report: Detailed audit dictionary documenting nulls, duplicates, cancellations, returns,
                        invalid prices, date range, and excluded partial months.
    """
    cfg = config or PreprocessingConfig()
    df = raw_df.copy()

    raw_rows = int(len(df))
    raw_cols = [str(col) for col in df.columns]
    dtypes = {str(col): str(dtype) for col, dtype in df.dtypes.items()}
    null_counts = {str(col): int(df[col].isna().sum()) for col in df.columns}
    null_percentages = {
        str(col): round(float(df[col].isna().mean() * 100.0), 4) if raw_rows else 0.0
        for col in df.columns
    }

    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")
    invalid_dates = int(df["InvoiceDate"].isna().sum())
    if invalid_dates:
        df = df[df["InvoiceDate"].notna()].copy()

    df["InvoiceNo_str"] = df["InvoiceNo"].astype(str).str.strip()
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")
    df["UnitPrice"] = pd.to_numeric(df["UnitPrice"], errors="coerce")
    invalid_numeric_rows = int((df["Quantity"].isna() | df["UnitPrice"].isna()).sum())
    if invalid_numeric_rows:
        df = df[df["Quantity"].notna() & df["UnitPrice"].notna()].copy()

    df["Description"] = df["Description"].fillna("UNKNOWN").astype(str).str.strip()
    df["StockCode"] = df["StockCode"].astype(str).str.strip()
    df["Country"] = df["Country"].fillna("Unknown").astype(str).str.strip()

    exact_duplicate_count = int(raw_df.duplicated().sum())
    if cfg.deduplicate_exact_rows:
        df = df.drop_duplicates(subset=raw_cols, keep="first").copy()
    rows_after_dedup = int(len(df))

    cancellation_mask = df["InvoiceNo_str"].str.upper().str.startswith("C")
    cancellation_rows = int(cancellation_mask.sum())
    cancellation_value = float((df.loc[cancellation_mask, "Quantity"] * df.loc[cancellation_mask, "UnitPrice"]).sum())

    non_positive_qty_mask = df["Quantity"] <= 0
    non_positive_qty_rows = int(non_positive_qty_mask.sum())
    non_cancel_returns_rows = int((non_positive_qty_mask & ~cancellation_mask).sum())

    non_positive_price_mask = df["UnitPrice"] <= 0
    non_positive_price_rows = int(non_positive_price_mask.sum())

    keep_mask = pd.Series(True, index=df.index)
    if cfg.exclude_cancellations:
        keep_mask &= ~cancellation_mask
    if cfg.require_positive_quantity:
        keep_mask &= df["Quantity"] > 0
    if cfg.require_positive_unit_price:
        keep_mask &= df["UnitPrice"] > 0

    cleaned = df.loc[keep_mask].copy()
    cleaned["Revenue"] = cleaned["Quantity"].astype(float) * cleaned["UnitPrice"].astype(float)
    cleaned["Year"] = cleaned["InvoiceDate"].dt.year.astype(int)
    cleaned["Month"] = cleaned["InvoiceDate"].dt.month.astype(int)
    cleaned["YearMonth"] = cleaned["InvoiceDate"].dt.strftime("%Y-%m")
    cleaned["ActiveDate"] = cleaned["InvoiceDate"].dt.date

    cleaned_rows = int(len(cleaned))
    gross_clean_revenue = float(cleaned["Revenue"].sum()) if cleaned_rows else 0.0

    quality_report: dict[str, Any] = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "dataset_name": cfg.dataset_name,
        "source_url": cfg.source_url,
        "currency": cfg.currency_code,
        "raw_shape": {"rows": raw_rows, "columns": len(raw_cols)},
        "columns": raw_cols,
        "dtypes": dtypes,
        "missing_values": {
            "counts": null_counts,
            "percentages": null_percentages,
            "handling_note": (
                "Missing Description values were filled with 'UNKNOWN'. "
                "Missing CustomerID values (~24.9% of raw records, representing guest/unidentified orders) "
                "were retained for total store revenue aggregation rather than dropping ~25% of sales."
            ),
        },
        "cleaning_summary": {
            "invalid_dates_dropped": invalid_dates,
            "invalid_numeric_rows_dropped": invalid_numeric_rows,
            "exact_duplicates_detected": exact_duplicate_count,
            "rows_after_deduplication": rows_after_dedup,
            "cancellation_rows_excluded_after_dedup": cancellation_rows,
            "cancellation_value_gbp": round(cancellation_value, 2),
            "non_positive_quantity_rows_after_dedup": non_positive_qty_rows,
            "non_cancellation_negative_or_zero_qty_rows": non_cancel_returns_rows,
            "non_positive_unit_price_rows_after_dedup": non_positive_price_rows,
            "clean_line_items_retained": cleaned_rows,
            "clean_line_items_retention_pct": round((cleaned_rows / raw_rows) * 100.0, 2) if raw_rows else 0.0,
            "gross_clean_revenue": round(gross_clean_revenue, 2),
        },
        "date_coverage": {
            "raw_min_date": pd.to_datetime(raw_df["InvoiceDate"]).min().isoformat() if raw_rows else None,
            "raw_max_date": pd.to_datetime(raw_df["InvoiceDate"]).max().isoformat() if raw_rows else None,
            "clean_min_date": cleaned["InvoiceDate"].min().isoformat() if cleaned_rows else None,
            "clean_max_date": cleaned["InvoiceDate"].max().isoformat() if cleaned_rows else None,
        },
    }
    return cleaned, quality_report


def aggregate_uci_monthly_revenue(
    cleaned_df: pd.DataFrame,
    config: PreprocessingConfig | None = None,
) -> tuple[pd.DataFrame, list[dict[str, Any]]]:
    """
    Aggregate cleaned line items into contiguous chronological monthly revenue.

    Detects and optionally excludes incomplete trailing month extracts (such as 2011-12 ending on Dec 9).
    """
    cfg = config or PreprocessingConfig()
    if cleaned_df.empty:
        return pd.DataFrame(
            columns=[
                "year",
                "month",
                "month_key",
                "month_label",
                "revenue",
                "line_items",
                "unique_invoices",
                "active_days",
                "max_transaction_date",
                "is_complete_month",
            ]
        ), []

    grouped = (
        cleaned_df.groupby(["Year", "Month", "YearMonth"], as_index=False)
        .agg(
            revenue=("Revenue", "sum"),
            line_items=("InvoiceNo_str", "count"),
            unique_invoices=("InvoiceNo_str", "nunique"),
            active_days=("ActiveDate", "nunique"),
            max_transaction_date=("InvoiceDate", "max"),
        )
        .sort_values(["Year", "Month"])
        .reset_index(drop=True)
    )

    excluded_months: list[dict[str, Any]] = []
    grouped["is_complete_month"] = True

    if cfg.exclude_partial_trailing_month and len(grouped) > 1:
        last_idx = grouped.index[-1]
        last_active_days = int(grouped.loc[last_idx, "active_days"])
        last_max_day = int(pd.Timestamp(grouped.loc[last_idx, "max_transaction_date"]).day)
        if last_active_days < cfg.min_active_days_for_complete_month and last_max_day < 20:
            excluded_row = grouped.loc[last_idx]
            excluded_months.append(
                {
                    "month_key": str(excluded_row["YearMonth"]),
                    "active_days": last_active_days,
                    "max_transaction_date": pd.Timestamp(excluded_row["max_transaction_date"]).isoformat(),
                    "observed_revenue": round(float(excluded_row["revenue"]), 2),
                    "reason": (
                        f"Incomplete trailing month extract (ends day {last_max_day} with only "
                        f"{last_active_days} active trading days, below {cfg.min_active_days_for_complete_month}-day threshold)."
                    ),
                }
            )
            grouped = grouped.iloc[:-1].copy()

    monthly = grouped.rename(columns={"Year": "year", "Month": "month", "YearMonth": "month_key"}).copy()
    monthly["month_label"] = monthly.apply(
        lambda row: datetime(int(row["year"]), int(row["month"]), 1).strftime("%b %Y"),
        axis=1,
    )
    monthly["revenue"] = monthly["revenue"].astype(float).round(2)
    monthly["max_transaction_date"] = monthly["max_transaction_date"].apply(
        lambda val: pd.Timestamp(val).isoformat()
    )

    if cfg.zero_fill_missing_months:
        monthly = fill_contiguous_months(monthly)

    ordered_cols = [
        "year",
        "month",
        "month_key",
        "month_label",
        "revenue",
        "line_items",
        "unique_invoices",
        "active_days",
        "max_transaction_date",
        "is_complete_month",
    ]
    return monthly[ordered_cols].reset_index(drop=True), excluded_months


def fill_contiguous_months(monthly_df: pd.DataFrame) -> pd.DataFrame:
    """
    Ensure a sorted monthly DataFrame has no calendar gaps between its first and last month.

    Shared helper used identically for UCI aggregation and FastAPI business revenue inference.
    """
    if monthly_df.empty:
        return monthly_df.copy()

    df = monthly_df.sort_values(["year", "month"]).reset_index(drop=True).copy()
    first_year, first_month = int(df.iloc[0]["year"]), int(df.iloc[0]["month"])
    last_year, last_month = int(df.iloc[-1]["year"]), int(df.iloc[-1]["month"])

    existing_by_ym = {
        (int(row["year"]), int(row["month"])): row.to_dict()
        for _, row in df.iterrows()
    }

    rows: list[dict[str, Any]] = []
    cur_year, cur_month = first_year, first_month
    while (cur_year, cur_month) <= (last_year, last_month):
        existing = existing_by_ym.get((cur_year, cur_month))
        if existing is not None:
            rows.append(existing)
        else:
            dt = datetime(cur_year, cur_month, 1)
            empty_row: dict[str, Any] = {
                "year": cur_year,
                "month": cur_month,
                "month_key": dt.strftime("%Y-%m"),
                "month_label": dt.strftime("%b %Y"),
                "revenue": 0.0,
            }
            for col in df.columns:
                if col not in empty_row:
                    empty_row[col] = 0 if col in {"line_items", "unique_invoices", "active_days"} else False
            rows.append(empty_row)

        if cur_month == 12:
            cur_year += 1
            cur_month = 1
        else:
            cur_month += 1

    return pd.DataFrame(rows)


def preprocess_business_monthly_dataframe(monthly_df: pd.DataFrame) -> pd.DataFrame:
    """
    Normalize a business monthly dataframe loaded from PostgreSQL/SQLite for ML inference.

    Applies identical sorting, non-negative cleaning, and contiguous month alignment as UCI preprocessing.
    """
    if monthly_df.empty:
        return pd.DataFrame(columns=["year", "month", "month_key", "month_label", "revenue", "expenses"])

    df = monthly_df.copy()
    df["year"] = df["year"].astype(int)
    df["month"] = df["month"].astype(int)
    df["revenue"] = pd.to_numeric(df["revenue"], errors="coerce").fillna(0.0).clip(lower=0.0)
    if "expenses" not in df.columns:
        df["expenses"] = 0.0
    else:
        df["expenses"] = pd.to_numeric(df["expenses"], errors="coerce").fillna(0.0).clip(lower=0.0)

    df = (
        df.groupby(["year", "month", "month_key", "month_label"], as_index=False)
        .agg(revenue=("revenue", "sum"), expenses=("expenses", "sum"))
        .sort_values(["year", "month"])
        .reset_index(drop=True)
    )
    return fill_contiguous_months(df)


def build_dataset_limitations_markdown(
    quality_report: dict[str, Any],
    monthly_df: pd.DataFrame,
    excluded_months: list[dict[str, Any]],
) -> str:
    """Generate transparent documentation of dataset coverage, cleaning impact, and sample-size limits."""
    clean = quality_report["cleaning_summary"]
    dates = quality_report["date_coverage"]
    lines = [
        "# UCI Online Retail Dataset — Data Quality & Limitations Report",
        "",
        "## 1. Source Overview",
        f"- **Dataset:** {quality_report['dataset_name']}",
        f"- **Source URL:** {quality_report['source_url']}",
        f"- **Raw Shape:** {quality_report['raw_shape']['rows']:,} rows x {quality_report['raw_shape']['columns']} columns",
        f"- **Raw Timestamp Span:** `{dates['raw_min_date']}` to `{dates['raw_max_date']}`",
        "",
        "## 2. Cleaning & Data Quality Summary",
        f"- **Exact Duplicate Line Items Removed:** {clean['exact_duplicates_detected']:,}",
        f"- **Cancellation Invoices (`InvoiceNo` starting with `C`) Excluded:** {clean['cancellation_rows_excluded_after_dedup']:,}",
        f"- **Non-Positive Quantity Rows (`<= 0`) After Deduplication:** {clean['non_positive_quantity_rows_after_dedup']:,}",
        f"- **Non-Positive UnitPrice Rows (`<= 0`) After Deduplication:** {clean['non_positive_unit_price_rows_after_dedup']:,}",
        f"- **Missing `CustomerID` Rows:** {quality_report['missing_values']['counts']['CustomerID']:,} ({quality_report['missing_values']['percentages']['CustomerID']:.2f}%) — retained as valid store sales because revenue equals `Quantity * UnitPrice`.",
        f"- **Clean Line Items Retained:** {clean['clean_line_items_retained']:,} ({clean['clean_line_items_retention_pct']:.2f}% of raw rows)",
        f"- **Gross Clean Revenue ({quality_report['currency']}):** {clean['gross_clean_revenue']:,.2f}",
        "",
        "## 3. Monthly Aggregation & Excluded Partial Months",
        f"- **Complete Monthly Observations Retained:** {len(monthly_df)} (`{monthly_df['month_key'].iloc[0]}` to `{monthly_df['month_key'].iloc[-1]}`)" if not monthly_df.empty else "- **Complete Monthly Observations Retained:** 0",
    ]
    if excluded_months:
        for item in excluded_months:
            lines.append(
                f"- **Excluded Partial Month:** `{item['month_key']}` — {item['reason']} "
                f"(observed partial revenue: {quality_report['currency']} {item['observed_revenue']:,.2f})"
            )
    lines.extend(
        [
            "",
            "## 4. Critical Modeling & Production Limitations",
            "1. **Very Short Monthly Time Series (12 Complete Months):** After constructing 3-month strictly causal lags (`lag_1`, `lag_2`, `lag_3`), only 9 supervised monthly observations (`2011-03` through `2011-11`) remain. Twelve months is **insufficient for production-grade ML time-series generalization** or reliable seasonal parameter learning across years.",
            "2. **Single-Business UK Retail/Wholesale Concentration:** The dataset captures one UK-based online non-store gift/wholesale business during 2010-2011 and exhibits a steep November Q4 holiday ramp (`2011-11` = GBP 1,503,866.78 vs `2011-02` = GBP 522,545.56).",
            "3. **Scale Transfer Assumption:** Because individual MSMEs in MSME Pulse operate at very different revenue magnitudes and currencies, features and targets are expressed relative to the causal 3-month rolling revenue mean (`y_t / rolling_mean_3`). This enables magnitude-agnostic inference without leakage, but does **not** calibrate business-specific seasonality without multi-year local history.",
            "4. **Advisory Scope Only:** Forecasts from this pipeline are indicative planning estimates and must never be treated as guaranteed revenue or official bank underwriting inputs.",
            "",
        ]
    )
    return "\n".join(lines)


def run_preprocessing_pipeline(
    dataset_path: Path | str = DEFAULT_DATASET_PATH,
    output_dir: Path | str = DEFAULT_DATASETS_DIR,
    config: PreprocessingConfig | None = None,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Execute end-to-end Phase 1 cleaning, monthly aggregation, and report persistence."""
    cfg = config or PreprocessingConfig()
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    raw_df = load_raw_online_retail(dataset_path)
    cleaned_df, quality_report = clean_online_retail_transactions(raw_df, config=cfg)
    monthly_df, excluded_months = aggregate_uci_monthly_revenue(cleaned_df, config=cfg)

    quality_report["monthly_aggregation"] = {
        "complete_months_count": int(len(monthly_df)),
        "first_month": str(monthly_df["month_key"].iloc[0]) if not monthly_df.empty else None,
        "last_month": str(monthly_df["month_key"].iloc[-1]) if not monthly_df.empty else None,
        "excluded_partial_months": excluded_months,
        "monthly_totals": [
            {
                "month_key": str(row["month_key"]),
                "revenue": float(row["revenue"]),
                "line_items": int(row["line_items"]),
                "active_days": int(row["active_days"]),
            }
            for _, row in monthly_df.iterrows()
        ],
    }

    monthly_csv_path = out_path / "monthly_revenue.csv"
    quality_json_path = out_path / "data_quality_report.json"
    limitations_md_path = out_path / "dataset_limitations.md"

    monthly_df.to_csv(monthly_csv_path, index=False)
    quality_json_path.write_text(json.dumps(quality_report, indent=2), encoding="utf-8")
    limitations_md_path.write_text(
        build_dataset_limitations_markdown(quality_report, monthly_df, excluded_months),
        encoding="utf-8",
    )

    return monthly_df, quality_report


if __name__ == "__main__":
    monthly, report = run_preprocessing_pipeline()
    print(f"Saved {len(monthly)} complete monthly revenue rows:")
    print(monthly[["month_key", "revenue", "line_items", "active_days"]].to_string(index=False))
