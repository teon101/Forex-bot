import sys

import pandas as pd

from backtest_v1 import find_all_setups, report, run_backtest
from candles import add_candle_patterns
from levels import to_hourly

PAIR_FILE = sys.argv[1] if len(sys.argv) > 1 else "GBPUSD_M15.csv"
RSI_PERIOD = 14
RSI_MIDLINE = 50  # above 50 supports buys, below 50 supports sells


def rsi(close, period=RSI_PERIOD):
    change = close.diff()
    gain = change.clip(lower=0)
    loss = -change.clip(upper=0)
    # Wilder smoothing, the same method TradingView uses for RSI
    avg_gain = gain.ewm(alpha=1 / period, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1 / period, adjust=False).mean()
    return 100 - 100 / (1 + avg_gain / avg_loss)


def add_rsi(hourly):
    h = hourly.copy()
    h["rsi"] = rsi(h["close"])
    # a 1H candle is only final once its hour has ended
    h["final_at"] = h["time"] + pd.Timedelta(hours=1)
    return h.set_index("final_at")


def filter_setups(setups, hourly):
    h = add_rsi(hourly)
    keep = []
    blocked = 0
    for s in setups.itertuples():
        # the entry happens when the entry candle closes, 15 minutes after it opens
        known_at = s.time + pd.Timedelta(minutes=15)
        pos = h.index.searchsorted(known_at, side="right") - 1
        if pos < 0 or pd.isna(h.iloc[pos]["rsi"]):
            blocked += 1
            continue
        value = h.iloc[pos]["rsi"]
        if s.side == "buy":
            ok = value > RSI_MIDLINE
        else:
            ok = value < RSI_MIDLINE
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
    print(f"v3: RSI {RSI_PERIOD} above or below {RSI_MIDLINE} on 1H")
    print("setups before RSI filter:", len(setups))

    setups, blocked = filter_setups(setups, hourly)
    print("setups after RSI filter:", len(setups))

    trades, skipped = run_backtest(m15, setups, hourly)
    skipped["rsi filter"] = blocked
    trades_file = f"trades_v3_{PAIR_FILE}"
    trades.to_csv(trades_file, index=False)
    report(trades, skipped)
    print("every trade saved to", trades_file)
