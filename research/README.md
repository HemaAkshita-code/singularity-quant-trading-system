# Research Component

## Overview

The research component develops and evaluates quantitative trading strategies using historical NSE stock market data.

The initial strategy is a Simple Moving Average (SMA) crossover strategy. Its signals are evaluated using the backtesting and portfolio simulation components.

## Directory Structure

```text
research/
├── strategies/
│   └── moving_average_crossover_strategy.py
├── evaluation/
│   ├── mac_evaluation.py
│   └── performance_metrics.py
├── reports/
└── README.md
```

## Moving Average Crossover Strategy (SMA 20/50)

### Overview

The initial strategy uses two Simple Moving Averages:

- Fast SMA: 20 trading sessions.
- Slow SMA: 50 trading sessions.

### Trading Rules

| Condition | Signal | Action |
|---|---|---|
| SMA 20 crosses above SMA 50 | BUY | Enter a long position |
| SMA 20 crosses below SMA 50 | SELL | Exit the long position |
| No crossover | No signal | Maintain current position |

The strategy follows a long-only approach and does not use short selling.

### Signal Generation

1. Calculate the 20-session and 50-session moving averages using closing prices.
2. Compare the current and previous moving-average values.
3. Generate a BUY signal when SMA 20 crosses above SMA 50.
4. Generate a SELL signal when SMA 20 crosses below SMA 50.
5. Maintain the existing position when no crossover occurs.

Signals are confirmed using closing-price information and passed to the backtester for next-session execution.

## Performance Evaluation

The research evaluation module currently supports:

- Total return.
- Annualized return (CAGR).
- Maximum drawdown.
- Annualized Sharpe ratio.
- Buy-and-hold benchmark comparison.

These metrics evaluate profitability and risk using the daily portfolio-value history.

## Running the Evaluation

From the project root:

```bash
python -m research.evaluation.mac_evaluation
```

## Benchmark Comparison

The SMA strategy is compared against a buy-and-hold benchmark using the same historical dataset and initial capital.

The benchmark purchases shares during the first trading session and holds them until the end of the evaluation period.

This comparison helps determine whether the strategy provides an advantage over a passive investment approach.

## Current Research Limitations

- The initial strategy uses fixed SMA periods of 20 and 50 sessions.
- The strategy is long-only.
- Execution is based on next-session opening prices.
- The current evaluation uses historical data and simplified transaction-cost assumptions.
- Out-of-sample evaluation has not yet been completed.

## Research Roadmap

- [x] SMA 20 and SMA 50 calculation.
- [x] Crossover-based BUY and SELL signal generation.
- [x] Long-only position tracking.
- [x] Portfolio backtesting with next-session execution.
- [x] Transaction-cost modelling.
- [x] Cash, shares and portfolio-value tracking.
- [x] Total return calculation.
- [x] Annualized return calculation.
- [x] Maximum drawdown calculation.
- [x] Annualized Sharpe ratio calculation.
- [x] Buy-and-hold benchmark comparison.
- [ ] Out-of-sample strategy evaluation.
- [ ] SMA parameter tuning and robustness analysis.
- [ ] Multi-stock strategy evaluation.
- [ ] Additional strategy research.