# Macro bias backtest
Generated: 2026-11-29 16:48:08 ICT
Prices: GC=F and ^GSPC daily OHLC (Yahoo v8), 2010-01-04 to 2026-11-27.
IS: 2010-01-01 .. 2019-12-31. OOS: 2020-01-01 .. 2026-11-27.
Lags: FRED yields/USD +1 session; COT available Friday of report week (Tue data); GLD tonnes +1 session (published 06:30 ET next day); DIX/GEX conservative +1 session; VIX/VIX3M/GVZ lag 0 at close.
Keep rule (pre-registered): OOS n_active>=80 (1d) or 40 (5d); OOS strategy mean>0 and same sign as IS; OOS bootstrap p<0.10 or |t|>=1.65. Correlated signals (|r|>=0.60) drop the weaker OOS t.

## Directional gold (next day / next week)
- real_yield_5d [gold 1d]: IS hit 50.63% (base 51.21%, n=2368, mean 0.77 bp, t=0.40, p=0.684) | OOS hit 49.37% (base 54.26%, n=1661, mean -0.50 bp, t=-0.17, p=0.855, years+ 4/7) | DROP — IS/OOS sign flip; OOS mean<=0; OOS not sig (p=0.855, t=-0.17)
- real_yield_5d [gold 5d]: IS hit 48.86% (base 53.32%, n=2368, mean -0.77 bp, t=-0.18, p=0.849) | OOS hit 50.27% (base 56.92%, n=1657, mean 6.24 bp, t=1.00, p=0.319, years+ 5/7) | DROP — IS/OOS sign flip; OOS not sig (p=0.319, t=1.00)
- usd_5d [gold 1d]: IS hit 50.86% (base 51.21%, n=2507, mean 0.18 bp, t=0.09, p=0.903) | OOS hit 49.94% (base 54.26%, n=1738, mean 0.49 bp, t=0.17, p=0.868, years+ 3/7) | DROP — OOS not sig (p=0.868, t=0.17)
- usd_5d [gold 5d]: IS hit 47.35% (base 53.32%, n=2507, mean -11.87 bp, t=-2.76, p=0.006) | OOS hit 48.62% (base 56.92%, n=1734, mean -6.74 bp, t=-1.06, p=0.284, years+ 2/7) | DROP — OOS mean<=0; OOS not sig (p=0.284, t=-1.06)
- breakeven_5d [gold 1d]: IS hit 49.20% (base 51.21%, n=2307, mean -1.69 bp, t=-0.88, p=0.358) | OOS hit 48.48% (base 54.26%, n=1617, mean -3.14 bp, t=-1.10, p=0.260, years+ 2/7) | DROP — OOS mean<=0; OOS not sig (p=0.260, t=-1.10)
- breakeven_5d [gold 5d]: IS hit 50.07% (base 53.32%, n=2307, mean 3.11 bp, t=0.75, p=0.448) | OOS hit 51.33% (base 56.92%, n=1613, mean 3.92 bp, t=0.64, p=0.529, years+ 5/7) | DROP — OOS not sig (p=0.529, t=0.64)
- dgs2_5d [gold 1d]: IS hit 50.56% (base 51.21%, n=2302, mean 2.21 bp, t=1.16, p=0.251) | OOS hit 51.20% (base 54.26%, n=1580, mean 4.95 bp, t=1.76, p=0.080, years+ 4/7) | KEEP — survives OOS
- dgs2_5d [gold 5d]: IS hit 51.56% (base 53.32%, n=2302, mean 8.99 bp, t=2.17, p=0.027) | OOS hit 50.38% (base 56.92%, n=1576, mean 7.71 bp, t=1.27, p=0.225, years+ 5/7) | DROP — OOS not sig (p=0.225, t=1.27)
- gld_hold_5d [gold 1d]: IS hit 50.15% (base 51.21%, n=2385, mean 1.56 bp, t=0.81, p=0.438) | OOS hit 50.55% (base 54.26%, n=1713, mean -3.76 bp, t=-1.29, p=0.203, years+ 3/7) | DROP — IS/OOS sign flip; OOS mean<=0; OOS not sig (p=0.203, t=-1.29)
- gld_hold_5d [gold 5d]: IS hit 49.22% (base 53.32%, n=2385, mean 1.84 bp, t=0.44, p=0.655) | OOS hit 50.09% (base 56.92%, n=1709, mean -1.70 bp, t=-0.27, p=0.766, years+ 4/7) | DROP — IS/OOS sign flip; OOS mean<=0; OOS not sig (p=0.766, t=-0.27)
- gld_hold_3d [gold 1d]: IS hit 48.70% (base 51.21%, n=2156, mean -0.08 bp, t=-0.05, p=0.970) | OOS hit 48.95% (base 54.26%, n=1659, mean -6.04 bp, t=-2.10, p=0.035, years+ 1/7) | DROP — OOS mean<=0
- gld_hold_3d [gold 5d]: IS hit 48.52% (base 53.32%, n=2156, mean -0.11 bp, t=-0.03, p=0.977) | OOS hit 48.10% (base 56.92%, n=1655, mean -12.89 bp, t=-2.06, p=0.035, years+ 2/7) | DROP — OOS mean<=0
- cot_mm_follow [gold 1d]: IS hit 48.91% (base 51.21%, n=2513, mean -1.17 bp, t=-0.59, p=0.568) | OOS hit 49.08% (base 54.26%, n=1738, mean -5.61 bp, t=-1.91, p=0.053, years+ 0/7) | DROP — OOS mean<=0
- cot_mm_follow [gold 5d]: IS hit 51.93% (base 53.32%, n=2513, mean 9.34 bp, t=2.17, p=0.033) | OOS hit 49.60% (base 56.92%, n=1734, mean -14.17 bp, t=-2.23, p=0.026, years+ 3/7) | DROP — IS/OOS sign flip; OOS mean<=0
- cot_mm_fade_ext [gold 1d]: IS hit 51.16% (base 51.21%, n=1421, mean 1.35 bp, t=0.92, p=0.369) | OOS hit 50.11% (base 54.26%, n=940, mean 2.29 bp, t=1.09, p=0.259, years+ 6/7) | DROP — OOS not sig (p=0.259, t=1.09)
- cot_mm_fade_ext [gold 5d]: IS hit 51.23% (base 53.32%, n=1421, mean 3.33 bp, t=1.06, p=0.307) | OOS hit 50.53% (base 56.92%, n=940, mean 6.63 bp, t=1.54, p=0.121, years+ 6/7) | DROP — OOS not sig (p=0.121, t=1.54)

## Directional SPX
- dix_gt_45 [spx 1d]: IS hit 48.25% (base 54.85%, n=1399, mean 0.47 bp, t=0.35, p=0.724) | OOS hit 52.31% (base 53.83%, n=1277, mean 3.35 bp, t=1.26, p=0.219, years+ 4/7) | DROP — OOS not sig (p=0.219, t=1.26)
- dix_gt_45 [spx 5d]: IS hit 46.53% (base 60.69%, n=1399, mean 2.95 bp, t=1.02, p=0.321) | OOS hit 54.27% (base 58.93%, n=1275, mean 11.21 bp, t=2.08, p=0.033, years+ 4/7) | KEEP — survives OOS
- es_lev_follow [spx 1d]: IS hit 49.88% (base 54.85%, n=2516, mean -0.90 bp, t=-0.48, p=0.625) | OOS hit 50.55% (base 53.83%, n=1735, mean 0.89 bp, t=0.29, p=0.779, years+ 5/7) | DROP — IS/OOS sign flip; OOS not sig (p=0.779, t=0.29)
- es_lev_follow [spx 5d]: IS hit 49.13% (base 60.69%, n=2516, mean 2.36 bp, t=0.60, p=0.539) | OOS hit 48.01% (base 58.93%, n=1731, mean -3.31 bp, t=-0.53, p=0.593, years+ 3/7) | DROP — IS/OOS sign flip; OOS mean<=0; OOS not sig (p=0.593, t=-0.53)
- es_lev_fade_ext [spx 1d]: IS hit 48.69% (base 54.85%, n=1224, mean 0.70 bp, t=0.54, p=0.594) | OOS hit 47.37% (base 53.83%, n=893, mean -2.97 bp, t=-1.20, p=0.236, years+ 2/7) | DROP — IS/OOS sign flip; OOS mean<=0; OOS not sig (p=0.236, t=-1.20)
- es_lev_fade_ext [spx 5d]: IS hit 47.47% (base 60.69%, n=1224, mean -3.58 bp, t=-1.35, p=0.174) | OOS hit 47.36% (base 58.93%, n=889, mean -11.90 bp, t=-2.35, p=0.024, years+ 1/7) | DROP — OOS mean<=0
- vix_term_contango [spx 1d]: IS hit 53.24% (base 54.85%, n=2515, mean 2.37 bp, t=1.28, p=0.203) | OOS hit 53.43% (base 53.83%, n=1735, mean 3.97 bp, t=1.29, p=0.205, years+ 5/7) | DROP — OOS not sig (p=0.205, t=1.29)
- vix_term_contango [spx 5d]: IS hit 58.37% (base 60.69%, n=2515, mean 9.05 bp, t=2.29, p=0.018) | OOS hit 57.37% (base 58.93%, n=1731, mean 14.55 bp, t=2.35, p=0.017, years+ 6/7) | KEEP — survives OOS
- dgs2_5d [spx 1d]: IS hit 50.65% (base 54.85%, n=2306, mean 2.84 bp, t=1.60, p=0.106) | OOS hit 51.24% (base 53.83%, n=1577, mean 1.33 bp, t=0.45, p=0.641, years+ 4/7) | DROP — OOS not sig (p=0.641, t=0.45)
- dgs2_5d [spx 5d]: IS hit 49.78% (base 60.69%, n=2306, mean 8.24 bp, t=2.19, p=0.025) | OOS hit 50.29% (base 58.93%, n=1573, mean 1.71 bp, t=0.29, p=0.752, years+ 3/7) | DROP — OOS not sig (p=0.752, t=0.29)
- usd_5d [spx 1d]: IS hit 49.44% (base 54.85%, n=2510, mean -0.29 bp, t=-0.16, p=0.871) | OOS hit 49.51% (base 53.83%, n=1735, mean 0.17 bp, t=0.06, p=0.923, years+ 4/7) | DROP — IS/OOS sign flip; OOS not sig (p=0.923, t=0.06)
- usd_5d [spx 5d]: IS hit 51.12% (base 60.69%, n=2510, mean -0.63 bp, t=-0.16, p=0.874) | OOS hit 50.09% (base 58.93%, n=1731, mean -0.79 bp, t=-0.13, p=0.920, years+ 1/7) | DROP — OOS mean<=0; OOS not sig (p=0.920, t=-0.13)
- dix_lag0_sensitivity [spx 1d]: IS hit 48.46% (base 54.85%, n=1399, mean 1.68 bp, t=1.29, p=0.208) | OOS hit 52.00% (base 53.83%, n=1277, mean 3.44 bp, t=1.24, p=0.205, years+ 5/7) | DROP — OOS not sig (p=0.205, t=1.24)

## Range / volatility filters
- gvz_high_p80 [gold range]: IS on 1.48% vs off 0.91% (diff 0.57%, t=10.12, p=0.000, n_on=459) | OOS on 2.21% vs off 1.49% (diff 0.72%, t=9.74, p=0.000, n_on=457) | KEEP — survives OOS; on=0.0221 off=0.0149
- gvz_gt_25 [gold range]: IS on 1.90% vs off 0.96% (diff 0.94%, t=8.79, p=0.000, n_on=148) | OOS on 2.92% vs off 1.49% (diff 1.42%, t=11.80, p=0.000, n_on=228) | KEEP — survives OOS; on=0.0292 off=0.0149
- vix_high_p80 [spx range]: IS on 1.86% vs off 0.87% (diff 0.98%, t=18.66, p=0.000, n_on=416) | OOS on 2.07% vs off 1.02% (diff 1.05%, t=13.84, p=0.000, n_on=350) | KEEP — survives OOS; on=0.0207 off=0.0102
- vix_gt_20 [spx range]: IS on 1.82% vs off 0.84% (diff 0.98%, t=21.89, p=0.000, n_on=508) | OOS on 1.73% vs off 0.88% (diff 0.85%, t=19.11, p=0.000, n_on=717) | KEEP — survives OOS; on=0.0173 off=0.0088
- vix_backwardation [spx range]: IS on 2.17% vs off 0.94% (diff 1.24%, t=15.52, p=0.000, n_on=203) | OOS on 2.83% vs off 1.11% (diff 1.72%, t=10.55, p=0.000, n_on=127) | KEEP — survives OOS; on=0.0283 off=0.0111
- gex_negative [spx range]: IS on 1.98% vs off 0.97% (diff 1.00%, t=11.08, p=0.000, n_on=154) | OOS on 2.44% vs off 1.08% (diff 1.36%, t=11.92, p=0.000, n_on=195) | KEEP — survives OOS; on=0.0244 off=0.0108

## Survivors used in daily score
- Gold 1d: ['dgs2_5d']
- SPX 1d: none
- Gold 5d (weekly only, not in daily score): none
- SPX 5d (weekly only): ['dix_gt_45', 'vix_term_contango']
- Gold range: ['gvz_high_p80', 'gvz_gt_25']
- SPX range: ['vix_high_p80', 'vix_gt_20', 'vix_backwardation', 'gex_negative']
Composite gold: gold_macro_score [gold 1d]: IS hit 50.56% (base 51.21%, n=2302, mean 2.21 bp, t=1.16, p=0.268) | OOS hit 51.20% (base 54.26%, n=1580, mean 4.95 bp, t=1.76, p=0.081, years+ 4/7) | KEEP — survives OOS

## Formula
Daily macro score is an integer in [-2, +2], summed from surviving 1d signals each in {-1,0,+1}, then clipped.
Gold score = clip(dgs2_5d, -2, 2)
  real_yield_5d: +1 if DFII10 (lag+1) is down over 5 sessions, else -1.
  usd_5d: +1 if DTWEXBGS (lag+1) is down over 5 sessions, else -1.
  breakeven_5d: +1 if T10YIE (lag+1) is up over 5 sessions, else -1.
  dgs2_5d: +1 if DGS2 (lag+1) is down over 5 sessions, else -1.
  gld_hold_5d/3d: +1 if GLD tonnes (lag+1) rose over 5/3 sessions, else -1.
  cot_mm_follow: +1 if CFTC gold managed-money net rose on the latest Friday-released report, else -1.
  cot_mm_fade_ext: +1 if 156-week percentile of MM net <=20, -1 if >=80, else 0.
Only the listed surviving names are actually added.
SPX: no 1d directional signal survived OOS. Daily SPX macro score = 0.
How to use with the existing /5 scalp score (only if the composite itself survived OOS):
- If |score|=2: add +0.5 (score>0) or -0.5 (score<0) to the /5 score, and block a new entry that goes against the macro sign.
- If |score|=1: do not change the /5 score; only skip a counter-trend entry when the /5 score is already weak (<=3).
- If score=0: no change.
Vol filter (does not add direction): if a kept high-vol flag is on, do not tighten mean-reversion fades; treat as breakout/wider-stop session, or skip fade entries.
Composite gold OOS mean 4.95 bp/day, hit 51.2%, t=1.76, p=0.081, keep=True.

## Latest (already lagged)
{
  "gold_last_date": "2026-11-27",
  "gold_score": 1.0,
  "gold_components": {
    "dgs2_5d": 1.0
  },
  "spx_last_date": "2026-11-27",
  "spx_score": 0.0,
  "spx_components": {}
}
