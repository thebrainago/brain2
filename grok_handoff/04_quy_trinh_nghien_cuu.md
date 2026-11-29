# 04 – Quy trình nghiên cứu

## Dữ liệu
| Nguồn | Dùng cho | Nơi lưu |
|---|---|---|
| MT5 XM tick thật 100% (Strategy Tester) | Kiểm hệ CFD cuối cùng (vàng GOLD.i#, US500Cash#) | Slot `E:\mt5_tester\p4` (GOLD), `p6` (US500). Cache đã xoá 29/11 → lần chạy sau tự tải lại |
| MT5 XM M1 BID + spread từng nến | Mô phỏng Python, nghiên cứu FX | Box `/workspace/bt_3m/*_M1_xmserver.csv` |
| Tick/1m futures CME từ Fxaurum TickDb | Tín hiệu order-flow (delta, imbalance, sweep, cá mập) | Box `/workspace/bt_3m/*.parquet`; máy nhà `E:\GrokWork\feeds`, `tick_store` |
| Tick Sierra .scid/.depth (đến 29/11) | Kiểm công cụ Sierra, lịch sử dài | `E:\GrokWork\sierra_archive_20261129` (format: header 56 byte, record 40 byte `<qffffIIII`, t = µs từ 1899-12-30 UTC; giá GC /10, ES /100) |
| Kênh Telegram công khai | Kiểm định nguồn bổ sung | Box `/workspace/src_eval` |
| Platform recorder (MBO/DOM) | Bài lệnh bị rút / bị khớp (sắp làm) | `FlowDb` qua RPC `recHist/recExport` |

## Quy tắc kiểm định (bắt buộc)
1. **Chia mẫu:** IS (trong mẫu) và OOS (ngoài mẫu) cố định trước khi chạy. Hệ chính: A 01/06–19/08, B 20/08–27/11/2026. FX: IS 02/06/2025–31/05/2026, OOS 01/06–27/11/2026.
2. **Chi phí:** spread từng nến + 0,5× trượt; swap; kiểm **spread ×2** và **×3** – hệ phải còn dương ở ×2.
3. **Placebo / ngẫu nhiên:** hướng ngẫu nhiên cùng thời điểm, giờ ngẫu nhiên ±7 ngày, mức giá ngẫu nhiên, momentum ngẫu nhiên. Báo p_rand, p_day, p_lvl. Nhận khi p < 0,05 và hơn placebo ≥95% (40 seed).
4. **Gương:** đảo chiều tín hiệu (mirror) để kiểm hệ không chỉ ăn một chiều thị trường.
5. **Sức chịu:** trễ vào 1–2 nến, bỏ swap, gap ±20%, gap 5% trong phiên (tính % vốn mất).
6. **Ổn định:** hai nửa mẫu cùng dấu; số tháng dương (6/6 hoặc 5/6); không phụ thuộc 1–2 ngày.
7. **Chồng lấn:** kiểm tín hiệu mới có trùng hệ/tin đang có không (vd. `bt_3m/v3/OVERLAP_ALERTS_VS_SYSTEMS.md`; phá IB khi không có lệnh v2_c1 ±60' chỉ còn +0,71).
8. **Xác nhận MT5:** ứng viên Python phải chạy lại MT5 tick thật trước khi vào sổ; số MT5 ≈ Python mới tin.
9. **Đa kiểm định:** đã quét rất nhiều cấu hình trên 6 tháng → coi kết quả là lạc quan; khuyên demo nửa lot 4–8 tuần trước khi tăng lot.
10. **Không bịa:** thiếu số → KHÔNG CÓ. Ghi rõ "mô phỏng Python" hay "MT5".

## Cách chạy job dài
- Chạy **tách nền** (detached), có **checkpoint** từng bước, file `STATUS.md` cập nhật tiến độ ("DONE …" khi xong), log riêng; watchdog kiểm treo.
- Output ghi ra **E:** (máy nhà) hoặc `/workspace/...` (box). Giữ ≥6GB RAM trống. MT5 chỉ slot p4/p6.
- Chuyển file box ↔ máy nhà qua `C:\Users\DUNG\grok_xfer\` (thư mục được phép).
- Không chạy Fxaurum `syncTicks/syncHistory`.

## Nhận / loại
- **Nhận vào sổ:** qua OOS, spread ×2 dương, placebo ≥95%, MT5 xác nhận, gap 5% chịu được ở lot đã chọn.
- **Watch / forward-test:** có dấu hiệu nhưng mẫu nhỏ hoặc 1 phép thử chưa đạt → chỉ log hoặc dòng thông tin, không tính điểm.
- **Loại:** không qua phí ×2, thua placebo, hai nửa trái dấu.

## Những gì đã loại / theo dõi (và vì sao)
| Hạng mục | Kết luận | Lý do | Nơi lưu |
|---|---|---|---|
| FX (15 cặp + Rithmic 6E/6B/6A/6C/6J) | **Loại** | Tín hiệu thật 47 cấu hình qua OOS vs placebo 57 vs gương 49; scalp chết vì phí (spread ≈ 0,5 ATR-M5); EURAUD hỏng spread ×2; NZDJPY mất lãi ở ×2 | `/workspace/bt_3m/fx/README_FX.md` |
| CFD chỉ số khác (US30, GER40, US100, JP225, UK100, OIL…) | **Bỏ** | Vài ứng viên giấy (US30, GER40) nhưng lot tối thiểu XM Micro 0,1 quá đắt cho 100 USD; chưa tick MT5 | như trên |
| Scalp US500 | Loại | OOS âm hoặc spread ×2 âm | `bt_3m/v3` |
| Sách Mạnh tay | Không dùng | Gap 5% mất 96–100% vốn | trang bản chốt |
| Công cụ chỉ Sierra (CVD/delta divergence, volume climax, stacked imbalance, VAH/VAL, TPO POC, HVN/LVN, delta node bán, sự kiện MBO) | **Loại** | Không qua phí ×2 / p_day | `/workspace/of_tools_eval`, `E:\GrokWork\of_tools_eval` |
| **ES phá IB 60'** | **Qua** → dòng thông tin trong tin SP500 | n=122, +1,54 pt net/30', p_rand 0,021, p_day 0,011, OOS +3,15; phá xuống yếu (net×2 −0,06) | như trên + `ib_events.jsonl` |
| ES naked POC phiên kế; GC delta node mua | Watch | Mẫu nhỏ / chưa đạt cả hai p | như trên |
| 80% rule, poor high/low, single prints | Không đủ mẫu | n 8–24; 80% rule chỉ 23–33% | như trên |
| Heatmap pulled vs filled | Chưa đủ dữ liệu | 1 lệnh filled / 5 phiên → chờ Platform recorder vài tuần | – |
| Nguồn Telegram: Iceberg, Fast move, level touch, Signal #N, tường firmtape, WyckFlow walls | Loại bias | Không hơn ngẫu nhiên / trái dấu | `/workspace/src_eval/README.md` |
| AurumGamma, livegexlevels, Fxaurum OI levels | Forward-test | Mẫu nhỏ (n 4–19) | như trên |

## Thư mục nghiên cứu
- Box: `/workspace/bt_3m` (hệ chính, v3, fx, guide PDF), `/workspace/src_eval`, `/workspace/of_tools_eval`, `/workspace/HE_THONG_DA_LOC_2026-11-28`.
- Máy nhà: `E:\GrokWork\src_eval`, `E:\GrokWork\of_tools_eval`, `E:\GrokWork\ib_dryrun`, `E:\GrokWork\bt_v3`, `E:\GrokWork\research_expand_20261120` (thư viện m1 + code cho shadow_f4/shadow_fwd; thư mục scid trùng đã xoá 29/11).
- Git: `thebrainago/brain2` nhánh `grok/scenarios-v3`, `grok/he-thong-da-loc-2026-11-28`, `grok/handoff-20261129`.
