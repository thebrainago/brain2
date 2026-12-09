# read-only export: H1/D1 bars + demo deals (no account id printed)
import MetaTrader5 as mt5, pandas as pd, datetime as dt, sys
ok=mt5.initialize(path=r"C:\Program Files\MetaTrader 5\terminal64.exe")
if not ok: print("init fail", mt5.last_error()); sys.exit(1)
a=mt5.account_info()
if a.trade_mode!=0: print("not demo -> stop"); mt5.shutdown(); sys.exit(1)
for s in ("XAUUSDm","US500m"):
    for tf,nm,cnt in ((mt5.TIMEFRAME_H1,"h1",20000),(mt5.TIMEFRAME_D1,"d1",5000)):
        r=None
        for c in (cnt,15000,10000,8000,5000,3000,2000,1000):
            r=mt5.copy_rates_from_pos(s,tf,0,c)
            if r is not None and len(r): break
        d=pd.DataFrame(r); d.to_csv(f"{s}_{nm}.csv",index=False)
        print(s,nm,len(d),pd.to_datetime(d.time.min(),unit='s'),pd.to_datetime(d.time.max(),unit='s'))
D=mt5.history_deals_get(dt.datetime(2026,11,29),dt.datetime.now()+dt.timedelta(days=1)) or []
df=pd.DataFrame([x._asdict() for x in D])
cols=['time','type','entry','magic','position_id','symbol','volume','price','profit','swap','commission','fee']
df=df[[c for c in cols if c in df.columns]]; df.to_csv("demo_deals.csv",index=False)
print("deals",len(df)); print(df[df.entry==1].groupby('magic').profit.agg(['count','sum']).round(1))
mt5.shutdown()


