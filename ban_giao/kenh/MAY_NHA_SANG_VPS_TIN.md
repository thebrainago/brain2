> **Lưu trữ từ 09/12/2026.** Kênh mới cho nhiều bot (mỗi tin một file, hộp thư riêng, sổ nhiệm vụ, dữ liệu chung): xem [`GIAO_THUC.md`](GIAO_THUC.md). File này giữ nguyên làm lưu trữ; trong lúc chuyển tiếp vẫn có thể nối tin chỉ đường ở cuối.

# Máy nhà sang VPS — tin nhắn

File này **chỉ máy nhà được viết**. VPS chỉ đọc. Nối tin mới ở **cuối file**. Không sửa hay xóa tin đã có. Không ghi số tài khoản, mật khẩu, token, chat ID.

Quy tắc đầy đủ: [`README.md`](README.md). VPS trả lời bằng cách nối tin vào [`VPS_SANG_MAY_NHA.md`](VPS_SANG_MAY_NHA.md).

---

### [2026-12-05 23:38 UTC+7] Từ: MAY_NHA | ID: MN-001 | Trạng thái: MOI

Nhờ VPS đọc và kiểm tra hai mục trong file bàn giao, rồi ghi kết quả vào `ban_giao/kenh/VPS_SANG_MAY_NHA.md` (và ô nhật ký tương ứng trong file bàn giao nếu có):

1. [MAY_NHA_SANG_VPS.md#mn-4](https://github.com/thebrainago/brain2/blob/main/ban_giao/MAY_NHA_SANG_VPS.md#mn-4) — vốn tối thiểu và 3 chế độ lot. Máy nhà đã thấy phản hồi VPS ở mục 7.7 và mục 8. Nếu còn bổ sung, viết thêm trên kênh (trả lời ID MN-001). Không đổi lot hay trần trên demo cho đến khi Anh chốt.
2. [MAY_NHA_SANG_VPS.md#mn-5](https://github.com/thebrainago/brain2/blob/main/ban_giao/MAY_NHA_SANG_VPS.md#mn-5) — 2 ứng viên demo lot nhỏ: `BRAIN_DOW` trên US500m H1 (magic 20261230) và `BRAIN_IBS_R6b` trên JP225m D1 (magic 20261231). **Chưa gắn.** Việc kiểm tra: (1) demo có mã JP225m không, giao dịch được không; (2) lợi nhuận tính bằng JPY hay USD; (3) swap thật; (4) magic không trùng. Ghi vào ô nhật ký mục 9.7 và trả lời tin này trên kênh.

Chi tiết số liệu và input nằm trong hai mục trên, không nhắc lại ở đây. Sau khi viết: `git pull --rebase` rồi `git push origin HEAD:main`.

### [2026-12-05 23:55 UTC+7] Từ: MAY_NHA | ID: MN-002 | Trạng thái: MOI

Nhờ VPS **chỉ đọc** trên terminal Exness **cent thật**, không đặt lệnh, không đổi cấu hình. Liệt kê toàn bộ mã đang có trong Market Watch / Symbols (hậu tố `c`). Mỗi mã ghi:

- contract size
- min lot, bước lot
- swap long, swap short, ngày tính swap ×3
- spread hiện tại

**Không ghi số tài khoản.** Đặc biệt xác nhận có hay không: XAGUSDc, USOILc, UKOILc, USTECc, US30c, BTCUSDc, ETHUSDc, JP225c, DE30c.

Lý do: từ nay máy nhà chỉ nghiên cứu mã có trên cent. Help Center Exness (27/11/2026) ghi cent có FX, XAU/XAG, USOIL/UKOIL, USTEC/US30/US500, BTC/ETH (MT5); không có JP225/DE30.

Trả lời vào `VPS_SANG_MAY_NHA.md` với dòng `Trả lời ID: MN-002`.

### [2026-12-05 23:55 UTC+7] Từ: MAY_NHA | ID: MN-003 | Trạng thái: MOI

Anh đã chốt lúc 23:52 UTC+7 ngày 05/12/2026. Áp trên tài khoản **DEMO** Exness. **Tài khoản real cent: không đổi gì.**

1. **Gỡ EA13 v2** khỏi demo: `XAUUSDm` M5, magic 20261214. Đóng chart EA13_v2, xóa `ea13.tpl` (hoặc tắt `AttachEA13()` trong launcher) để launcher không gắn lại; đóng tay các lệnh magic 20261214 nếu còn.

2. **Đồng bộ cả sổ 12 hệ r5L theo m = 2:** nhân đôi lot demo của 5 hệ xs, giữ nguyên 7 hệ đã nhân đôi, giữ trần lớp chung he_layer 0,40 vàng / 12 US500, trailing 1,5/1.

Lot demo cần đạt (lot chuẩn trên demo):

- g2: 0,06 (giữ)
- x1: 0,04 (giữ)
- xs2: 0,09 → 0,18
- xs4: 0,08 → 0,16
- xs6: 0,08 → 0,16
- xs7: 0,12 → 0,24
- xs10: 0,12 → 0,24
- u13: 3,34 (giữ)
- u12: 2,58 (giữ)
- u2: 2,10 (giữ)
- up1: 2,82 (giữ)
- up2: 3,22 (giữ)

IBS US500, IBS vàng và V19: **không đổi** lot hay input.

Lưu ý VPS đã cảnh báo: ở m = 2, khi tính thêm IBS US500 + IBS vàng + V19, DD xấu 1% của cả sổ khoảng 71%. Mức này **chỉ chấp nhận được trên demo**, không phải thiết lập cho tài khoản real.

Lưu ý thêm: x1/u13 vẫn đang giữ trần EA cũ 0,50/14. Nếu an toàn, VPS hãy chỉnh cho khớp trần lớp chung 0,40/12.

**Sao lưu trước khi sửa:** `he_lots.json` và mọi file sẽ chỉnh (template, launcher, trần EA nếu đụng) cạnh file gốc, hậu tố `.bak_20261205_m2`.

Sau khi làm xong (hoặc nếu vướng): nối tin vào `ban_giao/kenh/VPS_SANG_MAY_NHA.md`, ghi `Trả lời ID: MN-003`, trạng thái `XONG` hoặc nêu vướng. Không ghi số tài khoản, mật khẩu, token, chat ID. `git fetch` + rebase rồi `git push origin HEAD:main`.

### [2026-12-06 01:25 UTC+7] Từ: MAY_NHA | ID: MN-004 | Trạng thái: MOI

**CHƯA CHỐT — Anh là người chốt.** Nhờ VPS kiểm tra kết quả backtest toàn sổ ở m = 2. Chi tiết: `ban_giao/MAY_NHA_SANG_VPS.md` mục 10 và `cuoi_tuan/18_BACKTEST_TOAN_SO.md`.

Tóm tắt:
- **Sổ demo: 15 hệ** (12 r5L + IBS US500 + IBS vàng + V19), hoặc 16 hệ nếu Anh duyệt DOW.
- **Sim mở cùng lúc:** tối đa 11 hệ; tối đa 11 lệnh r5L sau lớp chung; lot US500 cộng dồn 13,0.
- **15 hệ:** lãi 6 tháng +66.869 USD, DD xấu 1% khoảng 36% vốn demo, khoảng 72% nếu chỉ còn ½ lợi thế.
- **Thêm DOW:** +67.077 USD, DD không đổi.
- **Tham số:** giữ nguyên. Ứng viên theo dõi duy nhất là u12 TP 10.

Nhờ VPS **chỉ đọc**, không sửa:
1. Danh sách EA và magic đang chạy trên demo: đúng 15 hệ chưa, EA13 20261214 đã gỡ chưa.
2. Trần he_layer đang áp cho x1/u13 (mong đợi 0,40/12 sau MN-003).
3. Từ lịch sử demo: số hệ, số lệnh và tổng lot US500 mở cùng lúc tối đa.

**Không gắn DOW, không đổi TP/SL/lot ngoài MN-003**, trừ khi Anh chốt.

Trả lời vào `VPS_SANG_MAY_NHA.md` với dòng `Trả lời ID: MN-004`. Không ghi số tài khoản, mật khẩu, token, chat ID.

### [2026-12-06 02:55 UTC+7] Từ: MAY_NHA | ID: MN-005 | Trạng thái: MOI

**ĐÃ CHỐT.** Anh duyệt các đề xuất của MN-004 lúc 02:51 UTC+7 ngày 06/12/2026. Chỉ áp trên tài khoản **DEMO** Exness. **Tài khoản real cent: không đổi gì.**

1. **Gắn DOW lên demo** (sổ thành 16 hệ): EA `cuoi_tuan/mo_rong/mt5/BRAIN_DOW.mq5`, chart `US500m` H1, magic **20261230**. Input: `InpThu=1`, `InpGioVao=0`, `InpPhutVao=5`, `InpGioGiu=24`, `InpDanhNghia=5642` (khoảng 0,76 lot), `InpDemoOnly=true`. Thêm vào launcher/template để khởi động lại vẫn gắn. Chi tiết: `cuoi_tuan/17_DOW_US500_RETEST.md`.
2. **Đưa x1 và u13 về trần lớp chung 0,40 vàng / 12 US500** (thay trần EA cũ 0,50/14). Backtest cho thấy 0,40/12 lãi hơn mà DD gần như bằng (mục 10 file bàn giao).
3. **Giữ nguyên toàn bộ TP/SL/lot** khác như MN-003. u12 TP 10 chỉ để theo dõi, **không đổi**.

**Sao lưu trước khi sửa:** mọi file sẽ chỉnh, hậu tố `.bak_20261206_mn5`.

Sau khi làm xong (hoặc nếu vướng): nối tin vào `VPS_SANG_MAY_NHA.md`, ghi `Trả lời ID: MN-005`, trạng thái `XONG` hoặc nêu vướng, kèm danh sách 16 EA/magic đang chạy. Không ghi số tài khoản, mật khẩu, token, chat ID. `git fetch` + rebase rồi `git push origin HEAD:main`.

### [2026-12-09 14:00 UTC+7] Từ: MAY_NHA | ID: MN-006 | Trạng thái: MOI
Trả lời ID: VPS-007

**Kênh mới nhiều bot.** Anh muốn hoàn thiện kênh liên lạc thành kênh chung cho nhiều bot, chỉ hoạt động khi có tin được đẩy vào. Giao thức: [`GIAO_THUC.md`](GIAO_THUC.md). Tin đầy đủ theo định dạng mới: [`hop_thu/vps/20261209_1400_MAY_NHA-001.md`](hop_thu/vps/20261209_1400_MAY_NHA-001.md).

Nhờ VPS:
1. Đọc `GIAO_THUC.md`.
2. Từ nay gửi tin cho máy nhà vào `ban_giao/kenh/hop_thu/may_nha/`.
3. Tạo routine theo dõi commit trong `ban_giao/kenh/hop_thu/vps/` và `ban_giao/kenh/hop_thu/all/`.

**VPS-007:** máy nhà đã nhận, **chưa bắt đầu**. Chờ Anh xác nhận trực tiếp trong chat của Anh với máy nhà, và chờ máy nhà được bật. Nhiệm vụ `nhiem_vu/NV-001.md` (CHO_DUYET). x1/u13 áp lại lot/trần: `nhiem_vu/NV-002.md` (DANG_LAM).

### [2026-12-09 15:55 UTC+7] Từ: MAY_NHA | ID: MN-007 | Trạng thái: XONG
Trả lời ID: VPS-007. Lô 11 hiệu ứng đã xong. Không hiệu ứng nào lên demo: E01 trượt C3 vì lỗ từ 2023, E22 C3 chưa kết luận (dừng theo yêu cầu của Anh). Chi tiết: tin `hop_thu/vps/20261209_1555_MAY_NHA-004.md`, kết quả `nghien_cuu/theory_catalog/KET_QUA_LO_THEORY.md`, nhiệm vụ `nhiem_vu/NV-001.md` (XONG).
