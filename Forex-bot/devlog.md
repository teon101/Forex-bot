# Devlog

- [x] Step 0: strategy spec
- [x] Build 1: price data
- [x] Build 2: setup detection
- [ ] Build 3: backtest
- [ ] Build 4: validation
- [ ] Build 5: demo bot
- [ ] Build 6: hardening
- [ ] Build 7: small live

## Where I am now
Build 3 (backtest) in progress. backtest.py written. Next: run it on the real GBPUSD file, then hand-check 5 trades from backtest_trades.csv (include at least 1 buy) against the MT5 chart.

## Log
- 2026-12-09: Step 0 done (strategy.md).
- 2026-12-09: Build 1: saved EURUSD and GBPUSD M15 candles to CSV, matched chart.
- 2026-12-10: Build 2: setups.py flags break and retest setups. Fixed: price must leave the level before a retest counts.

- 2026-12-12: Build 2 done. 469 setups found on GBPUSD M15 (20000 candles).

## Ideas for later versions
Version 1 stays simple on purpose. Add these one at a time, test each against v1:
- Psychological levels (round numbers, the 00 and 50 prices) as a second level type. Test swing only, round only, both.
- Trailing stop behind new structure after +2R.
- A news rule (the FOMC spike on 2026-12-09 was a real event).
- A trend filter using the 4H and 1H trend (strategy.md has no rule for it yet).
- Cap on confirmation candle size (some entries sit 20 pips from the level).
- Indicator version (EMA crossover, RSI, stochastic).
- More pairs (EURUSD first).
