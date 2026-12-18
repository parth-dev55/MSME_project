# MSME Pulse — Complete Project Documentation & AI Agent Implementation Guide

> **Project:** MSME Pulse  
> **Problem statement:** FT-06 — AI-Powered MSME Credit & Business Health Assessment  
> **Purpose:** Product specification and single source of truth for developers and AI coding agents.  
> **Status:** Architecture & repository scaffold verified; business modules follow incrementally per phased roadmap. Production integrations and regulated lending use are future scope.

## 1. Product overview

MSME Pulse is a financial-intelligence platform for Micro, Small and Medium Enterprises. It converts fragmented business records into a consolidated view of financial health, highlights potential risks, estimates working-capital needs, forecasts revenue when sufficient history exists, and provides an explainable **credit-readiness assessment** with practical improvement suggestions.

**Product promise:** From fragmented financial records to understandable business insights and actionable credit-readiness improvements.

### Primary users

1. **MSME owner/operator:** creates a profile, uploads data, views financial health, tests scenarios and reads recommendations.
2. **Demo administrator/analyst (optional MVP):** manages sample businesses and synthetic data.
3. **Future lender/authorized financial partner:** may receive properly authorized and consented information; not required for the hackathon.

The product is not a lender, loan marketplace, credit bureau or loan-approval engine. Its prototype score is an indicative financial-readiness measure, not an official credit score or probability of default.

## 2. Problem and root causes

MSMEs may keep banking transactions, sales, expenses, invoices, inventory and repayment records in separate places. Owners can struggle to understand cash flow, delayed receivables, working-capital pressure, debt-service capacity and future financial risks.

Root causes include fragmented formats, limited finance expertise, revenue being mistaken for liquidity, receivables/inventory tying up cash, lack of explainable assessments and restricted access to sensitive financial information.

## 3. Goals and non-goals

### MVP goals

- Create an MSME business profile and demo mode.
- Import synthetic data and CSV files for transactions, invoices and inventory.
- Validate, normalize and categorize records.
- Calculate core financial metrics.
- Display monthly trends and data completeness.
- Generate a transparent, rule-based readiness indicator.
- Detect explainable early-warning conditions.
- Forecast revenue with a simple baseline and clear limitations.
- Provide a what-if simulator.
- Generate metric-linked recommendations and a downloadable summary.
- Work without external banking or GST integrations.

### Non-goals

- Approving/rejecting loans or guaranteeing eligibility.
- Claiming a bureau-equivalent score or validated probability of default.
- Scraping bank, GST or government portals.
- Connecting to real bank accounts without authorized consent-based arrangements.
- Training a production risk model on fabricated labels.
- Moving money or originating loans.
- Requiring Kafka, NiFi, Kubernetes or microservices for the basic demo.

## 4. End-to-end user workflow

1. User opens the application and signs in or enters clearly labelled demo mode.
2. User creates a business profile or selects a preloaded synthetic MSME.
3. User chooses sample data or uploads transaction, invoice and inventory CSV files.
4. Backend validates file type, size, headers, dates, numeric values and required fields.
5. Valid records are normalized and stored in PostgreSQL.
6. Analytics calculates financial metrics.
7. Assessment evaluates data completeness, financial indicators and documented rules.
8. Forecasting estimates revenue from historical observations where enough history exists.
9. Early-warning rules identify concerning trends.
10. Dashboard presents results with explanations and data-quality indicators.
11. User changes assumptions in the what-if simulator.
12. Backend recalculates scenario metrics without changing historical records.
13. User reviews recommendations and downloads a report.

### Top-down workflow diagram

```mermaid
flowchart TD
    A([Start]) --> B[Open MSME Pulse]
    B --> C{Sign in or Demo Mode?}
    C -->|Sign in| D[Authenticate User]
    C -->|Demo| E[Load Sample MSME]
    D --> F[Create or Select Business]
    E --> F
    F --> G[Choose Data Input]
    G --> H{Input Type}
    H -->|CSV upload| I[Upload Transactions / Invoices / Inventory]
    H -->|Sample data| J[Load Synthetic Dataset]
    I --> K[Validate File and Records]
    J --> L[Normalize Data]
    K --> M{Data Valid?}
    M -->|No| N[Show Errors and Guidance]
    N --> G
    M -->|Yes| L
    L --> O[(PostgreSQL)]
    O --> P[Calculate Financial Metrics]
    P --> Q[Generate Readiness Assessment]
    P --> R[Forecast Revenue]
    P --> S[Detect Early Warnings]
    Q --> T[Combine Insights]
    R --> T
    S --> T
    T --> U[Display Dashboard and Explanations]
    U --> V{User Wants Scenario?}
    V -->|Yes| W[Change Revenue / Costs / Collections]
    W --> X[Recalculate Scenario]
    X --> U
    V -->|No| Y[View Recommendations / Export Report]
    Y --> Z([End])
```

## 5. Functional modules

### 5.1 Authentication and business profile

MVP supports JWT authentication and a clearly labelled demo mode. Business profile fields: name, industry, business type, currency and financial-year start. Every business-owned record must reference `business_id`. Never trust a client-supplied business ID without checking user access. Passwords must never be stored in plain text.

### 5.2 Data ingestion

Supported inputs: transaction CSV, invoice CSV and inventory CSV (templates in `datasets/templates/`). PDF extraction is optional stretch scope and extracted values must be reviewed before acceptance.

Example transaction CSV:

```csv
transaction_date,description,amount,direction,category,counterparty
2026-01-03,Customer payment,125000,IN,CUSTOMER_RECEIPT,ABC Traders
2026-01-05,Raw material purchase,45000,OUT,RAW_MATERIAL,XYZ Supply
2026-01-08,Electricity bill,8000,OUT,UTILITIES,Power Company
```

`direction` is `IN` or `OUT`. Store money as decimal values.

Example invoice CSV:

```csv
invoice_number,customer_name,invoice_date,due_date,amount,paid_amount,payment_date,status
INV-001,ABC Traders,2026-01-01,2026-01-30,50000,50000,2026-01-20,PAID
INV-002,North Stores,2026-01-10,2026-02-09,75000,0,,OVERDUE
```

Example inventory CSV:

```csv
sku,product_name,quantity,unit_cost,stock_date
SKU-001,Product A,120,250,2026-01-31
SKU-002,Product B,60,400,2026-01-31
```

Validation requirements: allow supported file types only; configurable file-size/row limits; validate dates and numeric values; return row number, field and reason for each error; detect duplicate files/records; never silently turn invalid data into zero; do not execute spreadsheet formulas/macros; avoid unnecessary retention of raw files.

### 5.3 Financial analytics engine

All authoritative calculations are deterministic backend logic using `BigDecimal`. Never ask an LLM to calculate financial metrics.

| Metric | Prototype calculation | Caveat |
|---|---|---|
| Cash inflow | Sum classified incoming transactions | Depends on categorization |
| Cash outflow | Sum classified outgoing transactions | Separate operating and financing items where possible |
| Net cash movement | Inflows − outflows | Not accounting profit |
| Receivables outstanding | Sum unpaid invoice balances | Exclude void/paid invoices |
| Overdue receivables | Unpaid balance with due date before as-of date | Define report date consistently |
| Inventory value | Sum quantity × unit cost | Depends on stock accuracy |
| Working-capital proxy | Current assets − current liabilities | Only when required components exist |
| Operating working-capital proxy | Receivables + inventory − payables | Not a full balance sheet |
| DSO | Average receivables ÷ credit sales × days | Requires credit sales and average receivables |
| DSCR | Cash flow available for debt service ÷ scheduled debt service | Requires reliable debt-service data |

Label estimates and unavailable metrics clearly. Do not call cash movement profit.

### 5.4 Credit-readiness assessment

Use a transparent rule-based indicator for the prototype. Illustrative weights:

| Factor | Weight |
|---|---:|
| Cash-flow stability | 25 |
| Revenue consistency | 20 |
| Receivables/payment health | 15 |
| Debt-servicing capacity | 15 |
| Working-capital efficiency | 15 |
| Inventory/payables management | 10 |
| **Total** | **100** |

These are prototype design weights only, not an industry standard or lender policy. Each factor must return its score, status and explanation. Show data completeness separately. Missing data must be `NOT_AVAILABLE`, not automatically poor. Store assessment version, period and timestamp. State that the assessment is indicative and not a loan decision.

### 5.5 Forecasting

Start with an explainable baseline, such as a weighted moving average. Require a minimum history threshold; return method, input period, forecast and limitations. Show historical and forecast values separately. Do not claim accuracy until tested against held-out historical observations.

Example: `Forecast = 0.5 × latest month + 0.3 × previous month + 0.2 × month before`.

### 5.6 Early-warning engine

Potential rules:
- Revenue decline beyond a configurable threshold.
- Outgoing cash exceeds incoming cash across multiple periods.
- Overdue receivables exceed a configured share of total receivables.
- High customer concentration, if counterparty data exists.
- High inventory relative to sales, if reliable records exist.
- Low DSCR, only if debt-service data is supplied.

Each alert includes severity (`INFO`, `WARNING`, `CRITICAL`), metric, observed value, threshold/comparison, period, explanation, suggested action and data limitations. Do not label a signal as fraud/default without validated evidence.

### 5.7 What-if simulator

Inputs can include revenue change %, expense change %, collection delay/improvement and optional inventory/payables changes. Validate assumptions, apply them to a copy of baseline values, recalculate affected metrics and return baseline-vs-scenario comparisons. Scenario values must never overwrite actual historical records.

### 5.8 AI improvement advisor

An LLM may turn verified metrics and rule outputs into plain-language explanations. Backend calculates all numbers and passes a compact structured context to the LLM. The LLM must not invent missing values, guarantee eligibility or make unsupported claims. Keep API keys server-side. If the provider is unavailable, use deterministic recommendation templates.

## 6. High-level system architecture

See [`docs/architecture/system-architecture.md`](./docs/architecture/system-architecture.md) for detailed module boundaries and component interaction.

| Technology | MVP? | Purpose |
|---|---|---|
| React + TypeScript + Vite + Tailwind | Yes | UI |
| Recharts, Axios, React Router, TanStack Query | Yes | Charts, HTTP client, routing, query cache |
| Spring Boot 3.4 + Java 21 + Spring Security (JWT) | Yes | API and deterministic domain logic |
| PostgreSQL 16 + Flyway | Yes | Durable source-of-truth database & migrations |
| Redis 7 | Optional | Short-TTL read cache |
| Python 3 + FastAPI + Pandas + NumPy + Scikit-learn | Optional | Stateless forecast/analytics service |
| Gemini API | Optional | Natural-language wording only |
| Docker + Docker Compose | Recommended | Local reproducibility |

## 7. Implemented repository structure

```text
msme-pulse/
├── README.md
├── docs.md
├── .gitignore
├── .env.example
├── docker-compose.yml
├── frontend/
│   ├── package.json
│   ├── vite.config.ts
│   ├── tsconfig.json
│   ├── tsconfig.node.json
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   ├── index.html
│   ├── Dockerfile
│   ├── .env.example
│   └── src/
│       ├── assets/{images,icons,fonts}/
│       ├── components/{common,layout,charts,dashboard,ui}/
│       ├── pages/{auth,dashboard,financial-analytics,cash-flow,credit-readiness,risk-monitoring,revenue-forecast,what-if-simulator,ai-advisor,data-upload,reports,business-profile}/
│       ├── features/{authentication,business,transactions,analytics,assessment,alerts,forecasting,simulation,recommendations}/
│       ├── services/{api/httpClient.ts,endpoints/}/
│       ├── hooks/
│       ├── context/
│       ├── store/
│       ├── routes/AppRouter.tsx
│       ├── types/api.ts
│       ├── utils/
│       ├── constants/
│       ├── schemas/
│       ├── styles/index.css
│       ├── App.tsx
│       └── main.tsx
├── backend/
│   ├── pom.xml
│   ├── mvnw / mvnw.cmd
│   ├── .mvn/wrapper/
│   ├── Dockerfile
│   └── src/
│       ├── main/java/com/msmepulse/
│       │   ├── MsmePulseApplication.java
│       │   ├── config/{SecurityConfig,RedisConfig,CorsConfig,OpenApiConfig}.java
│       │   ├── common/{exception,response,enums,constants,util,audit}/
│       │   ├── security/{jwt,filter,authentication,authorization}/
│       │   ├── auth/{controller,service,dto,entity,repository}/
│       │   ├── business/{controller,service,dto,entity,repository}/
│       │   ├── ingestion/{controller,service,parser,validator,normalizer,dto,entity,repository}/
│       │   ├── transaction/{controller,service,dto,entity,repository}/
│       │   ├── invoice/{controller,service,dto,entity,repository}/
│       │   ├── inventory/{controller,service,dto,entity,repository}/
│       │   ├── analytics/{controller,service,calculator,dto,repository}/
│       │   ├── assessment/{controller,service,calculator,dto,entity,repository}/
│       │   ├── risk/{controller,service,rules,detector,dto,entity,repository}/
│       │   ├── forecasting/{controller,service,client,dto}/
│       │   ├── simulation/{controller,service,calculator,dto}/
│       │   ├── recommendation/{controller,service,client,prompt,dto}/
│       │   ├── report/{controller,service,generator}/
│       │   └── dashboard/{controller,service,dto}/
│       ├── main/resources/
│       │   ├── application.yml
│       │   ├── application-dev.yml
│       │   ├── application-prod.yml
│       │   ├── application-test.yml
│       │   └── db/migration/V1__baseline_extensions.sql
│       └── test/java/com/msmepulse/
│           ├── unit/MsmePulseApplicationSmokeTest.java
│           └── integration/
├── ml-service/
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── .env.example
│   ├── app/
│   │   ├── main.py
│   │   ├── api/routes/{health,forecasting,prediction}.py
│   │   ├── core/{config,logging}.py
│   │   ├── schemas/{forecast,prediction}.py
│   │   ├── services/{forecasting_service,prediction_service}.py
│   │   ├── models/baseline/
│   │   ├── preprocessing/{cleaning,feature_engineering}.py
│   │   └── utils/
│   └── tests/test_health.py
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

Keep domain modules inside one Spring Boot application.

## 8. Data model

The PostgreSQL schema design comprises 14 proposed entities documented in full in [`docs/database/entity-relationship.md`](./docs/database/entity-relationship.md):

1. `User` (`users`)
2. `Business` (`businesses`)
3. `BusinessMembership` (`business_memberships`)
4. `ImportHistory` (`import_history`)
5. `Transaction` (`transactions`)
6. `Invoice` (`invoices`)
7. `Inventory` (`inventory_snapshots`)
8. `FinancialMetric` (`financial_metrics`)
9. `CreditAssessment` (`credit_assessments`)
10. `RiskAlert` (`risk_alerts`)
11. `Forecast` (`forecasts`)
12. `Simulation` (`simulations`)
13. `Recommendation` (`recommendations`)
14. `Report` (`reports`)

All IDs use `UUID`, all monetary values use `NUMERIC(19, 2)` (`BigDecimal`), and all migrations are managed via Flyway (`backend/src/main/resources/db/migration/`).

## 9. REST API design

See [`docs/api/api-contracts.md`](./docs/api/api-contracts.md) for the complete endpoint catalog under `/api/v1` and internal `ml-service` routes.

## 10. Frontend screens and UX

1. Landing/login and clearly labelled demo entry (`pages/auth/`).
2. Business onboarding & profile (`pages/business-profile/`).
3. Data import with downloadable templates and row-level errors (`pages/data-upload/`).
4. Dashboard with date filter, currency and data completeness (`pages/dashboard/`).
5. Financial health analytics & cash-flow trends (`pages/financial-analytics/`, `pages/cash-flow/`).
6. Credit readiness with factor breakdown and limitations (`pages/credit-readiness/`).
7. Early warnings with severity, trigger and action (`pages/risk-monitoring/`).
8. Forecast with historical/forecast distinction and method label (`pages/revenue-forecast/`).
9. What-if simulator with baseline-vs-scenario view (`pages/what-if-simulator/`).
10. AI Improvement Advisor plan (`pages/ai-advisor/`).
11. Downloadable report (`pages/reports/`).

Use plain language. Label actual, estimated, forecast and simulated values. Show period/currency. Do not use color alone to convey risk. Explain every score and expose missing data.

## 11. Redis caching strategy

Redis is optional (enabled via `REDIS_ENABLED=true`, configured in `RedisConfig.java` and `infrastructure/redis/redis.conf`). Candidate keys:

- `dashboard:{businessId}:{from}:{to}:v{dataVersion}`
- `forecast:{businessId}:{period}:{dataVersion}`

Use short configurable TTLs, invalidate after data changes, never use cache as authorization, and never cache raw statements or tokens.

## 12. Security, privacy and compliance

- Use synthetic data by default and explain the purpose of any upload.
- Obtain clear user permission before processing uploads.
- Provide deletion/reset controls for demo data.
- Keep secrets in environment variables (`JWT_SECRET`, `POSTGRES_PASSWORD`, `GEMINI_API_KEY`).
- Validate uploads and enforce business-level authorization on every business endpoint.
- Avoid logging bank account numbers, personal identifiers or raw financial documents.

India-specific note: Account Aggregator is a consent-based ecosystem with participant eligibility, technical and operational requirements. Before production, obtain qualified review of applicable RBI requirements, DPDP obligations, Account Aggregator participation and any regulated-entity partnership.

## 13. Synthetic data strategy

Create 5–10 fictional MSMEs with 12 months of records covering: Healthy stable, High sales / slow collections, Declining revenue, Expense pressure, Seasonal business, and Incomplete records. Label all generated records as synthetic.

## 14. Implementation roadmap

See [`docs/implementation/phased-roadmap.md`](./docs/implementation/phased-roadmap.md).

## 15. Testing strategy and acceptance criteria

- **Unit tests (`backend/src/test/java/com/msmepulse/unit/`):** financial formulas, scoring, missing-data handling, forecast, alert thresholds and scenario calculations.
- **Integration tests (`backend/src/test/java/com/msmepulse/integration/`):** CSV upload/persistence, business authorization, dashboard aggregation, assessment generation, scenarios and report generation.
- **ML service tests (`ml-service/tests/`):** FastAPI endpoints, schema validation, data sufficiency checks.

## 16. Evaluator demo script

Use a fictional manufacturing MSME:
- Monthly revenue: ₹10,00,000
- Monthly expenses: ₹7,00,000
- Outstanding receivables: ₹8,00,000
- Available cash: ₹1,00,000

Demo sequence: show 12 months of records → explain revenue/expenses/cash movement/receivables → show overdue receivables and cash-flow warning → explain readiness factors + completeness + limitations → simulate collection delay improvement → compare baseline vs scenario → show improvement plan and report export.

## 17. Judge Q&A & Coding Agent Rules

- **Controller → Service → Repository** layering; never expose JPA entities directly; constructor injection only.
- **`BigDecimal`** for all monetary calculations; never `double`/`float`.
- **No LLM numeric math:** LLM receives verified metrics only and falls back deterministically.
- **No premature complexity:** No Kafka, Kubernetes, or NiFi.
- **Preserve working code:** Do not overwrite verified components without approval.
