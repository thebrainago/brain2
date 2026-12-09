import MetaTrader5 as mt5, datetime as dt
mt5.initialize(path=r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe")
a=mt5.account_info()
if "trial" in (a.server or "").lower(): raise SystemExit("not real")
U=dt.timezone.utc
def t(x): return dt.datetime.fromtimestamp(int(x),U)
for n in ["XAUUSDc","US500c"]:
    r=mt5.copy_rates_from_pos(n,mt5.TIMEFRAME_M5,0,400)
    print("=====",n,"bars",len(r),"first",t(r[0]['time']),"last",t(r[-1]['time']))
    # gaps
    for i in range(1,len(r)):
        if r[i]['time']-r[i-1]['time']>3600: print("  GAP",t(r[i-1]['time']),"->",t(r[i]['time']))
    today=[b for b in r if t(b['time']).date()==dt.date(2026,12,9)]
    if today:
        hi=max(today,key=lambda b:b['high']); lo=min(today,key=lambda b:b['low'])
        print("  TODAY(srv day) O",today[0]['open'],"H",hi['high'],"at",t(hi['time']),"L",lo['low'],"at",t(lo['time']),"C",today[-1]['close'])
    asia=[b for b in today if t(b['time']).hour<7]
    if asia:
        print("  ASIA 00-07UTC (07-14 VN) O",asia[0]['open'],"H",max(b['high'] for b in asia),"L",min(b['low'] for b in asia),"C",asia[-1]['close'])
    eu=[b for b in today if t(b['time']).hour>=7]
    if eu:
        print("  EU from 07UTC (14 VN) O",eu[0]['open'],"H",max(b['high'] for b in eu),"L",min(b['low'] for b in eu),"C",eu[-1]['close'])
    y=[b for b in r if t(b['time']).date()==dt.date(2026,12,8)]
    if y: print("  YDAY 12/08 srv H",max(b['high'] for b in y),"L",min(b['low'] for b in y),"C",y[-1]['close'])
    # ER H1 24
    h=mt5.copy_rates_from_pos(n,mt5.TIMEFRAME_H1,1,26)
    c=[b['close'] for b in h]
    num=abs(c[-1]-c[-25]); den=sum(abs(c[i]-c[i-1]) for i in range(len(c)-24,len(c)))
    print("  ER(H1,24) closed bars", round(num/den,3), "last closed H1", t(h[-1]['time']))
    for b in r[-12:]:
        print("   M5",t(b['time']).strftime("%H:%M UTC"),b['open'],b['high'],b['low'],b['close'])
ps=mt5.positions_get() or []
print("positions",len(ps),"pending",len(mt5.orders_get() or []))
mt5.shutdown()
