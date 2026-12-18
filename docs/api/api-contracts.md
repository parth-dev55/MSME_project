# MSME Pulse — FastAPI REST API Contracts

Base Path: `/api/v1`  
Interactive Swagger UI: `http://localhost:8000/docs`  
OpenAPI Schema: `http://localhost:8000/openapi.json`  
Health Check: `GET /health`

## 1. Standard Error Envelope

```json
{
  "timestamp": "2026-12-18T10:00:00Z",
  "status": 400,
  "code": "CSV_VALIDATION_FAILED",
  "message": "Missing required CSV columns.",
  "path": "/api/v1/businesses/{business_id}/imports/transactions",
  "details": [
    { "row": 1, "field": "headers", "reason": "Missing columns: category, counterparty" }
  ]
}
```

## 2. Endpoints (`/api/v1`)

### Auth
- `POST /auth/register` — Register user and return JWT
- `POST /auth/login` — Authenticate email/password and return JWT
- `POST /auth/demo` — Issue JWT for seeded demo owner (`rahul@apexpulse.demo`)
- `GET /auth/me` — Return current authenticated user

### Business
- `POST /businesses` — Create business (`OWNER` role assigned)
- `GET /businesses` — Paginated list of user's businesses
- `GET /businesses/{business_id}` — Get business profile
- `PATCH /businesses/{business_id}` — Update business profile (`OWNER` only)
- `POST /businesses/{business_id}/demo-data/load` — Load/reset synthetic demo dataset

### Ingestion & Ledgers
- `POST /businesses/{business_id}/imports/transactions` — Upload & validate transactions CSV
- `POST /businesses/{business_id}/imports/invoices` — Upload & validate invoices CSV
- `POST /businesses/{business_id}/imports/inventory` — Upload & validate inventory CSV
- `GET /businesses/{business_id}/imports` — Paginated import history
- `GET /imports/{import_id}/errors` — Row-level validation errors
- `GET /businesses/{business_id}/transactions` — Paginated transactions ledger (`direction=IN|OUT`)
- `GET /businesses/{business_id}/invoices` — Paginated invoices list
- `GET /businesses/{business_id}/inventory` — Latest inventory valuation snapshot

### Dashboard & Financial Analytics
- `GET /businesses/{business_id}/dashboard?from=YYYY-MM-DD&to=YYYY-MM-DD` — Consolidated overview
- `GET /businesses/{business_id}/analytics/revenue?from=...&to=...` — Revenue, expenses & category mix
- `GET /businesses/{business_id}/analytics/cash-flow?from=...&to=...` — Inflows, outflows, cumulative movement & counterparties
- `GET /businesses/{business_id}/analytics/working-capital?asOf=YYYY-MM-DD` — Receivables aging, inventory value, working-capital proxy, DSO, DSCR

### Credit Readiness & Alerts
- `POST /businesses/{business_id}/assessments` — Compute & persist assessment
- `GET /businesses/{business_id}/assessments/latest` — Latest assessment & data completeness
- `GET /businesses/{business_id}/assessments` — Paginated assessment history
- `GET /businesses/{business_id}/alerts` — Early-warning alerts (`INFO`, `WARNING`, `CRITICAL`)

### Forecast, ML Evaluation, Simulator, Recommendations & Reports
- `GET /businesses/{business_id}/forecast/revenue?horizonMonths=3` — UCI Online Retail pre-trained ML forecast (`XGBoost Regressor`, `uci-retail-xgboost-v1`) + Weighted Moving Average baseline fallback (`3–5` months) / `INSUFFICIENT_HISTORY` (`< 3` months), 4-model benchmark comparison, business causal backtest MAE/RMSE/MAPE, expected cash-flow trend, and explicit dataset limitations
- `POST /businesses/{business_id}/ml/forecast/train?horizonMonths=3` — Re-run UCI chronological training & expanding walk-forward evaluation (`ml/revenue_forecasting/train.py`), persist `revenue_forecast_model.joblib`, and return refreshed business forecast
- `GET /businesses/{business_id}/ml/evaluation` — Business causal backtest evaluation metrics, UCI 4-model benchmark table (`WeightedMovingAverage`, `LinearRegression`, `RandomForest`, `XGBoost`), dataset split metadata, and limitations
- `POST /businesses/{business_id}/scenarios` — Run non-destructive what-if simulation
- `GET /businesses/{business_id}/scenarios/{scenario_id}` — Retrieve saved simulation
- `GET /businesses/{business_id}/recommendations` — Verified-metric recommendations (optional Gemini phrasing)
- `GET /businesses/{business_id}/reports/financial-health` — Full financial health report JSON
- `GET /businesses/{business_id}/reports/financial-health/download` — Downloadable report attachment
