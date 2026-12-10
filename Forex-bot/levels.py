import pandas as pd
from swings import find_swings

PIP = 0.0001          # 1 pip for EURUSD and GBPUSD
LEVEL_ZONE = 5 * PIP  # swing points this close count as the same level
MIN_TOUCHES = 2       # a level needs at least 2 swing points


def to_hourly(df):
    df = df.copy()
    df["time"] = pd.to_datetime(df["time"])
    df = df.set_index("time")

    # squash every 4 candles of 15 minutes into 1 candle of 1 hour
    hourly = df.resample("1h").agg(
        {"open": "first", "high": "max", "low": "min", "close": "last"}
    )
    return hourly.dropna().reset_index()


def find_levels(hourly):
    hourly = find_swings(hourly)

    # every swing high and swing low price, lowest to highest
    prices = sorted(
        list(hourly.loc[hourly["swing_high"], "high"])
        + list(hourly.loc[hourly["swing_low"], "low"])
    )

    # group prices that sit within 5 pips of the first price in the group
    groups = []
    group = []
    for price in prices:
        if group and price - group[0] > LEVEL_ZONE:
            groups.append(group)
            group = []
        group.append(price)
    if group:
        groups.append(group)

    # keep only groups with 2+ swing points
    strong = [
        {"price": round(sum(g) / len(g), 5), "touches": len(g)}
        for g in groups
        if len(g) >= MIN_TOUCHES
    ]
    return pd.DataFrame(strong, columns=["price", "touches"])


if __name__ == "__main__":
    df = pd.read_csv("GBPUSD_M15.csv")
    hourly = to_hourly(df)
    levels = find_levels(hourly)

    last_price = hourly["close"].iloc[-1]
    levels["distance_pips"] = ((levels["price"] - last_price) / PIP).round(1)
    nearest = levels.loc[levels["distance_pips"].abs().sort_values().index]

    print("hourly candles:", len(hourly))
    print("strong levels:", len(levels))
    print("last price:", last_price)
    print(nearest.head(8).to_string(index=False))
