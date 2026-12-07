p = r"C:\GrokWork\real_dca\real_hedge2.py"
s = open(p, encoding="utf-8").read()
def rep(a, b):
    global s
    assert s.count(a) == 1, a[:60]
    s = s.replace(a, b)
# breakdown entry must still be near/below the broken level, and below the low of the last finished campaign
rep('''def near_support(bid):''', '''BRK_NEAR = 2.0
def breakdown_entry_ok(bid, last_camp_low):
    if bid > BRK_H1 + BRK_NEAR: return False, "bid %.1f da hoi tren muc pha %.0f+%.0f" % (bid, BRK_H1, BRK_NEAR)
    if last_camp_low is not None and bid >= last_camp_low: return False, "bid %.1f chua thung day dot truoc %.1f" % (bid, last_camp_low)
    return True, "ok"

def near_support(bid):''')
# live: campaign low tracking
rep('''    if not mine: st["rev"] = False''', '''    if mine: st["camp_low"] = min(st.get("camp_low") or bid, bid)
    elif st.get("camp_low"):
        st["last_camp_low"] = st.pop("camp_low"); st["last_camp_t"] = time.time()
    if st.get("last_camp_t") and time.time() - st["last_camp_t"] > 12 * 3600: st.pop("last_camp_low", None); st.pop("last_camp_t", None)
    if not mine: st["rev"] = False''')
rep('''        go, why = (True, "pha day: " + bwhy) if bk else (False, bwhy)
        if not bk:''', '''        go, why = (True, "pha day: " + bwhy) if bk else (False, bwhy)
        if bk:
            eo, ew = breakdown_entry_ok(bid, st.get("last_camp_low"))
            if not eo: bk = False; bwhy = bwhy + " nhung " + ew
        if not bk:''')
# sim: same rule
rep('''    shorts = []; closed = []; st = {}; rev = False; last_t = -1e18''', '''    shorts = []; closed = []; st = {}; rev = False; last_t = -1e18; camp_low = None; last_camp_low = None''')
rep('''        if not shorts: rev = False
        h1c''', '''        if shorts: camp_low = min(camp_low or l, l)
        elif camp_low is not None: last_camp_low, camp_low = camp_low, None
        if not shorts: rev = False
        h1c''')
rep('''            if not bk: continue
            st = {}''', '''            if not bk: continue
            if not breakdown_entry_ok(c, last_camp_low)[0]: continue
            st = {}''')
rep("dt.datetime.utcnow()", "dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)")
open(p, "w", encoding="utf-8").write(s); print("patched")