# MSME Pulse — Phased Implementation Roadmap

1. **Phase 0 (Current): Repository & Architecture Scaffold**
   - Folder structure for `frontend/`, `backend/`, `ml-service/`, `infrastructure/`, `datasets/`, `docs/`, `scripts/`.
   - Package configs (`package.json`, `pom.xml`, `requirements.txt`), Docker Compose, `.env.example`, and documentation.
2. **Phase 1: Core Vertical Slice (Database + Auth + Business + Demo Mode)**
   - Flyway migrations for the 14 entities.
   - JWT authentication + demo-mode entry + business authorization guard.
   - Synthetic manufacturing MSME seed dataset (12 months) and end-to-end dashboard vertical slice.
3. **Phase 2: CSV Data Ingestion & Validation**
   - CSV parsers (`transactions`, `invoices`, `inventory`), row-level validation errors, SHA-256 duplicate detection, and Data Upload UI.
4. **Phase 3: Deterministic Financial Analytics Engine**
   - `BigDecimal` monthly cash flow, revenue, overdue receivables, working-capital proxy, DSO, and DSCR with unit tests.
5. **Phase 4: Credit-Readiness Scoring & Early-Warning Rules**
   - Versioned 6-factor scoring with `NOT_AVAILABLE` handling, data completeness indicator, and risk alert engine.
6. **Phase 5: Revenue Forecasting & What-If Simulator**
   - Weighted moving average baseline + FastAPI `ml-service` integration + non-destructive scenario comparison UI.
7. **Phase 6: AI Improvement Advisor & Financial Health Reports**
   - Verified-metric recommendation engine with optional server-side Gemini phrasing and deterministic fallback + report export.
8. **Phase 7: Verification, Security Hardening & Demo Polish**
   - Integration tests, responsive empty/loading/error states, Redis cache invalidation verification, and evaluator demo rehearsal.
