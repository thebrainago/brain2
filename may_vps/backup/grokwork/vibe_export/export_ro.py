import MetaTrader5 as mt5, pandas as pd, datetime, json, sys
from pathlib import Path
out = Path(r'C:\GrokWork\vibe_export')
start = datetime.datetime(2025, 1, 1)
end = datetime.datetime(2027, 1, 1)
jobs = [
  ('REAL', r'C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe', __REDACTED_ACCOUNT__),
  ('DEMO', r'C:\Program Files\MetaTrader 5\terminal64.exe', __REDACTED_ACCOUNT__),
]
for tag, exe, expect in jobs:
    ok = mt5.initialize(path=exe)
    a = mt5.account_info()
    print(tag, 'init', ok, 'login_match', a is not None and a.login == expect, 'server', a.server if a else None, 'currency', a.currency if a else None, 'balance', a.balance if a else None, 'equity', a.equity if a else None)
    if not ok or a is None or a.login != expect:
        mt5.shutdown(); print(tag, 'SKIP'); continue
    deals = mt5.history_deals_get(start, end) or []
    orders = mt5.history_orders_get(start, end) or []
    pos = mt5.positions_get() or []
    dd = pd.DataFrame([d._asdict() for d in deals])
    oo = pd.DataFrame([o._asdict() for o in orders])
    pp = pd.DataFrame([p._asdict() for p in pos])
    dd.to_csv(out / f'{tag}_deals.csv', index=False, encoding='utf-8')
    oo.to_csv(out / f'{tag}_orders.csv', index=False, encoding='utf-8')
    pp.to_csv(out / f'{tag}_positions.csv', index=False, encoding='utf-8')
    print(tag, 'deals', len(dd), 'orders', len(oo), 'open_pos', len(pp))
    if len(dd):
        t = pd.to_datetime(dd.time, unit='s')
        print(tag, 'range', t.min(), t.max(), 'symbols', dict(dd.symbol.value_counts()))
    syms = set(dd.symbol.unique()) if len(dd) else set()
    syms = {s for s in syms if s}
    for s in sorted(syms):
        mt5.symbol_select(s, True)
        info = mt5.symbol_info(s)
        if info: print(tag, s, 'contract', info.trade_contract_size, 'digits', info.digits, 'profit_ccy', info.currency_profit)
        for tfname, tf in (('M5', mt5.TIMEFRAME_M5), ('H1', mt5.TIMEFRAME_H1), ('D1', mt5.TIMEFRAME_D1)):
            fr = mt5.copy_rates_range(s, tf, start if tfname != 'M5' else datetime.datetime(2026, 9, 1), end)
            if fr is None or len(fr) == 0:
                print(tag, s, tfname, 'none', mt5.last_error()); continue
            f = pd.DataFrame(fr)
            f.to_csv(out / f'{tag}_{s}_{tfname}.csv', index=False)
            print(tag, s, tfname, len(f), pd.to_datetime(f.time, unit='s').min(), pd.to_datetime(f.time, unit='s').max())
    mt5.shutdown()
