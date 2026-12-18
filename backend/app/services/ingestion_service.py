from decimal import Decimal
import json
import math
import uuid

from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.import_record import ImportRecord
from app.models.inventory import InventorySnapshot
from app.models.invoice import Invoice
from app.models.transaction import Transaction
from app.repositories.financial_repository import FinancialRepository
from app.schemas.transaction import CsvImportResponse
from app.utils.csv_validator import (
    load_and_validate_csv,
    parse_iso_date,
    parse_non_negative_decimal,
    parse_positive_decimal,
)
from app.utils.exceptions import ForbiddenError, NotFoundError, ValidationDetail
from app.utils.response import PagedResponse, scale_money, sha256_hex

VALID_INVOICE_STATUSES = {"PENDING", "PARTIALLY_PAID", "PAID", "OVERDUE", "VOID"}


class IngestionService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = FinancialRepository(db)

    def ingest_csv(
        self,
        business_id: uuid.UUID,
        import_type: str,
        filename: str | None,
        raw_bytes: bytes,
    ) -> CsvImportResponse:
        file_hash = sha256_hex(raw_bytes)
        safe_name = filename or "upload.csv"

        existing = self.repo.find_import_by_hash(business_id, file_hash)
        if existing is not None:
            return CsvImportResponse(
                import_id=existing.id,
                import_type=existing.import_type,
                file_name=existing.file_name,
                status="DUPLICATE_FILE_SKIPPED",
                total_rows=existing.row_count,
                valid_rows=existing.valid_count,
                error_rows=existing.error_count,
                net_value_impact=Decimal("0.00"),
                errors=[],
                created_at=existing.created_at,
            )

        df = load_and_validate_csv(
            raw_bytes,
            safe_name,
            import_type,
            settings.max_upload_mb,
            settings.max_csv_rows,
        )

        record = ImportRecord(
            business_id=business_id,
            import_type=import_type,
            file_name=safe_name,
            file_hash=file_hash,
            status="PROCESSING",
        )
        self.db.add(record)
        self.db.flush()

        errors: list[ValidationDetail] = []
        valid_rows = 0
        net_impact = Decimal("0.00")

        if import_type == "TRANSACTIONS":
            valid_rows, net_impact = self._process_transactions(
                business_id, record.id, df, errors
            )
        elif import_type == "INVOICES":
            valid_rows, net_impact = self._process_invoices(
                business_id, record.id, df, errors
            )
        else:
            valid_rows, net_impact = self._process_inventory(
                business_id, record.id, df, errors
            )

        record.row_count = len(df)
        record.valid_count = valid_rows
        record.error_count = len(errors)
        record.status = "COMPLETED" if not errors else "COMPLETED_WITH_WARNINGS"
        record.errors_json = json.dumps([e.model_dump() for e in errors])

        self.db.commit()
        self.db.refresh(record)

        return CsvImportResponse(
            import_id=record.id,
            import_type=record.import_type,
            file_name=record.file_name,
            status=record.status,
            total_rows=record.row_count,
            valid_rows=record.valid_count,
            error_rows=record.error_count,
            net_value_impact=scale_money(net_impact),
            errors=errors,
            created_at=record.created_at,
        )

    def list_imports(self, business_id: uuid.UUID, page: int, size: int) -> PagedResponse[CsvImportResponse]:
        items, total = self.repo.list_imports_paged(business_id, page, size)
        total_pages = math.ceil(total / size) if size > 0 else 0
        mapped = [
            CsvImportResponse(
                import_id=rec.id,
                import_type=rec.import_type,
                file_name=rec.file_name,
                status=rec.status,
                total_rows=rec.row_count,
                valid_rows=rec.valid_count,
                error_rows=rec.error_count,
                net_value_impact=Decimal("0.00"),
                errors=self._parse_errors_json(rec.errors_json),
                created_at=rec.created_at,
            )
            for rec in items
        ]
        return PagedResponse(
            items=mapped,
            page=page,
            size=size,
            total_elements=total,
            total_pages=total_pages,
        )

    def get_import_errors(
        self,
        import_id: uuid.UUID,
        user_business_checker,
        user_id: uuid.UUID,
    ) -> list[ValidationDetail]:
        rec = self.repo.get_import_by_id(import_id)
        if rec is None:
            raise NotFoundError(f"Import {import_id} not found.")
        if user_business_checker(rec.business_id, user_id) is None:
            raise ForbiddenError("You do not have access to this import record.")
        return self._parse_errors_json(rec.errors_json)

    def _process_transactions(self, business_id: uuid.UUID, import_id: uuid.UUID, df, errors: list[ValidationDetail]) -> tuple[int, Decimal]:
        existing_keys = self.repo.existing_tx_keys(business_id)
        to_insert: list[Transaction] = []
        valid = 0
        net = Decimal("0.00")

        for idx, row in df.iterrows():
            row_num = int(idx) + 2
            tx_date = parse_iso_date(row["transaction_date"], row_num, "transaction_date", errors)
            amount = parse_positive_decimal(row["amount"], row_num, "amount", errors)
            direction = str(row["direction"]).strip().upper()
            if direction not in ("IN", "OUT"):
                errors.append(ValidationDetail(row=row_num, field="direction", reason="Direction must be IN or OUT."))
                direction = ""
            desc = str(row["description"]).strip()
            if not desc:
                errors.append(ValidationDetail(row=row_num, field="description", reason="Description is required."))

            if tx_date is None or amount is None or not direction or not desc:
                continue

            category = str(row["category"]).strip().upper() or "GENERAL"
            counterparty = str(row["counterparty"]).strip() or None
            dedup_key = sha256_hex(f"{business_id}|{tx_date}|{amount}|{direction}|{desc}|{counterparty or ''}")
            if dedup_key in existing_keys:
                continue
            existing_keys.add(dedup_key)

            to_insert.append(Transaction(
                business_id=business_id,
                import_id=import_id,
                transaction_date=tx_date,
                description=desc,
                amount=amount,
                direction=direction,
                category=category,
                counterparty=counterparty,
                deduplication_key=dedup_key,
                is_synthetic=False,
            ))
            valid += 1
            net = net + amount if direction == "IN" else net - amount

        if to_insert:
            self.db.add_all(to_insert)
        return valid, net

    def _process_invoices(self, business_id: uuid.UUID, import_id: uuid.UUID, df, errors: list[ValidationDetail]) -> tuple[int, Decimal]:
        existing_nums = self.repo.existing_invoice_numbers(business_id)
        to_insert: list[Invoice] = []
        valid = 0
        net = Decimal("0.00")

        for idx, row in df.iterrows():
            row_num = int(idx) + 2
            inv_num = str(row["invoice_number"]).strip()
            customer = str(row["customer_name"]).strip()
            inv_date = parse_iso_date(row["invoice_date"], row_num, "invoice_date", errors)
            due_raw = str(row["due_date"]).strip()
            due_date = parse_iso_date(due_raw, row_num, "due_date", errors) if due_raw else None
            amount = parse_positive_decimal(row["amount"], row_num, "amount", errors)
            paid = parse_non_negative_decimal(row["paid_amount"], row_num, "paid_amount", errors)
            status = str(row["status"]).strip().upper()
            if status not in VALID_INVOICE_STATUSES:
                errors.append(ValidationDetail(row=row_num, field="status", reason="Invalid invoice status."))
                status = ""
            if not inv_num:
                errors.append(ValidationDetail(row=row_num, field="invoice_number", reason="Invoice number is required."))
            if not customer:
                errors.append(ValidationDetail(row=row_num, field="customer_name", reason="Customer name is required."))

            if not inv_num or not customer or inv_date is None or amount is None or paid is None or not status:
                continue
            if inv_num in existing_nums:
                continue
            existing_nums.add(inv_num)

            inv = Invoice(
                business_id=business_id,
                import_id=import_id,
                invoice_number=inv_num,
                customer_name=customer,
                invoice_date=inv_date,
                due_date=due_date,
                amount=amount,
                paid_amount=paid,
                status=status,
                is_synthetic=False,
            )
            to_insert.append(inv)
            valid += 1
            net += inv.unpaid_balance

        if to_insert:
            self.db.add_all(to_insert)
        return valid, net

    def _process_inventory(self, business_id: uuid.UUID, import_id: uuid.UUID, df, errors: list[ValidationDetail]) -> tuple[int, Decimal]:
        existing_keys = self.repo.existing_stock_keys(business_id)
        to_insert: list[InventorySnapshot] = []
        valid = 0
        net = Decimal("0.00")

        for idx, row in df.iterrows():
            row_num = int(idx) + 2
            sku = str(row["sku"]).strip()
            product_name = str(row["product_name"]).strip()
            stock_date = parse_iso_date(row["stock_date"], row_num, "stock_date", errors)
            unit_cost = parse_non_negative_decimal(row["unit_cost"], row_num, "unit_cost", errors)
            qty: int | None = None
            try:
                qty = int(str(row["quantity"]).strip())
                if qty < 0:
                    errors.append(ValidationDetail(row=row_num, field="quantity", reason="Quantity cannot be negative."))
                    qty = None
            except ValueError:
                errors.append(ValidationDetail(row=row_num, field="quantity", reason="Quantity must be an integer."))

            if not sku:
                errors.append(ValidationDetail(row=row_num, field="sku", reason="SKU is required."))
            if not product_name:
                errors.append(ValidationDetail(row=row_num, field="product_name", reason="Product name is required."))

            if not sku or not product_name or stock_date is None or unit_cost is None or qty is None:
                continue
            if (sku, stock_date) in existing_keys:
                continue
            existing_keys.add((sku, stock_date))

            snap = InventorySnapshot(
                business_id=business_id,
                import_id=import_id,
                sku=sku,
                product_name=product_name,
                quantity=qty,
                unit_cost=unit_cost,
                snapshot_date=stock_date,
                is_synthetic=False,
            )
            to_insert.append(snap)
            valid += 1
            net += snap.total_value

        if to_insert:
            self.db.add_all(to_insert)
        return valid, net

    @staticmethod
    def _parse_errors_json(raw: str | None) -> list[ValidationDetail]:
        if not raw:
            return []
        try:
            items = json.loads(raw)
            return [ValidationDetail(**item) for item in items]
        except Exception:
            return []
