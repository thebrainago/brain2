import io, shutil, py_compile, sys
SUF = ".bak_20261207_rate"
def patch(path, edits):
    raw = open(path, "rb").read()
    crlf = b"\r\n" in raw
    s = raw.decode("utf-8").replace("\r\n", "\n")
    shutil.copy2(path, path + SUF)
    for old, new, cnt in edits:
        assert s.count(old) == cnt, (path, old[:50], s.count(old))
        s = s.replace(old, new)
    if crlf: s = s.replace("\n", "\r\n")
    open(path, "wb").write(s.encode("utf-8"))
    py_compile.compile(path, doraise=True, cfile=path + ".pyc_chk")
    import os; os.remove(path + ".pyc_chk")
    print("patched", path)

# fxa_levels: drop NQ (flag file re-enables), cycle 600 -> 900s + jitter
patch(r"C:\GrokWork\fxa\fxa_levels.py", [
 ('R_RATE = 0.04\nCYCLE_SEC = 600\n',
  'import random as _rnd\nif not os.path.exists(r"C:\\GrokWork\\fxa\\ENABLE_NQ"): SPECS.pop("NQ", None)   # 07/12 giam tai Rithmic: US100 ngoai tam; tao file ENABLE_NQ de bat lai\nR_RATE = 0.04\nCYCLE_SEC = 900   # 07/12: 600 -> 900 (giam tai Rithmic)\n', 1),
 ('await asyncio.sleep(max(30, CYCLE_SEC - (time.time() - t0)))',
  'await asyncio.sleep(max(30, CYCLE_SEC - (time.time() - t0)) + _rnd.uniform(0, 60))', 1),
])

# mbo_rec: drop NQ, no idle dead subscription when md=False (backoff+jitter), resubscribe after md comes back
patch(r"C:\GrokWork\mbo_vps\mbo_rec.py", [
 ('import idx_front as F; out += [F.front("ES"), F.front("NQ")]\n    except Exception: out += [("CME", "ESZ6"), ("CME", "NQZ6")]',
  'import idx_front as F; out += [F.front("ES")] + ([F.front("NQ")] if os.path.exists(r"C:\\GrokWork\\mbo_vps\\ENABLE_NQ") else [])   # 07/12: NQ tat (giam tai Rithmic)\n    except Exception: out += [("CME", "ESZ6")]', 1),
 ('    log("SUBSCRIBE %s" % (r.get("error") or "ok"))\n',
  '    log("SUBSCRIBE %s" % (r.get("error") or "ok"))\n    if r.get("error") or g.logged_in is not True:\n        try: await ws.close()\n        except Exception: pass\n        raise RuntimeError("subscribe_failed_or_md_false")   # 07/12: khong ngoi cho voi subscribe chet; backoff co jitter o main()\n    md_lost = None\n', 1),
 ('                g.logged_in = bool((msg.get("data") or {}).get("md")); continue\n',
  '                g.logged_in = bool((msg.get("data") or {}).get("md"))\n                if not g.logged_in and md_lost is None: md_lost = time.time()\n                elif g.logged_in and md_lost is not None:\n                    log("md lost %ds then back -> resubscribe" % (time.time() - md_lost)); return "resub"\n                continue\n', 1),
 ('import asyncio, gzip, json, os, sys, time, ctypes\n', 'import asyncio, gzip, json, os, sys, time, ctypes, random\n', 1),
 ('await asyncio.sleep(back); back = min(back * 2, 300)', 'await asyncio.sleep(back + random.uniform(0, back * 0.3)); back = min(back * 2, 300)', 1),
])

# gc_feed / es_feed: backoff + jitter for retry (30 -> 120s), reset after live subscribe
for p in (r"C:\GrokWork\roll\gc_feed.py", r"C:\GrokWork\roll\es_feed.py"):
    patch(p, [
     ('import asyncio, json, os, struct, sys, time, msvcrt\n', 'import asyncio, json, os, struct, sys, time, msvcrt, random\n', 1),
     ('    while not os.path.exists(STOP):\n        ws = None\n', '    back = 30\n    while not os.path.exists(STOP):\n        ws = None\n', 1),
     ('log("live subscribed " + st)', 'log("live subscribed " + st); back = 30', 1),
     ('        await asyncio.sleep(30)\n    log("STOP")', '        await asyncio.sleep(back + random.uniform(0, 15)); back = min(back * 2, 120)\n    log("STOP")', 1),
    ])
