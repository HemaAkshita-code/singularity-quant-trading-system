
import pandas as pd
import numpy as np

def calculate_annualized_return(
    results,
    initial_capital
):
    """
    Calculate annualized portfolio return (CAGR).

    Args:
        results: DataFrame containing date and portfolio_value.
        initial_capital: Starting portfolio capital.

    Returns:
        Annualized return as a percentage.
    """

    if results.empty:
        raise ValueError("Backtest results cannot be empty.")

    if initial_capital <= 0:
        raise ValueError("Initial capital must be positive.")

    start_date = pd.to_datetime(results["date"].iloc[0])
    end_date = pd.to_datetime(results["date"].iloc[-1])

    elapsed_days = (end_date - start_date).days

    if elapsed_days <= 0:
        raise ValueError("Backtest period must be longer than zero days.")

    final_value = float(
        results["portfolio_value"].iloc[-1]
    )

    if final_value < 0:
        raise ValueError("Final portfolio value cannot be negative.")

    years = elapsed_days / 365.25

    annualized_return = (
        (final_value / initial_capital) ** (1 / years) - 1
    ) * 100

    return annualized_return


def calculate_total_return(results, initial_capital):
    final_value = results["portfolio_value"].iloc[-1]

    return (
        (final_value / initial_capital) - 1
    ) * 100

def calculate_maximum_drawdown(results):
    """
    Calculate the maximum peak-to-trough decline in portfolio value.

    Returns:
        float: Maximum drawdown as a negative percentage.
    """

    if results.empty:
        raise ValueError("Backtest results cannot be empty.")

    if "portfolio_value" not in results.columns:
        raise ValueError("Missing portfolio_value column.")

    portfolio_values = results["portfolio_value"].astype(float)

    if portfolio_values.isna().any():
        raise ValueError("Portfolio values contain missing values.")

    if (portfolio_values <= 0).any():
        raise ValueError("Portfolio values must be positive.")

    # Highest portfolio value reached up to each day
    running_peak = portfolio_values.cummax()

    # Percentage decline from each running peak
    drawdowns = (portfolio_values / running_peak) - 1

    # Most severe decline
    maximum_drawdown = drawdowns.min() * 100

    return maximum_drawdown

def calculate_annualized_sharpe_ratio(results, risk_free_rate=0.0):
    """
    Calculate the annualized Sharpe ratio.

    Args:
        results: DataFrame containing daily portfolio_value.
        risk_free_rate: Annual risk-free rate as a decimal.
                        Example: 0.06 means 6%.

    Returns:
        float: Annualized Sharpe ratio.
    """

    if results.empty or len(results) < 2:
        raise ValueError("At least two portfolio values are required.")

    if "portfolio_value" not in results.columns:
        raise ValueError("Missing portfolio_value column.")

    portfolio_values = results["portfolio_value"].astype(float)

    if portfolio_values.isna().any() or (portfolio_values <= 0).any():
        raise ValueError("Portfolio values must be positive and non-missing.")

    if risk_free_rate <= -1:
        raise ValueError("Risk-free rate must be greater than -100%.")

    # Calculate daily portfolio returns
    daily_returns = portfolio_values.pct_change().dropna()

    # Convert annual risk-free rate to daily rate
    daily_risk_free_rate = (
        (1 + risk_free_rate) ** (1 / 252)
    ) - 1

    # Calculate daily excess returns
    excess_returns = daily_returns - daily_risk_free_rate

    # Calculate average excess return and standard deviation
    average_excess_return = excess_returns.mean()
    daily_volatility = excess_returns.std(ddof=1)

    if daily_volatility == 0 or not np.isfinite(daily_volatility):
        raise ValueError("Cannot calculate Sharpe ratio with zero or invalid volatility.")

    # Annualize the Sharpe ratio
    sharpe_ratio = (
        average_excess_return / daily_volatility
    ) * np.sqrt(252)

    return sharpe_ratio

def calculate_buy_and_hold_benchmark(
    prices,
    initial_capital=100_000,
    transaction_cost=0.001
):
    """
    Simulate buying shares on the first trading session
    and holding them until the end of the dataset.

    Shares are purchased at the first session's opening price.
    Portfolio value is marked to market using daily closing prices.
    """

    if prices.empty:
        raise ValueError("Price data cannot be empty.")

    required_columns = {"date", "open", "close"}

    if not required_columns.issubset(prices.columns):
        raise ValueError("Price data is missing required columns.")

    if initial_capital <= 0:
        raise ValueError("Initial capital must be positive.")

    if transaction_cost < 0:
        raise ValueError("Transaction cost cannot be negative.")

    prices = prices.sort_values("date").reset_index(drop=True)

    first_open = float(prices.loc[0, "open"])

    if first_open <= 0:
        raise ValueError("Opening price must be positive.")

    # Calculate maximum affordable whole shares, including buying cost
    shares = int(
        initial_capital // (first_open * (1 + transaction_cost))
    )

    purchase_value = shares * first_open
    buying_cost = purchase_value * transaction_cost

    cash = initial_capital - purchase_value - buying_cost

    # Calculate daily portfolio value
    benchmark = prices[["date", "close"]].copy()

    benchmark["cash"] = cash
    benchmark["shares"] = shares

    benchmark["portfolio_value"] = (
        cash + shares * benchmark["close"]
    )

    return benchmark