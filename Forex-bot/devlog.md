# Devlog

- [x] Step 0: strategy spec
- [x] Build 1: price data
- [ ] Build 2: setup detection
- [ ] Build 3: backtest
- [ ] Build 4: validation
- [ ] Build 5: demo bot
- [ ] Build 6: hardening
- [ ] Build 7: small live

## Where I am now
Build 2 in progress. Done: swings.py, levels.py, candles.py, session check (10:00 to 22:00 server time), setups.py (break, retest, confirmation). Next: hand-check 10 flagged setups on the chart, then Build 3.

## Log
- 2026-12-09: Step 0 done (strategy.md).
- 2026-12-09: Build 1: saved EURUSD and GBPUSD M15 candles to CSV, matched chart.
- 2026-12-10: Build 2: setups.py flags break and retest setups. Fixed: price must leave the level before a retest counts.
