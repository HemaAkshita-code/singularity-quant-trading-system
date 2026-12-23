## Moving Average Crossover Strategy (SMA 20/50)

### Overview
Implemented a basic trend-following strategy using two Simple Moving Averages (SMA):

- **Fast SMA:** 20 trading sessions
- **Slow SMA:** 50 trading sessions

The strategy generates trading signals when the fast moving average crosses the slow moving average.

### Trading Rules

| Condition | Signal | Action |
|---|---|---|
| SMA 20 crosses above SMA 50 | BUY | Enter a long position |
| SMA 20 crosses below SMA 50 | SELL | Exit the long position |
| No crossover | No signal | Maintain current position |

The strategy is long-only. It does not use short selling.

### Implementation

**Strategy module:**  
`research/strategies/moving_average_crossover_strategy.py`

**Signal engine:**  
`backtester/engine/engine.py`

**Evaluation script:**  
`research/evaluation/mac_evaluation.py`

**Portfolio backtester:**  
`backtester/engine/portfolio_backtester.py`

### Signal Generation

1. Calculate the 20-session and 50-session SMAs using historical closing prices.
2. Compare the current and previous sessions' moving averages.
3. Generate a BUY signal when SMA 20 crosses above SMA 50.
4. Generate a SELL signal when SMA 20 crosses below SMA 50.
5. Maintain the existing position when no crossover occurs.

### Backtesting Methodology

The portfolio backtester simulates:

- Initial capital of ₹1,00,000.
- Execution of signals at the next trading session's opening price.
- Long-only positions with whole-share quantities.
- Transaction costs of 0.1% per trade.
- Cash balance and shares held.
- Daily portfolio valuation using closing prices.
- Mark-to-market valuation of any open position at the end of the dataset.

Signals are generated using the current session's data and executed on the following session to avoid look-ahead bias.

### Running the Evaluation

From the project root, run:

```bash
python -m research.evaluation.mac_evaluation
```

### Current Backtesting Implementation

The initial backtesting implementation uses a Simple Moving Average (SMA)
crossover strategy with a 20-day fast moving average and a 50-day slow
moving average.

**Strategy rules:**
- BUY when SMA 20 crosses above SMA 50.
- SELL when SMA 20 crosses below SMA 50.
- The strategy follows a long-only approach.

**Execution assumptions:**
- Signals are generated using closing-price data.
- Trades are executed at the next trading session's opening price.
- A transaction cost of 0.1% is applied to executed trades.
- Only whole shares are purchased.
- Open positions are marked to market using the latest closing price.

**Initial evaluation:**
- Initial capital: ₹100,000
- Final portfolio value: ₹94,889.42
- Total return: -5.11%
- Annualized return (CAGR): -1.04%

These results represent the current baseline implementation using
historical Reliance Industries stock data. Additional performance
metrics and benchmark comparisons are still under development.

### Backtesting and Performance Evaluation

- [x] SMA 20 and SMA 50 calculation.
- [x] Crossover-based BUY and SELL signal generation.
- [x] Long-only position tracking.
- [x] Signal generation using historical stock data.
- [x] Portfolio backtesting with next-session execution.
- [x] Transaction cost modelling.
- [x] Cash, shares, and portfolio value tracking.
- [x] Total return calculation.
- [x] Annualized return (CAGR) calculation.
- [ ] Maximum drawdown calculation.
- [ ] Annualized Sharpe ratio calculation.
- [ ] Buy-and-hold benchmark comparison.
- [ ] Out-of-sample strategy evaluation.