import pandas as pd

from research.strategies.moving_average_crossover_strategy import (
    MovingAverageCrossoverStrategy
)
from backtester.engine.engine import engine
from backtester.portfolio.portfolio_backtester import run_backtest

from research.evaluation.performance_metrics import (
    calculate_annualized_return,
    calculate_maximum_drawdown,
    calculate_annualized_sharpe_ratio,
    calculate_buy_and_hold_benchmark
)


def evaluate_stock(ticker):

    print(f"\n========== {ticker} EVALUATION ==========")

    prices = pd.read_csv(
        f"data/raw/NSE_{ticker}_5Y.csv"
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

    strategy_results = engine(prices, strategy)

    results, trades = run_backtest(
        strategy_results,
        initial_capital=100000,
        transaction_cost=0.001
    )

    print("\n========== TRADE HISTORY ==========")
    print(trades.to_string(index=False))

    print("\n========== PORTFOLIO SUMMARY ==========")
    print(results.tail(10).to_string(index=False))

    total_return = (
        results.iloc[-1]["portfolio_value"] / 100000 - 1
    ) * 100

    annualized_return = calculate_annualized_return(
        results,
        initial_capital=100000
    )

    max_drawdown = calculate_maximum_drawdown(results)

    sharpe_ratio = calculate_annualized_sharpe_ratio(
        results,
        risk_free_rate=0.0
    )

    benchmark_results = calculate_buy_and_hold_benchmark(
        prices,
        initial_capital=100000,
        transaction_cost=0.001
    )

    benchmark_return = (
        benchmark_results["portfolio_value"].iloc[-1] / 100000 - 1
    ) * 100

    print("\n========== PERFORMANCE METRICS ==========")
    print(f"Total Return: {total_return:.2f}%")
    print(f"Annualized Return: {annualized_return:.2f}%")
    print(f"Maximum Drawdown: {max_drawdown:.2f}%")
    print(f"Sharpe Ratio: {sharpe_ratio:.2f}")
    print(f"Buy-and-Hold Return: {benchmark_return:.2f}%")

    return {
        "ticker": ticker,
        "total_return": total_return,
        "annualized_return": annualized_return,
        "maximum_drawdown": max_drawdown,
        "sharpe_ratio": sharpe_ratio,
        "benchmark_return": benchmark_return
    }


if __name__ == "__main__":

    ticker = "HDFCBANK"

    evaluate_stock(ticker)