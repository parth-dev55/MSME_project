# MSME Pulse

**AI-Powered MSME Financial Intelligence & Credit Readiness Platform**  
**Problem statement:** FT-06 — AI-Powered MSME Credit & Business Health Assessment

MSME Pulse turns fragmented business records—transactions, sales, invoices and inventory—into an understandable financial-health view. It calculates deterministic financial indicators, highlights potential risks, forecasts revenue when enough history exists, supports non-destructive what-if scenarios and provides actionable improvement suggestions.

> **Important:** This is a hackathon prototype. Its readiness assessment is indicative only. It is not an official credit score, probability of default, loan approval or lending decision.

## Core capabilities

- MSME business profile, JWT authentication, and clearly labelled demo mode.
- CSV import for transactions, invoices and inventory with downloadable templates.
- File and row validation, normalization and duplicate detection.
- Financial dashboard: revenue, expenses, cash movement, receivables and working-capital indicators.
- Explainable, rule-based credit-readiness assessment with separate data-completeness indicator.
- Early-warning rules for declining revenue, cash pressure and overdue receivables.
- Revenue forecast using a clearly identified baseline method (plus optional FastAPI ML service).
- What-if simulator for revenue, expenses and collection assumptions.
- Recommendations based on verified metrics; optional server-side Gemini wording with deterministic fallback.
- Financial-health report and export.

## Technology stack

| Layer | Technology |
|---|---|
| Frontend | React 18, TypeScript, Vite, Tailwind CSS, Recharts, Axios, React Router, TanStack Query |
| Backend | Java 21, Spring Boot 3.4, Spring Security, JWT (jjwt), Spring Data JPA, Hibernate, Bean Validation, Flyway, SpringDoc OpenAPI, Maven Wrapper |
| Database | PostgreSQL 16 |
| Cache | Redis 7 (optional read cache) |
| ML / Analytics service | Python 3, FastAPI, Uvicorn, Pandas, NumPy, Scikit-learn, Pydantic |
| AI explanations | Gemini API (optional, server-side wording only) |
| Local environment & DevOps | Docker, Docker Compose, Git, Environment variables |

The MVP is structured as a **Spring Boot modular monolith** (`com.msmepulse`) alongside a stateless Python FastAPI `ml-service`. Kafka, NiFi and Kubernetes are future-scope technologies, not MVP prerequisites.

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
│   ├── postcss.config.js
│   ├── Dockerfile
│   ├── .env.example
│   └── src/
│       ├── assets/{images,icons,fonts}/
│       ├── components/{common,layout,charts,dashboard,ui}/
│       ├── pages/{auth,dashboard,financial-analytics,cash-flow,credit-readiness,risk-monitoring,revenue-forecast,what-if-simulator,ai-advisor,data-upload,reports,business-profile}/
│       ├── features/{authentication,business,transactions,analytics,assessment,alerts,forecasting,simulation,recommendations}/
│       ├── services/{api,endpoints}/
│       └── {hooks,context,store,routes,types,utils,constants,schemas,styles}/
├── backend/                      # Spring Boot 3 modular monolith
│   ├── pom.xml
│   ├── mvnw / mvnw.cmd
│   ├── Dockerfile
│   └── src/
│       ├── main/java/com/msmepulse/
│       │   ├── MsmePulseApplication.java
│       │   ├── config/{SecurityConfig,RedisConfig,CorsConfig,OpenApiConfig}.java
│       │   ├── common/{exception,response,enums,constants,util,audit}/
│       │   ├── security/{jwt,filter,authentication,authorization}/
│       │   ├── auth/ business/ ingestion/ transaction/ invoice/ inventory/
│       │   ├── analytics/ assessment/ risk/ forecasting/ simulation/
│       │   └── recommendation/ report/ dashboard/
│       ├── main/resources/
│       │   ├── application.yml
│       │   ├── application-dev.yml
│       │   ├── application-prod.yml
│       │   ├── application-test.yml
│       │   └── db/migration/
│       └── test/java/com/msmepulse/{unit,integration}/
├── ml-service/                   # Stateless FastAPI forecasting/prediction service
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── .env.example
│   ├── app/{main.py,api/routes/,core/,schemas/,services/,models/baseline/,preprocessing/,utils/}
│   └── tests/
├── infrastructure/
│   ├── docker/nginx.conf
│   ├── postgres/init.sql
│   └── redis/redis.conf
├── datasets/
│   ├── sample/
│   ├── synthetic/
│   └── templates/{transactions_template,invoices_template,inventory_template}.csv
├── docs/
│   ├── architecture/system-architecture.md
│   ├── api/api-contracts.md
│   ├── database/entity-relationship.md
│   └── implementation/phased-roadmap.md
└── scripts/
```

See [`docs.md`](./docs.md) and the files under [`docs/`](./docs/) for full architecture, entity-relationship design, API contracts, security guidance, test plan, demo script and implementation roadmap.

## Local setup

### Prerequisites

- Java 21+ JDK (project compiles targeting Java 21 via `--release 21`)
- Maven Wrapper (`./mvnw` / `.\mvnw.cmd`, included in `backend/`) or Maven 3.9+
- Node.js 20 LTS+ and npm
- PostgreSQL 16+ (or Docker Desktop)
- Redis 7+ (optional; disabled by default in `dev` profile)
- Python 3.11+ with `venv` for `ml-service`
- Docker Desktop (recommended for full-stack container orchestration)

### Environment configuration

Create local environment files from `.env.example` (root, `frontend/.env.example`, and `ml-service/.env.example`). Never commit `.env` or secrets.

Key root variables:

```env
POSTGRES_DB=msme_pulse
POSTGRES_USER=postgres
POSTGRES_PASSWORD=change_me_db_password
SPRING_DATASOURCE_URL=jdbc:postgresql://localhost:5432/msme_pulse
SPRING_DATASOURCE_USERNAME=postgres
SPRING_DATASOURCE_PASSWORD=change_me_db_password
JWT_SECRET=change_me_replace_with_a_secure_64_char_random_hex_secret_key_here
REDIS_HOST=localhost
REDIS_PORT=6379
ML_SERVICE_URL=http://localhost:8001
GEMINI_API_KEY=
VITE_API_BASE_URL=http://localhost:8080/api/v1
```

### Installation & Running

#### Option 1: Docker Compose (full stack)

```bash
cp .env.example .env
docker compose up --build
```

#### Option 2: Run services individually

**Backend (Windows PowerShell):**

```powershell
cd backend
.\mvnw.cmd test
.\mvnw.cmd spring-boot:run
```

**Backend (macOS / Linux):**

```bash
cd backend
./mvnw test
./mvnw spring-boot:run
```

**Frontend:**

```bash
cd frontend
npm install
npm run build
npm run dev
```

**Python ML Service (Windows PowerShell):**

```powershell
cd ml-service
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest
uvicorn app.main:app --reload --port 8001
```

**Python ML Service (macOS / Linux):**

```bash
cd ml-service
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest
uvicorn app.main:app --reload --port 8001
```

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
- Preserve existing working code; avoid unnecessary rewrites.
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
