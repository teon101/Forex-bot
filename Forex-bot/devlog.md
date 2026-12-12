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
Build 3 (backtest) starting. Build 2 checked on the chart: 12-01 18:00 sell matched every rule. Buy side and pin bars not chart-checked yet, so include a buy in the Build 3 hand check. Known limit: levels still use all data (look-ahead), fixed first thing in Build 3.

## Log
- 2026-12-09: Step 0 done (strategy.md).
- 2026-12-09: Build 1: saved EURUSD and GBPUSD M15 candles to CSV, matched chart.
- 2026-12-10: Build 2: setups.py flags break and retest setups. Fixed: price must leave the level before a retest counts.
\n- 2026-12-12: Build 2 done. 469 setups found on GBPUSD M15 (20000 candles).\n