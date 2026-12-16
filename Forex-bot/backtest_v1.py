import math
import sys

import pandas as pd

from candles import add_candle_patterns
from levels import PIP, find_levels, to_hourly
from setups import scan_after_break

PAIR_FILE = sys.argv[1] if len(sys.argv) > 1 else "GBPUSD_M15.csv"
START_BALANCE = 1000.0
RISK_PERCENT = 0.5            # risk per trade, % of balance
PIP_VALUE_PER_LOT = 10        # dollars per pip for 1 standard lot (GBPUSD)
MIN_LOT = 0.01
STOP_BUFFER = 1 * PIP         # stop goes 1 pip beyond the structure
MIN_RR = 2                    # target must be at least 1:2
MAX_TRADES_PER_DAY = 3
MAX_LOSSES_IN_ROW = 3
MAX_DAILY_DRAWDOWN = 3.0      # percent
MAX_WEEKLY_DRAWDOWN = 6.0     # percent
WARMUP_HOURS = 500            # 1H candles of history needed before trading

_levels_cache = {}


def levels_on(day, hourly):
    """Strong levels known at the start of `day`, built from past candles only."""
    if day not in _levels_cache:
        prior = hourly[hourly["time"] < day]
        if len(prior) < WARMUP_HOURS:
            _levels_cache[day] = pd.DataFrame(columns=["price", "touches"])
        else:
            _levels_cache[day] = find_levels(prior.reset_index(drop=True))
    return _levels_cache[day]


def find_all_setups(m15, hourly):
    setups = []
    days = sorted(m15["time"].dt.normalize().unique())

    for day in days:
        day = pd.Timestamp(day)
        levels = levels_on(day, hourly)
        if levels.empty:
            continue

        window = hourly[
            (hourly["time"] >= day - pd.Timedelta(hours=2))
            & (hourly["time"] < day + pd.Timedelta(hours=23))
        ].reset_index(drop=True)
        prev_close = window["close"].shift(1)

        for level in levels["price"]:
            buys = (prev_close <= level) & (window["close"] > level)
            sells = (prev_close >= level) & (window["close"] < level)

            for side, mask in [("buy", buys), ("sell", sells)]:
                for hour_start in window.loc[mask, "time"]:
                    known_at = hour_start + pd.Timedelta(hours=1)
                    if not (day <= known_at < day + pd.Timedelta(days=1)):
                        continue
                    setup = scan_after_break(m15, level, side, known_at)
                    if setup is not None:
                        setups.append(setup)

    result = pd.DataFrame(setups)
    result = result.drop_duplicates(subset=["time", "side"])
    return result.sort_values("time").reset_index(drop=True)


def simulate_trade(highs, lows, start, side, entry, stop, target, risk):
    """Walk candles after entry. Return (exit_index, exit_price)."""
    current_stop = stop
    last = len(highs) - 1

    for j in range(start, len(highs)):
        if side == "buy":
            # stop is checked first, so a candle touching both counts as a loss
            if lows[j] <= current_stop:
                return j, current_stop
            if highs[j] >= target:
                return j, target
            if highs[j] >= entry + 2 * risk:
                current_stop = max(current_stop, entry + 0.5 * risk)
            if highs[j] >= entry + 1 * risk:
                current_stop = max(current_stop, entry)
        else:
            if highs[j] >= current_stop:
                return j, current_stop
            if lows[j] <= target:
                return j, target
            if lows[j] <= entry - 2 * risk:
                current_stop = min(current_stop, entry - 0.5 * risk)
            if lows[j] <= entry - 1 * risk:
                current_stop = min(current_stop, entry)
    return last, None  # still open at the end of the data


def run_backtest(m15, setups, hourly):
    highs = m15["high"].to_numpy()
    lows = m15["low"].to_numpy()
    closes = m15["close"].to_numpy()
    times = m15["time"]
    pos = pd.Series(m15.index, index=m15["time"])

    balance = START_BALANCE
    trades = []
    skipped = {"trade already open": 0, "daily limit": 0,
               "weekly limit": 0, "stop too wide for 0.01 lot": 0}
    busy_until = pd.Timestamp.min
    day_state = {}
    week_state = {}

    for s in setups.itertuples():
        if s.time <= busy_until:
            skipped["trade already open"] += 1
            continue

        day = s.time.date()
        week = tuple(s.time.isocalendar())[:2]
        d = day_state.setdefault(day, {"start": balance, "trades": 0, "streak": 0})
        w = week_state.setdefault(week, {"start": balance})

        day_change = (balance - d["start"]) / d["start"] * 100
        week_change = (balance - w["start"]) / w["start"] * 100
        if (d["trades"] >= MAX_TRADES_PER_DAY or d["streak"] >= MAX_LOSSES_IN_ROW
                or day_change <= -MAX_DAILY_DRAWDOWN):
            skipped["daily limit"] += 1
            continue
        if week_change <= -MAX_WEEKLY_DRAWDOWN:
            skipped["weekly limit"] += 1
            continue

        i = pos[s.time]
        spread = m15["spread"].iloc[i] * 0.00001   # spread is in points
        zone = m15.iloc[pos[s.retest_time]: i + 1]

        if s.side == "buy":
            entry = s.entry + spread                # buys pay the spread
            stop = zone["low"].min() - STOP_BUFFER
            risk = entry - stop
        else:
            entry = s.entry - spread
            stop = zone["high"].max() + STOP_BUFFER
            risk = stop - entry
        if risk <= 0:
            continue

        stop_pips = risk / PIP
        risk_amount = balance * RISK_PERCENT / 100
        lot = math.floor(risk_amount / (stop_pips * PIP_VALUE_PER_LOT) / MIN_LOT + 1e-9) * MIN_LOT
        lot = round(lot, 2)
        if lot < MIN_LOT:
            skipped["stop too wide for 0.01 lot"] += 1
            continue
        actual_risk = lot * stop_pips * PIP_VALUE_PER_LOT

        levels = levels_on(pd.Timestamp(day), hourly)["price"]
        if s.side == "buy":
            far_enough = levels[levels >= entry + MIN_RR * risk]
            target = far_enough.min() if len(far_enough) else entry + MIN_RR * risk
        else:
            far_enough = levels[levels <= entry - MIN_RR * risk]
            target = far_enough.max() if len(far_enough) else entry - MIN_RR * risk

        exit_i, exit_price = simulate_trade(highs, lows, i + 1, s.side, entry, stop, target, risk)
        if exit_price is None:
            exit_price = closes[exit_i]

        if s.side == "buy":
            r = (exit_price - entry) / risk
        else:
            r = (entry - exit_price) / risk
        pnl = r * actual_risk
        balance += pnl

        busy_until = times.iloc[exit_i]
        d["trades"] += 1
        d["streak"] = d["streak"] + 1 if r < 0 else 0

        trades.append({
            "entry_time": s.time, "side": s.side, "level": round(s.level, 5),
            "entry": round(entry, 5), "stop": round(stop, 5), "target": round(target, 5),
            "lot": lot, "exit_time": times.iloc[exit_i], "exit": round(exit_price, 5),
            "R": round(r, 2), "pnl": round(pnl, 2), "balance": round(balance, 2),
        })

    return pd.DataFrame(trades), skipped


def report(trades, skipped):
    if trades.empty:
        print("no trades")
        return

    n = len(trades)
    wins = (trades["R"] > 0).sum()
    curve = pd.concat([pd.Series([START_BALANCE]), trades["balance"]], ignore_index=True)
    drawdown = ((curve - curve.cummax()) / curve.cummax() * 100).min()

    streak = longest = 0
    for r in trades["R"]:
        streak = streak + 1 if r < 0 else 0
        longest = max(longest, streak)

    gains = trades.loc[trades["pnl"] > 0, "pnl"].sum()
    losses = -trades.loc[trades["pnl"] < 0, "pnl"].sum()

    print("trades:", n)
    print("win rate:", round(wins / n * 100, 1), "%")
    print("average R:", round(trades["R"].mean(), 3))
    print("final balance: $", round(curve.iloc[-1], 2),
          "(", round((curve.iloc[-1] / START_BALANCE - 1) * 100, 1), "% )")
    print("max drawdown:", round(drawdown, 1), "%")
    print("longest losing streak:", longest)
    print("profit factor:", round(gains / losses, 2) if losses else "n/a")
    print("by side:")
    print(trades.groupby("side")["R"].agg(["count", "mean"]).round(3).to_string())
    print("skipped setups:", skipped)


if __name__ == "__main__":
    df = pd.read_csv(PAIR_FILE)
    df["time"] = pd.to_datetime(df["time"])

    hourly = to_hourly(df)
    m15 = add_candle_patterns(df)

    setups = find_all_setups(m15, hourly)
    print("setups found (levels from past data only):", len(setups))

    trades, skipped = run_backtest(m15, setups, hourly)
    trades_file = "trades_v1_" + PAIR_FILE
    trades.to_csv(trades_file, index=False)
    report(trades, skipped)
    print("every trade saved to", trades_file)
