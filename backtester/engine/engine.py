
def engine(prices, strategy):
    """
    Run a strategy over historical prices.

    Returns:
        pd.DataFrame containing indicators, generated signals,
        and position state.
    """

    # Let the strategy prepare its indicators
    data = strategy.prepare(prices)

    data = data.reset_index(drop=True)

    data["signal"] = None
    data["position"] = 0

    current_position = 0

    for index in range(1, len(data)):

        current_row = data.iloc[index]
        previous_row = data.iloc[index - 1]

        signal = strategy.generate_signal(
            current_row,
            previous_row
        )

        # Process BUY
        if signal == "buy" and current_position == 0:

            current_position = 1
            data.loc[index, "signal"] = "buy"

            print(
                f"BUY signal at index {index}, "
                f"date: {current_row['date']}"
            )

        # Process SELL
        elif signal == "sell" and current_position == 1:

            current_position = 0
            data.loc[index, "signal"] = "sell"

            print(
                f"SELL signal at index {index}, "
                f"date: {current_row['date']}"
            )

        # Maintain position state
        data.loc[index, "position"] = current_position

    return data
