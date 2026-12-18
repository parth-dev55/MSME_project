# MSME Pulse — System Architecture

## 1. Architectural Style

MSME Pulse follows a **Spring Boot modular monolith** architecture supported by an optional stateless **Python FastAPI ML/Analytics service**, a **React + TypeScript** SPA frontend, **PostgreSQL** as the durable source of truth, and **Redis** as an optional short-TTL read cache.

Why this architecture:
- Avoids distributed-systems overhead (no Kafka, NiFi, or Kubernetes for the MVP).
- Preserves strict domain boundaries via package-by-feature modules inside `com.msmepulse`.
- Keeps authoritative financial calculations (`BigDecimal`), rule-based credit-readiness scoring, and early-warning evaluations in deterministic, unit-tested backend Java code—never in the browser or an LLM.

## 2. High-Level Component Topology

```mermaid
flowchart TD
    User[MSME Owner / Demo User] -->|HTTPS| FE[React + TypeScript + Vite + Tailwind]
    FE -->|REST JSON + JWT| BE[Spring Boot 3 Modular Monolith]

    subgraph Backend [Spring Boot Backend - com.msmepulse]
        AUTH[auth + security]
        BUS[business]
        ING[ingestion]
        FIN[transaction + invoice + inventory + analytics]
        ASSESS[assessment + risk]
        SIM[simulation + dashboard]
        ADV[recommendation + report]
        FC[forecasting]
    end

    BE --> AUTH
    BE --> BUS
    BE --> ING
    BE --> FIN
    BE --> ASSESS
    BE --> SIM
    BE --> ADV
    BE --> FC

    ING --> DB[(PostgreSQL)]
    BUS --> DB
    FIN --> DB
    ASSESS --> DB
    SIM --> DB
    ADV --> DB

    BE <-->|Optional Read Cache| REDIS[(Redis)]
    FC -->|Internal REST JSON| ML[Python FastAPI ml-service]
    ADV -->|Verified Metrics Context Only| GEMINI[Gemini API - Optional]
```

## 3. Module Responsibilities

| Module | Package | Responsibility |
|---|---|---|
| `config` | `com.msmepulse.config` | Spring Security, JWT, CORS, Redis, and SpringDoc OpenAPI configuration |
| `common` | `com.msmepulse.common` | Shared exception hierarchy, API response envelopes, enums, constants, utilities, audit metadata |
| `security` | `com.msmepulse.security` | JWT token provider/parser, auth filters, user principal, business-level authorization guards |
| `auth` | `com.msmepulse.auth` | User registration, login, password hashing (BCrypt), current-user endpoints |
| `business` | `com.msmepulse.business` | MSME profile CRUD, business memberships (`OWNER`, `ANALYST`), synthetic demo loading |
| `ingestion` | `com.msmepulse.ingestion` | CSV upload endpoints, file/row validation, normalization, deduplication, import history |
| `transaction` | `com.msmepulse.transaction` | Cash-in/cash-out ledger persistence, filtering, categorization |
| `invoice` | `com.msmepulse.invoice` | Receivable invoice tracking, payment status, overdue calculation inputs |
| `inventory` | `com.msmepulse.inventory` | Periodic inventory SKU snapshots and stock valuation |
| `analytics` | `com.msmepulse.analytics` | Deterministic financial calculations (`BigDecimal`), cash movement, working capital proxy, DSO, DSCR |
| `assessment` | `com.msmepulse.assessment` | Versioned rule-based indicative credit-readiness scoring, factor explanations, data completeness |
| `risk` | `com.msmepulse.risk` | Early-warning rules (`INFO`, `WARNING`, `CRITICAL`) with thresholds and suggested actions |
| `forecasting` | `com.msmepulse.forecasting` | Baseline weighted moving average forecast + optional FastAPI `ml-service` client with fallback |
| `simulation` | `com.msmepulse.simulation` | Non-destructive what-if assumptions engine comparing baseline vs. scenario metrics |
| `recommendation` | `com.msmepulse.recommendation` | Deterministic metric-linked recommendations + optional Gemini natural-language phrasing |
| `report` | `com.msmepulse.report` | Consolidated financial-health report generation and downloadable export |
| `dashboard` | `com.msmepulse.dashboard` | Aggregated dashboard response composition with Redis caching |

## 4. Security & Data Integrity Principles

1. **Business-Level Authorization:** Every `/businesses/{businessId}/**` endpoint enforces `BusinessMembership` verification so users cannot access or mutate another MSME's records.
2. **Deterministic Authority:** Financial formulas and readiness scores are computed exclusively in Java using `BigDecimal` (`RoundingMode.HALF_UP`).
3. **LLM Guardrails:** Gemini API receives only verified aggregate metrics and rule outputs (never raw files or PII) and falls back cleanly to deterministic templates if unavailable or unconfigured.
4. **Clear Labeling:** Synthetic demo records, estimates, forecasts, and simulated scenarios are explicitly flagged so they are never mistaken for audited statements or official credit scores.
5. **Redis Fallback:** Redis caches computed dashboard/forecast responses with short TTLs and business-versioned keys; PostgreSQL remains the single source of truth.
