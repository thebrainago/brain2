# -*- coding: utf-8 -*-
# Read-only symbol specs. No orders, no symbol_select, no account number.
import MetaTrader5 as mt5
PATH = r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe"
ok = mt5.initialize(path=PATH)
print("init", bool(ok), "ver", mt5.version(), "err", mt5.last_error())
a = mt5.account_info()
if a is None:
    print("NO_ACCOUNT", mt5.last_error())
else:
    mode = {0: "DEMO", 1: "CONTEST", 2: "REAL"}.get(int(a.trade_mode), str(a.trade_mode))
    print("currency", a.currency, "leverage", a.leverage, "trade_mode", mode)
    print("margin_mode", a.margin_mode, "so_mode", a.margin_so_mode, "margin_call", a.margin_so_call, "stop_out", a.margin_so_so)
# list matching names only (read-only)
for pat in ("*XAU*", "*US500*", "*GOLD*", "*SPX*", "*SP500*"):
    xs = mt5.symbols_get(pat) or []
    names = [s.name for s in xs]
    print("NAMES", pat, names)
TARGETS = ["XAUUSDc", "US500c", "XAUUSD", "US500", "XAUUSDm", "US500m"]
# also add any US500/XAU c/cent-like names found
seen = set(TARGETS)
for pat in ("*XAU*", "*US500*"):
    for s in (mt5.symbols_get(pat) or []):
        if s.name not in seen:
            TARGETS.append(s.name)
            seen.add(s.name)
FIELDS = ("name","visible","volume_min","volume_step","volume_max","trade_contract_size",
          "trade_tick_size","trade_tick_value","trade_tick_value_profit","point","digits",
          "currency_profit","currency_margin","currency_base","trade_calc_mode",
          "margin_initial","margin_hedged","trade_mode","bid","ask","last")
for name in TARGETS:
    si = mt5.symbol_info(name)
    print("====", name, "====")
    if si is None:
        print("  NONE", mt5.last_error())
        continue
    for f in FIELDS:
        print(" ", f, getattr(si, f, None))
    tick = mt5.symbol_info_tick(name)
    if tick:
        print("  tick_bid", tick.bid, "tick_ask", tick.ask, "tick_last", tick.last, "tick_time", tick.time)
    px = None
    for cand in (si.ask, si.bid, si.last, (tick.ask if tick else 0), (tick.bid if tick else 0), (tick.last if tick else 0)):
        if cand and cand > 0:
            px = float(cand)
            break
    print("  px_used", px)
    if px:
        for vol in (si.volume_min, 0.01, 0.1, 1.0):
            if vol < si.volume_min - 1e-12:
                continue
            # snap to step
            import math
            n = math.floor(vol / si.volume_step + 1e-12)
            v = round(max(n * si.volume_step, si.volume_min), 8)
            try:
                m = mt5.order_calc_margin(mt5.ORDER_TYPE_BUY, name, v, px)
            except Exception as e:
                m = "ERR " + type(e).__name__
            print("  margin_buy vol", v, "px", px, "margin", m, "err", mt5.last_error())
mt5.shutdown()
print("DONE")
