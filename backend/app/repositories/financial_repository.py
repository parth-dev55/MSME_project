from datetime import date
import uuid
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.models.assessment import Assessment
from app.models.import_record import ImportRecord
from app.models.inventory import InventorySnapshot
from app.models.invoice import Invoice
from app.models.risk_alert import RiskAlert
from app.models.scenario import Scenario
from app.models.transaction import Transaction


class FinancialRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_transactions(
        self,
        business_id: uuid.UUID,
        from_date: date | None = None,
        to_date: date | None = None,
    ) -> list[Transaction]:
        stmt = select(Transaction).where(Transaction.business_id == business_id)
        if from_date is not None:
            stmt = stmt.where(Transaction.transaction_date >= from_date)
        if to_date is not None:
            stmt = stmt.where(Transaction.transaction_date <= to_date)
        stmt = stmt.order_by(Transaction.transaction_date.asc())
        return list(self.db.scalars(stmt))

    def list_transactions_paged(
        self,
        business_id: uuid.UUID,
        direction: str | None,
        page: int,
        size: int,
    ) -> tuple[list[Transaction], int]:
        stmt = select(Transaction).where(Transaction.business_id == business_id)
        if direction in ("IN", "OUT"):
            stmt = stmt.where(Transaction.direction == direction)
        stmt = stmt.order_by(Transaction.transaction_date.desc(), Transaction.created_at.desc())
        total = self.db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
        items = list(self.db.scalars(stmt.offset(page * size).limit(size)))
        return items, total

    def list_invoices(self, business_id: uuid.UUID) -> list[Invoice]:
        stmt = (
            select(Invoice)
            .where(Invoice.business_id == business_id)
            .order_by(Invoice.invoice_date.desc())
        )
        return list(self.db.scalars(stmt))

    def list_invoices_paged(self, business_id: uuid.UUID, page: int, size: int) -> tuple[list[Invoice], int]:
        stmt = (
            select(Invoice)
            .where(Invoice.business_id == business_id)
            .order_by(Invoice.invoice_date.desc())
        )
        total = self.db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
        items = list(self.db.scalars(stmt.offset(page * size).limit(size)))
        return items, total

    def list_latest_inventory(self, business_id: uuid.UUID) -> list[InventorySnapshot]:
        latest_date = self.db.scalar(
            select(func.max(InventorySnapshot.snapshot_date)).where(
                InventorySnapshot.business_id == business_id
            )
        )
        if latest_date is None:
            return []
        stmt = (
            select(InventorySnapshot)
            .where(
                InventorySnapshot.business_id == business_id,
                InventorySnapshot.snapshot_date == latest_date,
            )
            .order_by(InventorySnapshot.sku.asc())
        )
        return list(self.db.scalars(stmt))

    def list_imports_paged(self, business_id: uuid.UUID, page: int, size: int) -> tuple[list[ImportRecord], int]:
        stmt = (
            select(ImportRecord)
            .where(ImportRecord.business_id == business_id)
            .order_by(ImportRecord.created_at.desc())
        )
        total = self.db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
        items = list(self.db.scalars(stmt.offset(page * size).limit(size)))
        return items, total

    def get_import_by_id(self, import_id: uuid.UUID) -> ImportRecord | None:
        return self.db.get(ImportRecord, import_id)

    def find_import_by_hash(self, business_id: uuid.UUID, file_hash: str) -> ImportRecord | None:
        stmt = select(ImportRecord).where(
            ImportRecord.business_id == business_id,
            ImportRecord.file_hash == file_hash,
        )
        return self.db.scalar(stmt)

    def existing_tx_keys(self, business_id: uuid.UUID) -> set[str]:
        stmt = select(Transaction.deduplication_key).where(Transaction.business_id == business_id)
        return set(self.db.scalars(stmt))

    def existing_invoice_numbers(self, business_id: uuid.UUID) -> set[str]:
        stmt = select(Invoice.invoice_number).where(Invoice.business_id == business_id)
        return set(self.db.scalars(stmt))

    def existing_stock_keys(self, business_id: uuid.UUID) -> set[tuple[str, date]]:
        stmt = select(InventorySnapshot.sku, InventorySnapshot.snapshot_date).where(
            InventorySnapshot.business_id == business_id
        )
        return set(self.db.execute(stmt).all())

    def list_assessments_paged(self, business_id: uuid.UUID, page: int, size: int) -> tuple[list[Assessment], int]:
        stmt = (
            select(Assessment)
            .where(Assessment.business_id == business_id)
            .order_by(Assessment.created_at.desc())
        )
        total = self.db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
        items = list(self.db.scalars(stmt.offset(page * size).limit(size)))
        return items, total

    def list_alerts(self, business_id: uuid.UUID) -> list[RiskAlert]:
        stmt = (
            select(RiskAlert)
            .where(RiskAlert.business_id == business_id)
            .order_by(RiskAlert.created_at.desc())
        )
        return list(self.db.scalars(stmt))

    def get_scenario(self, scenario_id: uuid.UUID) -> Scenario | None:
        return self.db.get(Scenario, scenario_id)

    def list_scenarios(self, business_id: uuid.UUID) -> list[Scenario]:
        stmt = (
            select(Scenario)
            .where(Scenario.business_id == business_id)
            .order_by(Scenario.created_at.desc())
        )
        return list(self.db.scalars(stmt))

    def clear_business_financial_data(self, business_id: uuid.UUID) -> None:
        self.db.execute(delete(Transaction).where(Transaction.business_id == business_id))
        self.db.execute(delete(Invoice).where(Invoice.business_id == business_id))
        self.db.execute(delete(InventorySnapshot).where(InventorySnapshot.business_id == business_id))
        self.db.execute(delete(RiskAlert).where(RiskAlert.business_id == business_id))
        self.db.flush()
