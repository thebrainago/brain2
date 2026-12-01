# -*- coding: utf-8 -*-
"""he_feat.py - doc TickDb Fxaurum (CHI DOC) theo kieu TANG DAN de tiet kiem RAM tren VPS 4 GB.
Dung NGUYEN VAN se_feat.process / _merge_minutes (dac trung giong backtest). Khac se_feat.MinuteFeed:
- doc file .tick theo khoi (CHUNK ban ghi), chi doc phan moi them cua file dang ghi;
- moi khoi mang theo ban ghi cua phut cuoi (chua dong) sang khoi sau, nen moi phut luon duoc tinh tren du tick.
Khong ghi vao TickDb."""
import os, glob, numpy as np, pandas as pd
import se_feat as F
HDR = 32; REC = F.DT.itemsize  # 37
CHUNK = 150_000

def _proc(sym, a, day):
    if a is None or len(a) == 0: return None
    return F._feat_from_recs(sym, a, day)

class IncFeed:
    def __init__(self, sym, days=10, src=None):
        self.sym = sym; self.days = days; self.dir = os.path.join(src or F.SRC, sym)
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
    def last_tick_ms(self):
        v = [int(c['carry']['ts'].max()) for c in self.day.values() if len(c['carry'])]
        return max(v) if v else None
    def first_ms(self):
        v = [int(c['M'].index.min()) for c in self.day.values() if c['M'] is not None and len(c['M'])]
        return min(v) if v else None
    def frame(self):
        fr = [c['M'] for k, c in sorted(self.day.items()) if c['M'] is not None and len(c['M'])]
        if not fr: return None
        M = F._merge_minutes(fr); M.index = pd.DatetimeIndex(M.time_utc); return M.drop(columns='time_utc')
