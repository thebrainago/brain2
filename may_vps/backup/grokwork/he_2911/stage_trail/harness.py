# harness SHADOW cho he_trail moi: chi doc, khong gui lenh (send/close bi vo hieu), ghi vao scratch\
import sys, os, json, time, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
import MetaTrader5 as m
import he_trail as TR, he_layer as LY
c = json.load(open(os.path.join(os.path.dirname(HERE), "he_config.json"), encoding="utf-8"))
SC = os.path.join(HERE, "scratch")
tp = dict(c["trail_pertrade"]); tp["mode"] = "shadow"; tp["status_every_s"] = 30
json.dump(dict(trail_pertrade=tp), open(os.path.join(SC, "cfg.json"), "w"))
TR.CFG = os.path.join(SC, "cfg.json"); TR.OUT = os.path.join(SC, "out.jsonl"); TR.STF = os.path.join(SC, "state.json")
def _no(*a, **k): raise RuntimeError("harness: khong gui lenh")
TR._send_sl = _no; TR._close = _no
EXE = r"C:\Program Files\MetaTrader 5\terminal64.exe"
assert m.initialize(path=EXE, timeout=20000), m.last_error()
a = m.account_info(); assert a.login == int(c["demo_login"]) and a.trade_mode == 0
# kiem tra ATR luc mo cua lenh u13 da dong (mo 10/12 21:48:24 gio VN = 14:48:24 server/UTC)
t_open = int(dt.datetime(2026, 12, 10, 14, 48, 24, tzinfo=dt.timezone.utc).timestamp())
tk = m.symbol_info_tick("US500m")
print("ATR luc mo lenh 5254231646 (log cu: 30.577):", TR.atr_at_open(m, "US500m", t_open, int(tk.time), 14), " ATR hien tai:", LY.atr_h1(m, "US500m", 14))
end = time.time() + float(sys.argv[1])
while time.time() < end:
    TR.tick(c, m, LY); time.sleep(5)
print("xong")
m.shutdown()

