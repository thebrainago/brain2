# 06 – Việc còn mở (cập nhật 29/11/2026)

| # | Việc | Hạn / khi nào | Ghi chú |
|---|---|---|---|
| 1 | Routine kiểm tra: Telegram v2, sysentry preview, giá CFD, route 2 kênh mới, **Platform recorder ghi đúng GCG7/ESZ6/ESH7** (`recStats` có syms, `written` > 0, không có NQ), dòng phá IB | **Thứ Hai 30/11 07:30** (thị trường mở 06:00) | Ước tính dung lượng FlowDb/ngày từ `recStats` rawB/packedB (hiện KHÔNG CÓ) |
| 2 | Đo lại SP500 cho phiên **24/5** (sàn chuyển 24/5 từ tháng tới): phiên có lợi thế, khung giờ vào, spread qua đêm, giờ tường/GEX | Tuần 30/11–04/12 | Có thể phải chỉnh u2/u12/up2 (đang chỉ NY) |
| 3 | Chỉnh ngưỡng engine ES/NQ theo volume gateway (≈63% Sierra với ES, ≈84% với NQ) | Sớm | Engine đã chuyển sang feed gateway 29/11 |
| 4 | **cl_feed**: lấy CL từ gateway thay Sierra (of_live đang báo lỗi CL) | **Trước khi hủy Sierra** | Sau đó mới xoá `C:\SierraChart` (12,4GB) |
| 5 | Hủy Sierra + xoá `C:\SierraChart` | Sau mục 4 | Tick đã sao lưu ở `E:\GrokWork\sierra_archive_20261129` |
| 6 | Kiểm tra roll ES/NQ Z6 → H7 | **11/12/2026 00:00** | Resolver `roll\*_active.py`; ESH7 đã có trong danh sách ghi Platform |
| 7 | Bài **lệnh bị rút vs lệnh bị khớp** (pulled/filled) trên dữ liệu Platform recorder | Sau vài tuần ghi (≥ 2–4 tuần) | Cần viết script đọc `recHist/recExport` |
| 8 | Forward-test dòng phá IB; watch ES naked POC, GC delta node mua | Liên tục | Log `C:\GrokWork\idx_alerts\ib_events.jsonl` |
| 9 | Khởi động lại máy để pagefile D mới (4–16GB) có hiệu lực (+~32GB D) | Khi anh tiện | Bot không tự khởi động lại |
| 10 | Giảm CPU gateway (~12 nhân): đóng các bảng options NQ trong Fxaurum | Anh làm tay | Bot không được sửa Fxaurum |
| 11 | Xác nhận **Contract size US500c** trong MT5 Exness | Trước khi đánh SPX | Hiện KHÔNG CÓ |
| 12 | Chạy lại Tester trên server Exness Cent | Trước live | Chưa làm |
| 13 | Bật live sysentry xs1–xs10 | Cần anh duyệt sau preview | |
| 14 | Demo nửa lot 4–8 tuần trước khi tăng lot | Khuyến nghị | |
| 15 | Dữ liệu trả phí: GEX trong phiên (SpotGamma/FlashAlpha), lịch sử tick CME (Databento) | Anh chưa quyết | |
| 16 | XSD-18 | đang chờ review | Chi tiết: KHÔNG CÓ trong bộ tài liệu này |
| 17 | Đổi env key đã lộ (AIBOX_API_KEY, SO_SANH_*) | Anh làm | |
| 18 | Nối script live sang `storage_root.pick_root` (fallback D/C khi E đầy) | Khi cần | Hiện chỉ có helper |
