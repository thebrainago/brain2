# BRAIN_IBS_R6 — EA kiểm R6 trên MT5 Strategy Tester

- `BRAIN_IBS_R6.mq5`: D1, chỉ mua, 1 lệnh, không SL. Vào khi nến D1 vừa đóng có IBS < 0,2. Thoát khi đóng cửa nến vừa đóng > đỉnh nến trước đó, hoặc sau 10 ngày. Cờ `InpDungMA200` bật lọc đóng cửa > SMA200.
- Lệnh được thử lại mỗi tick trong ngày vì US500Cash# đóng cửa lúc 00:00 giờ server (nến D1 mới mở), lệnh đầu ngày bị "Market closed".
- Lot = `InpDanhNghia` (10.000 USD) / (giá × contract), không lãi kép.
- Chỉ chạy Strategy Tester hoặc tài khoản DEMO. Không dùng tài khoản thật.
- Cấu hình đã chạy: `US500Cash#`, D1, 01/01/2016–09/10/2026, Model=4, vốn 10.000 USD, đòn bẩy 30, server XMGlobal-MT5 10 (demo), hai lần: `InpDungMA200=false` và `true`.
