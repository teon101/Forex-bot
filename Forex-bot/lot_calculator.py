# lot size calculator
# for pairs where 1 standard lot = $10 per pip (EURUSD, GBPUSD, AUDUSD...)

PIP_VALUE_PER_LOT = 10  # capital letters = a value that never changes (a "constant")

# input() always returns a string, so float() casts it to a number
balance = float(input("account balance ($): "))
risk_percent = float(input("risk per trade (%): "))
stop_pips = float(input("stop loss (pips): "))

# how many dollars you're willing to lose on this trade
risk_amount = balance * risk_percent / 100

# how many lots so that hitting the stop loses exactly risk_amount
lot_size = risk_amount / (stop_pips * PIP_VALUE_PER_LOT)

# :.2f inside an f-string shows 2 decimal places
print(f"risk amount: ${risk_amount:.2f}")
print(f"lot size: {round(lot_size, 2)}")