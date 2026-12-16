import sys

import pandas as pd

from backtest_v1 import find_all_setups, report, run_backtest
from candles import add_candle_patterns
from levels import to_hourly

PAIR_FILE = sys.argv[1] if len(sys.argv) > 1 else "GBPUSD_M15.csv"
EMA_PERIOD = 50  # trend filter: 50 EMA on the 1H chart


def add_trend(hourly):
    h = hourly.copy()
    h["ema"] = h["close"].ewm(span=EMA_PERIOD, adjust=False).mean()
    # a 1H candle is only final once its hour has ended
    h["final_at"] = h["time"] + pd.Timedelta(hours=1)
    return h.set_index("final_at")


def filter_setups(setups, hourly):
    h = add_trend(hourly)
    keep = []
    blocked = 0
    for s in setups.itertuples():
        # the entry happens when the entry candle closes, 15 minutes after it opens
        known_at = s.time + pd.Timedelta(minutes=15)
        pos = h.index.searchsorted(known_at, side="right") - 1
        if pos < 0:
            blocked += 1
            continue
        last = h.iloc[pos]
        if s.side == "buy":
            ok = last["close"] > last["ema"]
        else:
            ok = last["close"] < last["ema"]
        if ok:
            keep.append(s.Index)
        else:
            blocked += 1
    return setups.loc[keep].reset_index(drop=True), blocked


if __name__ == "__main__":
    df = pd.read_csv(PAIR_FILE)
    df["time"] = pd.to_datetime(df["time"])

    hourly = to_hourly(df)
    m15 = add_candle_patterns(df)

    setups = find_all_setups(m15, hourly)
    print(f"v2: {EMA_PERIOD} EMA trend filter on 1H")
    print("setups before trend filter:", len(setups))

    setups, blocked = filter_setups(setups, hourly)
    print("setups after trend filter:", len(setups))

    trades, skipped = run_backtest(m15, setups, hourly)
    skipped["trend filter"] = blocked
    trades_file = f"trades_v2_{PAIR_FILE}"
    trades.to_csv(trades_file, index=False)
    report(trades, skipped)
    print("every trade saved to", trades_file)
