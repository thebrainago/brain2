import MetaTrader5 as mt5, json
ok=mt5.initialize(path=r"C:\Program Files\MetaTrader 5\terminal64.exe",timeout=20000)
a=mt5.account_info(); t=mt5.terminal_info()
pos=list(mt5.positions_get() or [])
keys=(5208193399,5208598879,5210251231,5210281710,5210281747)
now={p.ticket:(p.symbol,p.magic,p.volume,p.price_open,p.type,p.comment) for p in pos}
print("login",a.login,"trade_mode",a.trade_mode,"server",a.server,"balance",a.balance,"equity",a.equity,"connected",t.connected,"trade_allowed",t.trade_allowed)
print("n_pos",len(pos))
for k in keys:
    print("ticket",k, "OK" if k in now else "MISSING", now.get(k))
print("ea13", [ (p.ticket,p.symbol,p.magic,p.volume) for p in pos if p.magic==20261214])
print("magics", sorted({p.magic for p in pos}))
mt5.shutdown()
