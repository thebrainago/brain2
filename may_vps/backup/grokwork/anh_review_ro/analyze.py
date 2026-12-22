import MetaTrader5 as mt5, datetime as dt
from collections import defaultdict
mt5.initialize(path=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe")
ai=mt5.account_info()
print("eq",ai.equity,"bal",ai.balance,"margin",ai.margin,"free",ai.margin_free,"lev",ai.leverage,"cur",ai.currency)
for S in ["XAUUSDc","US500c"]:
    mt5.symbol_select(S,True); t=mt5.symbol_info_tick(S)
    if t: print("tick",S,t.bid,t.ask,dt.datetime.utcfromtimestamp(t.time))
for p in mt5.positions_get() or []:
    print("pos",p.symbol,p.ticket,"BUY" if p.type==0 else "SELL",p.volume,p.price_open,p.sl,p.tp,p.magic,round(p.profit,2),round(p.swap,2),dt.datetime.utcfromtimestamp(p.time))
for o in mt5.orders_get() or []:
    print("ord",o.symbol,o.ticket,o.type,o.volume_current,o.price_open,o.sl,o.tp)
now=dt.datetime.now()+dt.timedelta(days=1)
deals=mt5.history_deals_get(now-dt.timedelta(days=60),now) or []
byday=defaultdict(lambda:[0,0,0,0,0]); bysym=defaultdict(lambda:[0,0,0]); bymagic=defaultdict(lambda:[0,0])
dep=0; wins=[];losses=[]
for d in deals:
    if d.type==2: dep+=d.profit; print("balop",dt.datetime.utcfromtimestamp(d.time),d.profit); continue
    if d.entry in (1,3):
        pl=d.profit+d.swap+d.commission
        k=dt.datetime.utcfromtimestamp(d.time).strftime("%m-%d")
        byday[k][0]+=pl; byday[k][1]+=1; byday[k][2]+= (pl>0)
        bysym[d.symbol][0]+=pl; bysym[d.symbol][1]+=1; bysym[d.symbol][2]+=(pl>0)
        bymagic[d.magic][0]+=pl; bymagic[d.magic][1]+=1
        (wins if pl>0 else losses).append(pl)
    if d.entry==0: byday[dt.datetime.utcfromtimestamp(d.time).strftime("%m-%d")][3]+=d.volume
for k in sorted(byday): v=byday[k]; print("day",k,round(v[0],2),"closed",v[1],"win",v[2],"openvol",round(v[3],2))
for k,v in bysym.items(): print("sym",k,round(v[0],2),v[1],v[2])
for k,v in bymagic.items(): print("magic",k,round(v[0],2),v[1])
print("n",len(wins)+len(losses),"wins",len(wins),"sumwin",round(sum(wins),2),"losses",len(losses),"sumloss",round(sum(losses),2),"maxloss",round(min(losses),2) if losses else 0,"maxwin",round(max(wins),2) if wins else 0,"balops",round(dep,2))
mt5.shutdown()
