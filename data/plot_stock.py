
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

DATA_DIR = Path("data/raw")
SYMBOL = "RELIANCE"

file_path = DATA_DIR / f"NSE_{SYMBOL}_5Y.csv"

if not file_path.exists():
    raise FileNotFoundError(f"Stock file not found: {file_path}")

# --------------------------------------------------
# LOAD AND CLEAN DATA
# --------------------------------------------------

df = pd.read_csv(file_path)

# Handle whitespace and BOM characters in headers
df.columns = (
    df.columns
    .str.replace("\ufeff", "", regex=False)
    .str.strip()
)

# Standardize column names
df.columns = df.columns.str.lower()

df["date"] = pd.to_datetime(df["date"], errors="coerce")

df = df.sort_values("date").reset_index(drop=True)

# Calculate moving averages
df["SMA_20"] = df["close"].rolling(window=20).mean()
df["SMA_50"] = df["close"].rolling(window=50).mean()

# --------------------------------------------------
# PLOT
# --------------------------------------------------

fig, axes = plt.subplots(
    2, 1,
    figsize=(15, 9),
    sharex=True,
    gridspec_kw={"height_ratios": [3, 1]}
)

# Closing price and moving averages
axes[0].plot(
    df["date"], df["close"],
    label="Closing Price",
    linewidth=1
)

axes[0].plot(
    df["date"], df["SMA_20"],
    label="20-Day SMA",
    linewidth=1.2
)

axes[0].plot(
    df["date"], df["SMA_50"],
    label="50-Day SMA",
    linewidth=1.2
)

axes[0].set_title(f"{SYMBOL} - Daily Price History")
axes[0].set_ylabel("Price (INR)")
axes[0].legend()
axes[0].grid(True, alpha=0.3)

# Trading volume
axes[1].bar(
    df["date"], df["volume"],
    width=1,
    label="Trading Volume"
)

axes[1].set_ylabel("Volume")
axes[1].set_xlabel("Date")
axes[1].legend()
axes[1].grid(True, alpha=0.3)

plt.tight_layout()
plt.show()
