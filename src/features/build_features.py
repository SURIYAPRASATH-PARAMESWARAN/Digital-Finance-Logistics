import pandas as pd

def build_features(df):
    # 1️⃣ Target
    df["late_payment"] = (df["DaysLate"] > 0).astype(int)

    # 2️⃣ Convert dates
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    df["DueDate"] = pd.to_datetime(df["DueDate"])

    # 3️⃣ NEW FEATURE (legal, no leakage)
    df["payment_window_days"] = (df["DueDate"] - df["InvoiceDate"]).dt.days

    # Convert Disputed to numeric 0/1
    df["Disputed"] = df["Disputed"].map({"Yes": 1, "No": 0})

    # 4️⃣ Feature set
    feature_cols = [
        "countryCode",
        "InvoiceAmount",
        "Disputed"
    ]

    X = df[feature_cols]
    y = df["late_payment"]

    print("✅ Features built")
    print("X shape:", X.shape)
    print("y mean (late rate):", y.mean())

    return X, y