import MetaTrader5 as mt5, json, datetime as dt
mt5.initialize(path=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe")
S="XAUUSDc"; si=mt5.symbol_info(S); t=mt5.symbol_info_tick(S)
print("bid",t.bid,"ask",t.ask,"stops_level",si.trade_stops_level,"fill",si.filling_mode,"digits",si.digits)
log=open(r"C:\GrokWork\common\hedge_1112.jsonl","a",encoding="utf-8")
orders=[("SELL_LIMIT",mt5.ORDER_TYPE_SELL_LIMIT,3663.0,3686.0,3632.0),("SELL_STOP",mt5.ORDER_TYPE_SELL_STOP,3639.0,3666.0,3607.0)]
for name,typ,p,sl,tp in orders:
    if name=="SELL_LIMIT" and p<=t.bid: print("skip limit, price above"); continue
    if name=="SELL_STOP" and p>=t.bid: print("skip stop, price below"); continue
    for fm in (mt5.ORDER_FILLING_RETURN, mt5.ORDER_FILLING_IOC, mt5.ORDER_FILLING_FOK):
        r=mt5.order_send({"action":mt5.TRADE_ACTION_PENDING,"symbol":S,"volume":0.03,"type":typ,"price":p,"sl":sl,"tp":tp,"magic":20261212,"comment":"hedge_"+name,"type_time":mt5.ORDER_TIME_GTC,"type_filling":fm})
        print(name,fm,r.retcode,r.comment,r.order)
        if r.retcode==mt5.TRADE_RETCODE_DONE: break
    log.write(json.dumps({"ts":str(dt.datetime.now()),"name":name,"price":p,"sl":sl,"tp":tp,"ret":r.retcode,"order":r.order})+"\n")
for o in mt5.orders_get(symbol=S) or []: print("ord",o.ticket,o.type,o.volume_current,o.price_open,o.sl,o.tp,o.magic)
mt5.shutdown()
