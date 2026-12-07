import MetaTrader5 as mt5
mt5.initialize(path=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe")
for s in mt5.symbols_get("*US500*") or []:
    t = mt5.symbol_info_tick(s.name); print(s.name, s.visible, t.bid if t else None, t.ask if t else None)
