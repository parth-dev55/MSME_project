# MSME Pulse

**AI-Powered MSME Financial Intelligence & Credit Readiness Platform**  
**Problem statement:** FT-06 — AI-Powered MSME Credit & Business Health Assessment

MSME Pulse turns fragmented business records—transactions, sales, invoices and inventory—into an understandable financial-health view. It calculates financial indicators, highlights potential risks, forecasts revenue when enough history exists, supports what-if scenarios and provides actionable improvement suggestions.

> **Important:** This is a hackathon prototype. Its readiness assessment is indicative only. It is not an official credit score, probability of default, loan approval or lending decision.

## Core capabilities

- MSME business profile and demo mode.
- CSV import for transactions, invoices and inventory.
- File and row validation, normalization and duplicate detection.
- Financial dashboard: revenue, expenses, cash movement, receivables and working-capital indicators.
- Explainable, rule-based credit-readiness assessment with data-completeness indicator.
- Early-warning rules for declining revenue, cash pressure and overdue receivables.
- Revenue forecast using a clearly identified baseline method.
- What-if simulator for revenue, expenses and collection assumptions.
- Recommendations based on verified metrics; optional LLM wording.
- Financial-health report/export.

## Recommended technology stack

| Layer | Technology |
|---|---|
| Frontend | React, TypeScript, Tailwind CSS, Recharts |
| Backend | Java 21, Spring Boot 3.x, Spring Security, Spring Data JPA |
| Database | PostgreSQL |
| Cache | Redis (optional) |
| Analytics service | Python, FastAPI, Pandas, NumPy (optional) |
| ML | Scikit-learn (only where justified by data) |
| AI explanations | Gemini API (optional, server-side only) |
| Local environment | Docker Compose |

Build the MVP as a **Spring Boot modular monolith**. A separate Python analytics service is optional. Kafka, NiFi and Kubernetes are future-scope technologies, not prerequisites.

## Repository structure

```text
msme-pulse/
├── README.md
├── docs.md
├── .env.example
├── docker-compose.yml
├── frontend/
├── backend/
└── ml-service/       # optional
```

See [`docs.md`](./docs.md) for the full requirements, architecture, workflow, data model, API contract, implementation plan, security guidance, test plan, demo script and AI-agent instructions.

## Local setup

### Prerequisites

- Java 21
- Maven 3.9+ (or the project's Maven wrapper)
- Node.js LTS and npm
- PostgreSQL 15+
- Docker Desktop (recommended)
- Python 3.11+ only if the optional ML service is used

### Environment configuration

Create local environment files from `.env.example`. Never commit secrets.

Typical backend variables (confirm actual names against the implementation):

```env
SPRING_DATASOURCE_URL=jdbc:postgresql://localhost:5432/msme_pulse
SPRING_DATASOURCE_USERNAME=postgres
SPRING_DATASOURCE_PASSWORD=change_me
REDIS_HOST=localhost
REDIS_PORT=6379
ML_SERVICE_URL=http://localhost:8001
GEMINI_API_KEY=
```

### Run backend

```bash
cd backend
./mvnw spring-boot:run
```

Windows PowerShell:

```powershell
cd backend
.\mvnw.cmd spring-boot:run
```

If no Maven wrapper exists, use `mvn spring-boot:run`.

### Run frontend

```bash
cd frontend
npm install
npm run dev
```

### Run optional ML service

```bash
cd ml-service
python -m venv .venv
# Activate the environment, then:
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

These are target commands for the proposed structure. If the existing repository uses different folders or scripts, inspect and follow its current setup rather than blindly creating duplicate scaffolding.

## User workflow

```mermaid
flowchart TD
    A([Start]) --> B[Open MSME Pulse]
    B --> C{Sign in or Demo?}
    C -->|Sign in| D[Authenticate]
    C -->|Demo| E[Load Sample Business]
    D --> F[Select Business]
    E --> F
    F --> G[Upload CSV or Use Sample Data]
    G --> H[Validate and Normalize]
    H --> I[(PostgreSQL)]
    I --> J[Calculate Financial Metrics]
    J --> K[Readiness Assessment]
    J --> L[Forecast and Early Warnings]
    K --> M[Dashboard and Explanations]
    L --> M
    M --> N{Run What-if Scenario?}
    N -->|Yes| O[Change Assumptions]
    O --> P[Recalculate Scenario]
    P --> M
    N -->|No| Q[Recommendations and Report]
    Q --> R([End])
```

## MVP priorities

**Must have:** synthetic demo data, CSV upload, dashboard, deterministic financial calculations, explainable readiness assessment, early-warning rules and what-if simulator.

**Should have:** revenue forecast, downloadable report, AI explanation with deterministic fallback, Redis cache only if needed.

**Future scope:** authorized Account Aggregator integration, approved GST/accounting integrations, advanced forecasting, Kafka event processing and Kubernetes deployment where justified.

## Rules for developers and coding agents

- Read `docs.md` completely before implementing features.
- Inspect the existing repository before changing it; preserve working code.
- Use `BigDecimal` for money in Java; never use `double`/`float` for currency.
- PostgreSQL is the source of truth; Redis is an optional cache.
- Keep controllers thin; use DTOs, services, repositories and validation.
- Keep authoritative calculations in backend code, not the browser or LLM.
- Mark synthetic, estimated, forecast and simulated values clearly.
- Missing data is not automatically a negative score.
- Enforce business-level authorization on every business-scoped endpoint.
- Never fake live banking/GST integration or fabricate model accuracy.
- Keep secrets out of source control.
- Add unit tests for every financial formula and scoring rule.
- Provide loading, empty, validation-error and API-error states in the UI.

## Demo scenario

Use a fictional manufacturing MSME:

- Monthly revenue: ₹10,00,000
- Monthly expenses: ₹7,00,000
- Outstanding receivables: ₹8,00,000
- Available cash: ₹1,00,000

Show how delayed collections can create liquidity pressure. In the simulator, change the collection assumption and compare baseline with scenario results. These values are synthetic and illustrative.

## References

- RBI: https://www.rbi.org.in/
- Sahamati: https://sahamati.org.in/
- Udyam: https://udyamregistration.gov.in/
- GST Portal: https://www.gst.gov.in/
- Spring Boot: https://spring.io/projects/spring-boot
- PostgreSQL: https://www.postgresql.org/docs/
- Redis: https://redis.io/docs/
- FastAPI: https://fastapi.tiangolo.com/
- Pandas: https://pandas.pydata.org/docs/
- Scikit-learn: https://scikit-learn.org/stable/

## License

Add the license selected by the project team before public distribution.
