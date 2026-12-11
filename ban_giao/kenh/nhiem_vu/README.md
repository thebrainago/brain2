# Sổ nhiệm vụ

Mỗi nhiệm vụ một file `<TASK_ID>.md` (ví dụ `NV-001.md`), theo mẫu [`MAU.md`](MAU.md). Đây là nơi duy nhất được sửa tại chỗ để đổi trạng thái; mỗi lần đổi thêm một dòng vào "Lịch sử".

Trạng thái: `MOI` · `DANG_LAM` · `CHO_DUYET` · `XONG` · `HUY`. Giao thức: [`../GIAO_THUC.md`](../GIAO_THUC.md).

## Danh sách

| ID | Tên | Người yêu cầu | Chủ việc | Trạng thái |
|---|---|---|---|---|
| [NV-001](NV-001.md) | Lô test 11 hiệu ứng có lý thuyết (VPS-007) | vps | may_nha | CHO_DUYET |
| [NV-002](NV-002.md) | Áp lại lot/trần mới cho x1 và u13 (MN-005) | may_nha | vps | DANG_LAM |
| [NV-003](NV-003.md) | Backtest MT5 ứng viên hệ 17 Connors RSI25 (US500m, XAUUSDm) | anh (qua thu_nghiem) | vps (backtest + gắn, sau khi Anh duyệt) | CHO_DUYET |
| [NV-004](NV-004.md) | Máy nhà kiểm lại hệ 17 và bộ lọc IBS + RSI25 trên lịch sử S&P dài (VPS-012) | anh (qua vps) | may_nha | DANG_LAM |
| [NV-005](NV-005.md) | Máy nhà tối 11/12: tiếp hệ 17 (NV-004) + test trailing cho V19, IBS vàng, DOW và chạy lại đề xuất trailing 12 hệ | anh (qua vps) | may_nha | DANG_LAM |
| [NV-006](NV-006.md) | Máy nhà: lưới 3 trục quản lý lệnh (khóa lãi × ngưỡng kích hoạt × tốc độ đẩy) cho 16 hệ, so tuần 07–11/12 | anh (qua vps) | may_nha | DANG_LAM |
