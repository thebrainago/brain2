# -*- coding: utf-8 -*-
import sys, io
src_path, out_path = sys.argv[1], sys.argv[2]
s = io.open(src_path, encoding="utf-8").read()
def rep(old, new, cnt=1):
    global s
    assert s.count(old) == cnt, (old[:60], s.count(old))
    s = s.replace(old, new)

rep('OUT = r"C:\\GrokWork\\common\\trail_pertrade.jsonl"', 'OUT = os.environ.get("HE_TRAIL_OUT") or r"C:\\GrokWork\\common\\trail_pertrade.jsonl"')
rep('period_s=5, comment_re=r"^XL_[BS]#\\d+", status_every_s=300, atr_n=14, err_backoff_s=30)',
    'period_s=5, comment_re=r"^XL_[BS]#\\d+", status_every_s=300, atr_n=14, err_backoff_s=30, systems=None, sl_buf_pts=2)')
rep('NAMES = {', '''DOC_PTS = ("11/12/2026 21:51 VN Anh duyet (t644u) bo REC theo DIEM/USD (brain2 cuoi_tuan/23_QUAN_LY_THEO_DIEM.md): per-system 'systems' trong trail_pertrade: "
           "mode points (arm_pts, dist_pts: don vi GIA, vd vang 5 = 5 USD gia, US500 30 = 30 diem), usd (arm_usd, giveback_usd tren TUNG VI THE, quy ra gia bang volume x tick_value/tick_size), atr (nhu cu). "
           "Khong co 'systems' -> kieu cu (magics + arm_atr/back_atr). SL chi tang, khong bao gio dat/dong o muc lo (SL >= vao + sl_buf_pts x point).")
NAMES = {''')
rep('''            if d != _S["cfg"]: _jl(dict(ev="config", mode=d["mode"], magics=d["magics"], arm_atr=d["arm_atr"], back_atr=d["back_atr"]))''',
    '''            if isinstance(d.get("systems"), dict) and d["systems"]: d["magics"] = [int(k) for k in d["systems"].keys()]
            if d != _S["cfg"]: _jl(dict(ev="config", mode=d["mode"], magics=d["magics"], arm_atr=d["arm_atr"], back_atr=d["back_atr"], systems=d.get("systems")))''')
# _peak: back = khoang cach GIA tuyet doi (khong nhan atr)
rep('rec = dict(peak=None, last=t0, atr0=float(atr), armed=False)', 'rec = dict(peak=None, last=t0, atr0=(float(atr) if atr else None), armed=False)')
rep('rec["peak"] = float(p.sl) + back * atr; rec["armed"] = True', 'rec["peak"] = float(p.sl) + back; rec["armed"] = True')
rep('rec["peak"] = float(p.sl) - back * atr; rec["armed"] = True', 'rec["peak"] = float(p.sl) - back; rec["armed"] = True')
rep('if pre and float(p.sl) > 0 and atr:', 'if pre and float(p.sl) > 0 and back:')
rep('def _peak(m, p, si, side, now_srv, pt, atr, back):   # atr = ATR dong bang (chi dung khi tao ban ghi moi)',
    'def _peak(m, p, si, side, now_srv, pt, atr, back):   # atr = ATR dong bang (chi luu khi tao ban ghi moi, None neu khong phai kieu ATR); back = khoang cach GIA trail')

i = s.index('def tick(c, m, LY):'); j = s.index('if __name__ == "__main__":')
NEW = io.open(sys.argv[3], encoding="utf-8").read()
s = s[:i] + NEW + "\n" + s[j:]
io.open(out_path, "w", encoding="utf-8", newline="\n").write(s)
print("patched ok", len(s))
