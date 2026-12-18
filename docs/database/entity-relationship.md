# MSME Pulse — Entity-Relationship Design

> **Design Rule:** Proposed entities and relationships are documented here **before** writing table DDL Flyway migrations. All primary keys use `UUID`, all monetary fields use `DECIMAL(19, 2)`, and every business-scoped entity references `businesses(id)` directly for strict tenant isolation.

## 1. Proposed Entities (14 Core Tables)

| # | Entity Class | Table Name | Scope | Purpose |
|---|---|---|---|---|
| 1 | `User` | `users` | Global | Authenticated user accounts (`email`, BCrypt `password_hash`, `full_name`) |
| 2 | `Business` | `businesses` | Tenant Root | MSME profile (`name`, `industry`, `business_type`, `currency`, `financial_year_start`, `is_demo`) |
| 3 | `BusinessMembership` | `business_memberships` | User ↔ Business | RBAC link (`OWNER`, `ANALYST`) with unique `(business_id, user_id)` |
| 4 | `ImportHistory` | `import_history` | Business | Tracks CSV uploads, SHA-256 `file_hash`, status, row/error counts, and row-level errors |
| 5 | `Transaction` | `transactions` | Business | Normalized cash inflows/outflows (`IN`/`OUT`, `amount`, `category`, `counterparty`, `deduplication_key`) |
| 6 | `Invoice` | `invoices` | Business | Customer receivables (`invoice_number`, `invoice_date`, `due_date`, `amount`, `paid_amount`, `status`) |
| 7 | `Inventory` | `inventory_snapshots` | Business | Stock snapshots (`sku`, `product_name`, `quantity`, `unit_cost`, `snapshot_date`) |
| 8 | `FinancialMetric` | `financial_metrics` | Business | Materialized monthly/period metrics (`cash_inflow`, `cash_outflow`, `net_cash_movement`, `receivables`, `dso`, `dscr`) |
| 9 | `CreditAssessment` | `credit_assessments` | Business | Versioned indicative readiness assessment (`score`, `band`, `data_completeness`, `factors_json`, `limitations_json`) |
| 10 | `RiskAlert` | `risk_alerts` | Business | Early-warning alerts (`alert_type`, `severity`, `metric_name`, `observed_value`, `threshold_value`, `status`) |
| 11 | `Forecast` | `forecasts` | Business | Revenue forecast runs (`method`, `history_months`, `forecast_json`, `limitations_json`, `source`) |
| 12 | `Simulation` | `simulations` | Business | What-if assumption scenarios (`assumptions_json`, `baseline_json`, `scenario_result_json`) |
| 13 | `Recommendation` | `recommendations` | Business | Metric-linked improvement actions (`category`, `priority`, `title`, `rationale`, `ai_phrasing`, `is_ai_enhanced`) |
| 14 | `Report` | `reports` | Business | Generated financial-health report metadata and snapshot (`period_start`, `period_end`, `format`, `payload_json`) |

## 2. Entity-Relationship Diagram

```mermaid
erDiagram
    USERS ||--o{ BUSINESS_MEMBERSHIPS : "has memberships"
    BUSINESSES ||--o{ BUSINESS_MEMBERSHIPS : "has members"
    BUSINESSES ||--o{ IMPORT_HISTORY : "receives uploads"
    IMPORT_HISTORY ||--o{ TRANSACTIONS : "ingests"
    IMPORT_HISTORY ||--o{ INVOICES : "ingests"
    IMPORT_HISTORY ||--o{ INVENTORY_SNAPSHOTS : "ingests"
    BUSINESSES ||--o{ TRANSACTIONS : "owns"
    BUSINESSES ||--o{ INVOICES : "owns"
    BUSINESSES ||--o{ INVENTORY_SNAPSHOTS : "owns"
    BUSINESSES ||--o{ FINANCIAL_METRICS : "aggregates"
    BUSINESSES ||--o{ CREDIT_ASSESSMENTS : "evaluates"
    BUSINESSES ||--o{ RISK_ALERTS : "triggers"
    BUSINESSES ||--o{ FORECASTS : "projects"
    BUSINESSES ||--o{ SIMULATIONS : "simulates"
    BUSINESSES ||--o{ RECOMMENDATIONS : "receives"
    BUSINESSES ||--o{ REPORTS : "exports"
    CREDIT_ASSESSMENTS ||--o{ RECOMMENDATIONS : "informs"
```

## 3. Integrity, Precision & Indexing Rules

- **No Floating-Point Currency:** Every amount column (`amount`, `paid_amount`, `unit_cost`, `observed_value`, `threshold_value`) uses PostgreSQL `NUMERIC(19, 2)` mapped to Java `BigDecimal`.
- **Idempotent Ingestion:**
  - `import_history`: index `(business_id, file_hash)` to detect duplicate file uploads.
  - `transactions`: unique `(business_id, deduplication_key)` to prevent duplicate transaction ingestion.
  - `invoices`: unique `(business_id, invoice_number)` to prevent duplicate invoice rows.
  - `inventory_snapshots`: unique `(business_id, sku, snapshot_date)` for snapshot idempotency.
- **Query Performance Indexes:** Composite indexes on `(business_id, transaction_date)`, `(business_id, due_date, status)`, `(business_id, snapshot_date)`, `(business_id, created_at DESC)`.
- **Audit Fields:** Core entities include `created_at` (`TIMESTAMPTZ`) and `updated_at` (`TIMESTAMPTZ`) managed via JPA auditing.
- **No Arbitrary Cross-Links:** Derived analytical artifacts (`FinancialMetric`, `CreditAssessment`, `RiskAlert`, `Forecast`, `Simulation`, `Recommendation`, `Report`) anchor cleanly to `business_id` (and optionally `assessment_id` on `recommendations` where generated from a specific assessment), avoiding fragile circular foreign keys.
