# Model A — Revenue Forecasting (UCI Online Retail Pipeline & Integration Report)

> **Status:** Trained on real UCI Online Retail data, evaluated chronologically + walk-forward, saved via `joblib`, integrated into FastAPI & React UI, and verified end-to-end.  
> **Production Readiness Notice (`is_production_ready: false`):** Only `12` complete monthly observations (`9` causal supervised points) exist after excluding incomplete December 2011 (`8` active trading days). This prototype model is **not production-ready** and must never be used for official credit scoring or lending decisions.

## 1. Dataset & Data Quality (`ml/revenue_forecasting/`)

- **Source:** UCI Online Retail (ID `352`), stored at `ml/revenue_forecasting/datasets/Online Retail.xlsx`.
- **Raw Shape:** `541,909` rows × `8` columns (`2010-12-01` to `2011-12-09`).
- **Cleaning Summary ([`data_quality_report.json`](../../ml/revenue_forecasting/datasets/data_quality_report.json)):**
  - Exact duplicates removed: `5,268`
  - Cancellations (`InvoiceNo` starting with `C`) excluded: `9,251`
  - Non-positive `Quantity <= 0` after dedup: `10,587` | Non-positive `UnitPrice <= 0` after dedup: `2,512`
  - Missing `CustomerID`: `135,080` (`24.93%`), retained for store-level `Quantity × UnitPrice` revenue.
  - Clean line items retained: `524,878` (`96.86%`), gross clean revenue **GBP `10,642,110.80`**.
- **Partial Month Exclusion:** `2011-12` (`8` active days, GBP `637,790.33`) excluded, leaving `12` complete months (`2010-12` through `2011-11`) in [`monthly_revenue.csv`](../../ml/revenue_forecasting/datasets/monthly_revenue.csv).

## 2. Strictly Causal Features & Evaluation (`train.py` / `evaluate.py`)

- **7 Orthogonal Causal Features (computed from `<= t - 1` + calendar month `t`):**
  `lag_1_ratio`, `lag_2_ratio`, `rolling_cv_3`, `mom_growth_1m`, `growth_2m`, `month_sin`, `month_cos`, predicting `target_ratio = revenue_t / rolling_mean_3(t)` so the saved model scales cleanly across MSME revenue magnitudes.
- **Chronological Splits:** Train `2011-03`–`2011-07` (`5`), Validation `2011-08`–`2011-09` (`2`), Held-Out Test `2011-10`–`2011-11` (`2`), plus `4`-step Expanding Walk-Forward (`2011-08`–`2011-11`).

| Model | Val RMSE (2M) | Test MAE (2M) | Test RMSE (2M) | Test MAPE | 4-Step Walk-Forward RMSE |
|---|---:|---:|---:|---:|---:|
| **Weighted Moving Average (0.5/0.3/0.2)** *(Baseline)* | £219,511.47 | £355,907.29 | £370,743.06 | 26.23% | £304,660.22 |
| **Linear Regression (Scaled Causal Features)** | £420,012.77 | £902,795.23 | £911,028.88 | 70.47% | £876,539.03 |
| **Random Forest Regressor** | £235,394.06 | £319,800.71 | £334,915.39 | 23.51% | £242,480.11 |
| **XGBoost Regressor** *(Selected)* | £256,794.85 | £311,156.97 | £325,693.71 | 22.88% | **£216,919.57** |

## 3. FastAPI & React Integration

- `backend/app/ml/inference/uci_predictor.py` & `backend/app/ml/services/ml_forecast_service.py` load `ml/revenue_forecasting/artifacts/revenue_forecast_model.joblib`, apply the identical `preprocess_business_monthly_dataframe` and `build_feature_row_from_history` pipeline to each business's PostgreSQL/SQLite history, enforce sufficiency thresholds (`< 3` `INSUFFICIENT_HISTORY`, `3–5` `BASELINE_FALLBACK_ONLY`, `>= 6` `SUFFICIENT_FOR_ML`), and surface recorded actuals, causal backtest predictions, future forecasts, expected cash-flow trend, UCI model comparison table, and explicit limitations in `RevenueForecastPage.tsx`.
