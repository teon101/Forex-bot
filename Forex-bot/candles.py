import pandas as pd


def add_candle_patterns(df):
    df = df.copy()

    body = (df["close"] - df["open"]).abs()
    candle_range = df["high"] - df["low"]
    lower_wick = df[["open", "close"]].min(axis=1) - df["low"]
    upper_wick = df["high"] - df[["open", "close"]].max(axis=1)

    prev_open = df["open"].shift(1)
    prev_close = df["close"].shift(1)

    bullish = df["close"] > df["open"]
    bearish = df["close"] < df["open"]

    # bullish engulfing: green body fully covers the previous red body
    df["bull_engulfing"] = (
        bullish
        & (prev_close < prev_open)
        & (df["open"] <= prev_close)
        & (df["close"] >= prev_open)
    )

    # bearish engulfing: red body fully covers the previous green body
    df["bear_engulfing"] = (
        bearish
        & (prev_close > prev_open)
        & (df["open"] >= prev_close)
        & (df["close"] <= prev_open)
    )

    # bullish pin bar: long lower wick (2x body or more), closes in the top third
    df["bull_pin"] = (
        (candle_range > 0)
        & (lower_wick >= 2 * body)
        & (df["close"] >= df["low"] + candle_range * 2 / 3)
    )

    # bearish pin bar: long upper wick (2x body or more), closes in the bottom third
    df["bear_pin"] = (
        (candle_range > 0)
        & (upper_wick >= 2 * body)
        & (df["close"] <= df["low"] + candle_range / 3)
    )
    return df


if __name__ == "__main__":
    df = pd.read_csv("GBPUSD_M15.csv")
    df = add_candle_patterns(df)

    cols = ["time", "open", "high", "low", "close"]
    for name in ["bull_engulfing", "bear_engulfing", "bull_pin", "bear_pin"]:
        print(name, df[name].sum())
        print(df[df[name]][cols].tail(2).to_string(index=False))
