# tele_vps — Telegram trên VPS (01/12/2026)

Các phần Telegram của Hệ 29/11 chạy trên VPS demo, chỉnh từ bản sao lưu máy nhà `home_backup_20261201.zip`. Đường dẫn đã đổi sang VPS: `C:\GrokWork`, `C:\Users\Administrator\GrokWork`. Không có token, chat id hay mật khẩu trong repo.

## Tin ra kênh: luôn ngắn (lệnh anh 08:46)
`GrokWork/common/short_msg.py` được `alert_fmt.render` gọi ở bước cuối, nên mọi tin đi qua tg_route, tg_sender.ps1 hay tg_sender_idx.ps1 đều theo dạng:
```
📊 VÀNG · phiên Á · 08:53 · giá 3598
🟥 BÁN 3600 · SL 3603 · TP 3550
🟥 BÁN 3613 · SL 3616 · TP 3602

👉 Ưu tiên bán ở 3600; vượt 3602 thì đứng ngoài
```
- Mỗi dòng một vùng giá CFD, tối đa 3 vùng, rồi một dòng trống và một dòng 👉 việc nên làm.
- Không có mã lệnh, dòng máy 🤖/PLAN|, danh sách nguồn hay dấu ngoặc.
- Bản đầy đủ của tin, gồm cả dòng máy cho EA/demo, chỉ ghi vào `C:\GrokWork\common\tg_full.jsonl`.
- Tin bias trước phiên được gộp vào tin vùng.

### Trình bày (cập nhật 09:00)
- Các vùng cùng phía cách nhau khoảng 3 giá được gộp thành một dải; SL lấy SL ngoài cùng. Mỗi phía tối đa 2 dòng, tổng tối đa 3 dòng.
- TP hiển thị là mức đối diện gần nhất cách ít nhất 1 lần SL, hoặc TP1 của engine, lấy mức gần hơn. Nếu không có mức nào trong khoảng 4 lần SL thì hiện mục tiêu 2R. Số gốc của engine vẫn ghi trong tg_full.jsonl.
- Mức "đứng ngoài" luôn nằm ngoài SL xa nhất của phía ưu tiên.
- Vùng ưu tiên cách giá quá 25 giá thì không được làm ưu tiên và không hiện.
- Tin quản lý lệnh của av2 (dời SL, đóng, cảnh báo, hủy) được viết lại thành một dòng tiêu đề và một dòng 👉. Tin "giữ lệnh" chỉ ghi vào file.
- Dòng 🔎 vĩ mô không ra kênh; macro_filter chỉ ghi log, chạy lúc 05:30 và 13:00 qua task VPS-MacroFilter (`install_macro.ps1`).

### 4 loại tin (lệnh anh 09:06)
1. **Kế hoạch phiên.** Á lúc 06:30. Âu lúc 07:00 giờ London, tức 14:00 giờ VN mùa đông và 13:00 mùa hè. Mỹ lúc 07:30 giờ New York, tức 19:30 giờ VN mùa đông và 18:30 mùa hè. Mỗi task Âu/Mỹ chạy ở cả hai giờ, script tự bỏ lần lệch hơn 45 phút (`common/sess_times.py`). Dòng đầu ghi hướng đang giữ, sau đó 2–3 vùng CFD kèm SL/TP và dòng 👉.
2. **Vào lệnh.** Gồm hành động, vùng vào, SL, 🎯 TP1/TP2, một dòng "Lý do: … + nến M5 xác nhận" và dòng 👉.
3. **Đổi hướng.** Chỉ vòng bias v2 (`av2_daemon`) được đăng; tin đổi bias từ nguồn khác bị chặn và chỉ ghi file.
4. **Nhịp bias.** Đọc 15 phút một lần khi phiên sôi động (08:00 London đến 16:00 New York, ngày thường), 30 phút ngoài giờ.
   - Chỉ đổi khi 2 lần đọc liên tiếp cùng hướng mới.
   - Giữa 2 tin đổi hướng của cùng một mã cách ít nhất 60 phút.
   - Lật quá 2 lần trong 4 giờ thì chuyển sang đứng ngoài.
   - Bỏ luật "chop" theo từng 15 giây và luật dải ATR.

### Dòng vĩ mô (09:21)
Tin kế hoạch phiên, tin trả lời "1" và báo cáo 07:30 có thêm một dòng thông tin, đặt trước dòng 👉:
- Vàng: `Vĩ mô ngày nghiêng MUA · biên độ cao GVZ 32 · ngày chạy khoảng 73 giá · bước DCA khoảng 36–55`
- SP500: `Vĩ mô tuần nghiêng BÁN · VIX 24 biên độ cao · bước DCA khoảng 38`

Dòng này đọc `latest.json` do `macro_filter` (bản cuối theo HANDOFF 07) ghi ra. Dữ liệu cũ hơn 36 giờ hoặc có file `MACRO_OFF` thì bỏ dòng. Dòng này không đổi vùng, không chặn tin, không tính điểm.

## Thành phần
| Thư mục | Việc | Task |
|---|---|---|
| idx_alerts/cfd_quotes.py | Giá Exness XAUUSDm/US500m và basis đo lại mỗi lần, ghi `mt5_quotes.json`. Do he_run gọi 5 giây một lần, chỉ chạy trên tài khoản demo | trong VPS-HeRun |
| zone_snapshot, idx_alerts/idx_zone_snapshot.py | Tin vùng trước phiên lúc 06:30, 14:00 và 19:30 | VPS-ZoneSnap-*, VPS-IdxSnap-* |
| tg_cmd/tg_cmd.py | Gõ "1" trong kênh thì trả ngay vùng CFD ngắn. Chỉ trả lời chat có trong danh sách | VPS-TgCmd |
| zonewatch, watch | Cảnh báo chạm vùng và tín hiệu bất ngờ cho XAU | VPS-ZoneWatch, VPS-WatchdogXau |
| idx_alerts/idx_watchdog.py | Cảnh báo cho US500 | VPS-IdxAlerts |
| alerts_v2 | Tin đổi bias | VPS-Av2Daemon |
| macro_filter | Chỉ ghi log | VPS-MacroFilter |
| sysentry | Chỉ xem trước, không có đường gửi. Chưa bật: chạy thử chiếm 157 MB, commit lên 89,1%, RAM trống còn 346 MB | — |
| common/tele_watch.ps1 | 5 phút một lần bật lại thành phần bị tắt, chỉ khi RAM còn trống từ 300 MB và commit không quá 93% | VPS-TeleWatch |

Cài đặt: chạy `tele_deploy.ps1` để chép file, có sao lưu sẵn. `install_tele.ps1 -Only <tên>` đăng ký task chạy khi đăng nhập; mỗi lần gọi chỉ một tên. `install_snap.ps1` đăng ký 6 task tin trước phiên. `tools/patch_vps.py` tạo lại các bản vá từ code máy nhà.

### 09:25
- Dòng đầu tin ghi "ngắn hạn GIẢM/TĂNG" thay cho "nghiêng …"; "chưa rõ hướng" giữ nguyên.
- Dòng vĩ mô vàng mở đầu bằng "Vĩ mô ngày …", dòng SPX vẫn là "Vĩ mô tuần …".
- Các dòng vùng xếp theo giá, cao nhất trước.
