# run_pipeline.py

from pathlib import Path

from src.data.load_data import load_raw_data
from src.features.build_features import build_features
from src.models.train_baseline import train_baseline

print("🚀 pipeline starting...")

# 1) Load data
df = load_raw_data()

# 2) Build features/target
X, y = build_features(df)

# 3) Train + generate quotes
quotes = train_baseline(X, y, meta=df)

# 4) Save outputs
out_dir = Path("outputs/tables")
out_dir.mkdir(parents=True, exist_ok=True)

out_path = out_dir / "instant_pay_quotes.csv"
quotes.to_csv(out_path, index=False)

print(f"\n✅ Saved: {out_path}")

# 5) Print a clean, readable top-10 table (terminal-safe)
import pandas as pd

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 50)

print("\n🔝 Top 10 highest quoted fees (approved only):")

cols = [
    "customerID", "invoiceNumber",
    "InvoiceAmount", "prob_late",
    "quoted_fee_%", "reason_codes",
    "approve_instant_pay", "actual_late"
]

top10 = (
    quotes[quotes["approve_instant_pay"] == 1]
    .sort_values("quoted_fee", ascending=False)
    .head(10)
    .copy()
)

# Make terminal output compact
top10["InvoiceAmount"] = top10["InvoiceAmount"].round(2)
top10["prob_late"] = top10["prob_late"].round(3)
top10["quoted_fee_%"] = (top10["quoted_fee"] * 100).round(2)

# Shorten text columns so they don't wrap
top10["customerID"] = top10["customerID"].astype(str)
top10["invoiceNumber"] = top10["invoiceNumber"].astype(str)
top10["reason_codes"] = top10["reason_codes"].astype(str).str.slice(0, 20)

# Pick only the compact columns
top10 = top10[cols]

print(top10.to_string(index=False))