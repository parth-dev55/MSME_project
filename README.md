# MSME Pulse

**AI-Powered MSME Financial Intelligence & Credit Readiness Platform**  
**Problem statement:** FT-06 — AI-Powered MSME Credit & Business Health Assessment

MSME Pulse turns fragmented business records—transactions, sales, invoices and inventory—into an understandable financial-health view. It calculates deterministic financial indicators, highlights potential risks, forecasts revenue when enough history exists, supports non-destructive what-if scenarios and provides actionable improvement suggestions.

> **Important:** This is a hackathon prototype. Its readiness assessment is indicative only. It is not an official credit score, probability of default, loan approval or lending decision.

## Core capabilities

- MSME business profile, JWT authentication, and clearly labelled demo mode.
- CSV import for transactions, invoices and inventory with downloadable templates.
- File and row validation, normalization and duplicate detection (via Pandas + Pydantic).
- Connected dashboards: Overview, Financial Analytics, Cash Flow Analysis, Revenue Forecast, and Working Capital.
- Explainable, rule-based credit-readiness assessment with separate data-completeness indicator.
- Early-warning rules for declining revenue, cash pressure, customer concentration and overdue receivables.
- Revenue forecasting using an offline-trained **UCI Online Retail** ML pipeline (`XGBoost Regressor` benchmarked chronologically against Weighted Moving Average baseline, Linear Regression, and Random Forest Regressor), with causal backtesting and deterministic fallback when history < 6 months.
- Non-destructive What-if simulator for revenue, expenses, collection and inventory assumptions.
- Verified-metric recommendations with optional server-side Gemini phrasing and deterministic fallback.
- Financial-health report and JSON export.

## Technology stack

| Layer | Technology |
|---|---|
| Frontend | React 18, TypeScript, Vite, Tailwind CSS, Recharts, Axios, React Router, TanStack Query |
| Backend | Python 3, FastAPI, Uvicorn, Pydantic v2, Pandas, NumPy |
| ORM & Migrations | SQLAlchemy 2.x, Alembic, psycopg |
| Database | PostgreSQL 16 (with SQLite local fallback for quick testing without Docker) |
| Authentication | JWT (`PyJWT`) + `bcrypt` password hashing + business-level membership checks |
| AI explanations | Gemini API (optional, server-side wording only) |
| Local environment & DevOps | Docker, Docker Compose, Git, Environment variables |

## Repository structure

```text
msme-pulse/
├── README.md
├── docs.md
├── .gitignore
├── .env.example
├── docker-compose.yml
├── frontend/                     # React + TypeScript + Vite + Tailwind SPA
│   ├── package.json
│   ├── vite.config.ts
│   ├── tsconfig.json
│   ├── tailwind.config.js
│   ├── Dockerfile
│   ├── .env.example
│   └── src/
├── backend/                      # Python FastAPI primary backend
│   ├── requirements.txt
│   ├── alembic.ini
│   ├── Dockerfile
│   ├── .env.example
│   ├── alembic/versions/
│   ├── app/
│   │   ├── main.py
│   │   ├── core/{config,database,security,dependencies}.py
│   │   ├── models/{user,business,business_member,transaction,invoice,inventory,assessment,risk_alert,import_record,scenario}.py
│   │   ├── schemas/
│   │   ├── api/v1/{router,auth,business,imports,transactions,invoices,inventory,dashboard,analytics,assessment,alerts,forecast,simulation,recommendations,reports}.py
│   │   ├── services/
│   │   ├── repositories/
│   │   ├── ml/                   # ML pipelines, joblib artifacts & evaluation
│   │   ├── utils/
│   │   └── seed/demo_data.py
│   └── tests/
├── infrastructure/
│   ├── docker/nginx.conf
│   └── postgres/init.sql
├── datasets/
│   ├── sample/                   # Realistic 12M MSME transactions, invoices & inventory test CSVs
│   ├── synthetic/                # Intentional edge-case validation CSV (3 invalid rows isolated)
│   └── templates/{transactions_template,invoices_template,inventory_template}.csv
├── ml/
│   └── revenue_forecasting/      # UCI Online Retail preprocessing, causal features, training & joblib artifacts
└── docs/
    ├── architecture/system-architecture.md
    ├── api/api-contracts.md
    ├── database/entity-relationship.md
    ├── implementation/phased-roadmap.md
    └── ml/model-a-revenue-forecasting.md
```

See [`docs.md`](./docs.md) and [`docs/`](./docs/) for full architecture, entity-relationship design, API contracts, security guidance, test plan and demo script.

## Local setup

### Prerequisites

- Python 3.11+ with `venv`
- Node.js 20 LTS+ and npm
- PostgreSQL 16+ (or Docker Desktop; local SQLite fallback is used automatically if `DATABASE_URL` is omitted)
- Docker Desktop (recommended for PostgreSQL + full-stack orchestration)

### Environment configuration

Copy `.env.example` to `.env` (root, `backend/.env.example`, and `frontend/.env.example`). Never commit `.env` or secrets.

Key variables:

```env
DATABASE_URL=postgresql+psycopg://postgres:change_me_db_password@localhost:5432/msme_pulse
JWT_SECRET_KEY=change_me_replace_with_a_secure_64_char_random_hex_secret_key_here
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
GEMINI_API_KEY=
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

### Installation & Running

#### Option 1: Docker Compose (full stack)

```bash
cp .env.example .env
docker compose up --build
```

#### Option 2: Run locally (Windows PowerShell)

**Backend (FastAPI + Alembic + pytest):**

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
alembic upgrade head
pytest -v
uvicorn app.main:app --reload --port 8000
```

Interactive Swagger UI is served at `http://localhost:8000/docs`.

**Frontend (React + Vite):**

```powershell
cd frontend
npm install
npm run lint
npm run build
npm run dev
```

Open `http://localhost:5173`.

## Rules for developers and coding agents

- Read `docs.md` completely before modifying features.
- Use `Decimal` for monetary calculations in Python; never use `float` for currency.
- PostgreSQL is the durable source of truth via SQLAlchemy 2.x and Alembic migrations.
- Keep authoritative calculations in backend services, not the browser or LLM.
- Mark synthetic, estimated, forecast and simulated values clearly.
- Missing data is not automatically a negative score (`NOT_AVAILABLE`).
- Enforce business-level authorization on every business-scoped endpoint.
- Keep secrets out of source control.

## Demo scenario & end-to-end test data

- **Pre-seeded workspace ledgers (synthetic):**
  - `Apex Precision Components`: ₹24,80,000 6M inflows, ₹16,20,000 outflows, ₹8,60,000 net cash movement, ₹4,25,000 pending receivables, ₹12,40,000 working-capital proxy.
  - `Kaveri Industrial Works (Demo)`: ~₹10,00,000 monthly revenue, ~₹7,00,000 monthly expenses, ₹8,00,000 outstanding receivables demonstrating liquidity pressure.
- **Uploadable sample & edge-case CSV datasets (`datasets/`):**
  - [`datasets/sample/sample_transactions_12m.csv`](./datasets/sample/sample_transactions_12m.csv): 24 transactions spanning 12 contiguous months (`2026-01`–`2026-12`), sufficient to drive analytics, risk alerts, and `SUFFICIENT_FOR_ML` revenue forecasting on any newly created business.
  - [`datasets/sample/sample_invoices.csv`](./datasets/sample/sample_invoices.csv): 8 invoices covering `PAID`, `PARTIALLY_PAID`, `PENDING`, and `OVERDUE` states plus customer concentration.
  - [`datasets/sample/sample_inventory.csv`](./datasets/sample/sample_inventory.csv): 6 manufacturing inventory SKUs for operating working-capital proxy calculation.
  - [`datasets/synthetic/synthetic_validation_edge_cases.csv`](./datasets/synthetic/synthetic_validation_edge_cases.csv): 8 transaction rows with 3 deliberate failures (negative amount, invalid date `2026-13-45`, invalid direction `TRANSFER`) proving row-level error isolation without zero-coercion.
  - Also accessible directly via one-click loaders inside **Data Uploads (`/data-upload`)**.
- **UCI Online Retail ML training corpus (`ml/revenue_forecasting/datasets/`):**
  - `Online Retail.xlsx` (`541,909` raw rows -> `524,878` clean rows -> `12` complete months `2010-12` to `2011-11` after excluding partial `2011-12`).

## Prototype flow & key assumptions / limitations

1. **Clearly Defined Input:** Authenticated CSV uploads (`transactions`, `invoices`, `inventory`), MSME business profiles (`POST /api/v1/businesses`), what-if assumption parameters, and historical UCI retail transactions.
2. **Processing & Model Layer:** Pandas/Pydantic validation quarantines malformed rows cleanly; `backend/app/services/analytics_service.py` computes authoritative metrics in `Decimal`; `ml/revenue_forecasting/` + `backend/app/ml/inference/uci_predictor.py` apply causal lag/rolling/growth features and load `revenue_forecast_model.joblib` (`XGBoost Regressor`, `uci-retail-xgboost-v1`).
3. **User-Facing Investigation UI:** React dashboards (`/dashboard`, `/financial-analytics`, `/cash-flow`, `/revenue-forecast`, `/working-capital`, `/credit-readiness`, `/early-warnings`, `/what-if-simulator`, `/ai-advisor`, `/data-upload`, `/reports`, `/business-profile`) plus FastAPI Swagger UI (`/docs`).
4. **Key Assumptions & Limitations:**
   - **Indicative Readiness Only:** The rule-based credit readiness score is NOT an official credit bureau score, probability of default, or lending approval.
   - **Cash Movement vs. Profit & Payables Proxy:** Net cash movement tracks `IN - OUT` cash flows; operating working-capital proxy equals `Receivables + Inventory - Payables` (without full AP ledger imports, payables default to `0`).
   - **Missing Debt Service (`NOT_AVAILABLE`):** DSCR is returned as `None` / `NOT_AVAILABLE` whenever debt-service data is absent instead of inventing a score.
   - **Short UCI ML History (`is_production_ready = false`):** Excluding incomplete `2011-12`, the UCI Online Retail dataset yields only `12` complete months (`9` causal supervised rows), which is insufficient for production ML seasonality calibration; cross-MSME forecasts rely on causal 3-month rolling-mean ratio scaling and fall back to Weighted Moving Average when a business has `< 6` months.
   - **Local vs. Container DB:** `DATABASE_URL` selects PostgreSQL 16 in production/Docker; omitting it uses local SQLite (`msme_pulse_local.db`) for zero-friction local testing.

## License

Add the license selected by the project team before public distribution.
