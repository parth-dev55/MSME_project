# Model A — Revenue Forecasting (Implementation & Evaluation Report)

> **Status:** Implemented, unit & integration tested, integrated into React Dashboard & Forecast UI, and documented prior to starting Model B.  
> **Important Disclaimer:** All training and validation metrics below are measured on **synthetic prototype data** (12 monthly observations per demo MSME). Synthetic validation results do not prove real-world predictive accuracy and must not be used for lending decisions.

## 1. Module Architecture (`backend/app/ml/`)

- `data/revenue_loader.py`: Aggregates persisted `Transaction` inflows (`IN`) and outflows (`OUT`) chronologically per `business_id`.
- `preprocessing/time_series.py`: Chronological sorting, numeric sanitization, and data-sufficiency thresholds (`MIN_BASELINE_MONTHS = 3`, `MIN_ML_MONTHS = 6`).
- `features/revenue_features.py`: Strictly causal feature builder (zero future leakage) generating 7 features per month $t$ from observations $\le t - 1$:
  - `lag_1`, `lag_2`, `lag_3`
  - `rolling_mean_3`, `rolling_std_3` (volatility)
  - `mom_growth_1` (`(lag_1 - lag_2) / max(lag_2, 1.0)`)
  - `trend_index`
- `models/revenue_regressor.py`: `Pipeline([StandardScaler(), Ridge(alpha=1.0)])` alongside `WeightedMovingAverage(0.5/0.3/0.2)` baseline comparator.
- `training/revenue_trainer.py`: Strict chronological holdout split (`Apr–Sep 2026` train = 6 samples, `Oct–Dec 2026` holdout test = 3 samples), evaluates MAE & RMSE on the unseen test window, refits on full supervised data for forward projection, and persists the model bundle via `joblib` (`app/ml/artifacts/revenue_forecast_{business_id}.joblib`).
- `evaluation/regression_metrics.py`: Computes held-out MAE, RMSE, and safe non-zero MAPE.
- `inference/revenue_predictor.py`: Loads serialized `.joblib` model (or retrains when history changes), generates recursive horizon projections (`Jan–Mar 2027`+), and computes **Expected Cash-Flow Trend** (`predicted_revenue - trailing_3m_avg_expenses`).
- `services/ml_forecast_service.py`: Orchestrates sufficiency checks (`INSUFFICIENT_HISTORY` < 3 months, `BASELINE_FALLBACK_ONLY` 3–5 months, `SUFFICIENT_FOR_ML` ≥ 6 months).

## 2. Observed Holdout Evaluation Results (Synthetic Demo Datasets)

Measured live via `GET /api/v1/businesses/{business_id}/forecast/revenue` (`trainSamples = 6`, `testSamples = 3`, training `Apr 2026 – Sep 2026`, validation `Oct 2026 – Dec 2026`):

| Business (Synthetic) | Model Version | Ridge MAE | Ridge RMSE | Baseline MAE | Baseline RMSE | Beats Baseline? |
|---|---|---:|---:|---:|---:|---|
| **Apex Precision Components** | `rev-ridge-v1.20261218134807` | ₹81,657.89 | ₹86,350.00 | ₹50,333.33 | ₹52,273.32 | No (`false`) |
| **Kaveri Industrial Works (Demo)** | `rev-ridge-v1.20261218134808` | ₹1,885.82 | ₹1,935.25 | ₹20,400.00 | ₹20,400.00 | Yes (`true`) |

### Observed Next-3-Month Forecasts (`Jan 2027 – Mar 2027`)

- **Apex Precision Components:**
  - `Jan 2027`: ML Predicted `₹4,68,494.00` (Baseline `₹4,65,500.00`, Expected Net Cash `₹1,81,827.33`)
  - `Feb 2027`: ML Predicted `₹4,99,734.89` (Baseline `₹4,69,250.00`, Expected Net Cash `₹2,13,068.22`)
  - `Mar 2027`: ML Predicted `₹5,58,205.36` (Baseline `₹4,73,275.00`, Expected Net Cash `₹2,71,538.69`)
- **Kaveri Industrial Works (Demo):**
  - `Jan 2027`: ML Predicted `₹10,34,476.18` (Baseline `₹10,15,600.00`, Expected Net Cash `₹3,10,976.18`)
  - `Feb 2027`: ML Predicted `₹10,63,908.92` (Baseline `₹10,17,400.00`, Expected Net Cash `₹3,40,408.92`)
  - `Mar 2027`: ML Predicted `₹8,53,974.28` (Baseline `₹10,18,180.00`, Expected Net Cash `₹130,474.28`)

### Interpretation & Known Limitations

1. On **Apex Precision Components**, the mid-year July inflow dip (`₹4,10,000 -> ₹3,50,000`) within a short 6-sample training window caused the Ridge trend coefficient to underperform the simpler 3-month Weighted Moving Average on `Oct–Dec` holdout (`₹86,350` vs `₹52,273` RMSE). The UI surfaces this comparison transparently (`Baseline Stronger`) rather than suppressing baseline results.
2. On **Kaveri Industrial Works**, where growth is steady, Ridge substantially outperformed the static-weight baseline on the holdout window (`₹1,935` vs `₹20,400` RMSE), though recursive multi-step extrapolation at horizon step 3 exhibits variance due to small sample size ($N = 12$).
3. Production deployment requires at least 24+ months of real observed business history to model seasonality and run rolling out-of-time cross-validation.
