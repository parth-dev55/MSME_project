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
- Revenue forecast using a clearly identified weighted moving average baseline.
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
│   └── templates/{transactions_template,invoices_template,inventory_template}.csv
└── docs/
    ├── architecture/system-architecture.md
    ├── api/api-contracts.md
    ├── database/entity-relationship.md
    └── implementation/phased-roadmap.md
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

## Demo scenario

Use a fictional manufacturing MSME:

- Apex Precision Components: ₹24,80,000 6M inflows, ₹16,20,000 outflows, ₹8,60,000 net cash movement, ₹4,25,000 pending receivables, ₹12,40,000 working-capital proxy.
- Kaveri Industrial Works (Demo): ~₹10,00,000 monthly revenue, ~₹7,00,000 monthly expenses, ₹8,00,000 outstanding receivables demonstrating liquidity pressure.

## License

Add the license selected by the project team before public distribution.
