
from pathlib import Path
import pandas as pd

DATA_DIR = Path("data/raw")
REPORT_DIR = Path("data/reports")
REPORT_DIR.mkdir(parents=True, exist_ok=True)

files = sorted(DATA_DIR.glob("*.csv"))

print("TOTAL STOCK FILES:", len(files))

stock_data = {}

for file in files:
    df = pd.read_csv(file)

    df.columns = df.columns.str.strip()

    # Normalize column names for comparison
    df.columns = (
        df.columns.str.lower()
        .str.replace(".", "", regex=False)
        .str.replace(" ", "_", regex=False)
    )

    # Parse dates consistently
    dates = pd.to_datetime(
        df["date"], errors="coerce", utc=True
    )

    dates = (
        dates.dt.tz_convert("Asia/Kolkata")
        .dt.tz_localize(None)
        .dt.normalize()
    )

    stock_data[file.stem] = {
        "rows": len(df),
        "dates": set(dates.dropna()),
        "columns": list(df.columns),
        "start": dates.min(),
        "end": dates.max()
    }

# Summary report
summary = []

for symbol, data in stock_data.items():
    summary.append({
        "Stock": symbol,
        "Rows": data["rows"],
        "Start_Date": data["start"],
        "End_Date": data["end"],
        "Date_Count": len(data["dates"]),
        "Columns": ", ".join(data["columns"])
    })

summary_df = pd.DataFrame(summary)

summary_df.to_csv(
    REPORT_DIR / "stock_audit_summary.csv",
    index=False
)

print("\nROW COUNT DISTRIBUTION")
print(summary_df["Rows"].value_counts().sort_index())

print("\nSTOCKS WITH NON-STANDARD ROW COUNTS")

common_count = summary_df["Rows"].mode()[0]

print(
    summary_df[
        summary_df["Rows"] != common_count
    ][["Stock", "Rows", "Start_Date", "End_Date"]]
)

# Compare dates between stocks with different row counts
reference = next(
    data["dates"]
    for data in stock_data.values()
    if data["rows"] == common_count
)

print("\nDATE DIFFERENCES AGAINST REFERENCE STOCK")

for symbol, data in stock_data.items():

    if data["rows"] == common_count:
        continue

    missing = reference - data["dates"]
    extra = data["dates"] - reference

    print(f"\n{symbol}")
    print("Missing dates:", sorted(missing)[:15])
    print("Extra dates:", sorted(extra)[:15])

print("\nReport saved to:")
print(REPORT_DIR / "stock_audit_summary.csv")
