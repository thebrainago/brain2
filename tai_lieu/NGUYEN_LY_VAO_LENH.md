# Nguyên lý vào lệnh

Tài liệu tổng hợp ngày 02/12/2026. Chỉ ghi những gì đã được chủ dự án nêu hoặc đã ghi trong repo. Không phải luật mới. Chi tiết và số liệu nằm ở file nguồn bên dưới.

Có ba lớp việc khác nhau, không trộn thành một luật:

1. Cách anh giao dịch tay trên điện thoại.
2. Cách canh vàng / SP500 bằng tường quyền chọn + order flow (Sierra Chart + Rithmic).
3. Cách 12 hệ đã chốt 29/11 vào lệnh trên demo.

---

## 1. Phong cách giao dịch tay

Nguồn: [`CHI_THI_CHU_DU_AN.md`](../CHI_THI_CHU_DU_AN.md), [`TRI_NHO/00_DOC_TRUOC.md`](../TRI_NHO/00_DOC_TRUOC.md).

- Ưu tiên ít lệnh, setup rõ, xác suất cao hơn là vào dày.
- Không đặt SL cứng. Chủ dự án (16/10): đánh không SL, có thể chịu lỗ đến khi giá quay lại hoặc đến mức DCA hoàn vốn.
- Khi đã lãi: thoát bằng TP, hoặc kéo SL về hòa / dương.
- Khi sai: chờ giá quay lại; DCA ở vùng giá đẹp; hoặc nhồi theo chiều giá đang chạy để cắt lệnh sai; hoặc hedge. Không dùng một kiểu xử lý cho mọi trường hợp.
- Cây xử lý khi sai: nếu thị trường hồi quy thì chờ / DCA ở vùng đẹp; nếu đổi xu hướng thì nhồi thuận / hedge.
- Đơn vị làm việc là hệ ghép (nhiều nguồn lệnh + bản đồ vùng chung + bộ quản lý chung), không phải một chiến lược đứng một mình.
- Với kiểu không SL, không lấy win-rate hay lãi trung bình làm thước chính. Thước là lỗ treo tối đa, thời gian kẹt, số tầng DCA và vốn/ký quỹ cần để ngồi qua, cộng swap lúc kẹt.

Ví dụ anh nêu trong chỉ thị: SP500 mở phiên tăng, quét Judas về ONH, mua lot nhỏ, lời vài USD thì chốt hoặc kéo SL dương.

---

## 2. Canh vàng / SP500: ba lớp (từ 11/11/2026)

Nguồn: [`reports/nguon_live/NGUYEN_TAC_CANH_GAMMA_BIGTRADE.md`](../reports/nguon_live/NGUYEN_TAC_CANH_GAMMA_BIGTRADE.md), [`thebrain-data/BAN_GIAO_QUY_TRINH_BAO_CAO_XAU.md`](../thebrain-data/BAN_GIAO_QUY_TRINH_BAO_CAO_XAU.md), [`thebrain-data/HANDOFF_XAU-System.md`](../thebrain-data/HANDOFF_XAU-System.md).

1. Luật vào lệnh gốc (hệ đã lọc, hoặc vùng tường) quyết định vào khoảng đâu.
2. Lớp quyền chọn (GEX, gamma flip, call/put wall, Max Pain, big trade) quyết định có nên vào và vào bao nhiêu.
3. Lớp xác nhận order flow futures CME trên Sierra Chart + Rithmic (footprint, delta/CVD, lệnh lớn, heatmap, TPO, VWAP) quyết định điểm vào. Forex/CFD là OTC: tick volume XM không dùng làm footprint.

Cách đọc tường (rút gọn; đủ chi tiết ở file nguồn):

- Trên gamma flip: gamma dương, hay hồi về trung bình. Dưới flip: gamma âm, dễ chạy, hợp breakout.
- Put wall = hỗ trợ. Call wall = kháng cự / nam châm.
- Xếp vùng S / A / B / C theo mức trùng nhiều nguồn và nhiều kỳ đáo hạn. Ưu tiên vùng S/A.
- Không đặt limit rồi quên: tường kỳ ngắn mất khi đáo hạn; OI cập nhật mỗi sáng phiên Mỹ; big trade lớn có thể dời tường trong phiên.
- Basis (GC − CFD, hoặc ES/NQ − CFD) tính lại mỗi lần, cùng thời điểm, không dùng số cố định. Vùng CFD = vùng gốc − basis.
- Big trade là bộ lọc hướng và đánh dấu mức, không phải tín hiệu vào trực tiếp. Vào khi giá chạm tường + big trade cùng hướng + footprint thấy hấp thụ / delta đảo chiều.
- Khuyến nghị báo cáo: chỉ vào khi có tường và có xác nhận order flow.

Vùng canh trong báo cáo XAU (19/11): dựng quanh tường GEX / PBE / CBE / Sup / Res gần giá, cộng IB, VWAP phiên, đỉnh đáy ngày trước. SL ngoài tường 5–7 giá; TP1 về Max Pain / POC / VWAP gần; TP2 tường đối diện. Đây là khuôn báo cáo, chưa phải edge đã kiểm chứng (xem [`KET_QUA_VA_BAI_HOC.md`](KET_QUA_VA_BAI_HOC.md)).

Phiên theo dõi thường dùng: Á, Âu (London), Mỹ. Lịch canh bot từng ghi 14:00–23:30 giờ VN, thứ 2–6.

---

## 3. Bộ 12 hệ đã chốt 29/11 (demo)

Nguồn: [`may_vps/he_2911/README.md`](../may_vps/he_2911/README.md). Lớp quản lý chung (mô phỏng): nhánh [`grok/portfolio-layer`](https://github.com/thebrainago/brain2/tree/grok/portfolio-layer/backtest_portfolio_layer).

- Tín hiệu sinh từ đặc trưng order-flow futures (TickDb Rithmic / file scid) ghép lên nến M1 CFD, rồi ghi CSV cho EA `BRAIN_XuLiLenh_r5L`.
- Bảy hệ vàng (XAUUSDm) và năm hệ SP500 (US500m). Có hệ vào theo giỏ (nhiều tầng, không SL), có hệ scalp (có SL/TP và thời gian giữ).
- Mỗi hệ chạy độc lập trên một chart. Các hệ có thể vào cùng chiều, giá gần nhau — đó là thiết kế, không phải lỗi.
- Giỏ: giãn bước, lot đều, không SL; có khóa cuối tuần / ngày lễ (xem README).
- Mô phỏng lớp quản lý chung (01/06–25/11/2026, vốn 10.000 USD) chọn: trần tổng lot mỗi mã, cộng cả 12 hệ; trailing stop chung theo mã (kích hoạt khi lãi thả nổi đạt 2 ATR H1, đóng hết khi tụt 1 ATR so với đỉnh). Không cắt lỗ chung, không giới hạn giờ giữ, không cắt lệnh kẹt — các cách này làm sụt giảm tệ hơn trên dữ liệu đó.
- Giới hạn số lệnh cùng chiều hoặc khoảng cách tối thiểu giữa lệnh cùng chiều có giảm sụt giảm nhưng mất nhiều lãi, nên không chọn. Chi tiết số trong [`KET_QUA_VA_BAI_HOC.md`](KET_QUA_VA_BAI_HOC.md).

Bot không đặt, sửa hay đóng lệnh tài khoản thật.

---

## 4. Việc tìm chiến lược (The Brain)

Nguồn: [`BO_TIEU_CHI_MOI.md`](../BO_TIEU_CHI_MOI.md), [`CHI_THI_CHU_DU_AN.md`](../CHI_THI_CHU_DU_AN.md).

- Tiêu chí đạt duy nhất: DD < 80% vốn và CAGR > 10%/năm. CAGR thấp được nâng lot (hệ số k), miễn DD vẫn dưới 80%.
- p-value, Holm, placebo chỉ là nhãn, không dùng để loại ý tưởng.
- Ưu tiên nguồn có lịch sử thật và có mã. Kiểm định: tham số chỉ chọn trên tập train, walk-forward, tính phí/trượt thật, tối ưu riêng từng mã.

Cách cài chart Sierra / Rithmic: [`CAI_DAT_TEMPLATE_RITHMIC.md`](CAI_DAT_TEMPLATE_RITHMIC.md).
