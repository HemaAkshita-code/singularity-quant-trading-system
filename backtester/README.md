# Backtester Component

## Overview

The backtester component simulates the execution of trading signals against historical market data and tracks portfolio performance over time.

It allows trading strategies to be evaluated using historical prices, available capital and transaction costs.

## Directory Structure

```text
backtester/
├── engine/
│   └── engine.py
├── portfolio/
│   └── portfolio_backtester.py
├── tests/
└── README.md
```

## Current Implementation

The portfolio backtester currently supports:

- Initial capital of ₹1,00,000.
- Long-only trading.
- Whole-share quantities.
- Next-trading-session execution.
- Execution using the next session's opening price.
- Transaction costs of 0.1% per trade.
- Cash and share balance tracking.
- Daily portfolio valuation using closing prices.
- Mark-to-market valuation of open positions.

Signals generated using closing-price information are executed on the following trading session to avoid look-ahead bias.

## Execution Logic

1. Receive trading signals from the strategy engine.
2. Carry the signal forward for next-session execution.
3. Execute BUY or SELL orders at the next session's opening price.
4. Account for transaction costs.
5. Update available cash and share holdings.
6. Calculate daily portfolio value.

## Portfolio Valuation

Daily portfolio value is calculated as:

```text
Portfolio Value = Cash + (Shares Held × Closing Price)
```

Open positions are marked to market at the end of the historical dataset. They are not automatically liquidated.

## Current Limitations

The current historical portfolio backtester uses a simplified execution model.

It does not yet simulate:

- Order-book depth.
- Real market liquidity.
- Partial fills.
- Unfilled orders.
- Bid-ask spreads.
- Market impact and slippage.

These features are intended to be explored through integration with the exchange and simulated trading agents.

## Pending Work

- [ ] Add comprehensive unit tests for portfolio accounting.
- [ ] Test insufficient cash and order execution edge cases.
- [ ] Test partial and unfilled orders after exchange integration.
- [ ] Evaluate execution assumptions against the exchange matching engine.
- [ ] Improve transaction-cost and slippage modelling.