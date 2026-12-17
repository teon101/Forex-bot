"""Run with: python test_market_math.py   (prints nothing if all checks pass)"""
import pandas as pd

from market_math import PIP, actual_risk, lot_size, r_multiple, spread_price
from sessions import in_session


def test_lot_size():
    # $1000 at 0.5% = $5 risk
    assert lot_size(1000, 0.5, 10 * PIP) == 0.05   # 10 pips -> $100 per lot
    assert lot_size(1000, 0.5, 3 * PIP) == 0.16    # 3 pips  -> 0.1666 rounded down
    assert lot_size(1000, 0.5, 1000 * PIP) == 0.0  # too wide even for 0.01 lot


def test_actual_risk():
    assert round(actual_risk(0.05, 10 * PIP), 6) == 5.0


def test_r_multiple():
    assert round(r_multiple("buy", 1.0, 1.002, 0.001), 6) == 2.0
    assert round(r_multiple("sell", 1.0, 1.001, 0.001), 6) == -1.0


def test_spread():
    assert round(spread_price(7), 8) == 0.00007


def test_session():
    assert in_session(pd.Timestamp("2026-12-01 10:00"))
    assert in_session(pd.Timestamp("2026-12-01 21:45"))
    assert not in_session(pd.Timestamp("2026-12-01 22:00"))
    assert not in_session(pd.Timestamp("2026-12-01 09:45"))


if __name__ == "__main__":
    test_lot_size()
    test_actual_risk()
    test_r_multiple()
    test_spread()
    test_session()
    print("all checks passed")
