# Strategy spec (Step 0)

Status: DONE. All rules are if/then. Changes from the draft are marked in the Decision log.

## Scope
- Pairs: EURUSD and GBPUSD.
- Sessions: trade only during London or New York session. Exact UTC hours: TODO in Build 2.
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
