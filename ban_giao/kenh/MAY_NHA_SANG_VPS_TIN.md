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
