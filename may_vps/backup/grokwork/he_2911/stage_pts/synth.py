import sys, os, json, types, time
STAGE = r"C:\GrokWork\he_2911\stage_pts"; LIVE = r"C:\GrokWork\he_2911"
os.environ["HE_TRAIL_OUT"] = os.path.join(STAGE, "synthetic_out.jsonl")
sys.path.insert(0, LIVE); sys.path.insert(0, STAGE)
import he_trail as TR
if os.path.exists(TR.OUT): os.remove(TR.OUT)
TR.STF = os.path.join(STAGE, "state", "synthetic_state.json")
class SI: pass
class P: pass
class Tk:
    def __init__(s, bid, ask, t): s.bid, s.ask, s.time = bid, ask, t
class FakeM:
    TRADE_RETCODE_DONE = 10009; TRADE_RETCODE_PLACED = 10008; ORDER_TYPE_BUY = 0; ORDER_TYPE_SELL = 1; TIMEFRAME_M1 = 1; TIMEFRAME_H1 = 16385; TRADE_ACTION_SLTP = 6
    def __init__(s): s.pos = []; s.tick = {}
    def positions_get(s): return s.pos
    def symbol_info(s, sym):
        i = SI(); i.point = 0.01 if sym == "XAUUSDm" else 0.01; i.digits = 2; i.trade_stops_level = 10
        i.trade_contract_size = 100.0 if sym == "XAUUSDm" else 1.0; i.trade_tick_size = 0.01; i.trade_tick_value = 1.0 if sym == "XAUUSDm" else 0.01
        i.trade_tick_value_profit = i.trade_tick_value; return i
    def symbol_info_tick(s, sym): return s.tick[sym]
    def copy_rates_from_pos(s, *a): return None
    def order_calc_profit(s, typ, sym, vol, a, b): return (b - a) * vol * (100.0 if sym == "XAUUSDm" else 1.0)
    def account_info(s): return types.SimpleNamespace(login=1, trade_mode=0)
LY = types.SimpleNamespace(atr_h1=lambda m, s, n: 25.0, demo_ok=lambda c, m: True)
m = FakeM(); now = int(time.time()); c = {"symbols": {"XAU": "XAUUSDm", "US500": "US500m"}}
def pos(tk, magic, typ, sym, vol, op, sl=0.0):
    p = P(); p.ticket = tk; p.magic = magic; p.type = typ; p.symbol = sym; p.volume = vol; p.price_open = op; p.sl = sl; p.tp = 0.0; p.comment = "XL_B#1"; p.time = now - 100; p.profit = 0; return p
m.pos = [pos(1, 2026112908, 0, "US500m", 3.34, 7000.0),   # u13 BUY
         pos(2, 2026112901, 0, "XAUUSDm", 0.05, 4000.0),  # g2 BUY
         pos(3, 2026112911, 1, "US500m", 2.0, 7000.0),    # up1 SELL
         pos(4, 2026112903, 0, "XAUUSDm", 0.10, 4000.0)]  # xs2 BUY -> must be ignored
c_cfg = json.load(open(os.path.join(STAGE, "he_config.json"), encoding="utf-8"))
TR._S["t_start"] = now - 10
def step(us_bid, xau_bid, label):
    m.tick = {"US500m": Tk(us_bid, us_bid + 0.6, now), "XAUUSDm": Tk(xau_bid, xau_bid + 0.3, now)}
    TR._S["last"] = 0; TR._S["cfg_t"] = 0; TR.tick(c, m, LY)
    print(label)
# 1: nothing armed (u13 +23pts=76.8 USD<80, g2 +4.9 <5, up1 sell -23 <30)
step(7023.0, 4004.9, "step1 below arm")
# 2: peak: u13 7040 (+40pts=133.6USD), g2 4010, up1 SELL ask 6960 (-40)
step(7040.0, 4010.0, "step2 arm + peak")
step(7038.0, 4009.5, "step3 small pullback")
m.tick = {"US500m": Tk(6959.4, 6960.0, now), "XAUUSDm": Tk(4009.5, 4009.8, now)}
rec = None
# update sells peak: ask 6960
TR._S["last"] = 0; TR._S["cfg_t"] = 0; TR.tick(c, m, LY)
# 3: u13 drops to 7030 (below tgt ~7037) -> expect close at profit; g2 dives to 3999 (below entry) -> never close at loss
step(7030.0, 3999.0, "step4 drop")
print(open(TR.OUT, encoding="utf-8").read())
