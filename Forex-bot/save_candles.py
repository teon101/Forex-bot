import MetaTrader5 as mt5
import pandas as pd

PAIRS = ["EURUSD", "GBPUSD"]

mt5.initialize()

for pair in PAIRS:
    rates = mt5.copy_rates_from_pos(pair, mt5.TIMEFRAME_M15, 0, 500)

    if rates is None:
        print("No candles for", pair, "- check it is in MT5 Market Watch.")
        continue

    df = pd.DataFrame(rates)
    df["time"] = pd.to_datetime(df["time"], unit="s")
    df.to_csv(f"{pair}_M15.csv", index=False)

    print(pair, "saved", len(df), "candles")

mt5.shutdown()
