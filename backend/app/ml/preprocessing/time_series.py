import pandas as pd

MIN_BASELINE_MONTHS = 3
MIN_ML_MONTHS = 6


def prepare_monthly_revenue_series(df: pd.DataFrame) -> pd.DataFrame:
    """Sort chronologically and sanitize missing/negative revenue entries without inventing history."""
    if df.empty:
        return df.copy()

    cleaned = df.sort_values(["year", "month"], ascending=True).reset_index(drop=True)
    cleaned["revenue"] = pd.to_numeric(cleaned["revenue"], errors="coerce").fillna(0.0).clip(lower=0.0)
    cleaned["expenses"] = pd.to_numeric(cleaned["expenses"], errors="coerce").fillna(0.0).clip(lower=0.0)
    return cleaned
