import MetaTrader5 as mt5
ok = mt5.initialize(path=r"C:\Program Files\MetaTrader 5\terminal64.exe")
print("init", ok, mt5.last_error())
if ok:
    ps = mt5.positions_get() or ()
    print("total", len(ps))
    for p in ps:
        if p.magic in (2026112902, 2026112908):
            print(p.magic, p.symbol, p.type, p.volume, round(p.profit,2), p.comment)
    mt5.shutdown()
