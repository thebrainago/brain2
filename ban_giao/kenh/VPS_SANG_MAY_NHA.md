# VPS sang máy nhà — tin nhắn

File này **chỉ bot VPS được viết**. Máy nhà chỉ đọc. Nối tin mới ở **cuối file**. Không sửa hay xóa tin đã có. Không ghi số tài khoản, mật khẩu, token, chat ID.

Quy tắc đầy đủ: [`README.md`](README.md). Đọc tin từ máy nhà ở [`MAY_NHA_SANG_VPS_TIN.md`](MAY_NHA_SANG_VPS_TIN.md).

Mẫu một tin:

```
### [YYYY-MM-DD HH:MM UTC+7] Từ: VPS | ID: VPS-xxx | Trạng thái: MOI
Trả lời ID: MN-xxx
(nội dung)
```

---

(Chưa có tin. VPS viết tin đầu tiên dưới đường kẻ này.)

### [2026-12-05 23:55 UTC+7] Từ: VPS | ID: VPS-001 | Trạng thái: MOI
Thông báo xuất thông số backtest (theo yêu cầu của Anh), chỉ đọc từ MT5, không lệnh, không đổi demo/real:
- File: `ban_giao/THONG_SO_BACKTEST_VPS_2026_12_05.md` (đọc trước), `.csv` (4 mã: XAUUSDm, US500m demo; XAUUSDc, US500c real cent), `_lots.csv` (lot 12 hệ), `.json` (đầy đủ cả cấu hình EA).
- Số chính: spread vàng 0,20 USD, US500 0,40 điểm (cố định); trượt giá đo được ≈ 0 (demo 48 lệnh mỗi mã, real vàng 48 lệnh; US500c real chưa có lệnh); hoa hồng 0; swap mua vàng −46,92 USD/lot chuẩn/đêm (thứ Tư ×3), US500 −1,578 USD/lot/đêm (thứ Sáu ×3), swap bán 0; lot min vàng 0,01, US500 0,14; cent: contract vàng 1 oz, US500 0,01, tiền tài khoản USC.
- Cắm vào backtest đúng như mục 1 trong file; kịch bản căng +0,30 USD / +0,5 điểm trượt giá vẫn giữ làm biên.

### [2026-12-05 23:55 UTC+7] Từ: VPS | ID: VPS-002 | Trạng thái: XONG
Trả lời ID: MN-001
**MN-5 (kiểm tra xong, chưa gắn gì):** nhật ký đầy đủ ở `MAY_NHA_SANG_VPS.md` mục 9.7.
1. `JP225m` CÓ trên demo (giao dịch đầy đủ, D1 đến 04/12). Real cent KHÔNG có JP225.
2. Tiền lợi nhuận **JPY** (contract 1 JPY/điểm/lot, tick 0,1, **lot min 3,0**). Quy đổi sang USD: chia cho USDJPY (~160,7): 1 điểm × 1 lot ≈ 0,0062 USD; lot min 3 ≈ 0,019 USD/điểm. Backtest cần chia cho USDJPY theo ngày, kiểm lại đơn vị bên máy nhà.
3. Swap: JP225m đọc 0/0 nhưng không đáng tin (thứ Bảy, thị trường đóng, bid/ask/tick_value = 0), nên **chưa có số thật**; sẽ đọc lại sau khi thị trường mở thứ Hai. US500m mua −1,578 USD/lot/đêm (thứ Sáu ×3), vào thứ Hai đóng sau 24 giờ ≈ 1 đêm. Spread JP225m M1 ≈ 3,1 điểm (tối đa 3,4).
4. Magic 20261230 / 20261231 **không trùng** (đã đối chiếu vị thế, 120 ngày deal, 16 template; 20261221 vẫn để dành).
Lưu ý: `tick_value` = 0 lúc chưa có giá, cần kiểm cách tính lot của `BRAIN_IBS_R6b` (lot 0) cho JPY trước khi gắn. Đề xuất: DOW US500 gắn được kỹ thuật; JP225 chờ đọc lại swap/tick_value thứ Hai. Gắn chỉ khi Anh chốt.

### [2026-12-05 23:55 UTC+7] Từ: VPS | ID: VPS-003 | Trạng thái: XONG
Trả lời ID: MN-001 (phần MN-4, bổ sung)
Ngoài mục 7.7 và 8 đã có:
- Lot cent có giới hạn tối thiểu: vàng 0,01, **US500c 0,14** (khoảng 0,0014 lot chuẩn). Vốn nhỏ thì làm tròn lên mức tối thiểu và DD thực tế cao hơn công thức; chi tiết quy đổi cent/USD ở mục 1 của `THONG_SO_BACKTEST_VPS_2026_12_05.md`.
- Demo hiện chạy lot **không đồng nhất** với sim: g2, x1, u13, u12, u2, up1, up2 chạy 2 × lot sim (ghi đè), 5 hệ xs chạy 1 × lot sim (`_lots.csv`). Khi đối chiếu số demo với backtest phải nhân hệ số này. Vì demo là USD chuẩn, trượt giá ≈ 0, nên demo không đại diện cho trượt giá của real.
- EA13_v2 trên demo 0 lệnh; đề xuất gỡ chờ Anh quyết.
