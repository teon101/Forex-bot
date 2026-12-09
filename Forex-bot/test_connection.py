import MetaTrader5 as mt5

if not mt5.initialize():
    print("MT5 connection failed:", mt5.last_error())
    quit()

print("MT5 version:", mt5.version())

account = mt5.account_info()
if account is None:
    print("No account found. Log into your demo account in MT5.")
else:
    print("Logged in as:", account.login, "on server:", account.server)

mt5.shutdown()