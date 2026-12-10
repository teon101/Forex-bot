import pandas as pd

SWING_SIZE = 3  # candles needed on each side of a swing point


def find_swings(df, size=SWING_SIZE):
    window = size * 2 + 1  # the candle itself + size candles on each side
    df = df.copy()

    highest = df["high"].rolling(window, center=True).max()
    lowest = df["low"].rolling(window, center=True).min()

    df["swing_high"] = df["high"] == highest
    df["swing_low"] = df["low"] == lowest
    return df


if __name__ == "__main__":
    df = pd.read_csv("GBPUSD_M15.csv")
    df = find_swings(df)

    print(df[df["swing_high"]][["time", "high"]].tail(5))
    print(df[df["swing_low"]][["time", "low"]].tail(5))
    print("swing highs:", df["swing_high"].sum())
    print("swing lows:", df["swing_low"].sum())
