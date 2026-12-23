
import pandas as pd


def run_backtest(
    prices,
    initial_capital=100_000,
    transaction_cost=0.001
):
    """
    Simulate a long-only strategy.

    Signals generated at today's close are executed
    at the next trading day's open.

    transaction_cost=0.001 means 0.1% per trade.
    """

    data = prices.copy().reset_index(drop=True)

    required_columns = {"date", "open", "close", "signal"}

    missing = required_columns - set(data.columns)
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    cash = float(initial_capital)
    shares = 0

    pending_signal = None
    trades = []
    portfolio_values = []

    for i in range(len(data)):
        row = data.iloc[i]
        execution_price = float(row["open"])

        # Execute the previous trading day's signal.
        if pending_signal == "buy" and shares == 0:

            affordable_shares = int(
                cash // (execution_price * (1 + transaction_cost))
            )

            if affordable_shares > 0:
                shares = affordable_shares

                trade_value = shares * execution_price
                fee = trade_value * transaction_cost
                cash -= trade_value + fee

                trades.append({
                    "date": row["date"],
                    "type": "BUY",
                    "price": execution_price,
                    "shares": shares,
                    "fee": fee
                })

        elif pending_signal == "sell" and shares > 0:
            trade_value = shares * execution_price
            fee = trade_value * transaction_cost
            cash += trade_value - fee

            trades.append({
                "date": row["date"],
                "type": "SELL",
                "price": execution_price,
                "shares": shares,
                "fee": fee
            })

            shares = 0

        # Mark the portfolio to market using today's closing price.
        portfolio_value = cash + shares * float(row["close"])

        portfolio_values.append({
            "date": row["date"],
            "cash": cash,
            "shares": shares,
            "close": float(row["close"]),
            "portfolio_value": portfolio_value
        })

        # Today's signal becomes tomorrow's pending signal.
        pending_signal = row["signal"]

    results = pd.DataFrame(portfolio_values)
    trades_df = pd.DataFrame(trades)

    return results, trades_df
