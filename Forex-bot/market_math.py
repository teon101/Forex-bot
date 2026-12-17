"""Price and money math. Pure functions, no pandas, no broker calls.

Used by the backtest and, later, by the live bot. Same numbers as backtest_v1.py.
"""
import math

PIP = 0.0001              # EURUSD and GBPUSD: 1 pip = 0.0001 price
POINT = 0.00001           # the broker's spread column is in points (1/10 pip)
PIP_VALUE_PER_LOT = 10.0  # dollars per pip for 1 standard lot
MIN_LOT = 0.01


def spread_price(spread_points):
    """Spread from the candle file (points) as a price distance."""
    return spread_points * POINT


def stop_in_pips(risk_price):
    """Distance between entry and stop, in pips."""
    return risk_price / PIP


def lot_size(balance, risk_percent, risk_price):
    """Largest lot in 0.01 steps that risks no more than risk_percent of balance.

    Returns 0.0 if even MIN_LOT would risk too much. The caller skips those trades.
    """
    risk_amount = balance * risk_percent / 100
    pips = stop_in_pips(risk_price)
    lot = math.floor(risk_amount / (pips * PIP_VALUE_PER_LOT) / MIN_LOT + 1e-9) * MIN_LOT
    return round(lot, 2)


def actual_risk(lot, risk_price):
    """Dollars at risk for this lot and stop distance."""
    return lot * stop_in_pips(risk_price) * PIP_VALUE_PER_LOT


def r_multiple(side, entry, exit_price, risk_price):
    """Result in R: +1 means the move equal to the stop distance in favour."""
    move = exit_price - entry if side == "buy" else entry - exit_price
    return move / risk_price
