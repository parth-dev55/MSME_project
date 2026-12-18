# MSME Pulse — System Architecture (FastAPI + React + PostgreSQL)

## 1. Architectural Style

MSME Pulse runs a **Python FastAPI modular monolith** backed by **PostgreSQL** (via SQLAlchemy 2.x and Alembic) and a **React + TypeScript + Tailwind CSS** SPA frontend.

Why this architecture:
- FastAPI serves as the single primary backend for authentication, CSV ingestion, deterministic financial calculations (`Decimal`), readiness scoring, early warnings, baseline forecasting, what-if simulations, and optional Gemini explanation wording.
- Keeps data processing (`Pandas`, `NumPy`, `Decimal`) and REST API contracts under one unified Python runtime without inter-service latency or Spring Boot boilerplate.
- Avoids unnecessary distributed infrastructure (no Kafka, NiFi, or Kubernetes for the MVP).

## 2. High-Level Component Topology

```mermaid
flowchart TD
    User[MSME Owner / Demo User] -->|HTTPS / HTTP| FE[React + TypeScript + Vite + Tailwind]
    FE -->|REST JSON + Bearer JWT| BE[Python FastAPI Backend - app/main.py]

    subgraph Backend [FastAPI Backend - app/]
        AUTH[api/v1/auth + core/security]
        BIZ[api/v1/business + seed]
        ING[api/v1/imports + csv_validator]
        FIN[api/v1/analytics + transactions + invoices + inventory]
        ASSESS[api/v1/assessment + alerts]
        SIM[api/v1/forecast + simulation + dashboard]
        ADV[api/v1/recommendations + reports]
    end

    BE --> AUTH
    BE --> BIZ
    BE --> ING
    BE --> FIN
    BE --> ASSESS
    BE --> SIM
    BE --> ADV

    AUTH --> DB[(PostgreSQL via SQLAlchemy 2.x + Alembic)]
    BIZ --> DB
    ING --> DB
    FIN --> DB
    ASSESS --> DB
    SIM --> DB
    ADV -->|Verified metrics context only| GEMINI[Gemini API - Optional]
```

## 3. Module Responsibilities

| Layer | Directory | Responsibility |
|---|---|---|
| Core | `app/core/` | Pydantic Settings (`config.py`), SQLAlchemy engine/session (`database.py`), JWT + bcrypt (`security.py`), auth & tenant guards (`dependencies.py`) |
| Models | `app/models/` | SQLAlchemy 2.0 ORM tables (`users`, `businesses`, `business_members`, `imports`, `transactions`, `invoices`, `inventory_snapshots`, `assessments`, `risk_alerts`, `scenarios`) |
| Schemas | `app/schemas/` | Pydantic v2 validation & camelCase API response DTOs |
| API Routes | `app/api/v1/` | Thin FastAPI routers under `/api/v1` |
| Services | `app/services/` | Authoritative deterministic `Decimal` calculations, rule scoring, alerts, forecasting, simulations, optional Gemini phrasing, and report generation |
| Repositories | `app/repositories/` | Encapsulated SQLAlchemy 2.x queries |
| Migrations | `alembic/versions/` | Versioned database schema migrations |
