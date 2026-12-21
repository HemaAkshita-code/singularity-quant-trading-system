import pandas as pd
from research.strategies.moving_average_crossover_strategy import MovingAverageCrossoverStrategy
from backtester.engine.engine import engine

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