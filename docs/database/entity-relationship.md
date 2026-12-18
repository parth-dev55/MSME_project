# MSME Pulse — Entity-Relationship Design

> **Implementation:** Managed via SQLAlchemy 2.x (`backend/app/models/`) and Alembic migrations (`backend/alembic/versions/`). All primary keys use `UUID`, all monetary columns use `Numeric(19, 2)` (`Decimal`), and business-scoped tables reference `businesses(id)`.

## 1. Core Database Tables (10 Tables)

| # | Model Class | Table Name | Scope | Purpose |
|---|---|---|---|---|
| 1 | `User` | `users` | Global | User accounts (`email`, bcrypt `password_hash`, `full_name`, `is_demo`) |
| 2 | `Business` | `businesses` | Tenant Root | MSME profile (`name`, `industry`, `business_type`, `currency`, `financial_year_start`, `is_demo`) |
| 3 | `BusinessMember` | `business_members` | User ↔ Business | RBAC link (`OWNER`, `ANALYST`) with unique `(business_id, user_id)` |
| 4 | `ImportRecord` | `imports` | Business | Tracks CSV uploads, SHA-256 `file_hash`, status, row/error counts, `errors_json` |
| 5 | `Transaction` | `transactions` | Business | Cash inflows/outflows (`IN`/`OUT`, `Numeric(19,2)`, `category`, `counterparty`, `deduplication_key`) |
| 6 | `Invoice` | `invoices` | Business | Customer receivables (`invoice_number`, `invoice_date`, `due_date`, `amount`, `paid_amount`, `status`) |
| 7 | `InventorySnapshot` | `inventory_snapshots` | Business | Stock snapshots (`sku`, `product_name`, `quantity`, `unit_cost`, `snapshot_date`) |
| 8 | `Assessment` | `assessments` | Business | Versioned indicative readiness score, band, `data_completeness`, `explanation_json` |
| 9 | `RiskAlert` | `risk_alerts` | Business | Early-warning alerts (`alert_type`, `severity`, `metric_name`, `observed_value`, `threshold_value`) |
| 10 | `Scenario` | `scenarios` | Business | Saved non-destructive what-if simulations (`assumption_json`, `baseline_json`, `scenario_result_json`) |

## 2. Entity-Relationship Diagram

```mermaid
erDiagram
    USERS ||--o{ BUSINESS_MEMBERS : "has memberships"
    BUSINESSES ||--o{ BUSINESS_MEMBERS : "has members"
    BUSINESSES ||--o{ IMPORTS : "receives uploads"
    IMPORTS ||--o{ TRANSACTIONS : "ingests"
    IMPORTS ||--o{ INVOICES : "ingests"
    IMPORTS ||--o{ INVENTORY_SNAPSHOTS : "ingests"
    BUSINESSES ||--o{ TRANSACTIONS : "owns"
    BUSINESSES ||--o{ INVOICES : "owns"
    BUSINESSES ||--o{ INVENTORY_SNAPSHOTS : "owns"
    BUSINESSES ||--o{ ASSESSMENTS : "evaluates"
    BUSINESSES ||--o{ RISK_ALERTS : "triggers"
    BUSINESSES ||--o{ SCENARIOS : "simulates"
```
