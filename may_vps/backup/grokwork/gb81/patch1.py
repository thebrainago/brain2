
import io, re, json
P = r"C:\GrokWork\he_2911\he_trail.py"
s = open(P, encoding="utf-8", newline="").read()
assert "\r\n" not in s
def rep(old, new, cnt=1):
    global s
    n = s.count(old); assert n == cnt, (n, old[:80])
    s = s.replace(old, new)

# 1) basket guard helpers, inserted before dry_status
rep('''def dry_status(cf):''', '''BASKET_GUARD = (2026112902, 2026112908)   # x1, u13: ro nhieu tang (GB-81, Anh duyet "Sua" 22/12/2026)

def basket_guard_ok(magic, n_basket, pnl_basket):
    """Thuan tuy (test duoc). Voi tang ro XL_ cua x1/u13: chi trail TUNG tang khi ro con dung 1 lenh, hoac tong lai/lo tha noi cua ro > 0.
    He khac: luon cho phep."""
    if int(magic) not in BASKET_GUARD: return True
    return int(n_basket) == 1 or float(pnl_basket) > 0

def _basket_stats(ps):
    """{magic: (so lenh mo cung magic+symbol, tong profit+swap)} tren TAT CA vi the (ke ca tang, hedge, khoa cuoi tuan)."""
    out = {}
    for q in ps:
        k = (int(q.magic), q.symbol)
        n, f = out.get(k, (0, 0.0))
        out[k] = (n + 1, f + float(q.profit) + float(getattr(q, "swap", 0.0) or 0.0))
    return out

def dry_status(cf):''')

rep('''    cand = [p for p in ps if int(p.magic) in mags and p.symbol in c["symbols"].values() and rx.match(p.comment or "")]
''', '''    cand = [p for p in ps if int(p.magic) in mags and p.symbol in c["symbols"].values() and rx.match(p.comment or "")]
    bstat = _basket_stats(ps)
''')

rep('''            fav_ref = best0 if str(cf.get("arm_source", "current")).lower() == "peak" else cur_fav   # peak: dinh loi tu luc mo (nen M1 + tick); current: loi hien tai (cu)
''', '''            arm_src = str(sc.get("arm_source") or cf.get("arm_source", "current")).lower()   # GB-81: arm_source rieng tung he (neu co), khong thi dung chung
            fav_ref = best0 if arm_src == "peak" else cur_fav   # peak: dinh loi tu luc mo (nen M1 + tick); current: loi hien tai (cu)
''')

rep('''            rows.append(row)
            if not armed or act is None: continue
''', '''            bn, bp = bstat.get((int(p.magic), p.symbol), (1, 0.0))
            g_ok = basket_guard_ok(p.magic, bn, bp)
            row["ro_n"] = bn; row["ro_pnl"] = round(bp, 2); row["guard_ok"] = g_ok
            rows.append(row)
            if not g_ok:                                   # GB-81: ro >= 2 lenh va tong ro <= 0 -> khong trail/dong tung tang
                if armed and act is not None and _S["lastlog"].get(("g", p.ticket)) != "skip":
                    _S["lastlog"][("g", p.ticket)] = "skip"; _jl(dict(ev="skip_basket_guard", act_bo_qua=act, **row))
                continue
            _S["lastlog"].pop(("g", p.ticket), None)
            if not armed or act is None: continue
''')

rep('''    print("he_trail logic OK")''', '''    # --- bo test GB-81 23/12/2026: guard ro
    assert basket_guard_ok(2026112908, 1, -200.0) is True       # ro con 1 lenh -> van trail
    assert basket_guard_ok(2026112908, 3, -50.0) is False      # ro 3 lenh, tong am -> bo qua
    assert basket_guard_ok(2026112908, 3, 0.0) is False
    assert basket_guard_ok(2026112902, 2, 5.0) is True        # ro 2 lenh, tong duong -> trail
    assert basket_guard_ok(2026112909, 3, -50.0) is True       # u12 khong thuoc guard
    print("he_trail logic OK")''')
open(P, "w", encoding="utf-8", newline="").write(s)
print("he_trail patched")

C = r"C:\GrokWork\he_2911\he_config.json"
raw = open(C, encoding="utf-8-sig", newline="").read()
c = json.loads(raw)
tp = c["trail_pertrade"]
u = tp["systems"]["2026112908"]
print("u13 before", u, "arm_source", tp["arm_source"])
assert u["giveback_usd"] == 10
u["giveback_usd"] = 30
u["arm_source"] = "current"
# keep formatting: detect indent
ind = 4 if "\n    \"" in raw else 2
out = json.dumps(c, ensure_ascii=False, indent=ind)
if raw.endswith("\n"): out += "\n"
open(C, "w", encoding="utf-8", newline="").write(out)
print("u13 after", u)

L = r"C:\GrokWork\he_2911\he_lots.json"
raw = open(L, encoding="utf-8-sig", newline="").read()
l = json.loads(raw)
print("xs2 before", l["lots"]["xs2"])
l["lots"]["xs2"] = 0.09
if "xs2" in l.get("chi_tiet", {}): l["chi_tiet"]["xs2"]["lot"] = 0.09
ind = 1 if "\n \"" in raw else 2
out = json.dumps(l, ensure_ascii=False, indent=ind)
if raw.endswith("\n"): out += "\n"
open(L, "w", encoding="utf-8", newline="").write(out)

