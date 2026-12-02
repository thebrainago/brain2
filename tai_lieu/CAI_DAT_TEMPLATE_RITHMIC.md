# Cách cài template Rithmic / Sierra Chart

Tài liệu ngày 02/12/2026. Gom từ [`thebrain-data/HANDOFF_XAU-System.md`](../thebrain-data/HANDOFF_XAU-System.md), [`may_vps/backup/RESTORE.md`](../may_vps/backup/RESTORE.md), [`may_vps/he_2911/README.md`](../may_vps/he_2911/README.md) và kiểm tra nhanh trên VPS cùng ngày (giờ VN).

Hai máy làm hai việc khác nhau:

- Máy nhà `DESKTOP-05PNLGF`: Sierra Chart nhìn chart (footprint, TPO, VWAP, depth) qua kết nối Rithmic.
- VPS `WIN-2A331NBQ5CQ`: Fxaurum Rithmic API lấy dữ liệu cho engine, không dùng Sierra Chart.

Không đưa mật khẩu, token, `license.key`, file đăng nhập RithmicUI (`.dat` và tương tự) vào git hay chat. Không đọc `E:\api.txt`. Trong tài liệu này, tên kết nối chỉ gọi là **Rithmic Paper Trading · Tokyo**. Khi cần đăng nhập: điền login Rithmic đã lưu trên máy, không commit.

---

## 1. Máy nhà — Sierra Chart + chartbook

### Phần mềm và kết nối

- Sierra Chart (bản ghi trong bàn giao 16/11: phiên bản 2982) đặt tại `C:\SierraChart`. Đây là bản Fxaurum (`SierraChartFXAURUM`).
- Kết nối dữ liệu: **Rithmic Direct - DTC**. Gói từng có: tick + aggressor (đủ footprint / delta / CVD), depth khi Sierra đang mở, Time & Sales, lệnh lớn, TPO / volume profile / VWAP.
- Gói đó **không** có: lịch sử bid/ask cũ, lịch sử depth, MBO trong Sierra, dữ liệu quyền chọn trong Sierra, xuất data.
- Mã vàng: hợp đồng front COMEX, ví dụ lúc lập chartbook là `GCZ6.COMEX`. Phải **đổi kỳ hạn** khi đáo hạn (sau đó máy từng dùng `GCG7` trên VPS). Chỉ số: `ES` / `NQ` (lúc lập là `ESZ6.CME`, `NQZ6.CME`).
- Máy nhà: GPU yếu — giữ chart nhẹ.

### Chartbook làm việc: `XAU-System-v1`

Đường dẫn trên máy nhà: `C:\SierraChart\Data\XAU-System-v1.Cht`.

Bố cục 2×2 (theo bàn giao 16/11, vẫn là chartbook đang dùng ngày 18/11):

| Ô | Chart | Nội dung |
|---|---|---|
| Trên trái, #1 | GC 5 phút, nến thường | VWAP có band, chấm lệnh lớn (≥ 20 hợp đồng), CVD. Tải 5 ngày, cập nhật 250 ms. |
| Trên phải, #4 | GC 1 phút footprint | Numbers Bars, Bid × Ask, imbalance chéo 300%, tối thiểu 20. Thang giá có thể khóa — kéo lại nếu giá chạy khỏi khung. |
| Dưới trái, #2 | GC 1 phút heatmap | Market Depth 20 mức, gộp 5 tick, 1 ngày, 1000 ms. |
| Dưới phải, #3 | GC 30 phút TPO | Có value area, 10 ngày. |

Study vẽ tường quyền chọn (nếu đã build): `C:\SierraChart\ACS_Source\XAU_OptionsWalls.cpp`, đọc `C:\GrokWork\walls.txt` khoảng 30 giây/lần. File chartbook có tham chiếu study `XAU_OptionsWalls`. Màu theo bàn giao: call wall đỏ, put wall xanh, gamma flip vàng, max pain tím, biên EM xám đứt.

Chartbook chỉ số (ES/NQ/CL/SI và micro): `C:\SierraChart\Data\XAU-Indices-v1.Cht`. Không nhầm với `XAU-System-v1`.

### Mở chartbook

1. Mở Sierra Chart (bản Fxaurum tại `C:\SierraChart`). Chạy quyền admin nếu máy đang để như vậy.
2. Vào kết nối dữ liệu, chọn Rithmic Direct - DTC, điền login Rithmic đã lưu, chọn kết nối **Rithmic Paper Trading · Tokyo**. Không lưu mật khẩu vào file sẽ commit.
3. File → Open Chartbook → `C:\SierraChart\Data\XAU-System-v1.Cht`.
4. Kiểm tra symbol còn đúng kỳ hạn front. Nếu mã cũ hết hạn, đổi sang hợp đồng mới rồi lưu chartbook.
5. Không xuất data. Bot không đặt lệnh từ Sierra.

### File cấm ghi đè

Không sửa, ghi đè hay xóa:

- `FXAURUM-Mod.Cht`
- `FXAURUM-Winter-Mod.Cht`

Bản sao lưu từng chốt: `C:\SierraChart_Backup\FXAURUM_2026-11-16`. Mỗi lần đụng Sierra, so hash hai file này với bản backup.

### File chartbook có đưa lên git không?

Không, trên nhánh này.

- `XAU-System-v1.Cht` có trên máy nhà và trong bản sao lưu riêng, nhưng bên trong có chuỗi định danh cá nhân nên không đưa lên repo công khai.
- Hai file Fxaurum-Mod là chartbook sản phẩm đã tùy biến, cũng không đưa lên repo công khai.
- Muốn lưu trên git sau này: mở chartbook trên máy nhà, gỡ thông tin cá nhân (nếu Sierra còn giữ), kiểm tra lại bằng cách tìm chuỗi đăng nhập / email, rồi thêm vào thư mục `tai_lieu/template_rithmic/` trên một nhánh, không commit cùng `license.key` hay file đăng nhập.

---

## 2. VPS — Fxaurum Rithmic API (lấy data, không phải Sierra)

Sierra Chart **không** chạy trên VPS. VPS dùng Fxaurum Platform + Rithmic API để ghi TickDb, rồi `he_feat.py` / engine đọc (chỉ đọc).

### Đường dẫn (kiểm tra VPS 02/12/2026, giờ VN)

- API: `C:\Users\Administrator\Desktop\FxaurumRithmicApi_v1.13.5.exe` (đang chạy). Tên file cài là v1.13.5; cửa sổ Platform có thể hiện số phiên bản giao diện khác — lấy theo file exe khi viết tài liệu.
- Platform: dưới `C:\Users\Administrator\AppData\Local\Fxaurum\platform\<thư mục phiên bản>\Fxaurum Platform.exe`.
- Cổng gateway nội bộ: `ws://127.0.0.1:9001/` (chỉ máy đó). Script `may_vps/grokwork/fxa/fxa_lib.py` kết nối cổng này.
- Thư mục data: `%LOCALAPPDATA%\FxaurumRithmic\` (TickDb / BarDb / FlowDb). **Không** đọc `license.key` hay file đăng nhập. **Không** đọc thư mục `RithmicUI` để lấy credential.
- File cài API (~124 MB) không nằm trong bản sao lưu public trên git.

Trên máy nhà (bàn giao 18/11) API từng cài tại `C:\Users\DUNG\Desktop\FxaurumRithmicApi_v1.13.5.exe`, data `%LOCALAPPDATA%\FxaurumRithmic\`.

### Cài và đăng nhập (máy mới hoặc sau khi mất phiên)

Chi tiết khôi phục cả VPS: [`may_vps/backup/RESTORE.md`](../may_vps/backup/RESTORE.md). Rút gọn phần Rithmic:

1. Cài Fxaurum Platform và Fxaurum Rithmic API (file exe trên Desktop nếu còn).
2. Mở API, đăng nhập bằng login Rithmic đã lưu, kết nối **Rithmic Paper Trading · Tokyo**. Đợi trạng thái connected.
3. Bấm **Open Platform** nếu Platform chưa chạy. Cổng 9001 phải lắng nghe.
4. Không bật tính năng vào lệnh hay copy-trade trong app (app có tính năng đó; để tắt, không dùng).
5. Điền lại cấu hình từ bản sao lưu **đầy đủ** (Drive, thư mục `VPS_backup`) nếu cần. Bản đó có thể chứa `license.key` — không copy vào repo public.
6. Bật các task liên quan khi RAM trống khoảng 300 MB trở lên. Trên VPS: `VPS-FxaLevels`, `VPS-FxaSupervisor`. Script tự mở lại khi API rớt: `C:\GrokWork\fxa\fxa_autoopen.ps1` (bản trong repo: `may_vps/grokwork/fxa/fxa_autoopen.ps1`).

Luồng data cho bộ 29/11: API ghi TickDb → `he_feat.py` đọc tăng dần; phần tick mới hơn được bù bằng `C:\GrokWork\feeds\*.scid` (chỉ đọc). Không chạy Strategy Tester trên VPS 4 GB. Không đóng Fxaurum Platform, Rithmic API, Edge, Grok Bot, các terminal MT5. Không reboot VPS nếu không được chủ dự án đồng ý.

### Việc phải làm tay sau khôi phục

Script `restore.ps1` không đăng nhập Rithmic giúp được. Phải đăng nhập Windows Administrator rồi đăng nhập API / Platform bằng tay. Phiên đăng nhập và TickDb không nằm trong bản sao lưu public (nặng và có thể chứa bí mật).

---

## 3. Luật an toàn (giữ nguyên)

- Bot chỉ đọc dữ liệu. Không đặt lệnh, không copy-trade.
- Không sửa file license / đăng nhập Rithmic, không sửa bên trong `SierraChartFXAURUM.exe`.
- Không commit mật khẩu, token, số tài khoản, log thô, feed, zip đầy đủ, file `.dat` / `license.key`.
- Máy nhà: không tắt terminal XM chính; không tự đổi nguồn hay sleep. Data lớn ghi ổ E, không nhồi ổ C.
