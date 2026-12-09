"""Ham chung: thong ke, hoan vi, Holm. Khong chua du lieu."""
import numpy as np, pandas as pd
RNG = np.random.default_rng(12345)

def pf(x):
    x = np.asarray(x, float)
    g = x[x > 0].sum(); l = -x[x < 0].sum()
    return np.inf if l == 0 and g > 0 else (np.nan if l == 0 else g / l)

def summ(df, col='pnl', date='date'):
    """n, win%, avg, PF; chia 60/40 theo thoi gian."""
    d = df.sort_values(date)
    x = d[col].values; n = len(x)
    out = dict(n=n)
    if n == 0:
        return out
    k = int(round(n * 0.6))
    a, b = x[:k], x[k:]
    out.update(win=(x > 0).mean() * 100, avg=x.mean(), pf=pf(x),
               n1=len(a), avg1=a.mean() if len(a) else np.nan, pf1=pf(a) if len(a) else np.nan,
               n2=len(b), avg2=b.mean() if len(b) else np.nan, pf2=pf(b) if len(b) else np.nan)
    return out

def perm_pool(pool, k, obs, iters=10000, alt='greater'):
    """H0: tap con k su kien lay ngau nhien tu 'pool' (placebo). Thong ke = trung binh."""
    pool = np.asarray(pool, float)
    if k == 0 or len(pool) < k: return np.nan
    m = np.array([pool[RNG.integers(0, len(pool), k)].mean() for _ in range(iters)])
    return pval(m, obs, alt)

def pval(null, obs, alt):
    null = np.asarray(null)
    if alt == 'greater': return (1 + (null >= obs - 1e-12).sum()) / (len(null) + 1)
    if alt == 'less': return (1 + (null <= obs + 1e-12).sum()) / (len(null) + 1)
    d = abs(obs - null.mean()); return (1 + (np.abs(null - null.mean()) >= d - 1e-12).sum()) / (len(null) + 1)

def signflip(diff, iters=20000, alt='greater'):
    """Kiem dinh cap: lat dau ngau nhien cua chenh lech."""
    diff = np.asarray(diff, float); n = len(diff)
    if n < 5: return np.nan
    s = RNG.choice([-1, 1], size=(iters, n))
    m = (s * diff).mean(axis=1)
    return pval(m, diff.mean(), alt)

def holm(pvals):
    """pvals: dict name->p (bo NaN). Tra ve dict name->p dieu chinh Holm."""
    items = [(k, v) for k, v in pvals.items() if v == v]
    items.sort(key=lambda kv: kv[1]); m = len(items); out = {}; run = 0
    for i, (k, v) in enumerate(items):
        run = max(run, min(1, (m - i) * v)); out[k] = run
    return out

def load_intra(path):
    d = pd.read_csv(path, index_col=0)
    d.index = pd.to_datetime(d.index, utc=True).tz_convert('America/New_York')
    return d[['open', 'high', 'low', 'close']].dropna()

def session_date(idx):
    """Ngay phien futures: 18:00 ET hom truoc -> 17:00 ET."""
    return (idx + pd.Timedelta(hours=6)).tz_localize(None).normalize()
