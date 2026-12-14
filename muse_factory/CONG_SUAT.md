# Công suất: một tài khoản Muse làm được bao nhiêu việc, cần bao nhiêu tài khoản

## Số liệu đo được (14/12/2026, tài khoản muse01, gói free)
| Mốc | % hạn mức tuần đã dùng | Việc đã làm |
|---|---|---|
| 14/12 16:46 | **5%** | clone brain2 + chạy một backtest Python nhẹ + bắt đầu cài Wine/MT5 (phần nhẹ) |
| 14/12 23:14 | **34%** | thêm ~1–1,5 giờ agent làm việc nặng liên tục: cài Wine/MT5, biên dịch EA, nhiều lần thử tester |
Hạn mức tuần reset **20/12** (không rõ giờ). Có thêm "1B token bổ sung" (0% dùng, không hết hạn) — **chưa rõ có bị trừ sau khi hạn mức tuần cạn không** (cần thử).

Suy ra: việc Python nhẹ ≈ **5%**, việc nặng nhiều giờ agent ≈ **~29% / 1–1,5 giờ**. Hạn mức dường như tính theo **mức agent làm việc (token)**, không phải thời gian máy chạy — nên "chạy nền rồi `sleep`" rẻ hơn nhiều so với agent liên tục thao tác (chưa đo riêng; đo ở lần chạy J0001).

## Ước tính mỗi tài khoản mỗi tuần (100%)
| Loại việc | % ước/việc | Việc/tuần/tài khoản |
|---|---|---|
| Backtest Python nhẹ, ít can thiệp (như J0001) | 8–12% | ~8–10 |
| Việc nặng nhiều giờ agent (cài đặt, gỡ lỗi liên tục) | 25–30% | **3–4** |
| Pilot trích sách (J0003, ≤ 60 trang) | 15–30% (chưa đo) | 3–6 |
| Sách đầy đủ ~300 trang | 60–100%+ (suy từ pilot) | ≈ 1 cuốn |
→ Quy đổi thô: **~3,5–5 giờ agent làm việc nặng / tài khoản / tuần**; giá tài khoản 5.000đ/tuần (bảo hành 7 ngày) ⇒ **~1.200–2.500đ cho mỗi việc nặng**.

## Cần bao nhiêu tài khoản để "chạy liên tục"
Hai cách hiểu:
- **Hàng đợi không bao giờ cạn** (khả thi): mỗi tuần 20 việc loại trung bình ⇒ **5–6 tài khoản** (~30.000đ/tuần). 10 việc/tuần ⇒ 3 tài khoản.
- **Agent hoạt động 24/7** (không cần): 168 giờ ÷ ~4,3 giờ/tài khoản ≈ 39 tài khoản/tuần (~195.000đ) — chỉ nên nếu việc thật sự cần agent suy nghĩ liên tục. Việc chạy nền dài tốn ít hạn mức hơn nên thực tế nhỏ hơn nhiều.
Khuyến nghị đợt đầu: **3 tài khoản** (muse01 đã dùng 34% + 2 mới), chạy J0001 và J0003, đo % tiêu hao thật rồi chỉnh bảng trên.

## Tuần tự hay song song?
- **Chạy trên Muse: song song** — mỗi tài khoản có máy ảo riêng (~1,5 CPU, 6 GB RAM, 150 GB đĩa). Nhiều tài khoản = nhiều CPU miễn phí; một VM đơn lẻ yếu nên đừng dồn việc CPU nặng vào một tài khoản.
- **Giao việc từ box: tuần tự** — mỗi lần chỉ mở **một** cửa sổ Chrome VPN (RAM box + chi phí Grok), dán tin nhắn khởi động ~5 phút rồi đóng, mở tài khoản kế. Dùng **profile Chrome riêng cho từng tài khoản** (`/home/box/chrome-profile/muse02`…) để giữ phiên đăng nhập, khỏi 2FA lại. Xem [VAN_HANH_BOX.md](VAN_HANH_BOX.md).
- Giao việc so le (cách nhau vài phút) vì tất cả cùng một IP VPN: tránh bị coi là bất thường.
- Chi phí Grok mỗi lần giao (đăng nhập có sẵn + dán + bấm Allow + kiểm preflight): ước vài phút trình duyệt ≈ vài chục xu USD, so với ~4 USD cho một buổi chiều quan sát Muse từng bước. Giao việc **ít mà dài** quan trọng hơn mua nhiều tài khoản.

## Cần đo ở tuần đầu
1. % tiêu hao thật của J0001 và J0003 (đọc ở màn hình Muse khi tài khoản kế được giao việc hoặc Anh xem).
2. Muse có chạy tiếp khi đóng trình duyệt không.
3. Token 1B bổ sung có dùng được sau khi hết hạn mức tuần không.
4. Hạn mức reset theo tuần lịch (20/12) hay 7 ngày kể từ lúc mua/dùng lần đầu.
Cập nhật bảng này sau tuần đầu.
