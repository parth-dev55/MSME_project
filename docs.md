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

- **Forecasting (`ml/revenue_forecasting/` + `backend/app/ml/inference/uci_predictor.py`):**
  - Pre-trained chronologically on cleaned **UCI Online Retail** monthly revenue (`12` complete months `2010-12`–`2011-11` after removing `5,268` exact duplicates, `9,251` cancellations, non-positive rows, and incomplete trailing `2011-12`), comparing Weighted Moving Average (`0.5/0.3/0.2`), Linear Regression, Random Forest Regressor, and **XGBoost Regressor** (`uci-retail-xgboost-v1`, selected by lowest 4-step expanding walk-forward RMSE).
  - Applies strictly causal lag-ratio, volatility, growth, and Fourier calendar features relative to the business's trailing 3-month rolling revenue mean; falls back deterministically to Weighted Moving Average when `3 <= history_months < 6` and returns `INSUFFICIENT_HISTORY` when `< 3`.
- **What-if simulator (`backend/app/services/simulation_service.py`):** Applies assumptions to copies of baseline metrics and stores scenarios without altering historical ledgers.
- **Recommendations (`backend/app/services/recommendation_service.py`):** Generates metric-anchored recommendations with optional Gemini API phrasing and deterministic fallback.

## 6. Frontend investigation screens

1. **Dashboard Overview (`/dashboard`):** KPI summary, Credit Readiness ring gauge, Revenue vs Expenses Recharts view, ML forecast summary strip.
2. **Financial Analytics (`/financial-analytics`):** Period comparison, category mix, and monthly summary table.
3. **Cash Flow Analysis (`/cash-flow`):** Cumulative trend, counterparties, and paginated persisted transaction ledger.
4. **Revenue Forecast (`/revenue-forecast`):** Actual vs. causal backtest vs. future ML forecast separation, UCI 4-model comparison benchmark table, causal feature importances, and explicit dataset/prototype limitations.
5. **Working Capital (`/working-capital`):** Proxy composition, receivables aging buckets, DSO, pending invoices, and inventory valuation.
6. **Credit Readiness (`/credit-readiness`) & Early Warnings (`/early-warnings`):** Factor explanations, independent data completeness (`NOT_AVAILABLE` support), and triggered rule alerts.
7. **What-if Simulator (`/what-if-simulator`), AI Advisor (`/ai-advisor`), Data Uploads (`/data-upload` with one-click sample & edge-case CSV loaders), Financial Reports (`/reports`), Business Profile (`/business-profile`), Auth (`/auth`).**

## 7. Prototype inputs, test data, key assumptions & limitations

- **Uploadable test datasets:** `datasets/sample/{sample_transactions_12m,sample_invoices,sample_inventory}.csv` and `datasets/synthetic/synthetic_validation_edge_cases.csv` (plus seeded demo workspaces `Apex Precision Components` and `Kaveri Industrial Works (Demo)` and the raw/aggregated UCI files in `ml/revenue_forecasting/datasets/`).
- **Monetary & accounting boundary:** Authoritative analytics run deterministically in Python `Decimal` and separate cash movement (`IN - OUT`) from net accounting profit; `operating_working_capital_proxy = Receivables + Inventory - Payables` assumes unimported trade payables equal `0`.
- **Missing data policy:** Missing debt-service data sets `DSCR = NOT_AVAILABLE` (`None`) without lowering numeric scores; data completeness is tracked separately.
- **ML prototype readiness (`is_production_ready = false`):** Twelve complete UCI months (`9` supervised rows) are insufficient for multi-year seasonality learning or production lending decisions; outputs remain indicative planning aids only.
