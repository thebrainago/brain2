# 05 – Ràng buộc an toàn (bắt buộc)

## Tuyệt đối không
1. **Không đặt lệnh thật** (live). Không bật AutoTrading. Sysentry live chỉ khi anh duyệt.
2. **Không gửi Telegram thử** nếu anh không yêu cầu rõ ràng. Loại tin live mới phải được anh duyệt.
3. **Không in / ghi log token, key, mật khẩu, biến môi trường.** Che chat_id, link mời khi đưa lên git (repo brain2 là PUBLIC).
4. **Không đọc `E:\api.txt`.**
5. **Không sửa** chartbook, template, credential, exe của FXAURUM / `SierraChartFXAURUM.exe` / gateway.
6. **Không chạy** Fxaurum `syncTicks` / `syncHistory`; không đụng task `XAU-FxaHistSync`.
7. **Không kill** `claude.exe`, Sierra, MT5 XM chính (demo 345930355; PID đổi mỗi lần khởi động – 29/11 là 12628), gateway Fxaurum. Chỉ kill đúng PID do mình tạo.
8. **Không thao tác git** trong `C:\Users\DUNG\brain2` hay `E:\brain2_grok`; không đụng nhánh `main`. Git chỉ làm từ clone riêng (box), nhánh `grok/*`.
9. **Không đụng** `quet_tin_hieu_dem.py`.
10. Không xoá: backup + script rollback, `sierra_archive_20261129`, TickDb/BarDb/FlowDb/OptionsDb, trạng thái live, cài đặt FXAURUM/Sierra/MT5, repo brain2, `D:\Riot Games`.

## Luôn làm
- MT5 tester chỉ slot **p6 / p4**. Giữ ≥ **6GB RAM** trống. Output ghi ra **E:** (ưu tiên E → D → C).
- Mỗi thay đổi live: **backup → script rollback → dry-run → chỉ khởi động lại đúng task bị ảnh hưởng → kiểm log**. Có file kill-switch nếu được.
- Báo cáo ngắn bằng tiếng Việt, giờ UTC+7, số thật; thiếu ghi KHÔNG CÓ.
- Xoá dữ liệu lớn (>1GB) không chắc chắn → liệt kê để anh duyệt, không tự xoá.
- Cẩn thận junction: `E:\mt5_tester\p6\Bases`, `E:\brain2_grok\mt5_slots\*\Bases` trỏ về `E:\brain2_grok\shared_bases`; `...\FxaurumRithmic\OptionsDb` trỏ về E. Không xoá đệ quy xuyên junction.

## Khuyến nghị bảo mật còn treo
- Anh nên đổi các env key đã lộ trước đây (AIBOX_API_KEY, SO_SANH_*).
