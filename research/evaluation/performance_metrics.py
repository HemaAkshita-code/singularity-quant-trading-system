
import pandas as pd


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
