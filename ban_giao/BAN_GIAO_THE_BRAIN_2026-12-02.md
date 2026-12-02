# BÀN GIAO — Dự án The Brain (2 tháng 12 năm 2026, giờ VN UTC+7)

Dành cho một Grok/AI mới nhận việc. Đọc hết file này (5 phút) rồi mới làm gì đó. Không có secret trong file; đừng thêm vào.

## 0. Luật cứng (không phá)
- Bot **không bao giờ** đặt/sửa/đóng lệnh trên tài khoản thật. Tài khoản thật chỉ được **đọc** (Python MetaTrader5, chỉ đọc). EA chỉ chạy trên **demo**.
- Không đọc/in/commit: mật khẩu, token Telegram, thông tin Rithmic, `license.key`, file `.dat` của RithmicUI, `E:\api.txt`. Không đưa số tài khoản hay mật khẩu vào git (repo này **công khai**).
- Không commit file bẩn, zip backup, log, feed, state. Không đẩy `home_backup_*.zip`.
- Trên VPS (4 GB RAM): không đóng Fxaurum Platform, Rithmic API, Edge, Grok Bot, MT5; không chạy Strategy Tester; không copy tick; không reboot. Không khởi động tiến trình nếu RAM trống < ~300–350 MB hoặc commit > ~93%.
- Chủ dự án nhạy chi phí: ít bước, ít tool call. Trả lời tiếng Việt có dấu, ngắn, số thật, giờ UTC+7. Thiếu số thì ghi "CHƯA ĐO ĐƯỢC", mô phỏng ghi rõ "mô phỏng".
- Tin Telegram phải **ngắn**: vùng giá CFD + hành động cụ thể, không mã, không nguồn, không thuật ngữ.
- Khi chủ gõ "1" trong chat Grok Bot: trả lời ngay trong chat báo cáo ngắn vàng + SP500 từ `C:\GrokWork\common\tg_full.jsonl` trên VPS (không đẩy sang Telegram).

## 1. Repo và nhánh
Repo: https://github.com/thebrainago/brain2 (công khai). `main` là lịch sử dài 1.000+ commit; **việc 2026-11/12 nằm ở các nhánh `grok/*`, chưa merge vào main**.

| Nhánh | Nội dung | Trạng thái |
|---|---|---|
| `grok/scenarios-v3` | Nghiên cứu 28/11: hệ vàng + SP500, số MT5 tick thật, deals từng hệ (`grok_systems/`) | Số gốc để dựng lại mọi thứ sau |
| `grok/handoff-20261129` | Bàn giao máy nhà 29/11, backtest vĩ mô, DCA, việc còn mở (`grok_handoff/`) | Tham khảo |
| `grok/backtest-gop-2911` | Gộp 12 hệ "Cân bằng" trên một dòng thời gian (`backtest_gop_2911/`) | Xong |
| `grok/portfolio-layer` | Lớp quản lý chung + nhân lot ×2 (`backtest_portfolio_layer/`, `may_vps/he_2911/he_layer.py`) | **Đang chạy trên demo từ 02/12 10:15** |
| `grok/tet2027-vang` | Kế hoạch vàng Tết 2027, tài khoản cent thật chỉ đọc (`research/tet2027_vang/`) | Phân tích xong (V1) |
| `grok/vps-maintenance`, `may_vps/backup` | Xoay log, harden VPS, sao lưu cấu hình VPS (không secret) | Xong |
| `main` (thư mục `may_vps/`) | Báo Telegram, he_2911 bản trước lớp chung | Đang chạy |
| Nhánh cũ (`seeker/*`, `evo/*`, `vong2/*`, `claude/*`, `gann/*`) | Pha Seeker/QuantLab/MT5 tester tháng 8–10/2026 | Đã dừng; chỉ để tra cứu |

## 2. Đang chạy thật (demo) — 02/12/2026
- **Hệ 29/11 "Cân bằng"**: 7 hệ vàng (XAUUSDm: g2, x1, xs2, xs4, xs6, xs7, xs10) + 5 hệ SP500 (US500m: u13, u12, u2, up1, up2) trên **demo Exness**. EA `BRAIN_XuLiLenh_r5L` (12 chart) đọc `Common\Files\he2911\*.csv`; `he_run` (Python, VPS) ghi CSV khi có tín hiệu mới.
- Lot demo ×1,5 (01/12) → **×2** (02/12). Vàng: g2 0,06; x1 0,04. SP500: u13 3,34; u12 2,58; u2 2,10; up1 2,82; up2 3,22. Sau khi nạp lại EA: xs2 0,18; xs4 0,16; xs6 0,16; xs7 0,24; xs10 0,24 (xem `may_vps/he_2911/he_config.json`).
- **Lớp quản lý chung (live 02/12 10:15)**: trần tổng lot vàng 0,50 / US500 14; trailing chung theo symbol (kích hoạt khi lãi ≥ 2 ATR(H1,14), đóng hết khi tụt 1 ATR từ đỉnh).
- **Chưa xong**: nạp lại EA r5L trên 12 chart khi demo phẳng (để chặn lot ở lệnh nhồi + đưa 5 hệ scalp vàng lên ×2). Không tắt MT5, không reboot.
- Báo Telegram ngắn (kế hoạch phiên 06:30/14:00/19:30, vào lệnh, đổi hướng) và watchdog trong `may_vps/tele_vps/`.
- Dữ liệu: gateway Fxaurum–Rithmic (ES/GC), HistData/Dukascopy M1, tick XM. Nguồn tín hiệu v2 cần tick tương lai sống; riêng MT5 không tự tạo được.
- Kế hoạch tương lai gần: nạp EA khóa cuối tuần theo giờ New York trước 14/03/2027; theo dõi file `Windows evaluation` hết hạn 29/05/2027 (VPS).

## 3. Số đo thật (đọc từ file trong repo)
**Gộp 12 hệ**, sách cent 100 USD, 01/06–25/11/2026 (`backtest_gop_2911/ket_qua/`): lãi 211,90 USD, DD gộp 8,85 (vàng 7 hệ: 129,62 / 8,16; SPX 5 hệ: 82,29 / 9,50). Không tập con 2–4 hệ nào có lãi/DD bằng cả 12 hệ (23,9 so với tốt nhất ~15,6).
**Lớp quản lý chung** (deals thật, mô phỏng, lot demo ×1,5 trên vốn 10.000; `backtest_portfolio_layer/ket_qua/`):
| | Lãi | DD | PF | Ký quỹ đỉnh |
|---|---|---|---|---|
| Nền, 12 hệ độc lập | 32.923 | 1.911 | 2,01 | 1.276 |
| Có lớp chung (trần 0,25/7 + trailing 2/1 ATR) | 31.996 | 1.390 | 2,19 | 736 |
**Nhân lot** (có lớp chung): ×1,5 lãi 48.746 / DD 20,9%; **×2 lãi 63.992 / DD 27,8%** (thử sức 1,5 lần: 41,7%); ×2,5 lãi 80.831 / DD 34,7%; ×3 lãi 95.987 / DD 41,7%. Không mức nào bị gọi ký quỹ (1:200).
Họ luật đã thử và **không dùng**: giới hạn số hệ cùng chiều, khoảng cách tối thiểu cùng chiều (mất 11–39% lãi), cắt lỗ tổng, giới hạn thời gian giữ, cắt lệnh kẹt, chốt lãi tổng, trần ký quỹ (đều làm DD tăng hoặc không tác dụng).
**Tết 2027 vàng** (tài khoản cent thật, chỉ đọc): mùa vụ 01/12→Tết 15/22 năm tăng, TB +3,64%, tệ nhất −12,71%; V1 = giữ 4 lệnh, không DCA nếu không nạp thêm, nhồi bằng lãi khi D1 đóng cửa > 3.705, đóng hết 05/02/2027.

## 4. Giới hạn trung thực — đừng bỏ qua
- Chỉ **6 tháng** dữ liệu (01/06–25/11/2026); DD lớn nhất (09/2026) chi phối; hệ được chọn trên chính cửa sổ này nên là **trong mẫu**. Lãi 63.992/10.000 vốn không phải kỳ vọng thực tế.
- **Không có phiên MT5 Strategy Tester gộp** cho lớp chung (mô phỏng từ deals từng hệ). Giỏ vàng/SP500 là kiểu nhồi nghịch không SL: rủi ro đuôi (gap) lớn hơn DD lịch sử. Số thật thường xấu hơn test 1,5–2 lần.
- Test trên CFD XM, chạy demo Exness; hợp đồng US500c của Exness cent chưa xác nhận. Spread giả định vàng 0,25 / SPX 0,6.
- Forward test mới có ~vài ngày: chưa đủ để kết luận.

## 5. Việc tiếp theo, theo thứ tự
1. Nạp lại EA r5L khi demo phẳng; kiểm tra lot thực tế khớp `he_config.json`.
2. Ghi sổ **live vs backtest** hằng ngày (lãi, DD, số lệnh, slippage so với deals mô phỏng); báo lệch > 30%.
3. Chạy lại lớp chung bằng MT5 Strategy Tester trên máy nhà (khi bật): xác nhận trần/trailing.
4. Thêm lịch sử dài hơn (≥ 18 tháng) và walk-forward theo tháng cho 12 hệ + lớp chung.
5. Khi demo ≥ 4 tuần: quyết định có tăng lot hay không (chủ dự án quyết; không tự ý).
6. Dọn repo: gộp các nhánh `grok/*` vào main bằng PR sau khi chủ duyệt.

## 6. Cách làm việc
- Đừng commit từ `/workspace/brain2` trên box (bẩn); dùng worktree sạch: `git worktree add ../brain2_x -b <nhanh> origin/main`.
- Chạy lại backtest: `backtest_gop_2911/gop_2911.py`, `backtest_portfolio_layer/pl_prep.py → pl_run.py → pl_final.py → pl_scale.py` (cần deals từ `grok/scenarios-v3: grok_systems/v3/r4/deals/`).
- Mỗi lần xong việc: báo chủ 3–8 dòng: xong / chưa / kẹt / cần anh làm gì.
