import MetaTrader5 as mt5, datetime as dt
mt5.initialize(path=r'C:\Program Files\MetaTrader 5\terminal64.exe')
mt5.symbol_select('JP225m',True)
for tf,n in ((mt5.TIMEFRAME_D1,3),(mt5.TIMEFRAME_M1,2)):
    r=mt5.copy_rates_from_pos('JP225m',tf,0,n)
    print(tf,[(dt.datetime.utcfromtimestamp(x['time']).strftime('%m-%d %H:%M'),x['close'],int(x['spread'])) for x in r] if r is not None else mt5.last_error())
r=mt5.copy_rates_from_pos('JP225m',mt5.TIMEFRAME_M1,0,3000)
import numpy as np
sp=np.array([x['spread'] for x in r]); print('n',len(r),'spread pts(0.1) mean/med/p90/max',sp.mean(),np.median(sp),np.percentile(sp,90),sp.max(), 'last close',r[-1]['close'])
print(mt5.symbol_info('JP225m').swap_long, mt5.symbol_info('JP225m').swap_short)
print('tm',dt.datetime.utcfromtimestamp(mt5.symbol_info('JP225m').time))
mt5.shutdown()
