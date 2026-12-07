import MetaTrader5 as mt5, json, statistics as st, collections, datetime as dt
mt5.initialize(path=r"C:\Program Files\MetaTrader 5\terminal64.exe")
a=mt5.account_info(); print('acct',a.currency,'bal',round(a.balance,1),'eq',round(a.equity,1),'mode',a.trade_mode,'lev',a.leverage)
for s in ('XAUUSDm','US500m'):
    i=mt5.symbol_info(s); t=mt5.symbol_info_tick(s); print(s,'cs',i.trade_contract_size,'vmin',i.volume_min,'step',i.volume_step,'tickval',i.trade_tick_value,'ticksize',i.trade_tick_size,'prof',i.currency_profit,'bid',t.bid,'spread_pts',i.spread)
H=json.load(open(r"C:\GrokWork\he_2911\he_lots.json",encoding='utf-8')); print('he_lots keys',list(H.keys())); print('lots',json.dumps(H.get('lots')),{k:v for k,v in H.items() if k not in('lots',) and not isinstance(v,(dict,list))})
C=json.load(open(r"C:\GrokWork\he_2911\he_config.json",encoding='utf-8')); print('cfg',{k:C.get(k) for k in('lot_mult','lot_override','lot_ref','capital_ref','risk')})
now=dt.datetime.now(dt.timezone.utc)+dt.timedelta(days=1); fr=now-dt.timedelta(days=16)
D=mt5.history_deals_get(fr,now) or []; print('deals16d',len(D))
ent=[d for d in D if d.entry==mt5.DEAL_ENTRY_IN and d.type in(0,1)]
def mg(d):
    m=d.magic; return str(m) if not (2026112901<=m<=2026112999) else 'r5L_%02d'%(m-2026112900)
cnt=collections.Counter((d.magic) for d in D if d.entry==mt5.DEAL_ENTRY_IN); print('entries by magic',dict(cnt))
for m in (20261214,20261219,20261220):
    x=[d for d in D if d.magic==m]; print('magic',m,'deals',len(x),'pnl',round(sum(d.profit+d.swap+d.commission for d in x),2))
rows=collections.defaultdict(list); lat=collections.defaultdict(list); spr=collections.defaultdict(list)
for d in ent:
    o=mt5.history_orders_get(ticket=d.order)
    if not o: continue
    o=o[0]; t0=o.time_setup_msc
    tk=mt5.copy_ticks_range(d.symbol, dt.datetime.fromtimestamp((t0-300000)/1000,dt.timezone.utc), dt.datetime.fromtimestamp((t0+1500)/1000,dt.timezone.utc), mt5.COPY_TICKS_ALL)
    if tk is None or len(tk)==0: continue
    prev=[x for x in tk if x['time_msc']<=t0]
    if not prev: continue
    x=prev[-1]; ref=x['ask'] if d.type==0 else x['bid']; slip=(d.price-ref) if d.type==0 else (ref-d.price)
    k=d.symbol; rows[k].append(slip); lat[k].append(d.time_msc-t0); spr[k].append(x['ask']-x['bid'])
    rows[mg(d)].append(slip)
for k,v in rows.items():
    if len(v)>=1: print('SLIP',k,'n',len(v),'mean %.3f med %.3f p90 %.3f max %.2f'%(st.mean(v),st.median(v),sorted(v)[int(.9*(len(v)-1))],max(v)),('lat_ms_med %d spread_med %.3f'%(st.median(lat[k]),st.median(spr[k])) if k in lat else ''))
mt5.shutdown()
