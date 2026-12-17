"""Session rules. All times are broker server time.

Server time = New York time + 7 hours, all year (checked against the
session hour profile in winter and summer; see session_check.py).
"""

SESSION_START = 10   # 10:00 server time, inclusive
SESSION_END = 22     # 22:00 server time, exclusive


def in_session(timestamp):
    """True if a candle opening at this server time is inside the trading window."""
    return SESSION_START <= timestamp.hour < SESSION_END
