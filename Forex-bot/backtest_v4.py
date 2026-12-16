import sys

import pandas as pd

from backtest_v1 import find_all_setups, report, run_backtest
from backtest_v2 import filter_setups as ema_filter
from backtest_v3 import filter_setups as rsi_filter
from candles import add_candle_patterns
from levels import to_hourly

PAIR_FILE = sys.argv[1] if len(sys.argv) > 1 else "GBPUSD_M15.csv"

if __name__ == "__main__":
    df = pd.read_csv(PAIR_FILE)
    df["time"] = pd.to_datetime(df["time"])

    hourly = to_hourly(df)
    m15 = add_candle_patterns(df)

    setups = find_all_setups(m15, hourly)
    print("v4: 50 EMA trend filter + RSI 50 filter on 1H")
    print("setups before filters:", len(setups))

    setups, ema_blocked = ema_filter(setups, hourly)
    print("setups after EMA filter:", len(setups))

    setups, rsi_blocked = rsi_filter(setups, hourly)
    print("setups after RSI filter:", len(setups))

    trades, skipped = run_backtest(m15, setups, hourly)
    skipped["trend filter"] = ema_blocked
    skipped["rsi filter"] = rsi_blocked
    trades_file = f"trades_v4_{PAIR_FILE}"
    trades.to_csv(trades_file, index=False)
    report(trades, skipped)
    print("every trade saved to", trades_file)
