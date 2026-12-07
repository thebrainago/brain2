f = r"C:\GrokWork\real_dca\real_trend.py"
t = open(f, encoding="utf-8-sig").read()
t = t.replace("MAXTOTAL = 0.25; CHASE_MAX = 3", "MAXTOTAL = 0.22; CHASE_MAX = 5")
a = "        if time.time() - lastlog > 900:"
assert a in t
b = """        if ok and PB_LO <= bid <= PB_HI and time.time() - last_t >= GAP_S and st.get("pb_n", 0) < PB_MAX:
            r5 = mt5.copy_rates_from_pos(SYM, mt5.TIMEFRAME_M5, 1, 1)
            if r5 is not None and len(r5) == 1 and float(r5[-1]["close"]) > float(r5[-1]["open"]) and float(r5[-1]["low"]) >= PB_LO - 2:
                r = mt5.order_send({"action": mt5.TRADE_ACTION_DEAL, "symbol": SYM, "volume": LOT, "type": mt5.ORDER_TYPE_BUY, "price": ask, "deviation": 30, "magic": MAGIC, "comment": "pullback_buy", "type_time": mt5.ORDER_TIME_GTC, "type_filling": mt5.ORDER_FILLING_IOC})
                log("PULLBACK BUY %.2f @%.2f rc=%s (lui ve %.0f-%.0f, M5 tang giu day, tong buy %.2f)" % (LOT, ask, r.retcode if r else None, PB_LO, PB_HI, tot))
                if r and r.retcode == 10009: last_t = time.time(); st["pb_n"] = st.get("pb_n", 0) + 1
"""
t = t.replace(a, b + a, 1)
t = t.replace("MIN_EQ = 2400.0", "PB_LO = 3706.0; PB_HI = 3716.0; PB_MAX = 2\nMIN_EQ = 2400.0", 1)
open(f, "w", encoding="utf-8").write(t)
