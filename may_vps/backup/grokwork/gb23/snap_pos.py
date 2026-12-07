import MetaTrader5 as mt5, json, time
ok=mt5.initialize(path=r"C:\Program Files\MetaTrader 5\terminal64.exe",timeout=20000)
a=mt5.account_info()
pos=[{
 "ticket":p.ticket,"symbol":p.symbol,"type":int(p.type),"volume":p.volume,
 "price":p.price_open,"sl":p.sl,"tp":p.tp,"magic":p.magic,"comment":p.comment,"profit":p.profit
} for p in (mt5.positions_get() or [])]
print(json.dumps({"init":ok,"login":a.login,"trade_mode":a.trade_mode,"n":len(pos),"pos":pos},ensure_ascii=False,indent=1))
open(r"C:\GrokWork\gb23\pos_before.json","w",encoding="utf-8").write(json.dumps(pos,ensure_ascii=False,indent=1))
mt5.shutdown()
