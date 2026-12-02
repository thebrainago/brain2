# Kết quả và bài học rút ra

Tài liệu tổng hợp ngày 02/12/2026. Mọi số đều lấy từ file nguồn, không phải số bịa. Mô phỏng thì ghi rõ là mô phỏng. File này không thay các báo cáo gốc — chỉ chỉ đường tới chúng.

Bảng họ chiến lược vòng 7–29 (14/10) không chép lại ở đây: [`tai_lieu/BANG_HO_CHIEN_LUOC.md`](BANG_HO_CHIEN_LUOC.md).

---

## 1. Tìm chiến lược và test MT5 (The Brain)

### 13/10/2026 — 630 lần chạy MT5

Nguồn: [`DANH_SACH_HE_DAT.md`](../DANH_SACH_HE_DAT.md).

- 197 cấu hình đạt cả trên đoạn dùng để chọn tham số (khoảng 2016–2022) lẫn đoạn để riêng ra kiểm tra (2023 đến 10/2026).
- Đây là bằng chứng MT5 mạnh nhất từng ghi trong sổ này. Chi tiết và rủi ro đọc trong chính file đó (cửa sổ dữ liệu, ghép đường vốn, mô phỏng Python là chuyện khác).

### 31/10/2026 — lỗi lot CSV phình khoảng 100 lần

Nguồn: [`TRI_NHO/TRANG_THAI.md`](../TRI_NHO/TRANG_THAI.md), [`reports/kiem_toan_he_dat.md`](../reports/kiem_toan_he_dat.md), [`ban_giao/BAN_GIAO_GROKBOT_2026-11-10.md`](../ban_giao/BAN_GIAO_GROKBOT_2026-11-10.md).

- Khi EA chạy kiểu vào từ CSV, lot trong CSV bị phình khoảng 100 lần → lãi và sụt giảm sai hoàn toàn.
- Hệ quả: 78 hệ từng gắn nhãn "ĐẠT" trong `reports/CHIEN_LUOC_DA_LOC.md` bị thay thế, phải chạy lại. Kết quả trước mốc này trong sổ mang trạng thái bị thay thế.
- Bài học: không tin nhãn "ĐẠT" trước khi đối chiếu lot và ngày vá. Kiểm toán 01/11: 5 hệ từng báo đạt, 0/5 còn đạt (chi tiết trong `reports/kiem_toan_he_dat.md`).

### 03/11/2026 — nâng lot trên tick thật, 8 hệ đạt

Nguồn: [`TRI_NHO/TRANG_THAI.md`](../TRI_NHO/TRANG_THAI.md).

Tám hệ đạt DD < 80% và CAGR > 10%/năm ở ít nhất một hệ số lot k (máy nhà, tick thật). Ví dụ: ghep60ff GBPCAD H1 k=10 CAGR 253,05% DD 27,89%; ghepe9b41 GBPNZD H4 k=10 CAGR 410,17% DD 36,40%. Bảng đủ 8 dòng nằm trong file trạng thái.

Giới hạn quan trọng: CSV tín hiệu hầu hết chỉ có khoảng 2024–2026 → kết quả vẫn in-sample. Cần tái sinh tín hiệu trên lịch sử dài. Đây không phải kỳ vọng khi chạy thật trên dữ liệu mới.

### 10/11/2026 — vòng 3 (V1 rồi V3)

Nguồn: [`ban_giao/BAN_GIAO_GROKBOT_2026-11-10.md`](../ban_giao/BAN_GIAO_GROKBOT_2026-11-10.md), báo cáo `reports/v3/`.

- Đạt V3 có điều kiện duy nhất: ghep60ff adxngang GBPCAD H1, lot CSV cố định. Lượt A (HistData M1, không tick thật) CAGR 15,32% DD 50,74%. Lượt B (99% tick thật) CAGR 58,96% DD 75,11%. Bộ quản lý lệnh chọn trên 2024–2026; bản lot theo vốn thì cháy.
- Đã trượt (không liệt kê hết): brainxlmrz (DD thật 92%), OnlyUJ 2245675 (MT5 lượt B −1,14%, V1 Python +32% là sai), nhiều hệ CSV ghép khác, Kivenara, MCA100, Friday Pro, RC105, Tendency EURUSD, phần Myfxbook đợt 1, FERRARI2009 IC.
- Một số hệ chưa kiểm định xong — không coi là trượt: b0be91 USDCAD H4, skea154 GBPCAD H4, mql5e52 EURGBP H1, lô 17/10 (197 cấu hình), UV2 NZDCAD, EMA_Cross_Demo AUDCAD, v.v.
- Bài học: mô phỏng Python có thể lạc quan so với MT5 tick thật (OnlyUJ). Lượt B đẹp hơn lượt A không có nghĩa đã chắc — cửa sổ ngắn và bộ quản lý chọn trên đúng cửa sổ đó.

---

## 2. Scalp vàng / order flow trên Sierra + Rithmic

Nguồn: [`thebrain-data/BAN_GIAO_QUY_TRINH_BAO_CAO_XAU.md`](../thebrain-data/BAN_GIAO_QUY_TRINH_BAO_CAO_XAU.md) (cập nhật 19/11), [`tai_lieu/SC_SEEKER_2026-11-18.md`](SC_SEEKER_2026-11-18.md).

Kết quả backtest đang dùng (file nguồn dặn đừng làm lại):

- Edge duy nhất được coi là vững: set C phiên London trên GC (14:00–20:00 giờ VN, c_ib_break_min 60, bắt buộc stacked imbalance). Khoảng 53 lệnh, khoảng +0,40R đến +0,42R sau phí (báo cáo 19/11 ghi ≈ +0,40R / ~53 lệnh; bàn giao Sierra 18/11 ghi 52 lệnh +0,42R).
- Set C phiên Á: âm (khoảng −0,37R) → đã tắt.
- Nới điều kiện phá IB, retest mức bật, trailing: âm hoặc không vững.
- Mười ý tưởng Brain Seeker ngày 18/11: không ý nào đủ chắc để báo live.
- Futures FX CME (6E/6J/6B/6A/6C): không có edge trong các lần đo đó.
- Chỉ báo / phân tích kỹ thuật thuần: không có edge trong backtest của ta.
- Tường GEX / Max Pain: mới là vùng phản ứng, chưa kiểm chứng. Cần đủ dữ liệu `fxa_levels.json` vài tuần rồi mới backtest.

Bài học: dữ liệu order flow thật (Sierra + Rithmic) không tự thành hệ. Lọc phiên và xác nhận imbalance quan trọng. Ít lệnh, chỉ giữ setup đã đo được.

---

## 3. SP500 và vàng tay_v2 (đến 27/11/2026)

Nguồn: [`ban_giao/BAN_GIAO_SP500_VANG_2026-11-27.md`](../ban_giao/BAN_GIAO_SP500_VANG_2026-11-27.md). Số USD dưới đây là kết quả đã đo trong các báo cáo được trích ở đó (một phần là mô phỏng / một phần MT5 — đọc file gốc trước khi dùng).

- Gắn luật ưu tiên data (big30 > delta15 > mức giá) vào HYB+AG làm điểm vào hoặc chặn DCA: không đạt. US500 lãi giảm từ +1.501,90 xuống khoảng +1.000, DD gần gấp đôi; XAU âm. Giữ 1–5 phút: mọi tín hiệu âm sau phí; lợi thế chỉ ở 30–60 phút → data dùng làm bộ lọc chiều, không phải tín hiệu vào ngắn.
- US500 — đạt trong các bài đó: tay_v2 lọc `p1_union_es` +657,83 USD, DD 1,77%. Bản nhân lot ×1,5 khi cùng chiều data / ×0,5 khi ngược: +920,39, DD 1,81%.
- XAU — chưa đạt trên MT5 tick thật: cửa sổ Python tháng 6–11 đẹp, nhưng MT5 tick thật 09/2025–11/2026 cháy. Python không phải proxy cho vàng. Nguyên nhân ghi trong bàn giao: đóng lỗ tổng 30% bị chạm liên tiếp trong các đợt chạy một chiều. Stress phải gồm cả gap vàng tăng.
- Đối chứng đã đạt trên MT5 trước đó: Hedge EMA55 H1 đảo 2 ATR ×1,5 = +13.051,52, DD 45,09%.

---

## 4. Lớp quản lý chung cho 12 hệ 29/11 (mô phỏng, 02/12/2026)

Nguồn: nhánh [`grok/portfolio-layer`](https://github.com/thebrainago/brain2/blob/grok/portfolio-layer/backtest_portfolio_layer/README.md), chưa nằm trên `main`. Đây là mô phỏng Python trên deals MT5 tick thật XM 01/06–25/11/2026, vốn tham chiếu 10.000 USD — không phải Strategy Tester.

Trên lot nền (lot demo đã ×1,5 lúc đo):

| Bộ | Lãi | Sụt giảm equity | Ký quỹ đỉnh (1:200) |
|---|---|---|---|
| 12 hệ độc lập, không luật chung | 32.923 | 1.911 | 1.276 |
| Trần lot + trailing chung (đề xuất) | 31.996 | 1.390 | 736 |

Luật đề xuất trên lot nền: trần vàng 0,25 lot, SP500 7 lot; trailing 2 ATR / 1 ATR theo mã.

Nhân lot kèm luật chung (bảng `backtest_portfolio_layer/ket_qua/nhan_lot.csv` trên cùng nhánh; cột `de_xuat`):

- ×1,5: lãi 48.746, sụt giảm 2.085 (20,9% vốn).
- ×2: lãi 63.992, sụt giảm 2.779 (27,8% vốn). Trần tương ứng vàng 0,50 / SP500 14.
- ×2,5: lãi 80.831, sụt giảm 3.475 (34,7% vốn). Cột stress 1,5 lần trong bảng đó = 52,1% vốn.
- ×3: lãi 95.987, sụt giảm 4.169 (41,7% vốn).

Bài học đã thử và không chọn (cùng dữ liệu 6 tháng):

- Cắt lỗ chung, giới hạn giờ giữ, cắt lệnh kẹt: làm sụt giảm tệ hơn (cắt đúng đáy của giỏ hồi quy).
- Giới hạn số hệ cùng chiều: 2 hệ giảm DD còn 1.455 nhưng mất 11% lãi.
- Khoảng cách tối thiểu giữa lệnh cùng chiều: DD giảm nhưng mất 20–39% lãi.
- Chỉ 6 tháng dữ liệu, một đợt sụt lớn (09/2026) chi phối. Số lãi 63.992 trên 10.000 là trong mẫu, không phải kỳ vọng chạy thật.

File README trên nhánh đó ghi "chưa triển khai lên demo" tại thời điểm viết. Trạng thái demo sau đó xem cấu hình máy và nhật ký phiên, không suy từ tài liệu này.

---

## 5. Bài học rút ra (gói lại)

1. Nhãn "ĐẠT" có thể sai vì lỗi kỹ thuật (lot CSV ×100) hoặc vì cửa sổ dữ liệu ngắn (CSV 2024–2026 = in-sample). Phải ghi rõ cách đo.
2. Mô phỏng Python không thay được MT5 tick thật, nhất là vàng.
3. Order flow và tường GEX là lớp xác nhận / vùng phản ứng; hầu hết ý tưởng mới chưa có edge, trừ set C London GC trong các lần đo đến 19/11.
4. Với rổ nhiều hệ cùng chiều: quản lý bằng trần lot và trailing chung tốt hơn cắt lỗ chung hay giới hạn số lệnh.
5. Tăng lot thì lãi và sụt giảm tăng cùng tỷ lệ. Trần an toàn nằm ở mức sụt giảm chịu được, không phải ở ký quỹ (trên dữ liệu đã đo, kể cả ×4 vẫn không cháy ký quỹ 1:200).
6. Chưa đo được thì ghi CHƯA ĐO ĐƯỢC. Không biến số trong mẫu thành kỳ vọng.
