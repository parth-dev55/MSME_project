# MSME Pulse — API Contracts

Base Path: `/api/v1`  
Content-Type: `application/json` (except `multipart/form-data` for CSV uploads and file download streams)  
OpenAPI Docs (dev): `/swagger-ui.html` and `/v3/api-docs`

## 1. Standard Error Envelope

All `4xx` / `5xx` errors return a consistent JSON structure without stack traces or internal secrets:

```json
{
  "timestamp": "2026-12-18T10:00:00Z",
  "status": 400,
  "code": "CSV_VALIDATION_FAILED",
  "message": "The uploaded file contains invalid rows.",
  "path": "/api/v1/businesses/{businessId}/imports/transactions",
  "details": [
    { "row": 4, "field": "amount", "reason": "Must be a positive decimal." }
  ]
}
```

## 2. Backend REST Endpoints (`/api/v1`)

### Authentication & User
| Method | Path | Description | Auth |
|---|---|---|---|
| `POST` | `/auth/register` | Register user account | Public |
| `POST` | `/auth/login` | Authenticate and issue JWT | Public |
| `GET` | `/auth/me` | Current authenticated user profile | Bearer JWT |

### Business Profile & Demo Mode
| Method | Path | Description | Auth |
|---|---|---|---|
| `POST` | `/businesses` | Create MSME profile (assigns creator `OWNER`) | Bearer JWT |
| `GET` | `/businesses` | Paginated list of user's businesses | Bearer JWT |
| `GET` | `/businesses/{businessId}` | Fetch single business profile | Business Member |
| `PATCH` | `/businesses/{businessId}` | Update business profile fields | Business `OWNER` |
| `POST` | `/businesses/{businessId}/demo-data/load` | Load or reset synthetic demo dataset | Business Member |

### Data Ingestion (CSV)
| Method | Path | Description | Auth |
|---|---|---|---|
| `POST` | `/businesses/{businessId}/imports/transactions` | Upload & validate transactions CSV | Business Member |
| `POST` | `/businesses/{businessId}/imports/invoices` | Upload & validate invoices CSV | Business Member |
| `POST` | `/businesses/{businessId}/imports/inventory` | Upload & validate inventory CSV | Business Member |
| `GET` | `/businesses/{businessId}/imports` | Paginated import history | Business Member |
| `GET` | `/imports/{importId}` | Import job summary | Business Member |
| `GET` | `/imports/{importId}/errors` | Row-level validation errors | Business Member |

### Dashboard & Financial Analytics
| Method | Path | Description | Auth |
|---|---|---|---|
| `GET` | `/businesses/{businessId}/dashboard?from=YYYY-MM-DD&to=YYYY-MM-DD` | Aggregated dashboard view | Business Member |
| `GET` | `/businesses/{businessId}/analytics/cash-flow` | Monthly cash inflows, outflows & net movement | Business Member |
| `GET` | `/businesses/{businessId}/analytics/revenue` | Revenue trend series | Business Member |
| `GET` | `/businesses/{businessId}/analytics/working-capital` | Receivables, inventory, payables proxy, DSO, DSCR | Business Member |

### Credit Readiness & Risk Monitoring
| Method | Path | Description | Auth |
|---|---|---|---|
| `POST` | `/businesses/{businessId}/assessments` | Compute & store indicative readiness assessment | Business Member |
| `GET` | `/businesses/{businessId}/assessments/latest` | Latest indicative assessment & completeness | Business Member |
| `GET` | `/businesses/{businessId}/assessments` | Paginated assessment history | Business Member |
| `GET` | `/businesses/{businessId}/alerts` | Paginated early-warning alerts (`INFO`, `WARNING`, `CRITICAL`) | Business Member |

### Forecasting & What-If Simulator
| Method | Path | Description | Auth |
|---|---|---|---|
| `GET` | `/businesses/{businessId}/forecast/revenue` | Baseline or ML revenue forecast with limitations | Business Member |
| `POST` | `/businesses/{businessId}/scenarios` | Simulate revenue/cost/collection assumptions | Business Member |
| `GET` | `/businesses/{businessId}/scenarios/{scenarioId}` | Retrieve saved simulation comparison | Business Member |

### Recommendations & Reports
| Method | Path | Description | Auth |
|---|---|---|---|
| `GET` | `/businesses/{businessId}/recommendations` | Verified-metric improvement recommendations | Business Member |
| `GET` | `/businesses/{businessId}/reports/financial-health` | Structured financial-health report JSON | Business Member |
| `GET` | `/businesses/{businessId}/reports/financial-health/download` | Downloadable report summary (PDF/CSV/JSON) | Business Member |

## 3. Internal Spring Boot ↔ Python `ml-service` Contract

Base URL: `${ML_SERVICE_URL}` (default `http://localhost:8001`)

| Method | Path | Description |
|---|---|---|
| `GET` | `/health` | Service liveness & readiness status |
| `POST` | `/api/v1/forecast/revenue` | Accepts historical monthly revenue series (`month`, `amount`); returns forecast horizon, baseline method label, and limitations |
| `POST` | `/api/v1/predict/risk-signals` | Optional anomaly / trend projection signals with strict data-sufficiency guardrails |
