# Tai tick Exness cong khai (ticks.ex2archive.com), doi sang nhi phan (int64 msc, f64 bid, f64 ask) moi thang.
import os, sys, struct, zipfile, urllib.request, io, time
import numpy as np, pandas as pd
OUT = r'E:\exness_ticks'
syms = sys.argv[1].split(',') if len(sys.argv) > 1 else ['US500m']
months = [(y, m) for y in (2025, 2026) for m in range(1, 13) if (y, m) >= (2025, 8) and (y, m) <= (2026, 11)]
os.makedirs(OUT, exist_ok=True)
for s in syms:
    for y, m in months:
        b = os.path.join(OUT, f'{s}_{y}_{m:02d}.bin')
        if os.path.exists(b): continue
        url = f'https://ticks.ex2archive.com/ticks/{s}/{y}/{m:02d}/Exness_{s}_{y}_{m:02d}.zip'
        z = os.path.join(OUT, f'{s}_{y}_{m:02d}.zip')
        for k in range(3):
            try:
                urllib.request.urlretrieve(url, z); break
            except Exception as e:
                print('retry', url, e, flush=True); time.sleep(10)
        else:
            print('FAIL', url, flush=True); continue
        with zipfile.ZipFile(z) as zf:
            with zf.open(zf.namelist()[0]) as f:
                df = pd.read_csv(f, usecols=[2, 3, 4], header=0, names=['ts', 'bid', 'ask'])
        t = pd.to_datetime(df.ts.str.rstrip('Z'), format='%Y-%m-%d %H:%M:%S.%f')
        arr = np.empty(len(df), dtype=[('msc', '<i8'), ('bid', '<f8'), ('ask', '<f8')])
        arr['msc'] = t.values.astype('datetime64[ms]').astype(np.int64)
        arr['bid'] = df.bid.values; arr['ask'] = df.ask.values
        arr = arr[np.argsort(arr['msc'], kind='stable')]
        arr.tofile(b + '.tmp'); os.replace(b + '.tmp', b); os.remove(z)
        print(s, y, m, len(arr), 'spread_med', float(np.median(arr['ask'] - arr['bid'])), flush=True)
print('DONE', flush=True)
