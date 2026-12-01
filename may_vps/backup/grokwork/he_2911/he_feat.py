# -*- coding: utf-8 -*-
"""he_feat.py - doc TickDb Fxaurum (CHI DOC) theo kieu TANG DAN de tiet kiem RAM tren VPS 4 GB.
Dung NGUYEN VAN se_feat.process / _merge_minutes (dac trung giong backtest). Khac se_feat.MinuteFeed:
- doc file .tick theo khoi (CHUNK ban ghi), chi doc phan moi them cua file dang ghi;
- moi khoi mang theo ban ghi cua phut cuoi (chua dong) sang khoi sau, nen moi phut luon duoc tinh tren du tick.
Khong ghi vao TickDb.
TickDb tren VPS chi duoc Fxaurum ghi ra dia theo dot (~25 phut/lan) -> phan sau tick cuoi cua TickDb duoc bu bang
file scid live cua gc_feed/es_feed (C:\\GrokWork\\feeds\\<HD>.<SAN>.scid, record 40 byte, gia x10 GC / x100 ES, cung nguon Rithmic).
Chi DOC file scid."""
import os, glob, struct, numpy as np, pandas as pd
import se_feat as F
HDR = 32; REC = F.DT.itemsize  # 37
CHUNK = 150_000
EPOCH_US = 2209161600 * 1000000
SCID = np.dtype([('t', '<i8'), ('o', '<f4'), ('h', '<f4'), ('l', '<f4'), ('c', '<f4'), ('nt', '<u4'), ('v', '<u4'), ('bv', '<u4'), ('av', '<u4')])
SCID_DIV = {'COMEX': 10.0, 'CME': 100.0}
FEED_DIR = r"C:\GrokWork\feeds"

def scid_path(sym, feed_dir=None):
    ex, hd = sym.split('.', 1)
    return os.path.join(feed_dir or FEED_DIR, "%s.%s.scid" % (hd, ex)), SCID_DIV.get(ex, 10.0)

def read_scid_from(fn, div, from_ms):
    """Ban ghi scid co ts >= from_ms (tim nhi phan), doi sang dtype TickDb (sd 66 mua / 83 ban, id = so thu tu ban ghi)."""
    if not os.path.exists(fn): return None
    sz = os.path.getsize(fn); n = (sz - 56) // 40
    if n <= 0: return None
    target = int(from_ms) * 1000 + EPOCH_US
    with open(fn, 'rb') as fh:
        def t_at(i):
            fh.seek(56 + i * 40); return struct.unpack('<q', fh.read(8))[0]
        if t_at(0) > target: return None          # scid khong phu tu moc cat -> khong bu (tranh lo hong)
        lo, hi = 0, n
        while lo < hi:
            mid = (lo + hi) // 2
            if t_at(mid) < target: lo = mid + 1
            else: hi = mid
        fh.seek(56 + lo * 40); b = fh.read((n - lo) * 40)
    r = np.frombuffer(b, dtype=SCID, count=len(b) // 40)
    a = np.zeros(len(r), F.DT)
    a['ts'] = (r['t'] - EPOCH_US) // 1000
    a['px'] = np.round(r['c'].astype('f8') / div, 4)
    a['q'] = r['v']
    a['sd'] = np.where(r['h'] > 0, 66, 83)
    a['id'] = np.arange(lo, lo + len(r), dtype='u8')
    return a

def _proc(sym, a, day):
    if a is None or len(a) == 0: return None
    return F._feat_from_recs(sym, a, day)

class IncFeed:
    def __init__(self, sym, days=10, src=None, feed_dir=None, use_scid=True):
        self.sym = sym; self.days = days; self.dir = os.path.join(src or F.SRC, sym)
        self.scid, self.div = scid_path(sym, feed_dir); self.use_scid = use_scid
        self.tail = None; self.tail_last = None; self.cut = None
        self.day = {}   # day -> dict(M=DataFrame minutes, off=byte offset da doc, carry=np array phut cuoi)
    def files(self):
        return sorted(glob.glob(os.path.join(self.dir, '*.tick')))[-(self.days + 1):]
    def _read(self, fn, off):
        sz = os.path.getsize(fn)
        if off == 0:
            with open(fn, 'rb') as fh:
                if fh.read(4) != b'FXTK': return None, 0
            off = HDR
        n = (sz - off) // REC
        if n <= 0: return np.zeros(0, F.DT), off
        with open(fn, 'rb') as fh:
            fh.seek(off); b = fh.read(n * REC)
        return np.frombuffer(b, dtype=F.DT, count=n).copy(), off + n * REC
    def refresh(self):
        keep = set()
        for fn in self.files():
            day = os.path.basename(fn)[:8]; keep.add(day)
            c = self.day.get(day) or dict(M=None, off=0, carry=np.zeros(0, F.DT), cm=None)
            try:
                a, off = self._read(fn, c['off'])
            except Exception:
                continue
            if a is None or (len(a) == 0 and c['off'] == off): self.day[day] = c; continue
            for s in range(0, max(len(a), 1), CHUNK):
                part = a[s:s + CHUNK]
                rec = np.concatenate([c['carry'], part]) if len(c['carry']) else part
                if len(rec) == 0: continue
                ts = rec['ts'].astype('int64'); last_m = ts.max() // 60000 * 60000
                m = _proc(self.sym, rec, day)
                c['carry'] = rec[ts >= last_m]
                if m is None: continue
                old = c['M']; cm = c.get('cm')
                if old is not None and cm is not None: old = old[old.index != cm]
                c['M'] = pd.concat([old, m]) if old is not None and len(old) else m
                c['cm'] = int(last_m)
            c['off'] = off; self.day[day] = c
        for d in list(self.day):
            if d not in keep: del self.day[d]
        self._tail()
    def tdb_last_ms(self):
        v = [int(c['carry']['ts'].max()) for c in self.day.values() if len(c['carry'])]
        return max(v) if v else None
    def _tail(self):
        self.tail = None; self.tail_last = None; self.cut = None
        t = self.tdb_last_ms()
        if not self.use_scid or t is None: return
        cut = t // 60000 * 60000
        try:
            a = read_scid_from(self.scid, self.div, cut)
        except Exception:
            a = None
        if a is None or len(a) == 0: return
        day = pd.Timestamp(cut, unit='ms', tz='UTC').strftime('%Y%m%d')
        m = _proc(self.sym, a, day)
        if m is None: return
        self.tail = m; self.cut = cut; self.tail_last = int(a['ts'].max())
    def last_tick_ms(self):
        v = [x for x in (self.tdb_last_ms(), self.tail_last) if x]
        return max(v) if v else None
    def first_ms(self):
        v = [int(c['M'].index.min()) for c in self.day.values() if c['M'] is not None and len(c['M'])]
        return min(v) if v else None
    def frame(self):
        fr = [c['M'] for k, c in sorted(self.day.items()) if c['M'] is not None and len(c['M'])]
        if not fr: return None
        if self.tail is not None:
            fr = [x[x.index < self.cut] for x in fr] + [self.tail]
            fr = [x for x in fr if len(x)]
        M = F._merge_minutes(fr); M.index = pd.DatetimeIndex(M.time_utc); return M.drop(columns='time_utc')
