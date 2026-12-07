import MetaTrader5 as mt5, json, statistics as st, collections, datetime as dt, re, os
OUT={}
F=['trade_contract_size','digits','point','trade_tick_value','trade_tick_value_profit','trade_tick_value_loss','trade_tick_size','volume_min','volume_max','volume_step','trade_stops_level','trade_freeze_level','swap_mode','swap_long','swap_short','swap_rollover3days','margin_initial','margin_maintenance','trade_calc_mode','trade_mode','spread','spread_float','currency_base','currency_profit','currency_margin','path']
def q(a,p): 
    s=sorted(a); return s[min(len(s)-1,int(p*(len(s)-1)))] if s else None
def sess(h): return 'Asia' if h<7 else 'EU' if h<13 else 'US' if h<21 else 'Late'
def run(tag,path,syms,days_rates=6,days_deals=60):
    o={}; ok=mt5.initialize(path=path); a=mt5.account_info(); o['account']=dict(currency=a.currency,leverage=a.leverage,trade_mode=a.trade_mode,balance_class=('cent' if 'cent' in (a.company or '').lower() else None)); o['symbols']={}
    now=dt.datetime.now(dt.timezone.utc)
    for s in syms:
        mt5.symbol_select(s,True); i=mt5.symbol_info(s)
        if i is None: o['symbols'][s]=None; continue
        d={k:getattr(i,k,None) for k in F}; d['margin_1lot_buy']=mt5.order_calc_margin(mt5.ORDER_TYPE_BUY,s,1.0,i.ask or 1.0) if i.ask else None; d['margin_min_lot_buy']=mt5.order_calc_margin(mt5.ORDER_TYPE_BUY,s,i.volume_min,i.ask) if i.ask else None
        t=mt5.symbol_info_tick(s); d['bid']=t.bid if t else None; d['ask']=t.ask if t else None
        rt=mt5.copy_rates_range(s,mt5.TIMEFRAME_M1,now-dt.timedelta(days=days_rates),now)
        sp=collections.defaultdict(list)
        if rt is not None:
            for r in rt:
                if r['spread']>0 and r['tick_volume']>0: sp[sess(dt.datetime.fromtimestamp(int(r['time']),dt.timezone.utc).hour)].append(r['spread']*i.point)
        d['spread_price']={k:dict(n=len(v),mean=round(st.mean(v),4),med=round(st.median(v),4),p90=round(q(v,.9),4),max=round(max(v),4)) for k,v in sp.items()}
        allv=[x for v in sp.values() for x in v]
        if allv: d['spread_price']['ALL']=dict(n=len(allv),mean=round(st.mean(allv),4),med=round(st.median(allv),4),p90=round(q(allv,.9),4))
        o['symbols'][s]=d
    D=mt5.history_deals_get(now-dt.timedelta(days=days_deals),now+dt.timedelta(days=1)) or []
    ex={}
    for s in syms:
        De=[x for x in D if x.symbol==s]; ent=[x for x in De if x.entry==mt5.DEAL_ENTRY_IN and x.type in(0,1)]
        vol=sum(x.volume for x in De if x.entry in(0,1)); comm=sum(x.commission for x in De); fee=sum(getattr(x,'fee',0) for x in De)
        e=dict(deals=len(De),entries=len(ent),lots_traded=round(vol,2),commission_total=round(comm,4),fee_total=round(fee,4),commission_per_lot=round(comm/vol,4) if vol else None,swap_total=round(sum(x.swap for x in De),3))
        sl=[];sprd=[];lat=[];lotsn=collections.Counter()
        i=mt5.symbol_info(s)
        for x in ent[-120:]:
            oo=mt5.history_orders_get(ticket=x.order)
            if not oo: continue
            oo=oo[0]; t0=oo.time_setup_msc
            tk=mt5.copy_ticks_range(s,dt.datetime.fromtimestamp((t0-300000)/1000,dt.timezone.utc),dt.datetime.fromtimestamp((t0+1500)/1000,dt.timezone.utc),mt5.COPY_TICKS_ALL)
            if tk is None or len(tk)==0: continue
            pv=[y for y in tk if y['time_msc']<=t0]
            if not pv: continue
            y=pv[-1]; ref=y['ask'] if x.type==0 else y['bid']; sl.append((x.price-ref) if x.type==0 else (ref-x.price)); sprd.append(y['ask']-y['bid']); lat.append(x.time_msc-t0)
            req=oo.price_open if oo.price_open else None
        if sl: e.update(n_meas=len(sl),slip_mean=round(st.mean(sl),4),slip_med=round(st.median(sl),4),slip_p90=round(q(sl,.9),4),slip_max=round(max(sl),4),slip_pos_share=round(sum(1 for v in sl if v>1e-9)/len(sl),3),spread_entry_mean=round(st.mean(sprd),4),spread_entry_med=round(st.median(sprd),4),spread_entry_p90=round(q(sprd,.9),4),latency_ms_med=int(st.median(lat)))
        ex[s]=e
    o['exec']=ex; mt5.shutdown(); return o
OUT['demo']=run('demo',r'C:\Program Files\MetaTrader 5\terminal64.exe',['XAUUSDm','US500m'],6,16)
OUT['real']=run('real',r'C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe',['XAUUSDc','US500c'],6,60)
G=r'C:\GrokWork\he_2911'; H=json.load(open(G+r'\he_lots.json',encoding='utf-8')); C=json.load(open(G+r'\he_config.json',encoding='utf-8'))
OUT['cfg']=dict(lots=H.get('lots'),lot_mult=H.get('lot_mult'),lot_ref_balance=H.get('lot_ref_balance'),lot_override=C.get('lot_override'),layer=C.get('layer'),symbols=C.get('symbols'))
T=os.path.expandvars(r'%APPDATA%\MetaQuotes\Terminal\D0E8209F77C8CF37AD8BF550E51FF075\MQL5\Files\he2911'); tp={}
for n in ('ea13','v19','ibs','ibs_xau'):
    x=open(T+'\\'+n+'.tpl',encoding='utf-8',errors='ignore').read().replace('\x00',''); m=re.search(r'symbol=(\S+).*?period_type=(\d).*?period_size=(\d+)',x,re.S); inp=re.search(r'<inputs>(.*?)</inputs>',x,re.S)
    tp[n]=dict(symbol=m.group(1) if m else None,tf=(m.group(2),m.group(3)) if m else None,inputs=[l.strip() for l in inp.group(1).split() if '=' in l] if inp else [])
OUT['eas']=tp
open(r'C:\GrokWork\tmp_params.json','w').write(json.dumps(OUT))
print(json.dumps(OUT,separators=(',',':')))
