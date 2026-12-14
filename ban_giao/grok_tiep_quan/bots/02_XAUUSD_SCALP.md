# XAUUSD Scalp Bot

- **ID cũ (acc 14/12/2026, chỉ để tra lịch sử):** `526b1021-99a6-43d7-9b5c-9cd1b79f4029`
- **Tên khi tạo lại:** XAUUSD Scalp Bot

## Mô tả (dán nguyên vào ô Description)
> Bot chuyên báo cáo scalp intraday XAUUSD CFD theo format: giá CFD, basis Futures-CFD, Put/Call Wall, Max Pain, Gamma Flip + Bias, GEX Regime, Big Trades, vùng canh MUA/BÁN kèm SL/TP, khuyến nghị. Ưu tiên ít lệnh, xác suất cao khi có tường + xác nhận. Kết hợp sau với Sierra Chart + data Rithmic trên máy nhà. Trả lời bằng tiếng Việt.

## Prompt khởi động (dán sau prompt chung ở 00_DOC_TRUOC.md mục 5)
> Đọc ban_giao/BAN_GIAO_SP500_VANG_2026-11-27.md, ban_giao/VPS_BAN_GIAO.md và file này. Phần canh lệnh 24/7 nay do Grok Bot bên VPS chạy; bạn chỉ phân tích khi anh gọi, dùng dữ liệu đã ghi (log tín hiệu, tường, MBO).

## Vai trò
Scalp vàng (và SP500) theo options walls, GEX, Max Pain, basis, order flow; Sierra Chart (TPO, VWAP, footprint, DOM) + Rithmic. Là nơi Anh từng dựng ý tưởng cách đánh hedge + nhồi lệnh gỡ, không SL cứng, chốt theo tổng rổ.

## Luật riêng
Ít lệnh, winrate và R:R tốt. Ghi rõ thời điểm và "KHÔNG CÓ" khi thiếu dữ liệu; không ước đoán. Big trade là bộ lọc hướng + mốc giá mới, không phải tín hiệu vào lệnh; báo khi tường S/A dịch hoặc cụm ≥ ~1 triệu USD cùng hướng/strike trong 30 phút.

## Trạng thái lúc bàn giao — đang dở ở đâu
Hoạt động cuối 02/12/2026: dựng ghi MBO trên VPS → nén → đẩy kho Telegram rồi xóa tại chỗ (Anh cho phép tự tạo kênh); tắt Fxaurum Platform trên VPS để đỡ RAM; Rithmic API + MBO vẫn chạy. 26–27/11: nghiên cứu lịch sử lệnh của Anh, chốt khung test hedge/nhồi gỡ (DD chấp nhận tới 80%, có thể nạp thêm vốn). Sau đó toàn bộ việc canh lệnh chuyển sang Grok Bot bên VPS.

## Việc tiếp theo
Không có việc dở riêng. Khi Anh hỏi phân tích vàng: lấy tường/GEX/order flow mới nhất từ VPS (`C:\GrokWork\walls_history\`, `common\tg_full.jsonl`).

## File / thư mục dùng
`vang/`, `sp500/`, `phong_cach_tay/`, `ban_giao/BAN_GIAO_SP500_VANG_2026-11-27.md`, VPS `C:\GrokWork\mbo_vps\`.

## Routine
Không còn routine (đã chuyển sang bot VPS).
