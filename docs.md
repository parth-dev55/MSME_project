# MSME Pulse — Complete Project Documentation & Implementation Guide

> **Project:** MSME Pulse  
> **Problem statement:** FT-06 — AI-Powered MSME Credit & Business Health Assessment  
> **Purpose:** Product specification and architecture reference for the React + FastAPI + PostgreSQL implementation.  
> **Status:** Migrated to Python FastAPI primary backend with SQLAlchemy 2.x, Alembic, PostgreSQL, and connected React TypeScript dashboards.

## 1. Product overview

MSME Pulse is a financial-intelligence platform for Micro, Small and Medium Enterprises. It converts fragmented business records into a consolidated view of financial health, highlights potential risks, estimates working-capital needs, forecasts revenue when sufficient history exists, and provides an explainable **credit-readiness assessment** with practical improvement suggestions.

The product is not a lender, loan marketplace, credit bureau or loan-approval engine. Its prototype score is an indicative financial-readiness measure, not an official credit score or probability of default.

## 2. Technology stack & architecture

- **Frontend:** React 18, TypeScript, Vite, Tailwind CSS, Recharts, Axios, React Router, TanStack Query.
- **Backend:** Python 3, FastAPI (`app/main.py`), Pydantic v2, Pandas, NumPy, PyJWT, bcrypt.
- **Database:** PostgreSQL 16 via SQLAlchemy 2.x and Alembic migrations (`backend/alembic/versions/`). Local SQLite fallback is used automatically when `DATABASE_URL` is omitted during offline development/testing.
- **AI (Optional):** Gemini API server-side for plain-language recommendation phrasing only, with deterministic template fallback.

See [`docs/architecture/system-architecture.md`](./docs/architecture/system-architecture.md), [`docs/database/entity-relationship.md`](./docs/database/entity-relationship.md), and [`docs/api/api-contracts.md`](./docs/api/api-contracts.md).

## 3. Financial calculations (`Decimal`)

All authoritative calculations run deterministically in Python (`backend/app/services/analytics_service.py`) using `decimal.Decimal` (`ROUND_HALF_UP`):

- **Cash inflow / outflow:** Sum of persisted `IN` / `OUT` transactions within period.
- **Net cash movement:** `Inflows − Outflows` (explicitly distinguished from accounting profit).
- **Outstanding & Overdue receivables:** Unpaid balances (`amount − paid_amount`) excluding `PAID` and `VOID` invoices; overdue filtered by `due_date < as_of`.
- **Inventory value:** Sum of `quantity × unit_cost` on latest snapshot date.
- **Operating working-capital proxy:** `Receivables + Inventory − Payables` (not a full balance sheet; missing payables transparently noted).
- **DSO:** `(Receivables ÷ Credit Sales) × Days`.
- **DSCR:** Marked `NOT_AVAILABLE` when verified debt-service records are absent.

## 4. Credit readiness & early warnings

- **Weights (`Total = 100`):** Cash-flow stability (25), Revenue consistency (20), Receivables/payment health (15), Debt-servicing capacity (15), Working-capital efficiency (15), Inventory/payables management (10).
- Missing dimensions are marked `NOT_AVAILABLE` and excluded from penalization while `dataCompleteness` is reported independently.
- **Early-warning severities:** `INFO`, `WARNING`, `CRITICAL` covering overdue receivables, negative cash months, declining inflows, customer concentration, high inventory holding, and data completeness.

## 5. Forecasting, simulator & recommendations

- **Forecasting (`backend/app/services/forecast_service.py`):** Weighted moving average (`0.5 × latest + 0.3 × previous + 0.2 × month before`), requiring `>= 3` historical months and separating historical vs forecast points.
- **What-if simulator (`backend/app/services/simulation_service.py`):** Applies assumptions to copies of baseline metrics and stores scenarios without altering historical ledgers.
- **Recommendations (`backend/app/services/recommendation_service.py`):** Generates metric-anchored recommendations with optional Gemini API phrasing and deterministic fallback.

## 6. Frontend screens

1. **Dashboard Overview (`/dashboard`):** KPI summary, Credit Readiness ring gauge, Revenue vs Expenses Recharts view.
2. **Financial Analytics (`/financial-analytics`):** Period comparison, category mix, and monthly summary table.
3. **Cash Flow Analysis (`/cash-flow`):** Cumulative trend, counterparties, and paginated persisted transaction ledger.
4. **Revenue Forecast (`/revenue-forecast`):** Historical vs baseline forecast separation, formula inputs, and limitations.
5. **Working Capital (`/working-capital`):** Proxy composition, receivables aging buckets, DSO, pending invoices, and inventory valuation.
6. **Credit Readiness (`/credit-readiness`) & Early Warnings (`/early-warnings`):** Factor explanations, completeness, and triggered rules.
7. **What-if Simulator (`/what-if-simulator`), AI Advisor (`/ai-advisor`), Data Uploads (`/data-upload`), Financial Reports (`/reports`), Business Profile (`/business-profile`), Auth (`/auth`).**
