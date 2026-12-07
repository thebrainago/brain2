# -*- coding: utf-8 -*-
# Read-only: profit/margin calc for US500c without symbol_select or orders.
import MetaTrader5 as mt5
PATH = r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe"
mt5.initialize(path=PATH)
# history without select
for tf_name, tf in (("D1", mt5.TIMEFRAME_D1), ("H1", mt5.TIMEFRAME_H1), ("M1", mt5.TIMEFRAME_M1)):
    rates = mt5.copy_rates_from_pos("US500c", tf, 0, 5)
    print("RATES", tf_name, "n", 0 if rates is None else len(rates), "err", mt5.last_error())
    if rates is not None and len(rates):
        for r in rates:
            print(" ", r)
# profit/margin at assumed and last-known prices
si = mt5.symbol_info("US500c")
print("US500c visible", si.visible if si else None, "min", si.volume_min if si else None, "ct", si.trade_contract_size if si else None)
for px in (6000.0, 6500.0, 6870.0, 7000.0, 7600.0, 7677.75):
    pr = mt5.order_calc_profit(mt5.ORDER_TYPE_BUY, "US500c", 1.0, px, px+1.0)
    mn = mt5.order_calc_margin(mt5.ORDER_TYPE_BUY, "US500c", 0.14, px)
    mn1 = mt5.order_calc_margin(mt5.ORDER_TYPE_BUY, "US500c", 1.0, px)
    print("px", px, "pnl_1lot_1pt", pr, "margin_0.14", mn, "margin_1.0", mn1, "err", mt5.last_error())
# gold confirm pnl
pr_g = mt5.order_calc_profit(mt5.ORDER_TYPE_BUY, "XAUUSDc", 0.01, 3794.0, 3795.0)
print("gold_0.01_lot_1USD pnl", pr_g, "err", mt5.last_error())
mt5.shutdown()
print("DONE")
