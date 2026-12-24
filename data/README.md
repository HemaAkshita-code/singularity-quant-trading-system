# Data Component

## Overview

The data component is responsible for collecting, organising, cleaning and validating historical NSE stock market data for the Singularity quantitative trading system.

The dataset is used by the research and backtesting components to generate trading signals and evaluate strategy performance.

## Current Dataset

- Market: National Stock Exchange of India (NSE)
- Coverage: Approximately 50 individual stocks
- Historical period: Approximately 5 years, depending on stock availability
- Data frequency: Daily
- Storage format: CSV

The collected data includes:

- Date
- Open
- High
- Low
- Close
- Adjusted Close (where provided by the source)
- Volume

## Directory Structure

```text
data/
├── raw/
│   ├── stocks/
│   └── indices/
├── processed/
├── reports/
├── data_inspect.py
├── cross_stock_audit.py
├── plot_stock.py
└── README.md
```

## Data Validation

The current validation process checks:

- Missing required columns and values.
- Duplicate dates.
- Invalid OHLC relationships.
- Zero or negative prices.
- Negative trading volume.
- Data consistency across stock files.

Additional validation work includes trading-calendar checks, corporate-action adjustments, unusually large daily price movements and cross-source comparisons.

## Data Source and Limitations

Historical stock data has been collected using Yahoo Finance data through the Python `yfinance` library.

Yahoo Finance is an unofficial data source. Its adjusted-price conventions, missing records and historical accuracy must be considered when using the data for research.

The treatment of dividends, stock splits, bonuses and other corporate actions must be documented consistently.

## Usage

Run data inspection scripts from the project root:

```bash
python -m data.data_inspect
```

Run the cross-stock audit:

```bash
python -m data.cross_stock_audit
```

## Pending Work

- [ ] Standardise all stocks into a common seven-column schema.
- [ ] Verify split and bonus adjustments.
- [ ] Add ticker rename mapping.
- [ ] Validate trading dates against the NSE holiday calendar.
- [ ] Flag unusual daily price movements.
- [ ] Compare selected records against a second data source.
- [ ] Export a combined `prices.csv` dataset.
- [ ] Implement incremental daily data updates.
- [ ] Document reproducible data rebuilding instructions.