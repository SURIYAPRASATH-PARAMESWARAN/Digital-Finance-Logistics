# Digital Finance Platform for Logistics (Invoice Instant Pay)

A mini **invoice decisioning + pricing engine** that predicts late-payment risk, decides whether to offer **Instant Pay**, and generates a **risk-based fee quote**.  
Outputs a platform-style table (`instant_pay_quotes.csv`) with decisions + explainable reason codes.

---

## Why this matters
Logistics businesses run on invoices. Carriers want faster cash, shippers pay later, and risk varies by invoice.  
This project simulates the core of a modern finance layer used in:
- invoice factoring / instant payout
- freight payments platforms
- supplier financing tools

---

## What this project does
This pipeline builds:

- **Risk Score**: predicts `P(late_payment)`
- **Decisioning**: approves instant pay if risk is below a threshold
- **Dynamic Pricing**: quotes a fee that increases with risk (capped)
- **Profit Simulation (toy)**: compares thresholds using fee income vs late-payment penalties
- **Explainability**: generates simple **reason codes** for each quote

---

## Dataset
IBM Late Payment Histories (Factoring-style invoice/payment data)  
Key fields used:
- `InvoiceAmount`, `Disputed`, `countryCode`
- `DaysLate` → converted into binary target `late_payment`

---

## Outputs
After running the pipeline, you get:

### 1) Quotes table (platform export)
Saved to:
- `outputs/tables/instant_pay_quotes.csv`

Columns include:
- `customerID`, `invoiceNumber`, `InvoiceDate`, `DueDate`
- `InvoiceAmount`, `Disputed`
- `prob_late` (model risk score)
- `quoted_fee` (dynamic pricing)
- `approve_instant_pay`
- `reason_codes` (explainability)

### 2) Console reporting
- Model ROC-AUC
- Approval rate across thresholds
- Profit simulation across thresholds
- Top 10 highest-fee approved quotes

---

## Method (simple + production-minded)
### Target
- `late_payment = 1 if DaysLate > 0 else 0`

### Features (leakage-safe)
Only features known at invoice time:
- `countryCode`
- `InvoiceAmount`
- `Disputed` (converted Yes/No → 1/0)

> Leakage avoided: no post-payment columns like `DaysToSettle`.

### Model
- Logistic Regression baseline (fast + interpretable)

### Decision Policy (MVP)
- Approve Instant Pay if `prob_late < threshold` (default threshold = `0.4`)

### Dynamic Pricing (MVP)
Risk-based fee:
- `fee = base_fee + risk_markup * prob_late`
- capped at `fee_cap`

Defaults:
- `base_fee = 1%`
- `risk_markup = 4%`
- `fee_cap = 6%`

### Reason Codes (MVP explainability)
Generated via simple rules:
- `DISPUTED_INVOICE`
- `HIGH_AMOUNT` (top 20% invoice amounts)
- `HIGH_RISK_SCORE` (top 20% risk)
- `ABOVE_AVG_FEE` (top 20% quoted fees)
- else: `LOW_RISK`

---

## Project structure
```text
digital-finance-logistics/
  data/
    raw/
  src/
    data/
      load_data.py
    features/
      build_features.py
    decision/
      instant_pay.py
      pricing.py
    models/
      train_baseline.py
  outputs/
    tables/
  run_pipeline.py
  README.md