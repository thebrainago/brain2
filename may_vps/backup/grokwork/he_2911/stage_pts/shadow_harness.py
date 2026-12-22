import sys, os, time, json
STAGE = r"C:\GrokWork\he_2911\stage_pts"; LIVE = r"C:\GrokWork\he_2911"
os.environ["HE_TRAIL_OUT"] = os.path.join(STAGE, "shadow_out.jsonl")
sys.path.insert(0, LIVE); sys.path.insert(0, STAGE)
import he_trail as TR, he_layer as LY, he_cfd as C
assert TR.HERE.lower() == STAGE.lower(), TR.HERE
c = json.load(open(os.path.join(LIVE, "he_config.json"), encoding="utf-8"))
m = C.connect(int(c["demo_login"]), list(c["symbols"].values()))
if m is None: print("MT5 demo not ready:", C._m.get("err")); sys.exit(1)
a = m.account_info(); assert a.login == int(c["demo_login"]) and a.trade_mode == 0
# make order sending impossible in this harness
def _no(*a, **k): raise RuntimeError("order_send blocked in shadow harness")
TR._send_sl = _no; TR._close = _no
for s in c["symbols"].values():
    si = m.symbol_info(s)
    print(s, "contract", si.trade_contract_size, "tick_value", si.trade_tick_value, "tick_value_profit", getattr(si, "trade_tick_value_profit", None), "tick_size", si.trade_tick_size, "point", si.point, "digits", si.digits, "stops_level", si.trade_stops_level)
for p in (m.positions_get() or []):
    if p.magic == 2026112908:
        si = m.symbol_info(p.symbol); upp, src = TR.usd_per_unit(m, si, p)
        formula = p.volume * si.trade_contract_size
        print("u13", p.ticket, "vol", p.volume, "usd/pt", upp, src, "contract*vol", formula, "arm pts", 80/upp, "giveback pts", 10/upp, "float profit", p.profit)
T = float(sys.argv[1]) if len(sys.argv) > 1 else 240
t0 = time.time(); n = 0
while time.time() - t0 < T:
    TR.tick(c, m, LY); n += 1; time.sleep(2)
print("ticks", n, "err_n", TR._S["err_n"])
