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
Build 3 (backtest) in progress. backtest.py written. v1 baseline result logged below (negative average R). Next: verify the backtest independently (recompute trades from the CSV), then Build 4 validation. Do not tune rules on this same data.

## Log
- 2026-12-09: Step 0 done (strategy.md).
- 2026-12-09: Build 1: saved EURUSD and GBPUSD M15 candles to CSV, matched chart.
- 2026-12-10: Build 2: setups.py flags break and retest setups. Fixed: price must leave the level before a retest counts.

- 2026-12-12: Build 2 done. 469 setups found on GBPUSD M15 (20000 candles).
- 2026-12-12: Build 3: v1 baseline on GBPUSD M15 (20000 candles, levels from past data only): 349 setups, 269 trades, win rate 20.8%, average R -0.122, balance 1000 to 861.47, max drawdown -20.2%, longest losing streak 11, profit factor 0.79. Buys -0.256 R (140 trades), sells +0.023 R (129 trades). Not yet verified by an independent check.

## Ideas for later versions
Version 1 stays simple on purpose. Add these one at a time, test each against v1:
- Psychological levels (round numbers, the 00 and 50 prices) as a second level type. Test swing only, round only, both.
- Trailing stop behind new structure after +2R.
- A news rule (the FOMC spike on 2026-12-09 was a real event).
- A trend filter using the 4H and 1H trend (strategy.md has no rule for it yet).
- Cap on confirmation candle size (some entries sit 20 pips from the level).
- Indicator version (EMA crossover, RSI, stochastic).
- More pairs (EURUSD first).
