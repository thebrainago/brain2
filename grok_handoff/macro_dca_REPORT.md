# Vol-scaled DCA / TP (t219u part B)

Updated: 2026-11-29 17:10 ICT

## Setup
- Data: Yahoo daily OHLC GC=F and ^GSPC, 2010-01-04 .. 2026-11-27. Not Exness CFD (basis caveat).
- Path: pessimistic daily (Low then High), gap exits at open. **No M5** (Dukascopy not downloaded). Same-day fills/stops can be slightly pessimistic vs real path.
- Style: always-long baskets, shared planned floor = first − (max_layers−1)×step − 1×step = first − (max_layers)×step, TP = average + 1.5–2.5×step, cap 3–5 layers, time stop 10 sessions, then restart next open.
- IS 2010–2019 chooses the grid; report OOS 2020-01-01 .. 2026-11-27 of the IS winners (not re-picked on OOS).
- Lots PRIMARY: gold 0.01 lot = 0.01 oz (HANDOFF: 1.00 lot cent = 1 oz) → $1/oz = $0.01/layer. SPX 0.10 lot = $0.001/point (HANDOFF 1.00 lot = $0.01/pt). If the contract is instead 1 oz / $0.10 per point, multiply USD by 100.
- Account 100 USD. A 20 USD equity cap almost never binds under PRIMARY lots (full-zone gold risk ≈ 0.15×step USD). The relevant stop is the **price floor**. p_total_loss = 0.0% in every IS-winner below.
- Always-long in the 2020–2026 gold/SPX bulls inflates absolute PnL. Use this to **compare spacing methods**, not as proof of a standalone edge.

## Gold OOS, IS-chosen winners

| Method | OOS n | Win% | avg R | sum USD prim. | max DD | p_stop | p_TP |
|---|---:|---:|---:|---:|---:|---:|---:|
| EDR 0.5×, L5, TP 1.5× | 908 | 91.63 | 0.110 | +203.80 | −24.01 | 8.04 | 91.41 |
| ATR 0.5×, L5, TP 1.5× | 549 | 87.43 | 0.068 | +101.95 | −33.33 | 9.29 | 85.97 |
| Fixed $25, L5, TP $50 | 441 | 78.00 | 0.049 | +81.68 | −41.50 | 13.38 | 69.39 |

Vol-scaled beats fixed on win rate, R, total, and drawdown. Fixed $25 is too tight in high GVZ (OOS high: p_stop 22.5%, avg +0.03 USD) and too wide in low vol (50% time-stop on IS).

Recommended formula: **step = 0.5 × ATR(14)** (or 0.5 × EDR, EDR = price×GVZ/100/√252). Max 5 layers. TP = 1.5×step from average. Total stop = first entry − 5×step.

## Gold rule table (USD on XAUUSD / GC)

Typical OOS average step from ATR 0.5× L5 (EDR 0.5× in parentheses):

| Regime | Condition | DCA step | Max layers | TP | Total stop from 1st entry |
|---|---|---:|---:|---:|---:|
| Low | GVZ < 15 | 11 (8) | 5 | 16 (12) | 53 (41) |
| Normal | 15 ≤ GVZ < 25 | 19 (14) | 5 | 29 (22) | 96 (72) |
| High | GVZ ≥ 25 | 49 (37) | 5 | 73 (56) | 245 (186) |

After 27/11/2026 close: GC 3668.5, ATR14 116.8, GVZ 35.84 (high). Next step ≈ **58 USD (ATR)** or **41 USD (EDR)**. TP ≈ 87 / 62. Floor ≈ 292 / 207 below first entry. Planned PRIMARY risk ≈ 7–9 USD if all 5 layers fill.

## SPX OOS, IS-chosen winners

| Method | OOS n | Win% | avg R | sum USD prim. | max DD | p_stop | p_TP |
|---|---:|---:|---:|---:|---:|---:|---:|
| EDR 0.5×, L5, TP 1.5× | 587 | 88.25 | 0.080 | +23.64 | −1.59 | 10.90 | 88.07 |
| Fixed 20 pts, L5, TP 30 | 1008 | 87.10 | 0.064 | +19.24 | −2.21 | 12.80 | 87.10 |
| ATR 0.5×, L5, TP 1.5× | 548 | 87.04 | 0.059 | +16.20 | −2.78 | 12.23 | 86.86 |

EDR 0.5× is the IS and OOS winner, especially in high vol (OOS high sum +19.42 vs weak low-vol). Fixed 20 loses in OOS low vol (avg −0.012 USD, p_stop 19.6%).

## SPX rule table (points on US500 / ES)

From ATR 0.5× (EDR similar):

| Regime | Condition | DCA step | Max layers | TP | Total stop from 1st entry |
|---|---|---:|---:|---:|---:|
| Low | VIX<15, contango, GEX≥0 | 23 | 5 | 34 | 115 |
| Normal | else | 30 | 5 | 45 | 150 |
| High | VIX≥20 or backwardation or GEX<0 | 38 | 5 | 57 | 190 |

After 27/11/2026 close: SPX 7297.49, ATR14 151.8 (elevated after 25/11), VIX ~24–27 (high). Next step ≈ **76 pts (ATR)** or **55 pts (EDR)**. TP ≈ 114 / 82. Floor ≈ 380 / 275 below first.

USD P/L under PRIMARY 0.10 lot=$0.001/pt is tiny; ×100 if 0.10 lot = $0.10/pt.

## Files
- Script: `/workspace/macro_dca/src/run_dca_bt.py`
- Results: `/workspace/macro_dca/results/summary.json`, `grid.csv`, `tops_brief.txt`, `top_oos_trades.json`, `REPORT.md`
