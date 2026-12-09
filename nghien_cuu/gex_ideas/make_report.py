"""Ghep KET_QUA.md tu cac res_*.json (chi so tong hop, khong co du lieu tho)."""
import json, numpy as np, pandas as pd
from gexlib import holm
L = json.load(open('res_long.json')); S = json.load(open('res_stops.json')); P = json.load(open('res_pilot.json')); N = json.load(open('res_pin.json'))
def f(x, d=2):
    return '–' if x is None or (isinstance(x, float) and np.isnan(x)) else ('∞' if x == float('inf') else f'{x:.{d}f}')
tests = {}
def row_p(tab, name): return [r for r in tab if r['name'] == name][0].get('p', float('nan'))
tests['4a Fade tường, long gamma (net GEX>0)'] = row_p(L['4'], 'fade_LG')
tests['4b Breakout tường, short gamma (net GEX<0)'] = row_p(L['4'], 'brk_SG')
tests['4c Kết hợp 4a+4b (net GEX)'] = row_p(L['4'], 'combined')
tests['4a-flip Fade, giá trên flip'] = row_p(L['4f'], 'fade_aboveFlip')
tests['4b-flip Breakout, giá dưới flip'] = row_p(L['4f'], 'brk_belowFlip')
tests['4c-flip Kết hợp theo flip'] = row_p(L['4f'], 'combined(flip)')
tests['5a Call Wall dời lên → mua (đóng→đóng)'] = row_p(L['5'], '5a_shifted_long_cc')
tests['5a2 Call Wall dời lên → mua retest'] = row_p(L['5'], '5a2_shifted_retest_buy')
tests['5b Call Wall không dời → fade'] = row_p(L['5'], '5b_notshifted_fade_cc')
tests['6a Fade ±1σ EM, long gamma'] = row_p(L['6'], '6a_EMfade_LG')
tests['6b Fade ±1σ EM, short gamma (2 phía)'] = row_p(L['6'], '6b_EMfade_SG')
tests['6c Stop EM ¼σ vs stop cố định 5 điểm'] = S['cmps'][0]['p']
tests['6d Stop EM ¼σ vs stop cố định cùng độ rộng TB'] = S['cmps'][1]['p']
tests['10a Ghim Max Pain 14:30–16:00 ET, long gamma (ES 5m)'] = row_p(N['es5m'], 'MP_ES5m_LG')
tests['10b Ghim Max Pain 15:00–16:00 ET, long gamma (ES 1h)'] = row_p(N['es1h'], 'MP_ES1h_last60_LG')
H = holm(tests)
def table(rows, pmap=None, names=None):
    out = ['| Mẫu | n | Thắng % | TB (điểm) | PF | 60% đầu: n / PF / TB | 40% sau: n / PF / TB | p | p Holm |', '|---|---|---|---|---|---|---|---|---|']
    for r in rows:
        nm = r['name']
        if r['n'] == 0:
            out.append(f'| {nm} | 0 | – | – | – | – | – | – | – |'); continue
        key = (names or {}).get(nm)
        p = r.get('p'); h = H.get(key) if key else None
        out.append(f"| {nm} | {r['n']} | {f(r['win'],1)} | {f(r['avg'])} | {f(r['pf'])} | {r['n1']} / {f(r['pf1'])} / {f(r['avg1'])} | {r['n2']} / {f(r['pf2'])} / {f(r['avg2'])} | {f(p,3) if p is not None else '–'} | {f(h,3) if h is not None else '–'} |")
    return '\n'.join(out)
nm4 = {'fade_LG': '4a Fade tường, long gamma (net GEX>0)', 'brk_SG': '4b Breakout tường, short gamma (net GEX<0)', 'combined': '4c Kết hợp 4a+4b (net GEX)'}
nm4f = {'fade_aboveFlip': '4a-flip Fade, giá trên flip', 'brk_belowFlip': '4b-flip Breakout, giá dưới flip', 'combined(flip)': '4c-flip Kết hợp theo flip'}
nm5 = {'5a_shifted_long_cc': '5a Call Wall dời lên → mua (đóng→đóng)', '5a2_shifted_retest_buy': '5a2 Call Wall dời lên → mua retest', '5b_notshifted_fade_cc': '5b Call Wall không dời → fade'}
nm6 = {'6a_EMfade_LG': '6a Fade ±1σ EM, long gamma', '6b_EMfade_SG': '6b Fade ±1σ EM, short gamma (2 phía)'}
nm10 = {'MP_ES5m_LG': '10a Ghim Max Pain 14:30–16:00 ET, long gamma (ES 5m)'}
nm10b = {'MP_ES1h_last60_LG': '10b Ghim Max Pain 15:00–16:00 ET, long gamma (ES 1h)'}
# bang stop
st = ['| Kiểu stop (fade ±1σ, thoát cuối phiên) | n | Thắng % | TB (điểm) | PF | 60% đầu: PF / TB | 40% sau: PF / TB |', '|---|---|---|---|---|---|---|']
for r in S['tab']:
    st.append(f"| {r['name']} | {r['n']} | {f(r['win'],1)} | {f(r['avg'])} | {f(r['pf'])} | {f(r['pf1'])} / {f(r['avg1'])} | {f(r['pf2'])} / {f(r['avg2'])} |")
cm = ['| So sánh cặp (cùng 194 sự kiện) | Chênh TB (điểm/lệnh) | p một phía | p Holm |', '|---|---|---|---|']
for c, k in zip(S['cmps'][:2], ['6c Stop EM ¼σ vs stop cố định 5 điểm', '6d Stop EM ¼σ vs stop cố định cùng độ rộng TB']):
    cm.append(f"| {c['a']} − {c['b']} | {f(c['mean_diff'])} | {f(c['p'],3)} | {f(H[k],3)} |")
for c in S['cmps'][2:]:
    cm.append(f"| {c['a']} − {c['b']} (tham khảo, ngoài Holm) | {f(c['mean_diff'])} | {f(c['p'],3)} | – |")
def pil(sym, k):
    t = P[sym][k]
    if not t: return '_Không có sự kiện._'
    out = ['| Mẫu | n | Thắng % | TB (điểm) | PF |', '|---|---|---|---|---|']
    for r in t:
        out.append(f"| {r['name']} | {r['n']} | {f(r.get('win'),0)} | {f(r.get('avg'))} | {f(r.get('pf'))} |" if r['n'] else f"| {r['name']} | 0 | – | – | – |")
    return '\n'.join(out)
c5 = L['5_counts']
md = f"""# Backtest 4 ý tưởng GEX: gamma regime, Call Wall roll, Expected Move, ghim cuối phiên

Ngày chạy: 09–10/12/2026 (giờ VN). Script: cùng thư mục. **Không commit dữ liệu thô.** Tất cả điểm là điểm giá ES (≈ US500); chi phí đã trừ.

## 1. Dữ liệu dùng (và chỗ thiếu)

| Nguồn | Phạm vi | Dùng cho | Ghi chú |
|---|---|---|---|
| gex-levels.com, bảng ES hằng ngày (đọc miễn phí từ file tĩnh của trang `/es-history`) | 02/06/2014 → 07/08/2026, 3.065 phiên (3.060 khớp giá) | Ý 4, 5, 6 (dài hạn) | Call Wall, Put Wall, Gamma Flip, net GEX; **tính từ chuỗi SPX cuối ngày, mọi kỳ hạn ≤60 DTE**, nên tường nằm sát giá (trung vị 0,05% từ 2024), khác định nghĩa 0DTE của Fxaurum. Gamma Flip trống ở 48% số phiên. Mức của ngày t chỉ dùng từ phiên t+1. |
| ES=F nến ngày OHLC (yfinance) | 2000 → 09/12/2026 | Ý 4, 5, 6 | Giá đóng cửa khớp đúng cột `spot` của gex-levels. |
| VIX đóng cửa (yfinance) | cùng kỳ | Ý 6: σ ngày = giá mở × VIX/100/√252 | **Chỉ là proxy** của Expected Move (VIX là IV 30 ngày, không phải 0DTE). |
| ES=F nến 1 giờ (yfinance) | 19/07/2024 → 09/12/2026 | Ý 6: thử stop theo đường đi giá | Nến 1h nên thứ tự chạm trong nến không biết: giả định bảo thủ, nến vào lệnh mà chạm stop thì tính thua. |
| Bản đồ sáng do gex-levels.com công bố (`api.gex-levels.com/public/history?symbol=ES`) | 10/08 → 08/12/2026, 76 phiên (55 phiên có Max Pain) | Ý 10 | Chỉ có 76 phiên (API công khai không trả xa hơn) và Max Pain chỉ có giá trị trong khoảng 10/08 → 30/10; từ đó về sau trường này bằng 0. |
| ES=F 5 phút / 1 giờ (yfinance) | 30/09 → 09/12/2026 (5m), thực dùng 30/09 → 30/10; từ 2024 (1h) | Ý 10 | 5m chỉ phủ 23 phiên có Max Pain (16 phiên long gamma). |
| **Pilot Fxaurum tự ghi (VPS)**: `levels_v2.jsonl` (Call/Put Wall, flip, regime, Max Pain mỗi ~10–15 phút) + chuỗi quyền chọn thô `fxa_raw` | 30/11 → 09/12/2026, ~7 phiên đủ, **ES và GC** | Pilot cả 4 ý | Có lỗ hổng ghi (từ sáng 03/12 đến sáng 04/12 giờ VN, và cuối tuần). Chuỗi 0DTE ES biến mất khỏi dữ liệu thô từ khoảng 13:30 ET nên Max Pain/volume lấy từ bản chuỗi cuối còn có. Giá lấy từ ES=F/GC=F 5 phút. |

**Không dùng được:**
- **emlama/gex-backtesting (513 ngày SPX 0DTE):** README trỏ dữ liệu 2,3 GB về `http://45.55.51.49/...`; máy chủ không phản hồi (timeout), và dữ liệu cũng không kèm giá SPX trong ngày. Không tải được.
- **FlashAlpha, OpenGEX, gex-engine:** là công cụ tính GEX từ chuỗi quyền chọn; ta không có chuỗi lịch sử nào dài hơn 9 ngày để chạy qua chúng.
- **Vàng (GC):** gex-levels.com không có trang cho vàng, nên **GC chỉ có pilot ~8 phiên**; không có kết luận dài hạn nào cho vàng.

## 2. Phương pháp (cố định trước khi xem kết quả)
- Chi phí: 0,4 điểm/vòng (US500) quy theo giá (`0,4 × giá/7000`) để các năm cũ không bị phạt quá tay; GC pilot 0,25.
- Chỉ tính tường cách giá mở ≥0,1% (daily) hoặc ≥0,05% (pilot); cách vào lệnh: **fade** = giới hạn tại tường, **breakout** = stop-entry cách tường 0,04%; thoát ở đóng cửa phiên (không stop), trừ phần thử stop của ý 6.
- **Long/short gamma:** chính theo dấu net GEX của phiên trước (định nghĩa của gex-levels); song song chạy bản theo **giá trên/dưới Gamma Flip** (đúng cách Anh nói), vì hai cách này **không trùng nhau**: 893 phiên net GEX dương nhưng giá nằm dưới flip.
- Placebo: p là xác suất một tập sự kiện ngẫu nhiên cùng cỡ rút từ toàn bộ sự kiện (mọi regime) có TB ≥ tập đã chọn (10.000 lần); cho tổ hợp 4c là hoán vị nhãn regime theo ngày (5.000 lần); stop là lật dấu cặp (20.000 lần); ý 10 là hoán vị độ lệch tới mục tiêu giữa các phiên. Holm áp dụng trên **15 kiểm định chính** (bảng cuối mục 3). Pilot (n≤7) không tính p.
- "60% đầu / 40% sau" theo thứ tự thời gian của sự kiện.

## 3. Kết quả từng ý tưởng

### Ý 4. Gamma regime: fade tường khi long gamma, breakout tường khi short gamma
ES, 2014–2026, daily, regime theo **net GEX**:

{table(L['4'][:7], names=nm4)}

Theo **giá trên/dưới Gamma Flip** (chỉ những phiên có flip, n nhỏ hơn):

{table(L['4f'], names=nm4f)}

- Fade tường **thua tiền** ở mọi regime (PF 0,93 chung; long gamma 0,90). Breakout không điều kiện hơi dương (PF 1,04, TB +0,45 điểm) nhưng khoảng tin cậy 95% của TB là [−1,4; +2,2] điểm, p(TB≤0)=0,31.
- Lọc theo regime **không thêm thông tin**: cả 4a, 4b, 4c lẫn bản flip đều p ≥ 0,39. Bản flip có breakout dưới flip PF 1,18 nhưng 60% đầu 1,05 và p=0,44.
- Không có kiểm định dùng sự kiện **chạm flip**: theo yêu cầu, không vào lệnh vì giá cắt flip.
- Pilot Fxaurum (0DTE, 30/11–09/12): **ES** chỉ có 3 sự kiện chạm tường (2 fade thắng, 1 breakout thua); **GC** 6 sự kiện: fade 3 lệnh TB −11,7 điểm, breakout 3 lệnh TB +9,7. Chỉ để tham khảo, quá ít để so sánh.

### Ý 5. Call Wall roll
Điều kiện: đóng cửa ngày t vượt Call Wall của ngày t−1 (tường cách ≥0,1% trước đó). "Dời lên" = Call Wall mới cao hơn ≥0,05% giá. Có {c5['closethrough']} sự kiện, trong đó {c5['shifted']} dời lên và chỉ {c5['notshifted']} không dời.

{table(L['5'], names=nm5)}

- **Phép thử bị suy biến:** với tường tính từ mọi kỳ hạn ≤60 DTE, tường gần như luôn đuổi theo giá, 96% sự kiện là "dời lên". Nhánh "không dời → fade" chỉ có 17 lệnh, không kết luận được.
- Mua theo hướng đóng→đóng: PF 1,05, p=0,84 (không hơn việc mua ngẫu nhiên một ngày). **Mua retest tại tường cũ thua nặng** (PF 0,32, TB −15 điểm/lệnh): những ngày giá quay lại chạm tường cũ thường là ngày giảm mạnh và đóng cửa thấp.
- Pilot (30/11–09/12): ES 1 sự kiện (thắng +3,9), GC 3 sự kiện (dời lên 1 thắng +16,6; không dời 2 lệnh TB −8,7).

### Ý 6. Expected Move
**6a/6b. Fade chạm ±1σ ngày** (σ = giá mở × VIX/100/√252, trung bình 46,7 điểm = 1,27% giá; giá chạm 16,8% số phía-ngày), thoát ở đóng cửa:

{table(L['6'], names=nm6)}

**6c/6d. Stop theo EM so với stop cố định** (ES=F 1h, {S['period'][0]} → {S['period'][1]}, {S['n']} sự kiện fade ±1σ mọi regime; stop cố định trung vị bằng ¼σ = {S['med']:.1f} điểm):

{chr(10).join(st)}

{chr(10).join(cm)}

- Fade ±1σ **không có lợi thế** ở cả long lẫn short gamma (PF 0,96 và ≈1,0). Regime không phân biệt được.
- Stop cố định **5 điểm** chỉ cho 11,9% lệnh thắng (σ trung bình trong mẫu này {S['mean_sg']:.0f} điểm, nên 5 điểm chỉ ≈6% σ). Stop EM ¼σ (trung vị {S['med']:.0f} điểm) tốt hơn 3,0 điểm/lệnh so với stop 5 điểm, nhưng p=0,15 (Holm 1,0) và nửa sau mẫu PF 0,91, nên mới là gợi ý chưa phải bằng chứng. Stop EM vs stop cố định *cùng độ rộng trung bình*: +3,3 điểm nhưng p=0,12; tức "co giãn theo σ" chưa chứng minh hơn "đúng độ rộng".
- Pilot Fxaurum dùng EM thật từ straddle 0DTE (7 phiên): ES 1 sự kiện (+0,8), GC 3 sự kiện (TB +0,9, PF 1,14). Quá ít.

### Ý 10. Cuối phiên Mỹ, long gamma: ghim về Max Pain?
Mục tiêu = Max Pain công bố buổi sáng, hướng = về phía Max Pain, vào 14:30 ET (ES 5 phút) thoát 16:00 ET. Placebo: hoán vị độ lệch tới Max Pain giữa các phiên.

{table(N['es5m'][:2] if False else [dict(r, name=r['name']) for r in N['es5m']], names=nm10)}

Biến thể 60 phút cuối (ES 1h, 15:00→16:00 ET, nhiều phiên hơn, từ tháng 8):

{table(N['es1h'], names=nm10b)}

- Với cửa sổ 90 phút (ES 5m), 16 phiên long gamma: giá tiến về Max Pain trong 62,5% phiên, PF 3,15, p thô 0,024 – nhưng **Holm trên 15 kiểm định là {f(H['10a Ghim Max Pain 14:30–16:00 ET, long gamma (ES 5m)'],2)}**, và chỉ có 16 phiên. Phiên short gamma cũng "ghim" (n=7), nên bằng chứng cho chữ "long gamma" yếu.
- Biến thể 60 phút cuối với nhiều phiên hơn **không lặp lại** (long gamma PF 0,83, p=0,45). Hai cửa sổ chồng lấn một phần mẫu nên không độc lập.
- Pilot Fxaurum tự ghi: cùng cách đo với Max Pain tính lại từ OI và với **strike volume cao nhất** trong ngày. **ES** 6 phiên (3 long gamma, cửa sổ 14:30–16:00 ET): Max Pain TB +7,9 điểm/lệnh, strike volume −2,4; **GC** (90 phút cuối trước 13:30 ET, giờ đóng cửa COMEX; 7 phiên, 6 long gamma): Max Pain TB −3,6 điểm (1/6 thắng); strike volume TB +0,4 (4/6 thắng). Chỉ là ghi chú, n≤7.

### Bảng kiểm định chính và hiệu chỉnh Holm (15 kiểm định)
| Kiểm định | p thô | p Holm |
|---|---|---|
""" + '\n'.join(f"| {k} | {f(v,3)} | {f(H[k],3)} |" for k, v in sorted(tests.items(), key=lambda kv: kv[1])) + f"""

Không kiểm định nào qua ngưỡng 0,05 sau Holm.

## 4. Kết luận từng ý

| Ý | Kết luận | Lý do ngắn |
|---|---|---|
| 4. Gamma regime (fade/breakout tường) | **Loại** | 3.000+ sự kiện, regime không thêm thông tin (p ≥ 0,39), fade tường thua tiền. |
| 5. Call Wall roll | **Loại** | Phép thử suy biến (96% "dời lên"); mua retest PF 0,32; nhánh fade chỉ 17 lệnh. |
| 6. EM làm mức fade | **Loại** | PF ~0,96–0,99 ở cả hai regime. |
| 6. Stop theo EM (≥¼σ) | **Danh sách theo dõi** (không phải ứng viên demo) | Stop ¼σ tốt hơn stop 5 điểm +3,0 điểm/lệnh nhưng p=0,15 và nửa sau mẫu yếu. Nguyên tắc "đừng đặt stop dưới ¼σ" hợp lý: stop 5 điểm chỉ thắng 11,9%. |
| 10. Ghim cuối phiên về Max Pain | **Danh sách theo dõi** | Chỉ 16 phiên (ES 5m), p thô 0,024, Holm {f(H['10a Ghim Max Pain 14:30–16:00 ET, long gamma (ES 5m)'],2)}; biến thể 60 phút không lặp lại. Cần ≥60 phiên long gamma, tiếp tục ghi `levels_v2` + chuỗi thô. |
| **Ứng viên demo** | **Không có** | |

## 5. Giới hạn cần nhớ
- Tường dài hạn là loại "mọi kỳ hạn ≤60 DTE, tính từ chuỗi cuối ngày", sát giá hơn nhiều so với tường 0DTE Fxaurum; kết luận dài hạn **không** tự động áp cho tường 0DTE trong ngày.
- Daily OHLC: không biết thứ tự cao/thấp trong ngày, nên không có stop trong ý 4–5 (thoát đóng cửa); đây là lý do nhánh stop của ý 6 được làm riêng trên nến 1h.
- σ trong phần dài hạn là proxy từ VIX; EM thật từ chuỗi 0DTE chỉ có trong pilot.
- **GC chỉ là pilot ~8 phiên**. Fxaurum mới ghi từ 30/11/2026; mẫu pilot (n=1–7 mỗi ô) chỉ để kiểm tra pipeline chạy được, không có giá trị thống kê.
- Số kiểm định chính là 15, mức Holm đã tính; các bảng nhạy cảm (flip, biến thể 60 phút, so sánh stop tham khảo) là thăm dò.
- ES=F là hợp đồng liên tục chưa điều chỉnh; ngày đổi hợp đồng có thể lệch mức tường vài điểm.

## 6. Chạy lại
`fetch_data.py` (tải giá/mức công khai) → `t_long.py` → `t_stops.py` → `t_pilot.py` (cần file xuất từ VPS: `levels_v2.jsonl`, `raw/*_raw_*.jsonl.gz`, chỉ đọc) → `t_pin.py` (cần `pub_es.json` tải bằng curl từ API công khai) → `make_report.py`. Chỉ số tổng hợp lưu ở `results/*.json`.
"""
open('KET_QUA.md', 'w').write(md)
print(md[:200]); print(H)
