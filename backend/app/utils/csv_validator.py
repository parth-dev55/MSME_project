from datetime import date
from decimal import Decimal, InvalidOperation
import io

import pandas as pd

from app.utils.exceptions import CsvValidationError, ValidationDetail
from app.utils.response import scale_money

REQUIRED_HEADERS = {
    "TRANSACTIONS": ["transaction_date", "description", "amount", "direction", "category", "counterparty"],
    "INVOICES": ["invoice_number", "customer_name", "invoice_date", "due_date", "amount", "paid_amount", "status"],
    "INVENTORY": ["sku", "product_name", "quantity", "unit_cost", "stock_date"],
}


def load_and_validate_csv(
    raw_bytes: bytes,
    filename: str | None,
    import_type: str,
    max_mb: int,
    max_rows: int,
) -> pd.DataFrame:
    if not raw_bytes:
        raise CsvValidationError(
            "Uploaded file is empty.",
            [ValidationDetail(row=1, field="file", reason="File cannot be empty.")],
        )
    if len(raw_bytes) > max_mb * 1024 * 1024:
        raise CsvValidationError(
            f"File exceeds maximum allowed size of {max_mb} MB.",
            [ValidationDetail(row=1, field="file", reason=f"Maximum size is {max_mb} MB.")],
        )
    safe_name = (filename or "").lower()
    if not safe_name.endswith(".csv"):
        raise CsvValidationError(
            "Unsupported file type.",
            [ValidationDetail(row=1, field="file", reason="Only .csv files are supported.")],
        )

    try:
        df = pd.read_csv(io.BytesIO(raw_bytes), dtype=str, keep_default_na=False)
    except Exception as exc:
        raise CsvValidationError(
            "Malformed CSV file.",
            [ValidationDetail(row=1, field="file", reason=f"CSV parse failed: {exc}")],
        ) from exc

    df.columns = [str(col).strip().lower() for col in df.columns]
    required = REQUIRED_HEADERS[import_type]
    missing = [col for col in required if col not in df.columns]
    if missing:
        raise CsvValidationError(
            "Missing required CSV columns.",
            [
                ValidationDetail(
                    row=1,
                    field="headers",
                    reason=f"Missing columns: {', '.join(missing)}",
                )
            ],
        )

    if len(df) == 0:
        raise CsvValidationError(
            "Uploaded CSV contains headers but no data rows.",
            [ValidationDetail(row=1, field="file", reason="At least one data row is required.")],
        )
    if len(df) > max_rows:
        raise CsvValidationError(
            f"Uploaded CSV exceeds maximum limit of {max_rows} rows.",
            [ValidationDetail(row=1, field="file", reason=f"Maximum supported rows: {max_rows}")],
        )
    return df


def parse_iso_date(raw: str, row_num: int, field: str, errors: list[ValidationDetail]) -> date | None:
    try:
        return date.fromisoformat(raw.strip())
    except ValueError:
        errors.append(ValidationDetail(row=row_num, field=field, reason="Expected ISO date YYYY-MM-DD."))
        return None


def parse_positive_decimal(raw: str, row_num: int, field: str, errors: list[ValidationDetail]) -> Decimal | None:
    try:
        val = Decimal(raw.strip())
        if val <= Decimal("0"):
            errors.append(ValidationDetail(row=row_num, field=field, reason="Must be a positive decimal."))
            return None
        return scale_money(val)
    except (InvalidOperation, ValueError):
        errors.append(ValidationDetail(row=row_num, field=field, reason="Must be a positive decimal."))
        return None


def parse_non_negative_decimal(raw: str, row_num: int, field: str, errors: list[ValidationDetail]) -> Decimal | None:
    try:
        val = Decimal(raw.strip())
        if val < Decimal("0"):
            errors.append(ValidationDetail(row=row_num, field=field, reason="Must be non-negative."))
            return None
        return scale_money(val)
    except (InvalidOperation, ValueError):
        errors.append(ValidationDetail(row=row_num, field=field, reason="Must be a valid decimal."))
        return None
