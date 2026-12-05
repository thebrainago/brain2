# Việc 3: tiến độ và bước tiếp theo (06/12/2026, giờ Việt Nam)

## Đã xong
- Tối ưu tổ hợp 12 hệ, stress lot: đề xuất u2 ×0,5, lot sách ×1 cho cent (xem `03_TOI_UU_VA_EA13.md` mục A).
- EA13 v1 (`ea13/EA13_TayAnh.mq5`) và v2 (`ea13/EA13_v2.mq5`, mặc định lọc D1 EMA200). Compile 0 lỗi.
- Test tick thật 09/2025–11/2026: v2 +4.543,24 / PF 1,27 / DD 17,4%, v1 +1.665,77 / PF 1,07 / DD 19,2%.
- Kiểm tra bền: 13 bản lân cận đều PF ≥ 1,14, 9/13 DD dưới 25%; theo quý 4/6 lãi, Q2 và Q3/2026 lỗ; chưa có dữ liệu Exness (mục D).

## Chưa làm
1. Test trên dữ liệu Exness thật (`XAUUSDm`/`XAUUSDc`): cần terminal Exness có lịch sử trên máy nhà, hoặc tải tick Exness về `E:\mt5_tester\p4`. VPS không dùng để test.
2. Quét trần lot 0,15–0,35 và cắt rổ −3/−5/−8% trên tick thật, rồi walk-forward 3 đoạn.
3. Chạy u2 ×0,5 cùng lớp trần lot và trailing chung (`backtest_portfolio_layer/pl_run.py`).
4. Bộ lọc cho đoạn giá đi ngang (ADX hoặc khoảng cách giá–EMA55 tối thiểu).

## Cách chạy test trên máy nhà
Tester `E:\mt5_tester\p4` (một test một lúc, báo trước nếu worker khác dùng). EA đã biên dịch vào `E:\mt5_tester\p4\MQL5\Experts\cuoi_tuan\`. Kịch bản chạy `D:\cuoi_tuan\ea13\runtest.ps1 -Name tên -Exp EA13_v2 -From 2025.09.01 -To 2026.11.25 -Inputs "InpDirEma=55;...;" -Model 4 -Sym GOLD.i#`. **Luôn đặt đủ input**, vì tester nhớ input của lần trước. D1 = 16408, H1 = 16385. Model 1 chạy khoảng 13 giây cho 15 tháng, Model 4 (tick thật) khoảng 5 phút. Chỉ tin số Model 4.

## Cách đưa EA13 v2 lên demo nếu qua kiểm tra
Chỉ làm khi Anh đồng ý và demo hết lệnh (GB-14). Không dùng tài khoản real.
1. Biên dịch `EA13_v2.mq5` bằng MetaEditor, đặt vào `MQL5\Experts` của terminal demo.
2. Gắn lên 1 chart `GOLD.i#` (XM demo) hoặc `XAUUSDm` (Exness demo), khung M5. Bật AutoTrading.
3. Input: `InpLot` 0,01; `InpMaxBuyLots` và `InpMaxSellLots` 0,10 lúc đầu (không phải 0,25); `InpMagic` 20261214 (khác 12 EA he_2911 là 20261129xx); giữ `InpUseFilter` true, `InpTrendTF` D1, các input còn lại theo mặc định.
4. Chạy tối thiểu 2 tuần, theo dõi lệnh, DD và log. Dừng nếu equity xuống dưới 85% vốn đầu hoặc có 2 tuần lỗ liên tiếp. Không chạy trên cùng symbol với EA khác của he_2911 nếu chưa tính trần lot chung.
5. Tăng trần lot lên 0,25 chỉ sau khi demo khớp với test (PF > 1,1, DD < 25%).
