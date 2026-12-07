import MetaTrader5 as mt5, json, os, re, glob, datetime as dt
F=['trade_contract_size','digits','point','trade_tick_value','trade_tick_size','volume_min','volume_max','volume_step','trade_stops_level','trade_freeze_level','swap_mode','swap_long','swap_short','swap_rollover3days','trade_calc_mode','trade_mode','spread','currency_base','currency_profit','currency_margin','visible','session_deals']
O={}
def info(s):
    d={k:getattr(s,k,None) for k in F}; d['name']=s.name; return d
for tag,path,sfx in (('demo',r'C:\Program Files\MetaTrader 5\terminal64.exe','m'),('real',r'C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe','c')):
    mt5.initialize(path=path); o={}
    allsym=[s.name for s in (mt5.symbols_get() or [])]
    o['match']=[n for n in allsym if re.search(r'JP|NIK|225|USDJPY|US500',n,re.I)]
    o['n_symbols']=len(allsym)
    o['info']={}
    for n in ['JP225'+sfx,'US500'+sfx,'USDJPY'+sfx]:
        if mt5.symbol_info(n) is None: o['info'][n]=None; continue
        mt5.symbol_select(n,True); s=mt5.symbol_info(n); o['info'][n]=info(s)
        t=mt5.symbol_info_tick(n); o['info'][n]['bid']=t.bid if t else None; o['info'][n]['ask']=t.ask if t else None
        try: o['info'][n]['margin_1lot']=mt5.order_calc_margin(mt5.ORDER_TYPE_BUY,n,1.0,t.ask)
        except Exception as e: pass
    if tag=='demo':
        now=dt.datetime.now()
        mg=set(p.magic for p in (mt5.positions_get() or []))|set(p.magic for p in (mt5.orders_get() or []))
        hm=set(d.magic for d in (mt5.history_deals_get(now-dt.timedelta(days=120),now+dt.timedelta(days=1)) or []))
        o['magics_open']=sorted(mg); o['magics_hist120']=sorted(m for m in hm if m)
        T=os.path.expandvars(r'%APPDATA%\MetaQuotes\Terminal\D0E8209F77C8CF37AD8BF550E51FF075\MQL5\Files\he2911')
        tm={}
        for f in glob.glob(T+r'\*.tpl'):
            tx=open(f,encoding='utf-16' if open(f,'rb').read(2) in (b'\xff\xfe',b'\xfe\xff') else 'utf-8',errors='ignore').read()
            for m in re.findall(r'InpMagic=(\d+)',tx): tm.setdefault(m,[]).append(os.path.basename(f))
        o['magics_tpl']=tm
        # charts in terminal profile
        o['chart_tpl_dir']=T
    mt5.shutdown(); O[tag]=o
print(json.dumps(O,ensure_ascii=False,indent=0,default=str))
