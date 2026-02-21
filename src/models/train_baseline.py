# src/models/train_baseline.py

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
import pandas as pd

from src.decision.instant_pay import instant_pay_decision
from src.decision.pricing import price_fee


def train_baseline(X, y, meta, loss_penalty_rate=0.05):
    """
    Trains a baseline logistic regression model to predict late payment risk,
    applies instant-pay decisioning + dynamic pricing,
    simulates profit, and returns an invoice quote table with reason codes.
    """

    # 1) Train / test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42
    )

    # Keep metadata aligned with X_test rows
    meta_test = meta.loc[X_test.index].copy()

    # 2) Train model
    model = LogisticRegression(max_iter=1000)
    model.fit(X_train, y_train)

    # 3) Predict probabilities
    probs = model.predict_proba(X_test)[:, 1]
    auc = roc_auc_score(y_test, probs)

    print("✅ Baseline model trained")
    print("ROC-AUC:", round(auc, 4))

    # 4) Sanity check
    if "InvoiceAmount" not in X_test.columns:
        raise ValueError("X must include 'InvoiceAmount' for profit simulation.")

    invoice_amt = X_test["InvoiceAmount"].astype(float)

    # 5) Pricing parameters
    base_fee = 0.01
    risk_markup = 0.04
    fee_cap = 0.06

    print("\n💸 Profit simulation (dynamic pricing):")
    print(
        f"base_fee={base_fee:.2%}, risk_markup={risk_markup:.2%}, "
        f"fee_cap={fee_cap:.2%}, loss_penalty_rate={loss_penalty_rate:.2%}"
    )

    # 6) Threshold sweep
    for t in [0.3, 0.4, 0.5, 0.6]:
        approved = instant_pay_decision(probs, threshold=t)
        approved = pd.Series(approved, index=X_test.index)

        fees = price_fee(
            probs,
            base_fee=base_fee,
            risk_markup=risk_markup,
            fee_cap=fee_cap
        )
        fees = pd.Series(fees, index=X_test.index)

        fee_income = (approved * invoice_amt * fees).sum()
        losses = (approved * y_test * invoice_amt * loss_penalty_rate).sum()

        profit = fee_income - losses
        approval_rate = approved.mean()
        avg_fee = fees[approved == 1].mean() if approval_rate > 0 else 0.0

        print(
            f"Threshold {t:.1f} -> Approval {approval_rate:.3f} | "
            f"Avg fee {avg_fee:.3%} | Profit £{profit:,.2f}"
        )

    # 7) FINAL OUTPUT TABLE (platform-style quotes)
    chosen_threshold = 0.4
    approved_final = instant_pay_decision(probs, threshold=chosen_threshold)
    fees_final = price_fee(probs, base_fee, risk_markup, fee_cap)

    quotes = pd.DataFrame({
        "customerID": meta_test["customerID"].values,
        "invoiceNumber": meta_test["invoiceNumber"].values,
        "InvoiceDate": meta_test["InvoiceDate"].astype(str).values,
        "DueDate": meta_test["DueDate"].astype(str).values,
        "Disputed": meta_test["Disputed"].values,
        "InvoiceAmount": invoice_amt.values,
        "prob_late": probs,
        "quoted_fee": fees_final,
        "approve_instant_pay": approved_final,
        "actual_late": y_test.values
    })

    # 8) Reason codes (simple rules, MVP explainability)
    amt_threshold = quotes["InvoiceAmount"].quantile(0.80)
    risk_threshold = quotes["prob_late"].quantile(0.80)
    fee_threshold = quotes["quoted_fee"].quantile(0.80)

    def make_reasons(row):
        reasons = []
        if str(row["Disputed"]).strip().lower() in ["yes", "1", "true"]:
            reasons.append("DISPUTED_INVOICE")
        if row["InvoiceAmount"] >= amt_threshold:
            reasons.append("HIGH_AMOUNT")
        if row["prob_late"] >= risk_threshold:
            reasons.append("HIGH_RISK_SCORE")
        if row["quoted_fee"] >= fee_threshold:
            reasons.append("ABOVE_AVG_FEE")
        return "|".join(reasons) if reasons else "LOW_RISK"

    quotes["reason_codes"] = quotes.apply(make_reasons, axis=1)

    return quotes