import pandas as pd
from pathlib import Path

def load_raw_data():
    data_path = Path("data/raw")

    files = list(data_path.glob("*.csv"))
    if not files:
        raise FileNotFoundError("❌ No CSV found in data/raw")

    df = pd.read_csv(files[0])
    print("✅ Data loaded")
    print("Shape:", df.shape)

    return df