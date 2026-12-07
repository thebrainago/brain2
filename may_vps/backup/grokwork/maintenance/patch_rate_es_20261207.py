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

patch(r"C:\GrokWork\roll\es_feed.py", [
 ('import asyncio, json, os, struct, sys, time, msvcrt\n', 'import asyncio, json, os, struct, sys, time, msvcrt, random\n', 1),
 ('    troll = time.time()\n    while not os.path.exists(STOP):\n', '    troll = time.time(); back = 30\n    while not os.path.exists(STOP):\n', 1),
 ('log("live subscribed " + st)', 'log("live subscribed " + st); back = 30', 1),
 ('        await asyncio.sleep(30)\n    log("STOP")', '        await asyncio.sleep(back + random.uniform(0, 15)); back = min(back * 2, 120)\n    log("STOP")', 1),
])
