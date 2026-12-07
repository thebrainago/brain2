import MetaTrader5 as mt5, datetime as dt, collections
mt5.initialize(path=r"C:\Program Files\MetaTrader 5\terminal64.exe")
assert mt5.account_info().trade_mode==0
d=mt5.history_deals_get(dt.datetime(2026,8,1),dt.datetime(2026,12,8)) or []
pos={}
for x in d:
    if x.magic<2026112901 or x.magic>2026112999: continue
    p=pos.setdefault(x.position_id,dict(m=x.magic,s=x.symbol,v=0,o=None,c=None))
    if x.entry==0: p["o"]=x.time; p["v"]=x.volume
    elif x.entry in (1,3): p["c"]=x.time
for p in mt5.positions_get() or []:
    if p.position_id if hasattr(p,'position_id') else p.ticket in pos: pass
ev=[]
for k,p in pos.items():
    if p["o"] is None: continue
    ev.append((p["o"],1,p)); ev.append((p["c"] or 2e9,-1,p))
ev.sort(key=lambda e:(e[0],e[1]))
op=[];mx=dict(n=0,sys=0,us=0)
cur=set()
for t,k,p in ev:
    if k==1: cur.add(id(p))
    else: cur.discard(id(p))
    act=[q for q in pos.values() if id(q) in cur]
    mx["n"]=max(mx["n"],len(act)); mx["sys"]=max(mx["sys"],len(set(q["m"] for q in act)))
    mx["us"]=max(mx["us"],round(sum(q["v"] for q in act if q["s"].startswith("US500")),2))
print(len(pos),mx)
mt5.shutdown()
