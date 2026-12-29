import pandas as pd
from research.strategies import moving_average_crossover_strategy as mac
from backtester.engine.engine import engine

from backtester.portfolio.combined_portfolio_backtesting import run_multiple_stocks_backtest

from research.evaluation.performance_metrics import (
    calculate_annualized_return,
    calculate_maximum_drawdown,
    calculate_annualized_sharpe_ratio,
    calculate_buy_and_hold_benchmark
)

stock_1 = "BEL"
stock_2 = "NTPC"
stock_3 = "BHARTIARTL"

initial_capital = 1000000  # Initial capital for each stock

capital_share_allocation = initial_capital/3  # Allocation for the third stock to ensure total allocation sums to 100%
s1_allocation = capital_share_allocation
s2_allocation = capital_share_allocation
s3_allocation = capital_share_allocation

price1 = pd.read_csv(
    f"data/raw/NSE_{stock_1}_5Y.csv"
)
price2 = pd.read_csv(
    f"data/raw/NSE_{stock_2}_5Y.csv"
)
price3 = pd.read_csv(
    f"data/raw/NSE_{stock_3}_5Y.csv"
)

price1.columns = (
        price1.columns
        .str.replace("\ufeff", "", regex=False)
        .str.strip()
        .str.lower()
    )

price2.columns = (
        price2.columns
        .str.replace("\ufeff", "", regex=False)
        .str.strip()
        .str.lower()
    )

price3.columns = (
        price3.columns
        .str.replace("\ufeff", "", regex=False)
        .str.strip()
        .str.lower()
    )

price1["date"] = pd.to_datetime(price1["date"])
price2["date"] = pd.to_datetime(price2["date"])
price3["date"] = pd.to_datetime(price3["date"])

price1 = price1.sort_values("date").reset_index(drop=True)
price2 = price2.sort_values("date").reset_index(drop=True)
price3 = price3.sort_values("date").reset_index(drop=True)

strat_result1 = engine(
    price1,
    mac.MovingAverageCrossoverStrategy(fast_window=20, slow_window=50)
)

strat_result2 = engine(
    price2,
    mac.MovingAverageCrossoverStrategy(fast_window=20, slow_window=50)
)

strat_result3 = engine(
    price3,
    mac.MovingAverageCrossoverStrategy(fast_window=20, slow_window=50)
)

result1, trades1, result2, trades2, result3, trades3 = run_multiple_stocks_backtest(
    prices=[strat_result1, strat_result2, strat_result3],
    s1_allocation=s1_allocation,
    s2_allocation=s2_allocation,    
    s3_allocation=s3_allocation,
    transaction_cost=0.001
)

final_portfolio_value = (
    result1["portfolio_value"].iloc[-1]
    + result2["portfolio_value"].iloc[-1]
    + result3["portfolio_value"].iloc[-1]
)

# Extract daily portfolio values
portfolio1 = result1[["date", "portfolio_value"]].rename(
    columns={"portfolio_value": "BEL"}
)

portfolio2 = result2[["date", "portfolio_value"]].rename(
    columns={"portfolio_value": "NTPC"}
)

portfolio3 = result3[["date", "portfolio_value"]].rename(
    columns={"portfolio_value": "BHARTIARTL"}
)

# Align all three portfolios by date
combined = portfolio1.merge(portfolio2, on="date", how="inner")
combined = combined.merge(portfolio3, on="date", how="inner")

# Calculate combined daily portfolio value
combined["portfolio_value"] = (
    combined["BEL"]
    + combined["NTPC"]
    + combined["BHARTIARTL"]
)

# Calculate combined metrics
combined_annualized_return = calculate_annualized_return(
    combined,
    initial_capital=initial_capital
)

combined_maximum_drawdown = calculate_maximum_drawdown(combined)

combined_sharpe_ratio = calculate_annualized_sharpe_ratio(combined)

print("\n========== COMBINED PORTFOLIO METRICS ==========")

print(f"Annualized Return: {combined_annualized_return:.2f}%")
print(f"Maximum Drawdown: {combined_maximum_drawdown:.2f}%")
print(f"Sharpe Ratio: {combined_sharpe_ratio:.2f}")


print(f"Final Portfolio Value (Stock 1): ₹{result1['portfolio_value'].iloc[-1]:,.2f}")
print(f"Final Portfolio Value (Stock 2): ₹{result2['portfolio_value'].iloc[-1]:,.2f}")
print(f"Final Portfolio Value (Stock 3): ₹{result3['portfolio_value'].iloc[-1]:,.2f}")
print(f"Final Combined Portfolio Value: ₹{final_portfolio_value:,.2f}")