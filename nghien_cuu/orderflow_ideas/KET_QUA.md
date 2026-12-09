# Nghiên cứu order flow GC/ES: 10 ý tưởng hợp lưu (sweeps, absorption, stops, iceberg, tường thanh khoản)

Ngày chạy: 10/12/2026, 03:47–04:00 (giờ VN), phiên VPS. Mã: `code/` cùng thư mục (nghiên cứu) và `may_vps/flow_archive/` (ghi và sao lưu). **Không commit dữ liệu thô** (repo công khai).

**Kết luận ngắn: chưa có ý tưởng nào có edge.** Trên toàn bộ lịch sử có sẵn (GC 65 phiên, ES 63 phiên), 528 kiểm định của các họ chạy được ~90 ngày: 58 kiểm định có p thô < 0,05 (ngẫu nhiên kỳ vọng ~26), nhưng **sau hiệu chỉnh BH < 0,05: 0; Holm < 0,05: 0** (BH nhỏ nhất 0,059; Holm nhỏ nhất 0,264). Dấu hiệu duy nhất lặp lại ở cả hai nửa mẫu là **absorption GC phiên Mỹ đọc ngược** (đi theo bên chủ động), nhưng **ES 63 phiên không xác nhận**.

## 1. Dữ liệu

| Mã | Số phiên | Khoảng (ngày phiên) | Nguồn dựng | Ghi chú |
|---|---|---|---|---|
| GC | **65** | 10/09 → 09/12/2026 | aggTrades qua API Fxaurum Rithmic, dựng lại sweeps / absorption / nến 1 phút (`agg_pull.py`, `aggrebuild.py`) | Đủ ~90 ngày lịch sử aggTrades |
| ES | **63** | 14/09 → 09/12/2026 | như trên | Phần 2 (14/09 → 26/10) kéo xong trên VPS lúc 03:08; đã chép đủ về box (27 phiên mới, 0 khác biệt với bản cũ) |

- **Cascade stops thật** (file `*_stops.csv`) chỉ có ở **8 phiên 30/11 → 09/12** cho cả GC và ES (cần order id của lệnh chủ động, lịch sử xa hơn không có). Vì vậy ý 7 (E) và D3 chỉ là **pilot 8 phiên**.
- **Iceberg và tường thanh khoản** (P1, P2, P3) lấy từ FlowDb do gateway tự ghi: **6 phiên 02/12 → 09/12** (tường EXECUTED chỉ xuất hiện ở 3 phiên). Chỉ là **pilot**.
- Chia mẫu theo thời gian: 60% đầu / 40% sau, mốc **04/11/2026** (GC 39/26 phiên, ES 37/26 phiên).

## 2. Cách đo
- Vào lệnh ở giá mở nến 1 phút kế tiếp sau sự kiện. Đo lợi nhuận theo hướng sau 1, 5, 15, 30 phút (điểm giá), và TP/SL đối xứng (GC 3/3 và 5/5 giá; ES 2/2 và 4/4 điểm), giữ tối đa 30 phút.
- **Chỉ số chính: excess** = kết quả của sự kiện trừ nền.
  - Với lợi nhuận 1/5/15/30 phút: nền = trung bình mọi phút cùng phiên (Á/Âu/Mỹ), cùng hướng. Lệnh ngược hướng tại cùng thời điểm luôn bằng đúng −(lệnh thuận), nên so với "hướng ngược" chỉ là gấp đôi lợi nhuận thô; trừ nền cùng hướng giúp bỏ xu hướng chung của phiên.
  - Với TP/SL: excess = (kết quả hướng − kết quả hướng ngược tại cùng sự kiện) / 2.
- p: bootstrap theo ngày (pilot ít phiên: bootstrap theo giờ), 2.000 lần.
- Hiệu chỉnh đa kiểm định **BH** và **Holm** trên 528 kiểm định của các họ ~90 ngày (A, B, C, D × 2 mã × phiên × thước đo). Pilot (D3, E, P1, P2, P3) báo riêng, không gộp.
- Chi phí giả định khứ hồi: GC 0,2 giá, ES 0,3 điểm.

## 3. Kết quả từng ý tưởng
Bảng dưới: phiên ALL, toàn mẫu. "thắng%", "TB net", "PF" là TP/SL theo nến (xem lưu ý). "excess 15p" là chỉ số chính.

| Ý | Root | Bộ lọc (rút gọn) | n | ngày | thắng% | TB net (điểm/lệnh) | PF | p (TP/SL) | excess 15p (điểm) | p 15p | nửa đầu / nửa sau (excess 15p) | Kết luận |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Ý 1/9 proxy: sweep vào absorption + M5 reclaim | GC | C: sweep≥25 vào vùng absorption≥50 + không phá đáy/đỉnh + M5 reclaim | 81 | 43 | 56,8 | 0,207 | 1,15 | 0,218 | 0,524 | 0,363 | 0,65 / 0,34 | Reject |
| Ý 1/9 proxy: sweep vào absorption + M5 reclaim | GC | C0 đối chứng: như C nhưng không cần vùng absorption | 1645 | 65 | 51,5 | -0,119 | 0,92 | 0,213 | 0,115 | 0,427 | 0,05 / 0,22 | Reject |
| Ý 1/9 proxy: sweep vào absorption + M5 reclaim | ES | C: sweep≥100 vào vùng absorption≥150 + không phá đáy/đỉnh + M5 reclaim | 506 | 62 | 42,9 | -0,575 | 0,56 | 0,464 | 0,092 | 0,758 | 0,27 / -0,41 | Reject |
| Ý 1/9 proxy: sweep vào absorption + M5 reclaim | ES | C0 đối chứng: như C nhưng không cần vùng absorption | 1916 | 63 | 46,9 | -0,423 | 0,65 | 0,270 | 0,048 | 0,772 | 0,08 / -0,01 | Reject |
| Ý 1/9: sweep vào iceberg đối diện + reclaim | GC | P1: sweep≥10 vào iceberg đối diện + không phá + M5 reclaim | 208 | 6 | 52,5 | -0,065 | 0,96 | 0,402 | 0,364 | 0,380 | — / 0,36 | Reject |
| Ý 1/9: sweep vào iceberg đối diện + reclaim | ES | P1: sweep≥50 vào iceberg đối diện + không phá + M5 reclaim | 151 | 6 | 43,0 | -0,578 | 0,56 | 0,974 | -1,369 | 0,010 | — / -1,37 | Reject (ngược hướng) |
| Ý 7: sweep + cascade stops cùng phía | GC | E1: sweep≥10 + cascade stops thật cùng phía ≤5s → đi theo | 1334 | 8 | 49,1 | -0,255 | 0,84 | 0,694 | 0,058 | 0,621 | — / 0,06 | Reject |
| Ý 7: sweep + cascade stops cùng phía | GC | E2: E1 + phá đỉnh/đáy 30 phút → đi theo | 398 | 8 | 46,5 | -0,416 | 0,76 | 0,188 | -0,157 | 0,714 | — / -0,16 | Reject |
| Ý 7: sweep + cascade stops cùng phía | GC | E3: sweep + cascade, KHÔNG có tường/iceberg cản → đi theo | 688 | 6 | 46,8 | -0,385 | 0,77 | 0,132 | -0,095 | 0,644 | — / -0,10 | Reject |
| Ý 7: sweep + cascade stops cùng phía | GC | E3c đối chứng: CÓ tường/iceberg cản → đi theo | 558 | 6 | 49,7 | -0,214 | 0,87 | 0,952 | 0,194 | 0,332 | — / 0,19 | Reject |
| Ý 7: sweep + cascade stops cùng phía | ES | E1: sweep≥50 + cascade stops thật cùng phía ≤5s → đi theo | 1273 | 8 | 45,4 | -0,484 | 0,61 | 0,618 | -0,303 | 0,016 | — / -0,30 | Reject (ngược hướng) |
| Ý 7: sweep + cascade stops cùng phía | ES | E2: E1 + phá đỉnh/đáy 30 phút → đi theo | 331 | 8 | 45,0 | -0,499 | 0,61 | 0,578 | -1,360 | 0,004 | — / -1,36 | Reject (ngược hướng) |
| Ý 7: sweep + cascade stops cùng phía | ES | E3: sweep + cascade, KHÔNG có tường/iceberg cản → đi theo | 430 | 6 | 44,9 | -0,505 | 0,60 | 0,837 | -0,470 | 0,058 | — / -0,47 | Reject |
| Ý 7: sweep + cascade stops cùng phía | ES | E3c đối chứng: CÓ tường/iceberg cản → đi theo | 651 | 6 | 43,3 | -0,567 | 0,56 | 0,174 | -0,404 | 0,042 | — / -0,40 | Reject (ngược hướng) |
| Ý 8: stop-hunt fade (proxy giá) | GC | D: giá thủng đỉnh/đáy 60 phút rồi đóng lại trong nến → fade | 4315 | 65 | 50,7 | -0,161 | 0,90 | 0,352 | 0,077 | 0,577 | 0,21 / -0,15 | Reject |
| Ý 8: stop-hunt fade (proxy giá) | GC | D2: như D + sweep cùng phía ≥25 → fade | 982 | 65 | 51,4 | -0,124 | 0,92 | 0,171 | 0,240 | 0,357 | 0,45 / -0,14 | Reject |
| Ý 8: stop-hunt fade (proxy giá) | ES | D: giá thủng đỉnh/đáy 60 phút rồi đóng lại trong nến → fade | 3607 | 63 | 48,8 | -0,348 | 0,70 | 0,074 | 0,191 | 0,439 | 0,49 / -0,15 | Reject |
| Ý 8: stop-hunt fade (proxy giá) | ES | D2: như D + sweep cùng phía ≥100 → fade | 1010 | 63 | 44,0 | -0,539 | 0,58 | 0,884 | -0,115 | 0,964 | 0,37 / -0,79 | Reject |
| Ý 8: stop-hunt + cascade stops thật | GC | D3: như D + cascade stops thật cùng phía → fade | 340 | 8 | 46,0 | -0,443 | 0,74 | 0,228 | -0,167 | 0,707 | — / -0,17 | Reject |
| Ý 8: stop-hunt + cascade stops thật | GC | D3c đối chứng: cùng ngày, không cascade → fade | 231 | 8 | 46,2 | -0,435 | 0,74 | 0,275 | -0,905 | 0,311 | — / -0,91 | Reject |
| Ý 8: stop-hunt + cascade stops thật | ES | D3: như D + cascade stops thật cùng phía → fade | 428 | 8 | 49,3 | -0,328 | 0,72 | 0,419 | 0,670 | 0,265 | — / 0,67 | Reject |
| Ý 8: stop-hunt + cascade stops thật | ES | D3c đối chứng: cùng ngày, không cascade → fade | 54 | 8 | 51,9 | -0,226 | 0,80 | 0,569 | 0,466 | 0,489 | — / 0,47 | Reject |
| Ý 2: tường thanh khoản (executed/pulled) | GC | P2: tường EXECUTED → theo phía tường | 38 | 3 | 47,4 | -0,358 | 0,79 | 0,882 | -0,680 | 0,766 | — / -0,68 | Reject |
| Ý 2: tường thanh khoản (executed/pulled) | GC | P2: tường PULLED lớn (peak≥p90) → fade | 26084 | 6 | 50,9 | -0,144 | 0,91 | 0,232 | -0,279 | 0,245 | — / -0,28 | Reject |
| Ý 2: tường thanh khoản (executed/pulled) | GC | P2: tường PULLED lớn (peak≥27) → theo phía tường | 26084 | 6 | 48,6 | -0,281 | 0,83 | 0,238 | 0,279 | 0,270 | — / 0,28 | Reject |
| Ý 2: tường thanh khoản (executed/pulled) | ES | P2: tường EXECUTED → theo phía tường | 58 | 3 | 43,1 | -0,576 | 0,56 | 0,441 | 3,400 | 0,012 | — / 3,40 | Theo dõi (pilot 3 phiên, n=58) |
| Ý 2: tường thanh khoản (executed/pulled) | ES | P2: tường PULLED lớn (peak≥p90) → fade | 39587 | 6 | 45,8 | -0,468 | 0,62 | 0,310 | 1,034 | 0,089 | — / 1,03 | Reject |
| Ý 2: tường thanh khoản (executed/pulled) | ES | P2: tường PULLED lớn (peak≥39) → theo phía tường | 39587 | 6 | 43,2 | -0,574 | 0,56 | 0,348 | -1,034 | 0,108 | — / -1,03 | Reject |
| Ý 3: iceberg | GC | P3: iceberg độ tin cậy tuyệt đối → theo phía iceberg | 11377 | 6 | 49,4 | -0,239 | 0,85 | 0,856 | -0,122 | 0,307 | — / -0,12 | Reject |
| Ý 3: iceberg | GC | P3: iceberg độ tin cậy tuyệt đối, hidden≥5 | 2164 | 6 | 49,3 | -0,245 | 0,85 | 0,941 | -0,404 | 0,329 | — / -0,40 | Reject |
| Ý 3: iceberg | ES | P3: iceberg độ tin cậy tuyệt đối → theo phía iceberg | 10465 | 6 | 41,8 | -0,627 | 0,53 | 0,091 | -0,029 | 0,913 | — / -0,03 | Reject |
| Ý 3: iceberg | ES | P3: iceberg độ tin cậy tuyệt đối, hidden≥25 | 800 | 6 | 44,4 | -0,525 | 0,59 | 0,207 | 0,120 | 0,815 | — / 0,12 | Reject |
| Ý 3: iceberg | ES | P3: iceberg độ tin cậy trung bình (chỉ 1 sự kiện) | 1 |  |  |  |  |  |  |  | — | Reject |
| (tham chiếu) sweep đi tiếp | GC | A: sweep vol≥10 → theo hướng sweep | 112869 | 65 | 49,0 | -0,262 | 0,84 | 0,078 | -0,079 | 0,017 | -0,12 / -0,03 | Reject (ngược hướng) |
| (tham chiếu) sweep đi tiếp | GC | A: sweep vol≥100 → theo hướng sweep | 858 | 64 | 50,2 | -0,184 | 0,88 | 0,307 | 0,313 | 0,477 | 0,43 / 0,19 | Reject |
| (tham chiếu) sweep đi tiếp | GC | A: sweep vol≥25 → theo hướng sweep | 19074 | 65 | 48,8 | -0,272 | 0,83 | 0,540 | -0,014 | 0,812 | -0,03 / 0,01 | Reject |
| (tham chiếu) sweep đi tiếp | GC | A: sweep vol≥50 → theo hướng sweep | 4126 | 65 | 48,7 | -0,274 | 0,83 | 0,999 | 0,098 | 0,615 | 0,13 / 0,06 | Reject |
| (tham chiếu) sweep đi tiếp | ES | A: sweep vol≥100 → theo hướng sweep | 42125 | 63 | 40,8 | -0,666 | 0,51 | 0,650 | 0,036 | 0,855 | -0,01 / 0,12 | Reject |
| (tham chiếu) sweep đi tiếp | ES | A: sweep vol≥250 → theo hướng sweep | 7388 | 63 | 39,3 | -0,727 | 0,48 | 0,007 | 0,200 | 0,315 | 0,01 / 0,52 | Reject (không qua BH/Holm) |
| (tham chiếu) sweep đi tiếp | ES | A: sweep vol≥50 → theo hướng sweep | 142258 | 63 | 40,7 | -0,670 | 0,51 | 0,253 | 0,025 | 0,557 | -0,01 / 0,08 | Reject |
| (tham chiếu) sweep đi tiếp | ES | A: sweep vol≥500 → theo hướng sweep | 1733 | 63 | 39,3 | -0,728 | 0,48 | 0,270 | -0,016 | 0,886 | -0,28 / 0,45 | Reject |
| (tham chiếu) absorption | GC | B: absorption vol≥150 → theo phía hấp thụ | 71 | 30 | 48,6 | -0,265 | 0,84 | 0,865 | -0,825 | 0,495 | -3,79 / 0,69 | Reject |
| (tham chiếu) absorption | GC | B: absorption vol≥20 → theo phía hấp thụ | 9325 | 65 | 47,8 | -0,326 | 0,80 | 0,108 | -0,220 | 0,117 | -0,32 / -0,10 | Reject |
| (tham chiếu) absorption | GC | B: absorption vol≥50 → theo phía hấp thụ | 1098 | 65 | 47,5 | -0,354 | 0,79 | 0,649 | -0,828 | 0,075 | -1,24 / -0,41 | Reject |
| (tham chiếu) absorption | ES | B: absorption vol≥150 → theo phía hấp thụ | 13660 | 63 | 41,5 | -0,639 | 0,52 | 0,840 | -0,202 | 0,481 | 0,03 / -0,71 | Reject |
| (tham chiếu) absorption | ES | B: absorption vol≥400 → theo phía hấp thụ | 1211 | 63 | 41,8 | -0,621 | 0,53 | 0,284 | -0,414 | 0,359 | -0,02 / -1,16 | Reject |
| (tham chiếu) absorption | ES | B: absorption vol≥50 → theo phía hấp thụ | 172818 | 63 | 43,5 | -0,558 | 0,57 | 0,889 | 0,010 | 0,780 | 0,03 / -0,05 | Reject |


### Nhận xét theo ý
- **Ý 1/9: sweep đập vào iceberg/absorption đối diện rồi reclaim (C, P1): Reject.** Bản proxy dài (C, dùng vùng absorption thay iceberg): GC n=81, thắng 56,8%, PF 1,15, excess 15p +0,52 (p 0,36); ES n=506, PF 0,56, excess +0,09 (p 0,76). Bản iceberg thật (P1, 6 phiên): GC +0,36 (p 0,38); **ES −1,37 điểm (p 0,010), ngược hướng**. GC C có PF > 1 nhưng mẫu nhỏ và p không đạt.
- **Ý 7: sweep + cascade stops cùng phía (E, pilot 8 phiên): Reject.** GC gần 0 (E1 +0,06, p 0,62). ES âm: E1 −0,30 (p 0,016), E2 có TBPL −1,36 (p 0,004), tức đi theo thì lỗ. Thêm điều kiện "không có tường/iceberg cản" (E3) không làm tốt hơn đối chứng có cản (E3c).
- **Ý 8: stop-hunt fade (D, D2, D3): Reject.** Bản giá 60+ phiên: GC excess 15p +0,08 (p 0,58), ES +0,19 (p 0,44); nửa đầu dương, nửa sau âm (GC 0,21 / −0,15; ES 0,49 / −0,15). Phiên Âu GC có tín hiệu TP/SL 5/5 (+0,57, p 0,001) nhưng nửa sau không lặp lại (p 0,28). D3 cascade thật (8 phiên): GC −0,17, ES +0,67 (p 0,27).
- **Ý 2: tường thanh khoản (P2, pilot 6 phiên): Reject, một điểm theo dõi.** Tường PULLED lớn: không có edge ở cả hai mã. Tường **EXECUTED trên ES**: excess 15p **+3,40 điểm (p 0,012)**, 30p +4,13 (p 0,020), nhưng chỉ **n=58 trên 3 phiên**, và TP/SL theo nến lại âm (thắng 43,1%, PF 0,56). GC tường EXECUTED n=38: −0,68 (p 0,77). Chỉ đáng ghi lại, chưa dùng.
- **Ý 3: iceberg (P3, pilot 6 phiên): Reject.** GC −0,12 (p 0,31), ES −0,03 (p 0,91); hidden lớn cũng không.
- **Tham chiếu A (sweep đi tiếp), B (absorption): Reject.** GC sweep nhỏ (vol≥10) hơi ngược hướng (−0,08, p 0,017).

### Hậu kiểm: absorption GC phiên Mỹ đọc ngược (đi theo bên chủ động)
Giả thuyết sinh ra từ GC, nên ES là phép kiểm độc lập.

| Mã | Bộ lọc | n | excess 5p | p | excess 15p | p | excess 30p | p |
|---|---|---|---|---|---|---|---|---|
| GC | B-REV vol≥20, phiên Mỹ | 4.300 | +0,42 | 0,006 | +0,56 | 0,024 | +0,77 | 0,018 |
| GC | B-REV vol≥20, phiên Mỹ, lọc trùng 10 phút | 1.631 | +0,21 | 0,018 | +0,28 | 0,016 | +0,34 | 0,016 |
| GC | B-REV vol≥50, phiên Mỹ | 556 | +1,41 | 0,0005 | +2,10 | 0,003 | +2,66 | 0,0005 |
| GC | B-REV vol≥50, phiên Mỹ, lọc trùng 10 phút | 359 | +0,60 | 0,049 | +0,76 | 0,024 | +1,05 | 0,029 |
| ES | B-REV vol≥50, phiên Mỹ | 157.001 | +0,01 | 0,83 | −0,01 | 0,83 | +0,05 | 0,48 |
| ES | B-REV vol≥150, phiên Mỹ | 12.174 | +0,16 | 0,19 | +0,21 | 0,52 | +0,37 | 0,55 |

→ GC có, **ES không lặp lại**. Coi là nhiễu cho tới khi có dữ liệu GC mới ngoài mẫu.

## 4. Đa kiểm định
| Họ | Số kiểm định | p thô < 0,05 | BH nhỏ nhất | Holm nhỏ nhất |
|---|---|---|---|---|
| A, B, C, D trên GC | 264 | 43 | 0,059 | 0,264 |
| A, B, C, D trên ES | 264 | 15 | 0,059 | 0,525 |
| **Tổng** | **528** | **58** (kỳ vọng ngẫu nhiên 26,4) | **0,059** | **0,264** |
| Pilot (D3, E, P1–P3) | 144 | 15 | không gộp | không gộp |

Không kiểm định nào qua BH hay Holm ở mức 0,05. Số p thô < 0,05 nhiều hơn kỳ vọng một chút, nhưng các p nhỏ nhất nằm rải ở nhiều họ/phiên khác nhau và không cùng hướng giữa GC và ES.

## 5. Lưu ý
- **Thắng% và PF là theo nến 1 phút**: nếu TP và SL cùng nằm trong một nến thì tính **thua**, nên thắng%/PF **bảo thủ** (thấp hơn thực tế có thể có). ES thắng% ~40% vì TP/SL 2 điểm so với chi phí 0,3 và quy tắc này. Vì vậy chỉ số chính là excess, không phải thắng%/PF.
- Sweep/absorption dựng lại từ aggTrades (theo lệnh chủ động), không phải bộ ghi sweeps nội bộ của gateway (bộ ghi đó không chạy).
- Cascade stops thật, iceberg, tường: chỉ 6–8 phiên cuối, không chia được 60/40.
- Absorption/sweep không gắn với vùng giá có ý nghĩa (VWAP, value area) như tài liệu gợi ý "vị trí trước, tín hiệu sau".

## 6. Bước tiếp theo
1. Ghi tiếp dữ liệu live (FlowRec, `may_vps/flow_archive/`) để có thêm phiên cascade stops / iceberg / tường; xem lại tường EXECUTED ES khi đủ ≥ 20 phiên.
2. Thử gắn sự kiện order flow vào vùng giá (VWAP, value area, mức phiên trước) thay vì mọi nơi.
3. Không đưa ý nào sang demo.

## Mã
- `code/agg_pull.py`, `code/aggrebuild.py`, `code/calib.py`: kéo aggTrades và dựng sweeps/absorption/stops/nến 1 phút (chạy trên VPS).
- `code/fwdlib.py`: nạp dữ liệu, lợi nhuận tương lai, excess, bootstrap, BH/Holm.
- `code/ideas.py`: các họ A–E, P1–P3. `code/ideas_extra.py`: hậu kiểm B ngược.
- `code/summarize.py`, `code/report.py`, `code/gen_md.py`: gộp GC+ES, hiệu chỉnh đa kiểm định, bảng.
- `../../may_vps/flow_archive/flow_rec.py`, `flow_daily_zip.py`: ghi order flow live và đóng gói sao lưu hằng ngày.
- Chạy: `python3 ideas.py GC|ES` rồi `ideas_extra.py`, `summarize.py GC ES`, `report.py GC ES`, `gen_md.py` (đường dẫn dữ liệu mặc định `/workspace/rithmic_api/ticks` và `/workspace/rithmic_api/data` trên box).
