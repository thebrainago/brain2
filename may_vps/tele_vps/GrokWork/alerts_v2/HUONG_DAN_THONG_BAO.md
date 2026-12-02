# HƯỚNG DẪN THÔNG BÁO TELEGRAM v2 (XAU · US500 · HỆ THỐNG) — 28/11/2026

Mẫu dưới đây lấy từ log 24–28/11 chạy qua bộ v2 (replay), không phải tin mới gửi. Chat và route giữ nguyên như cũ.

## 1. Quy tắc chung
- **Mã lệnh (ID)** dạng `X2411-02` (X = XAU, S = US500, ngày tháng, số thứ tự). Mọi tin sau đó về cùng một setup đều ghi đúng ID đó: vào vùng, dồn lệnh, DCA, dời SL, đóng, hủy.
- **Thứ tự dòng cố định:** 1) icon · loại tin · ID · giờ  2) hướng · Vào · SL · TP  3) Độ mạnh · Nguồn · Điểm  4) bối cảnh bias (chỉ khi cùng chiều, ngược bias hoặc đứng ngoài)  5) `Tay:` việc đánh tay  6) `🤖` dòng cho bot.
- **Dòng bot:** `ID|HÀNH_ĐỘNG|tài sản|BUY/SELL|vào|SL|TP|hệ số lot|tham chiếu|CFD`. Hành động: ARM, ENTER, ADD, MOVE_SL, PARTIAL, CLOSE, HOLD, CANCEL, WATCH. Giá `-` nghĩa là không đổi hoặc không áp dụng.
- Chỉ giá CFD, không ngoặc đơn, không chú thích dài. Giá GC thì ghi rõ `GC` và dòng bot có `|GC`, bot không được vào lệnh theo.
- Ngược bias thì lot x0.25 đến x0.5 và TP nhanh. Bias TRUNG TÍNH thì chỉ vào nửa size. DCA tối đa 1 lần và phải có SL chung.

## 2. Loại tin và việc phải làm
| Tin | Ý nghĩa | Tay |
|---|---|---|
| VÀO VÙNG ⭐ / DCA | Giá chạm vùng | Chờ M5 đóng xác nhận rồi mới vào |
| PHÁ MỨC | Giá phá mức chase | Đuổi sau M5 đóng ngoài mức, 1 lần |
| VÀO LỆNH / DỒN LỆNH | Bộ C/E của engine | Vào theo Vào/SL/TP, dồn lệnh dùng SL chung mới |
| DỜI SL / ĐÓNG / HỦY | Theo dõi lệnh theo ID | Làm đúng như dòng Tay |
| BIAS PHIÊN / KẾ HOẠCH | Tin đầu phiên, tách riêng | Đọc, chưa phải lệnh |
| BIAS ĐỔI / ĐỨNG NGOÀI / BIAS RÕ LẠI | Bias đã qua bộ lọc | Làm theo danh sách lệnh đang mở trong tin |

## 3. Mẫu thật
```
🔴 XAU · VÀO VÙNG ⭐ · X2411-02 · 08:09
BÁN · Vào 3657.3 · SL 3660.3 · TP 3646.9
Độ mạnh Yếu · Nguồn VWAP/profile
⚠️ NGƯỢC BIAS TĂNG · giảm size lot x0.25 · TP nhanh
Tay: chờ M5 đóng xác nhận trong vùng rồi vào · SL ngoài tường · lot x0.25
🤖 X2411-02|ARM|XAU|SELL|3657.3|3660.3|3646.9|0.25|-|CFD
```
```
🟢 XAU · DỒN LỆNH · X2411-25 · 22:25
MUA thêm · Vào 3558 · SL chung 3554 · TP 3568 · gốc X2411-23
Độ mạnh Mạnh · Nguồn dồn lệnh mua · Điểm 4/5
Bias TĂNG cùng chiều
Tay: thêm đúng 1 lần, dùng SL chung mới · không thêm lần 3 · lot x0.5
🤖 X2411-25|ADD|XAU|BUY|3558|3554|3568|0.5|X2411-23|CFD
```
```
🟢 XAU · DỜI SL · X2411-23 · 22:40
MUA · SL 3554→3555.5 hòa vốn · TP giữ 3568 · +1.0R · giá 3560.1
Lý do: đạt +1R
Tay: dời SL về hòa vốn · chốt 1 phần 50% nếu muốn khóa lãi
🤖 X2411-23|MOVE_SL|XAU|BUY|3555.5|3555.5|3568|-|-|CFD
🤖 X2411-23|PARTIAL|XAU|BUY|-|-|-|0.5|-|CFD
```
```
🟢 XAU · ĐÓNG · X2411-23 · 23:30
MUA · chạm TP 3568 · chốt lời · +2.0R · giá 3564.7
Tay: đóng toàn bộ X2411-23
🤖 X2411-23|CLOSE|XAU|BUY|-|-|-|-|TP|CFD
```
**Bias đổi đã xác nhận** (giữ ≥30 phút, ngoài VWAP ±2 ATR, cách lần đổi trước ≥60 phút):
```
🔄 US500 · BIAS ĐỔI · 13:34
TĂNG → GIẢM · tin cậy trung bình · đã xác nhận giữ 33 phút ngoài VWAP + 2 ATR
Lý do: giá dưới VWAP+POC; 2 nến M5 đóng cùng chiều
Lệnh ngược bias đang mở:
• S2611-08 MUA 7217.8: đóng, đang -0.2R
• S2611-10 MUA 7222.8: đóng, đang -0.4R
Chưa có ⭐ cùng chiều
Tay: không mở lệnh mới chỉ vì bias đổi · chỉ vào tại ⭐ hoặc DCA khi M5 xác nhận
🤖 BIAS|US500|SHORT|TB|since=13:34
🤖 S2611-08|CLOSE|US500|BUY|-|-|-|-|BIAS|CFD
🤖 S2611-10|CLOSE|US500|BUY|-|-|-|-|BIAS|CFD
```
**Đứng ngoài** (bias thô đảo ≥6 lần/60 phút, hoặc đã đổi 2 lần/4 giờ, hoặc đủ 6 lần/ngày). Ra khỏi khi một chiều ổn định đủ 60 phút:
```
🟡 US500 · ĐỨNG NGOÀI · 06:32
Bias đảo liên tục, chưa có hướng rõ · bias thô đảo chiều 6 lần trong 60 phút
Giữ nguyên trạng thái này tới khi một chiều ổn định đủ 60 phút, sớm nhất 07:32
Lệnh đang mở:
• S2611-03 MUA 7176.3: giữ SL không đổi, không DCA, đang +0.3R
• S2611-04 BÁN 7172.2: giữ SL không đổi, không DCA, đang -0.4R
• S2611-05 MUA 7179.4: giữ SL không đổi, không DCA, đang +0.2R
🤖 S2611-03|HOLD|US500|BUY|-|7146.3|7227.3|-|BIAS|CFD
```
**Hệ thống:**
```
🛠️ HỆ THỐNG · FEED · 22:42
Feed GC mất từ 24/11 22:42 · đã 13h53p — hệ thống đang mù, kiểm tra Sierra/Rithmic; giá cuối 3584.4 · GC.
Nguồn watchdog · Độ mạnh Mạnh
```

## 4. Xử lý lệnh đang mở khi bias đổi
- Lệnh cùng chiều bias mới: giữ, không nhắc.
- Lệnh ngược bias: đang lãi từ +0.5R thì **dời SL hòa vốn**, còn lại **đóng**. Lệnh đã ở hòa vốn thì giữ.
- Đứng ngoài: lãi từ +0.5R thì dời SL hòa vốn, còn lại giữ SL không đổi, **không DCA**, không mở lệnh mới.
- Bias đổi **không phải tín hiệu vào lệnh**. Chỉ vào tại ⭐ hoặc DCA khi M5 xác nhận.

## 5. Bật tắt
- `C:\GrokWork\alerts_v2\MODE`: `live` (gửi bản v2) · `shadow` (chỉ ghi `preview\preview.log`) · `off` (về như cũ ngay, không cần restart).
- Gỡ hẳn: `powershell -File C:\GrokWork\rollback_alerts_v2.ps1`. Bản gốc `alert_fmt.py` nằm ở `C:\GrokWork\backup_20261128_pre_alertsv2`.
