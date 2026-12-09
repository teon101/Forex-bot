# Strategy spec (Step 0)

Status: DONE. All rules are if/then. Changes from the draft are marked in the Decision log.

## Scope
- Pairs: EURUSD and GBPUSD.
- Sessions: trade only from 10:00 to 22:00 broker server time (03:00 to 15:00 New York time). Server time = New York time + 7 hours, all year.
- Timeframes: 4H for overall trend, 1H for main trend, 15M for execution.

## Setup: level break and retest
- If price breaks a support, resistance, or trendline, then wait for the current candle to close beyond it.
- If that candle closes beyond the level, then look for a retest of the level.
- If the retest holds and a confirmation candle (engulfing or pin bar) forms in the trade direction within 3 candles of the retest, then enter at the close of that candle.
- If no confirmation candle forms within 3 candles of the retest, then skip the setup.

## Stop loss
- If entering a buy, then place the stop below the structure low the setup depends on.
- If entering a sell, then place the stop above the structure high the setup depends on.
- If the stop distance is known, then calculate lot size so the loss at the stop equals 0.5% of balance.

## Take profit
- If the trade is entered, then the target is the next strong level that gives at least 1:2 risk to reward. If no strong level gives 1:2, then the target is exactly 1:2.

## Managing the open trade
- If price has not reached +1R, then do not move the stop.
- If price reaches +1R, then move the stop to breakeven.
- If price reaches +2R, then move the stop to lock at least +0.5R.
- If a new structure break forms after +2R, then trail the stop behind that structure.
- The stop never moves backwards.

## Risk and loss limits
- Risk per trade: 0.5% of balance.
- If 3 trades in a row lose, then stop trading for the day.
- If daily drawdown reaches 3%, then stop trading for the day.
- If weekly drawdown reaches 6%, then stop trading for the week.
- If a trade is open, then never add to a losing position.
- If 3 trades have been taken today, then stop trading for the day.

## Trade discipline
- If a trade loses, then take a 5-10 minute break before the next decision.
- If a trade is closed, then record entry reason, emotion, result, and mistake in the journal.

## Withdrawals
- The bot never withdraws. Profit is moved to the personal bank account manually, outside the bot.

## Decision log
- Confirmation window: set to 3 candles.
- Take profit: 1:2 minimum, next strong level if further.
- Weekly drawdown: 6% (the lower of the two notebook numbers).
- Withdrawal: manual only.
- Indicator version (EMA crossover, RSI, stochastic) is not in v1. Revisit after v1 works.
- Session hours: 10:00 to 22:00 server time. Checked in Build 2: busiest hours line up in winter and summer, so the server clock follows New York time.
- Swing point: a candle whose high (or low) is the highest (or lowest) of 3 candles on each side. Only known 3 candles later.
- Strong level: a 1H swing point where 2+ swing points sit within 5 pips of each other.
- Engulfing: candle body fully covers the previous candle body, in the trade direction.
- Pin bar: rejection wick at least 2x the body, closes in the top third (buy) or bottom third (sell).
- Confirmation candle must be at least 5 pips tall.
- Data note: the 2026-12-09 21:00 spike on both pairs is the FOMC decision (real news move). No news rule in v1.
