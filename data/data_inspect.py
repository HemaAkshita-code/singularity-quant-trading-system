
from pathlib import Path
import pandas as pd

DATA_DIR = Path("data/raw")

required_columns = [
    "Date", "Open", "High", "Low",
    "Close", "Volume"
]

files = list(DATA_DIR.glob("*.csv"))

print(f"Total CSV files found: {len(files)}")

for file in files:

    df = pd.read_csv(file)

    # Standardize column names for inspection
    df.columns = df.columns.str.strip()

    print("\n" + "=" * 60)
    print(f"STOCK: {file.stem}")
    print("=" * 60)

    print("Rows:", len(df))
    print("Columns:", list(df.columns))

    # Check required columns
    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    print("Missing required columns:", missing_columns)

    if missing_columns:
        continue

    # Convert date
    df["Date"] = pd.to_datetime(
        df["Date"], errors="coerce"
    )

    # Convert numerical columns
    numeric_cols = [
        "Open", "High", "Low", "Close", "Volume"
    ]

    for col in numeric_cols:
        df[col] = pd.to_numeric(
            df[col].astype(str).str.replace(",", ""),
            errors="coerce"
        )

    print("Date range:",
          df["Date"].min(),
          "to",
          df["Date"].max())

    print("Missing values:")
    print(df[required_columns].isnull().sum())

    print("Duplicate dates:",
          df["Date"].duplicated().sum())

    # OHLC consistency
    invalid_ohlc = (
        (df["High"] < df[["Open", "Close", "Low"]].max(axis=1))
        | (df["Low"] > df[["Open", "Close", "High"]].min(axis=1))
        | (df["High"] < df["Low"])
    )

    print("Invalid OHLC rows:", invalid_ohlc.sum())

    print("Zero/negative prices:",
          (df[["Open", "High", "Low", "Close"]] <= 0)
          .any(axis=1).sum())

    print("Negative volume:",
          (df["Volume"] < 0).sum())
