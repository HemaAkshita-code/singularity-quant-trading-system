import pandas as pd
from research.strategies.moving_average_crossover_strategy import MovingAverageCrossoverStrategy
from backtester.engine.engine import engine
from backtester.portfolio.portfolio_backtester import run_backtest
from research.evaluation.performance_metrics import calculate_annualized_return


prices = pd.read_csv(
    "data/raw/NSE_RELIANCE_5Y.csv"
)

prices.columns = (
    prices.columns
    .str.replace("\ufeff", "", regex=False)
    .str.strip()
    .str.lower()
)

prices["date"] = pd.to_datetime(prices["date"])

prices = prices.sort_values("date").reset_index(drop=True)

strategy = MovingAverageCrossoverStrategy(
    fast_window=20,
    slow_window=50
)

results = engine(prices, strategy)

print(results[["date", "close", "SMA_20", "SMA_50", "signal", "position"]].tail(20))

results, trades = run_backtest(
    results,
    initial_capital=100000,
    transaction_cost=0.001
)

print("\n========== TRADE HISTORY ==========")
print(trades.to_string(index=False))

print("\n========== PORTFOLIO SUMMARY ==========")
print(results.tail(10).to_string(index=False))

print("\nInitial Capital: ₹1,00,000")
print(f"Final Portfolio Value: ₹{results.iloc[-1]['portfolio_value']:,.2f}")

total_return = (
    results.iloc[-1]["portfolio_value"] / 100000 - 1
) * 100

print(f"Total Return: {total_return:.2f}%")

annualized_return = calculate_annualized_return(
    results,
    initial_capital=100000
)

print("\n========== PERFORMANCE METRICS ==========")

print(
    f"Annualized Return (CAGR): "
    f"{annualized_return:.2f}%"
)