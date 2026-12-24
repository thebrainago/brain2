import MetaTrader5 as mt5, pandas as pd, datetime
from pathlib import Path
out = Path(r'C:\GrokWork\vibe_export')
end = datetime.datetime(2027,1,1)
for tag, exe, expect, syms in [('DEMO', r'C:\Program Files\MetaTrader 5\terminal64.exe', __REDACTED_ACCOUNT__, ['XAUUSDm','US500m']), ('REAL', r'C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe', __REDACTED_ACCOUNT__, ['US500c'])]:
    mt5.initialize(path=exe)
    a = mt5.account_info()
    if a is None or a.login != expect:
        print(tag,'mismatch'); mt5.shutdown(); continue
    for s in syms:
        print(tag, s, 'select', mt5.symbol_select(s, True))
        for tfname, tf, st in (('M5', mt5.TIMEFRAME_M5, datetime.datetime(2026,9,1)), ('H1', mt5.TIMEFRAME_H1, datetime.datetime(2025,1,1))):
            fr = mt5.copy_rates_range(s, tf, st, end)
            if fr is None or len(fr)==0:
                fr2 = mt5.copy_rates_from_pos(s, tf, 0, 20000 if tfname=='M5' else 12000)
                if fr2 is None or len(fr2)==0:
                    print(tag, s, tfname, 'none', mt5.last_error()); continue
                fr = fr2
            f = pd.DataFrame(fr); f.to_csv(out / f'{tag}_{s}_{tfname}.csv', index=False)
            print(tag, s, tfname, len(f), pd.to_datetime(f.time, unit='s').min(), pd.to_datetime(f.time, unit='s').max())
    mt5.shutdown()
