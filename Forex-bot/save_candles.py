import MetaTrader5 as mt5
import pandas as pd

mt5.initialize()

rates = mt5.copy_rates_from_pos("EURUSD", mt5.TIMEFRAME_M15, 0, 500)
mt5.shutdown()

if rates is None:
    print("No candles returned. Check that EURUSD is in MT5 Market Watch.")
    quit()

df = pd.DataFrame(rates)
df["time"] = pd.to_datetime(df["time"], unit="s")
df.to_csv("EURUSD_M15.csv", index=False)

print(df.tail())
print("Saved", len(df), "candles to EURUSD_M15.csv")