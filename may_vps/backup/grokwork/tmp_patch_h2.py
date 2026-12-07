f = r"C:\GrokWork\real_dca\real_hedge2.py"
t = open(f, encoding="utf-8").read()
a = "        bk, bwhy = breakdown(h1[-1][3] if h1 else None, [x[3] for x in m15])\n"
assert a in t
b = a + """        import datetime as _dt
        _n = _dt.datetime.now(); _hm = _n.hour * 60 + _n.minute
        if not bk and 20 * 60 + 28 <= _hm <= 22 * 60 + 30 and m5 and m5[-1][3] < 3629.0 and (m5[-1][1] - m5[-1][2]) >= 5.0:
            bk, bwhy = True, "TIN 20:30 M5 dong %.1f < 3629, bien do %.1f" % (m5[-1][3], m5[-1][1] - m5[-1][2]); news_brk = True
"""
t = t.replace(a, b)
t = t.replace("    if not mine:\n        bk, bwhy", "    news_brk = False\n    if not mine:\n        bk, bwhy", 1)
c = "    px = send_sell(lot,"
assert c in t
t = t.replace(c, "    if news_brk and not mine: lot = max(lot, lot_fit(0.02, short_all, buy))\n" + c, 1)
t = t.replace("TRAIL_ARM = 12.0; TRAIL_W = 18.0", "TRAIL_ARM = 12.0; TRAIL_W = 14.0", 1)
open(f, "w", encoding="utf-8").write(t)
