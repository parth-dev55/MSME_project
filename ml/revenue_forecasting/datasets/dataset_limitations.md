# UCI Online Retail Dataset — Data Quality & Limitations Report

## 1. Source Overview
- **Dataset:** UCI Online Retail (ID 352)
- **Source URL:** https://archive.ics.uci.edu/dataset/352/online+retail
- **Raw Shape:** 541,909 rows x 8 columns
- **Raw Timestamp Span:** `2010-12-01T08:26:00` to `2011-12-09T12:50:00`

## 2. Cleaning & Data Quality Summary
- **Exact Duplicate Line Items Removed:** 5,268
- **Cancellation Invoices (`InvoiceNo` starting with `C`) Excluded:** 9,251
- **Non-Positive Quantity Rows (`<= 0`) After Deduplication:** 10,587
- **Non-Positive UnitPrice Rows (`<= 0`) After Deduplication:** 2,512
- **Missing `CustomerID` Rows:** 135,080 (24.93%) — retained as valid store sales because revenue equals `Quantity * UnitPrice`.
- **Clean Line Items Retained:** 524,878 (96.86% of raw rows)
- **Gross Clean Revenue (GBP):** 10,642,110.80

## 3. Monthly Aggregation & Excluded Partial Months
- **Complete Monthly Observations Retained:** 12 (`2010-12` to `2011-11`)
- **Excluded Partial Month:** `2011-12` — Incomplete trailing month extract (ends day 9 with only 8 active trading days, below 15-day threshold). (observed partial revenue: GBP 637,790.33)

## 4. Critical Modeling & Production Limitations
1. **Very Short Monthly Time Series (12 Complete Months):** After constructing 3-month strictly causal lags (`lag_1`, `lag_2`, `lag_3`), only 9 supervised monthly observations (`2011-03` through `2011-11`) remain. Twelve months is **insufficient for production-grade ML time-series generalization** or reliable seasonal parameter learning across years.
2. **Single-Business UK Retail/Wholesale Concentration:** The dataset captures one UK-based online non-store gift/wholesale business during 2010-2011 and exhibits a steep November Q4 holiday ramp (`2011-11` = GBP 1,503,866.78 vs `2011-02` = GBP 522,545.56).
3. **Scale Transfer Assumption:** Because individual MSMEs in MSME Pulse operate at very different revenue magnitudes and currencies, features and targets are expressed relative to the causal 3-month rolling revenue mean (`y_t / rolling_mean_3`). This enables magnitude-agnostic inference without leakage, but does **not** calibrate business-specific seasonality without multi-year local history.
4. **Advisory Scope Only:** Forecasts from this pipeline are indicative planning estimates and must never be treated as guaranteed revenue or official bank underwriting inputs.
