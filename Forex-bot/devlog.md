# Devlog

- [x] Step 0: strategy spec
- [x] Build 1: price data
- [x] Build 2: setup detection
- [x] Build 3: backtest
- [x] Build 4: validation (verdict: v1 has no edge)
- [ ] Build 5: demo bot
- [ ] Build 6: hardening
- [ ] Build 7: small live

## Where I am now
Build 4 done: v1 has no edge on GBPUSD or EURUSD after spread. Build 5 (demo bot) waits until a version shows an edge. Next: get much more history (try 100000 M15 candles per pair), rerun v1 on both pairs over the longer period, then test one change at a time (trend filter first).

## Log
- 2026-12-09: Step 0 done (strategy.md).
- 2026-12-09: Build 1: saved EURUSD and GBPUSD M15 candles to CSV, matched chart.
- 2026-12-10: Build 2: setups.py flags break and retest setups. Fixed: price must leave the level before a retest counts.

- 2026-12-12: Build 2 done. 469 setups found on GBPUSD M15 (20000 candles).
- 2026-12-12: Build 3: v1 baseline on GBPUSD M15 (20000 candles, levels from past data only): 349 setups, 269 trades, win rate 20.8%, average R -0.122, balance 1000 to 861.47, max drawdown -20.2%, longest losing streak 11, profit factor 0.79. Buys -0.256 R (140 trades), sells +0.023 R (129 trades). Not yet verified by an independent check.
- 2026-12-12: Build 3 verified: re-checked all 269 logged trades against the raw candles with separate code (entry price and spread, session, candle size, pattern, stop distance, 2R target, exit time and price, lot size, pnl, running balance, no overlaps, daily limits, a 1H break before entry). 0 problems. Not covered by that check: the retest and stop-structure logic, level building, and setups the bot missed.
- 2026-12-12: v1 GBPUSD findings: 152 full stops, 61 breakevens, 9 locked +0.5R, 47 targets. Spread costs about 0.076R per trade, so average R is roughly -0.046 before spread. GBPUSD fell from 1.34645 to 1.30507 over the file. Buys Sep to Nov: -0.591R (43 trades).
- 2026-12-12: Build 4: v1 untouched on EURUSD M15 (20000 candles): 175 trades, win rate 16.6%, average R -0.225, balance 1000 to 839.91, max drawdown -17.3%, longest losing streak 9, profit factor 0.63. Buys -0.409R (96), sells -0.001R (79). Verdict: no edge for v1. Caveat: both pairs share the USD and the same 9.7 months, so this is not fully independent evidence.

## Ideas for later versions
Version 1 stays simple on purpose. Add these one at a time, test each against v1:
- Psychological levels (round numbers, the 00 and 50 prices) as a second level type. Test swing only, round only, both.
- Trailing stop behind new structure after +2R.
- A news rule (the FOMC spike on 2026-12-09 was a real event).
- A trend filter using the 4H and 1H trend (strategy.md has no rule for it yet).
- Cap on confirmation candle size (some entries sit 20 pips from the level).
- Indicator version (EMA crossover, RSI, stochastic).
- More pairs (EURUSD first).
- Breakeven rule: 61 of the 108 trades that reached +1R came back to breakeven. Test a later breakeven move (for example +1.5R) as its own version.
- Skip setups with very small stops, since the spread is a big share of the risk (average stop 11 pips, spread 0.7).
