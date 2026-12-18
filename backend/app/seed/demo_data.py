from datetime import date
from decimal import Decimal
import uuid

from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.business import Business
from app.models.inventory import InventorySnapshot
from app.models.invoice import Invoice
from app.models.transaction import Transaction
from app.models.user import User
from app.repositories.business_repository import BusinessRepository
from app.repositories.financial_repository import FinancialRepository
from app.repositories.user_repository import UserRepository
from app.utils.response import scale_money, sha256_hex

DEMO_USER_EMAIL = "rahul@apexpulse.demo"
APEX_NAME = "Apex Precision Components"
KAVERI_NAME = "Kaveri Industrial Works (Demo)"


def ensure_demo_seed(db: Session) -> None:
    user_repo = UserRepository(db)
    biz_repo = BusinessRepository(db)

    demo_user = user_repo.get_by_email(DEMO_USER_EMAIL)
    if demo_user is None:
        demo_user = User(
            email=DEMO_USER_EMAIL,
            full_name="Rahul Sharma",
            password_hash=hash_password(str(uuid.uuid4())),
            is_demo=True,
        )
        user_repo.create(demo_user)

    if not biz_repo.list_demo_businesses():
        apex = Business(
            name=APEX_NAME,
            industry="Precision Manufacturing",
            business_type="Manufacturing MSME",
            currency="INR",
            financial_year_start=4,
            is_demo=True,
        )
        biz_repo.create_business(apex, demo_user.id)
        seed_apex_dataset(db, apex.id)

        kaveri = Business(
            name=KAVERI_NAME,
            industry="Auto Components",
            business_type="Manufacturing MSME",
            currency="INR",
            financial_year_start=4,
            is_demo=True,
        )
        biz_repo.create_business(kaveri, demo_user.id)
        seed_kaveri_dataset(db, kaveri.id)

    db.commit()


def reload_demo_dataset(db: Session, business: Business) -> None:
    FinancialRepository(db).clear_business_financial_data(business.id)
    if business.name.lower() == KAVERI_NAME.lower():
        seed_kaveri_dataset(db, business.id)
    else:
        seed_apex_dataset(db, business.id)
    db.commit()


def _tx(
    business_id: uuid.UUID,
    tx_date: date,
    description: str,
    amount: int,
    direction: str,
    category: str,
    counterparty: str,
) -> Transaction:
    key = sha256_hex(f"{business_id}|{tx_date}|{amount}|{direction}|{category}|{counterparty}")
    return Transaction(
        business_id=business_id,
        transaction_date=tx_date,
        description=description,
        amount=scale_money(amount),
        direction=direction,
        category=category,
        counterparty=counterparty,
        deduplication_key=key,
        is_synthetic=True,
    )


def _inv(
    business_id: uuid.UUID,
    number: str,
    customer: str,
    inv_date: date,
    due_date: date,
    amount: int,
    paid: int,
    payment_date: date | None,
    status: str,
) -> Invoice:
    return Invoice(
        business_id=business_id,
        invoice_number=number,
        customer_name=customer,
        invoice_date=inv_date,
        due_date=due_date,
        amount=scale_money(amount),
        paid_amount=scale_money(paid),
        payment_date=payment_date,
        status=status,
        is_synthetic=True,
    )


def _stock(
    business_id: uuid.UUID,
    sku: str,
    product_name: str,
    quantity: int,
    unit_cost: int,
    snapshot_date: date,
) -> InventorySnapshot:
    return InventorySnapshot(
        business_id=business_id,
        sku=sku,
        product_name=product_name,
        quantity=quantity,
        unit_cost=scale_money(unit_cost),
        snapshot_date=snapshot_date,
        is_synthetic=True,
    )


def seed_apex_dataset(db: Session, business_id: uuid.UUID) -> None:
    # 12 months (Jan–Dec 2026). Jul–Dec inflows = ₹24,80,000 (+12.5% MoM in Dec).
    # Jul–Dec outflows = ₹16,20,000 (+4.2% MoM in Dec). Net Cash Movement = ₹8,60,000.
    monthly_inflows = [
        310000, 325000, 360000, 355000, 380000, 410000,
        350000, 370000, 395000, 430000, 440000, 495000,
    ]
    monthly_outflows = [
        230000, 240000, 255000, 255000, 265000, 275000,
        240000, 252000, 268000, 278000, 285000, 297000,
    ]

    txs: list[Transaction] = []
    for month in range(1, 13):
        in_total = monthly_inflows[month - 1]
        oem_part = round(in_total * 0.55)
        domestic_part = round(in_total * 0.30)
        export_part = in_total - oem_part - domestic_part

        txs.append(_tx(business_id, date(2026, month, 5), "OEM batch supply payment", oem_part, "IN", "OEM_CONTRACT", "Vanguard Motors Ltd"))
        txs.append(_tx(business_id, date(2026, month, 14), "Domestic precision order receipt", domestic_part, "IN", "CUSTOMER_RECEIPT", "Bharat Gears Pvt Ltd"))
        txs.append(_tx(business_id, date(2026, month, 24), "Export CNC component remittance", export_part, "IN", "EXPORT_ORDER", "EuroMech Components"))

        out_total = monthly_outflows[month - 1]
        raw_mat = round(out_total * 0.45)
        payroll = round(out_total * 0.32)
        utilities = round(out_total * 0.11)
        logistics = out_total - raw_mat - payroll - utilities

        txs.append(_tx(business_id, date(2026, month, 6), "Alloy bar and steel billet purchase", raw_mat, "OUT", "RAW_MATERIAL", "Jindal Alloy Supply"))
        txs.append(_tx(business_id, date(2026, month, 10), "Shop-floor & engineering payroll", payroll, "OUT", "PAYROLL", "Apex Staff Payroll"))
        txs.append(_tx(business_id, date(2026, month, 18), "Industrial power & CNC tooling", utilities, "OUT", "UTILITIES", "MSEDCL Power Utility"))
        txs.append(_tx(business_id, date(2026, month, 26), "Freight dispatch & shed rent", logistics, "OUT", "LOGISTICS", "Western Freight Logistics"))

    db.add_all(txs)

    # 12 unpaid invoices totaling ₹4,25,000 + 4 paid invoices
    invoices = [
        _inv(business_id, "INV-2026-101", "Vanguard Motors Ltd", date(2026, 9, 5), date(2026, 10, 5), 140000, 140000, date(2026, 10, 2), "PAID"),
        _inv(business_id, "INV-2026-102", "Bharat Gears Pvt Ltd", date(2026, 9, 18), date(2026, 10, 18), 115000, 115000, date(2026, 10, 16), "PAID"),
        _inv(business_id, "INV-2026-103", "EuroMech Components", date(2026, 10, 4), date(2026, 11, 3), 160000, 160000, date(2026, 11, 1), "PAID"),
        _inv(business_id, "INV-2026-104", "Zenith Machine Tools", date(2026, 10, 20), date(2026, 11, 19), 95000, 95000, date(2026, 11, 17), "PAID"),
        # 4 Overdue invoices = ₹1,55,000
        _inv(business_id, "INV-2026-105", "Zenith Machine Tools", date(2026, 9, 12), date(2026, 10, 12), 45000, 0, None, "OVERDUE"),
        _inv(business_id, "INV-2026-106", "Metro Hydraulics", date(2026, 10, 6), date(2026, 11, 5), 40000, 0, None, "OVERDUE"),
        _inv(business_id, "INV-2026-107", "Deccan Industrial Co", date(2026, 10, 23), date(2026, 11, 22), 38000, 0, None, "OVERDUE"),
        _inv(business_id, "INV-2026-108", "Prime Auto Parts", date(2026, 11, 4), date(2026, 12, 4), 32000, 0, None, "OVERDUE"),
        # 8 Pending / Partially paid invoices = ₹2,70,000
        _inv(business_id, "INV-2026-109", "Vanguard Motors Ltd", date(2026, 11, 20), date(2026, 12, 20), 65000, 20000, date(2026, 12, 1), "PARTIALLY_PAID"),
        _inv(business_id, "INV-2026-110", "Bharat Gears Pvt Ltd", date(2026, 11, 24), date(2026, 12, 24), 48000, 0, None, "PENDING"),
        _inv(business_id, "INV-2026-111", "Surya Engineering", date(2026, 11, 28), date(2026, 12, 28), 35000, 0, None, "PENDING"),
        _inv(business_id, "INV-2026-112", "Omega Valves Ltd", date(2026, 12, 2), date(2027, 1, 1), 32000, 0, None, "PENDING"),
        _inv(business_id, "INV-2026-113", "Navbharat Forgings", date(2026, 12, 5), date(2027, 1, 4), 28000, 0, None, "PENDING"),
        _inv(business_id, "INV-2026-114", "Vanguard Motors Ltd", date(2026, 12, 9), date(2027, 1, 8), 36000, 0, None, "PENDING"),
        _inv(business_id, "INV-2026-115", "Kiran Precision", date(2026, 12, 12), date(2027, 1, 11), 26000, 0, None, "PENDING"),
        _inv(business_id, "INV-2026-116", "Apex Assemblies", date(2026, 12, 15), date(2027, 1, 14), 20000, 0, None, "PENDING"),
    ]
    db.add_all(invoices)

    # Inventory snapshots totaling ₹8,15,000 (+ ₹4,25,000 receivables = ₹12,40,000 working-capital proxy)
    stock_date = date(2026, 12, 18)
    db.add_all([
        _stock(business_id, "SKU-101", "CNC Machined Shafts", 400, 750, stock_date),
        _stock(business_id, "SKU-102", "Precision Taper Bearings", 350, 600, stock_date),
        _stock(business_id, "SKU-103", "Alloy Gear Blanks", 250, 620, stock_date),
        _stock(business_id, "SKU-104", "Brass Bushings Grade-A", 500, 180, stock_date),
        _stock(business_id, "SKU-105", "Industrial Fastener Kits", 300, 200, stock_date),
    ])


def seed_kaveri_dataset(db: Session, business_id: uuid.UUID) -> None:
    # Evaluator demo scenario: ~₹10,00,000/mo revenue, ~₹7,00,000/mo expenses, ₹8,00,000 receivables
    txs: list[Transaction] = []
    for month in range(1, 13):
        inflow = 880000 + month * 12000
        outflow = 630000 + month * 8500
        oem = round(inflow * 0.65)
        txs.append(_tx(business_id, date(2026, month, 8), "OEM auto component batch receipt", oem, "IN", "OEM_CONTRACT", "Shakti Motors Ltd"))
        txs.append(_tx(business_id, date(2026, month, 21), "Dealer network settlement", inflow - oem, "IN", "CUSTOMER_RECEIPT", "Western Auto Distributors"))

        raw_mat = round(outflow * 0.52)
        txs.append(_tx(business_id, date(2026, month, 11), "Forging steel raw material", raw_mat, "OUT", "RAW_MATERIAL", "Kalyani Steel Supply"))
        txs.append(_tx(business_id, date(2026, month, 25), "Plant payroll & utilities", outflow - raw_mat, "OUT", "PAYROLL", "Plant Operations"))
    db.add_all(txs)

    invoices: list[Invoice] = []
    for i in range(1, 11):
        invoices.append(_inv(
            business_id,
            f"KAV-INV-{200 + i}",
            "Shakti Motors Ltd" if i <= 5 else "Western Auto Distributors",
            date(2026, 9, i),
            date(2026, 10, i + 10),
            55000,
            0,
            None,
            "OVERDUE",
        ))
    for i in range(11, 16):
        invoices.append(_inv(
            business_id,
            f"KAV-INV-{200 + i}",
            "Deccan Fleet Spares",
            date(2026, 11, i),
            date(2026, 12, 28),
            50000,
            0,
            None,
            "PENDING",
        ))
    db.add_all(invoices)

    stock_date = date(2026, 12, 18)
    db.add_all([
        _stock(business_id, "KAV-01", "Forged Axle Hubs", 220, 900, stock_date),
        _stock(business_id, "KAV-02", "Brake Caliper Housings", 260, 550, stock_date),
    ])
