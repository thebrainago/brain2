"""Tai du lieu ngoai (cong khai) vao /workspace/gex_bt/data. Khong commit du lieu."""
import json, pandas as pd, yfinance as yf, urllib.request, os
D='/workspace/gex_bt/data'; os.makedirs(D,exist_ok=True)
# 1) gex-levels.com ES daily levels (free page asset)
t=urllib.request.urlopen('https://gex-levels.com/assets/es-history.js?v=hx1').read().decode()
j=json.loads(t[t.index('{'):t.rindex('}')+1])
lv=pd.DataFrame(j['rows'],columns=j['columns']); lv['date']=pd.to_datetime(lv['date']); lv.to_csv(f'{D}/es_levels_daily.csv',index=False)
# 2) price
def dl(t,name,**kw):
    d=yf.download(t,progress=False,auto_adjust=False,**kw)
    d.columns=[c[0].lower() for c in d.columns]; d.to_csv(f'{D}/{name}.csv'); return d
dl('ES=F','es_d',period='max',interval='1d'); dl('^GSPC','spx_d',period='max',interval='1d'); dl('^VIX','vix_d',period='max',interval='1d')
dl('GC=F','gc_d',period='max',interval='1d'); dl('^GSPC','spx_1h',period='730d',interval='1h'); dl('ES=F','es_1h',period='730d',interval='1h')
dl('GC=F','gc_1h',period='730d',interval='1h'); dl('ES=F','es_5m',period='60d',interval='5m'); dl('GC=F','gc_5m',period='60d',interval='5m')
print('ok')
