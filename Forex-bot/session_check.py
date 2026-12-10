import pandas as pd

PIP = 0.0001

df = pd.read_csv("GBPUSD_M15.csv")
df["time"] = pd.to_datetime(df["time"])
df["range_pips"] = (df["high"] - df["low"]) / PIP
df["hour"] = df["time"].dt.hour
df["month"] = df["time"].dt.month

winter = df[df["month"].isin([12, 1, 2])]
summer = df[df["month"].isin([6, 7, 8])]

table = pd.DataFrame(
    {
        "winter": winter.groupby("hour")["range_pips"].mean().round(1),
        "summer": summer.groupby("hour")["range_pips"].mean().round(1),
    }
)
print(table.to_string())
