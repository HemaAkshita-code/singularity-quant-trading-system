
from backtester.portfolio.portfolio_backtester import run_backtest

def run_multiple_stocks_backtest(prices, s1_allocation, s2_allocation, s3_allocation, transaction_cost=0.001):

    allocations = [s1_allocation, s2_allocation, s3_allocation]

    if any(amount < 0 for amount in allocations):
        raise ValueError("Allocations cannot be negative.")

    results1, trades1 = run_backtest(
        prices[0],
        initial_capital=s1_allocation,
        transaction_cost=transaction_cost
    )
    results2, trades2 = run_backtest(
        prices[1],
        initial_capital=s2_allocation,
        transaction_cost=transaction_cost
    )
    results3, trades3 = run_backtest(
        prices[2],
        initial_capital=s3_allocation,
        transaction_cost=transaction_cost
    )

    return results1, trades1, results2, trades2, results3, trades3
   