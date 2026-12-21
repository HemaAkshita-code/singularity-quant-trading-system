
import pandas as pd


class MovingAverageCrossoverStrategy:

    def __init__(self, fast_window=20, slow_window=50):
        self.fast_window = fast_window
        self.slow_window = slow_window

        if fast_window >= slow_window:
            raise ValueError("Fast window must be smaller than slow window.")

    def prepare(self, prices):
        """
        Calculate moving averages using the complete historical
        closing-price series.
        """
        data = prices.copy()

        data["SMA_20"] = (
            data["close"]
            .rolling(window=self.fast_window)
            .mean()
        )

        data["SMA_50"] = (
            data["close"]
            .rolling(window=self.slow_window)
            .mean()
        )

        return data

    def generate_signal(self, current_row, previous_row):
        """
        Generate a signal only when an actual crossover occurs.
        """

        # Ignore rows where moving averages aren't available
        if pd.isna(current_row["SMA_20"]) or pd.isna(current_row["SMA_50"]):
            return None

        if pd.isna(previous_row["SMA_20"]) or pd.isna(previous_row["SMA_50"]):
            return None

        # Bullish crossover
        if (
            previous_row["SMA_20"] <= previous_row["SMA_50"]
            and current_row["SMA_20"] > current_row["SMA_50"]
        ):
            return "buy"

        # Bearish crossover
        elif (
            previous_row["SMA_20"] >= previous_row["SMA_50"]
            and current_row["SMA_20"] < current_row["SMA_50"]
        ):
            return "sell"

        return None
