import pandas as pd
from candles import add_candle_patterns
from levels import PIP, find_levels, to_hourly

RETEST_ZONE = 3 * PIP        # price within 3 pips of the level counts as a retest
RETEST_WINDOW_HOURS = 12     # the retest must come within 12 hours of the break
CONFIRM_CANDLES = 3          # confirmation within 3 candles after the retest candle
MIN_CANDLE = 5 * PIP         # confirmation candle must be at least 5 pips tall
SESSION_START = 10           # broker server time
SESSION_END = 22


def in_session(timestamp):
    return SESSION_START <= timestamp.hour < SESSION_END


def scan_after_break(m15, level, side, start_time):
    """Walk the M15 candles after a break. Return a setup dict, or None."""
    end_time = start_time + pd.Timedelta(hours=RETEST_WINDOW_HOURS)
    window = m15[(m15["time"] >= start_time) & (m15["time"] < end_time)]

    retest_time = None
    retest_count = 0
    left_level = False  # price must first move away from the level

    for _, candle in window.iterrows():
        if side == "buy":
            closed_through = candle["close"] < level
            touched = candle["low"] <= level + RETEST_ZONE
            pattern = candle["bull_engulfing"] or candle["bull_pin"]
        else:
            closed_through = candle["close"] > level
            touched = candle["high"] >= level - RETEST_ZONE
            pattern = candle["bear_engulfing"] or candle["bear_pin"]

        # a close back through the level kills the setup
        if closed_through:
            return None

        if retest_time is None:
            if not touched:
                left_level = True
            elif left_level:
                retest_time = candle["time"]
                retest_count = 0
        else:
            retest_count += 1

        if retest_time is not None:
            if retest_count > CONFIRM_CANDLES:
                return None
            tall_enough = (candle["high"] - candle["low"]) >= MIN_CANDLE
            if pattern and tall_enough and in_session(candle["time"]):
                return {
                    "time": candle["time"],
                    "side": side,
                    "level": level,
                    "entry": candle["close"],
                    "retest_time": retest_time,
                    "break_time": start_time,
                }
    return None


def find_setups(m15, hourly, levels):
    m15 = add_candle_patterns(m15)
    prev_close = hourly["close"].shift(1)

    setups = []
    for level in levels["price"]:
        buy_breaks = hourly[(prev_close <= level) & (hourly["close"] > level)]
        sell_breaks = hourly[(prev_close >= level) & (hourly["close"] < level)]

        for side, breaks in [("buy", buy_breaks), ("sell", sell_breaks)]:
            for hour_start in breaks["time"]:
                # the break is known when its 1H candle closes, 1 hour later
                known_at = hour_start + pd.Timedelta(hours=1)
                setup = scan_after_break(m15, level, side, known_at)
                if setup is not None:
                    setups.append(setup)

    result = pd.DataFrame(
        setups,
        columns=["time", "side", "level", "entry", "retest_time", "break_time"],
    )
    result = result.drop_duplicates(subset=["time", "side"])
    return result.sort_values("time").reset_index(drop=True)


if __name__ == "__main__":
    df = pd.read_csv("GBPUSD_M15.csv")
    df["time"] = pd.to_datetime(df["time"])

    hourly = to_hourly(df)
    levels = find_levels(hourly)
    setups = find_setups(df, hourly, levels)

    print("setups found:", len(setups))
    print(setups["side"].value_counts().to_string())
    print(setups.tail(10).to_string(index=False))
