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

    total_trades = 0
    for signal in strategy_results["signal"]:
        if signal in ["buy", "sell"]:
            total_trades += 1

    return {
        "ticker": ticker,
        "total_return": total_return,
        "annualized_return": annualized_return,
        "maximum_drawdown": max_drawdown,
        "sharpe_ratio": sharpe_ratio,
        "benchmark_return": benchmark_return,
        "total_trades": total_trades,
        "final_portfolio_value": results.iloc[-1]["portfolio_value"]
    }

def store_report_to_csv(report, filename="evaluation_report.csv"):
    """
    Store the evaluation report to a CSV file.

    Args:
        report: List of dictionaries containing evaluation results.
        filename: Name of the CSV file to save the report.
    """
    df = pd.DataFrame(report)
    df.to_csv(filename, index=False)
    print(f"\nEvaluation report saved to {filename}")


if __name__ == "__main__":

    tickers = [
         "BSE",
    "HDFCLIFE",
    "ICICIBANK",
    "JIOFIN",
    "KOTAKBANK",
    "SBILIFE",
    "SHRIRAMFIN",
    "SBIN",
    "BAJAJ-AUTO",
    "EICHERMOT",
    "M&M",
    "MARUTI",
    "TMPV",
    "ADANIENT",
    "COALINDIA",
    "HINDALCO",
    "JSWSTEEL",
    "TATASTEEL",
    "TCS",
    "INFY",
    "HCLTECH",
    "TECHM",
    "BHARTIARTL",
    "HINDUNILVR",
    "ITC",
    "NESTLEIND",
    "TATACONSUM",
    "TITAN",
    "TRENT",
    "ASIANPAINT",
    "ETERNAL",
    "SUNPHARMA",
    "CIPLA",
    "DRREDDY",
    "APOLLOHOSP",
    "MAXHEALTH",
    "ONGC",
    "NTPC",
    "POWERGRID",
    "ULTRACEMCO",
    "GRASIM",
    "LT",
    "BEL",
    "ADANIPORTS",
    "INDIGO",
    "BAJAJFINSV",
    "BAJFINANCE",
    "AXISBANK", "RELIANCE", "HDFCBANK"

    ]

    all_results = []

    for ticker in tickers:
        result = evaluate_stock(ticker)
        if(result["total_return"] > result["benchmark_return"]):
            result["outperformed_benchmark"] = True
        else:
            result["outperformed_benchmark"] = False
        all_results.append(result)

    comparison = pd.DataFrame(all_results)

    print("\n========== MULTI-STOCK COMPARISON ==========")
    print(comparison.to_string(index=False))

    store_report_to_csv(
    all_results,
    "research/reports/sma_50_stocks_results.csv"
)
