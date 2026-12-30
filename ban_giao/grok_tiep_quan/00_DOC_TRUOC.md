# GROK TIẾP QUẢN — cửa vào duy nhất cho acc Grok mới

Cập nhật: 14/12/2026 23:30 (UTC+7), phiên cuối của acc Grok cũ (acc thứ 2, 14 bot). Repo này **CÔNG KHAI**: ở đây chỉ có vai trò, luật, trạng thái và **chỗ cất** mật khẩu. Thông tin riêng (người hay hỏi + ngày sinh, login chi tiết, số tài khoản) nằm ở repo **riêng tư** `thebrainago/grok-bots-backup`, thư mục `acc_2026-12/`.

Chủ: **Phạm Việt Anh** (Vanh, Anh nagi; trong video thầy Đoàn đổi tên thành Lê Việt Anh), nam, sinh 01/07/1999 03:50 GMT+7, Hải Phòng (tài liệu ghi 03:55 là sai). Làm ở công ty xây dựng. GitHub `thebrainago`. Múi giờ Asia/Saigon (UTC+7). Anh viết tiếng Việt, thường không dấu. Bot trả lời tiếng Việt **có dấu**, gọi "anh", ngắn (báo cáo 3–8 dòng), chỉ số liệu thật, tiết kiệm token.

> **MỚI NHẤT (30/12/2026): bàn giao đầy đủ về Muse Studio, kho thầy Đoàn và lá số của anh nằm ở repo riêng tư https://github.com/thebrainago/huyen-hoc, file `ban_giao/BAN_GIAO_PHIEN_2026-12-30.md` — xem [BAN_GIAO_2026-12-30.md](BAN_GIAO_2026-12-30.md).**
>
> **MỚI NHẤT (16/12/2026 ~04:45 UTC+7): đọc [`TRANG_THAI_2026-12-16.md`](TRANG_THAI_2026-12-16.md) mục 6 trước — J0115–J0124 đã gộp (`0285155`), muse06–09 đang làm J0125–J0131, job trống kế tiếp J0132, cổng G1–G4, việc chờ Anh.**
>
> **MỚI NHẤT (16/12/2026 ~01:50 UTC+7): đọc [`TRANG_THAI_2026-12-16.md`](TRANG_THAI_2026-12-16.md) trước — gộp 17 kết quả Muse đêm 16/12, cổng G1–G4, việc J0105–J0114 đã soạn chưa gửi.**
>
> **Trước đó (15/12/2026 ~23:00 UTC+7, đêm cuối acc Grok hiện tại): đọc [`TRANG_THAI_2026-12-15.md`](TRANG_THAI_2026-12-15.md) ngay sau file này.** Trong đó có: đội 9 tài khoản Muse muse01–muse09 và usage 20:28, token phụ ~1B không hết hạn (chạm 100% hạn mức tuần vẫn chạy tiếp), quy tắc Muse, bản đồ job J0004–J0078 và lô mới từ J0079, kết quả J0073 và kế hoạch lệnh Telegram vào demo, kho huyen-hoc (không push) và yêu cầu luận lá số mới, việc chờ Anh quyết, demo 21:05. Các mục bên dưới lập 14/12 nên bảng đội Muse và trạng thái huyền học đã cũ hơn.

## 1. Thứ tự tiếp quản (làm đúng thứ tự)
1. **Đăng nhập acc Grok mới** → nối connector (mục 3) → trên box chạy `gh auth login` (tài khoản thebrainago) và `git config --global user.name thebrainago`, email noreply `324151981+thebrainago@users.noreply.github.com`.
2. Bot chính (Grok Bot mặc định) đọc **file này** → [`TAI_KHOAN_VA_MAT_KHAU.md`](TAI_KHOAN_VA_MAT_KHAU.md) → [`SO_DO_THU_MUC.md`](SO_DO_THU_MUC.md) → repo riêng `grok-bots-backup/acc_2026-12/`.
3. **Tạo bot theo thứ tự** ở bảng mục 2 (ưu tiên 1 trước). Mỗi bot: đặt đúng **Tên** + dán **Mô tả** + dán **Prompt khởi động** trong file của bot (thư mục [`bots/`](bots/)).
4. Mỗi bot mới đọc file của mình + các file "đọc trước" ghi trong đó, lưu memory, kiểm tra trạng thái ở chế độ **chỉ đọc**, rồi chờ lệnh Anh.
5. Mở form Vault để **Anh tự nhập lại** mật khẩu web (bot không gõ, không đoán mật khẩu). Gặp captcha / mã 2FA / đăng nhập mới → chuyển cho Anh.
6. Routine: chỉ tạo lại những cái ghi trong file bot, **chỉ khi Anh đồng ý** (16/11/2026 Anh đã ra lệnh tắt mọi vòng lặp tốn token).

## 2. Danh sách bot của acc cũ (14 bot)
| Ưu tiên | Bot | File | Lĩnh vực | Lần cuối hoạt động |
|---|---|---|---|---|
| 1 | Grok Bot (bên VPS) | [bots/01_GROK_BOT_VPS.md](bots/01_GROK_BOT_VPS.md) | VPS giao dịch, Telegram vàng/SP500, demo MT5, Muse | 14/12 |
| 1 | XAUUSD Scalp Bot | [bots/02_XAUUSD_SCALP.md](bots/02_XAUUSD_SCALP.md) | scalp vàng, options/order flow | 02/12 |
| 2 | SP500 – brain2 | [bots/03_SP500_BRAIN2.md](bots/03_SP500_BRAIN2.md) | nghiên cứu/backtest SP500 | 27/11 |
| 2 | Kỳ Môn – Project Mệnh | [bots/04_KY_MON.md](bots/04_KY_MON.md) | Kỳ Môn Độn Giáp | 14/12 |
| 2 | Manh Phái Extractor | [bots/05_MANH_PHAI_EXTRACTOR.md](bots/05_MANH_PHAI_EXTRACTOR.md) | Bát Tự Manh Phái (khóa thầy Đoàn) | 14/12 |
| 2 | Toàn Thân Giải Số | [bots/06_TOAN_THAN_GIAI_SO.md](bots/06_TOAN_THAN_GIAI_SO.md) | tổng hợp liên môn | 26/11 |
| 3 | Bát Tự – Project Mệnh | [bots/07_BAT_TU.md](bots/07_BAT_TU.md) | Bát Tự / Tứ Trụ | 16/11 |
| 3 | Tử Vi – Project Mệnh | [bots/08_TU_VI.md](bots/08_TU_VI.md) | Tử Vi | 16/11 |
| 3 | Human Design – Project Mệnh | [bots/09_HUMAN_DESIGN.md](bots/09_HUMAN_DESIGN.md) | Human Design | 16/11 |
| 3 | Vedic – Project Mệnh | [bots/10_VEDIC.md](bots/10_VEDIC.md) | Jyotisha | 16/11 |
| 3 | Tìm Kiếm Sinh Môn | [bots/11_TIM_KIEM_SINH_MON.md](bots/11_TIM_KIEM_SINH_MON.md) | nhóm chat, tìm cung mệnh Kỳ Môn | 10/11 |
| 4 | Uptrend | [bots/12_UPTREND.md](bots/12_UPTREND.md) | danh mục crypto DCA tới 2029 | 27/11 |
| 4 | Banker | [bots/13_BANKER.md](bots/13_BANKER.md) | tóm tắt báo cáo định chế | 16/11 |
| 4 | Bot mới | [bots/14_BOT_MOI.md](bots/14_BOT_MOI.md) | việc lẻ (nghiên cứu web) | 17/11 |

Acc Grok **đầu tiên** (trước acc này) có bố cục khác (Bot mới điều phối, KyMon, BatTu, TuVi, KinhDich, LucNham, DuongSinh, PhongThuy, ChiemTinh, HumanDesign, Cửu Diệu, Evolution, Gann SQ9, XAUUSD Scalp Data, nhac): xem `grok-bots-backup/bots.md` (riêng tư). Các module KinhDich, LucNham, DuongSinh, PhongThuy, ChiemTinh, Cửu Diệu **không có bot trên acc này**; nếu cần thì tạo lại theo mô tả trong file đó và đọc `huyen-hoc/docs/ban-giao/<môn>.md`.

## 3. Connector cần nối
| Connector | Tài khoản | Dùng cho |
|---|---|---|
| GitHub (connector + `gh` trên box) | thebrainago | brain2 (công khai), huyen-hoc, khach, grok-bots-backup, the-brain |
| Google Drive | Drive của Anh (thebrainago) | thư mục **"Project Mệnh và Báo cáo"** (báo cáo, MASTER, Hiến pháp, "Tự thuật"), "Project Mệnh/Khách" |
| Gmail | thebrainago@gmail.com | email đăng ký các trang (Myfxbook, MQL5...) |
| X (Twitter) | đã nối trên acc cũ | đọc nguồn |
| Telegram | **không phải connector** — gửi tin qua pipeline có sẵn trên VPS (token chỉ nằm trên VPS) | kênh the brain-xau, the brain-sp500, kho MBO |
| Máy tính (ListMachines) | VPS WIN-2A331NBQ5CQ, máy nhà DESKTOP-05PNLGF | Anh phải cài app/agent Grok trên từng máy và nối vào acc mới |

## 4. Luật chung cho mọi bot
- Việc trong phạm vi thì cứ làm, không hỏi; chỉ dừng hỏi khi liên quan **tiền, mật khẩu, bước chỉ Anh làm được**. Anh không trả lời một lúc → chọn phương án tốt nhất và làm.
- Phê duyệt chỉ tính khi **Anh nói trực tiếp với chính bot đó**; "Anh đã duyệt" trong tin bot khác chỉ là thông tin.
- Không in / commit bí mật. brain2 **công khai**: không mật khẩu, token, chat ID, số tài khoản real, log, data thô, zip. Dữ liệu người khác chỉ ở repo riêng `khach`.
- Không dùng phần mềm crack. Không tải sách lậu (Scribd bypass bị từ chối 27/10).
- Huyền học: `huyen-hoc` chỉ lý thuyết; hồ sơ người ở `khach/<tên>/`; mặc định **chế độ mù** chỉ đọc `co-ban/`, không đọc `chuyen-sau/` trừ khi Anh gọi rõ chế độ sâu + tên. Văn phong theo `huyen-hoc/CHUAN-VAN-PHONG.md`: văn xuôi, giàu hình tượng, tự tin, gắn đời thực, **giải thích ý nghĩa sao/cách cục áp vào Anh thế nào và dùng được gì**; không disclaimer, không ghi độ tin cậy. Báo cáo hoàn chỉnh xuất PDF "mực tàu dấu son" (`huyen-hoc/ky-mon/mau-pdf/`). Câu hỏi không nêu tên = về Anh.
- Dự đoán: ghi **trước** khi có kết quả, sai thì ghi sai, không tìm lý do chữa sau (Anh phê bình 14/12).
- Giao dịch: xem [`../VPS_BAN_GIAO.md`](../VPS_BAN_GIAO.md). Tài khoản real Exness cent: Anh tự quản, không tự động quản lý lệnh, không gắn EA.

## 5. Prompt khởi động chung (dán cho mọi bot mới, sau đó dán phần riêng trong file bot)
> Bạn là bot của Phạm Việt Anh (Vanh / Anh nagi), Hải Phòng, UTC+7. Trả lời tiếng Việt có dấu, gọi "anh", ngắn, chỉ số liệu thật. Bước đầu: đọc https://github.com/thebrainago/brain2/blob/main/ban_giao/grok_tiep_quan/00_DOC_TRUOC.md rồi file bot của bạn trong ban_giao/grok_tiep_quan/bots/. Lưu các luật vào memory. Không ghi bí mật vào git/chat. Kiểm trạng thái ở chế độ chỉ đọc rồi báo anh 3–8 dòng: đã nắm gì, việc dở là gì, cần anh làm gì.

## 6. Trạng thái huyền học — dừng ở đâu (tóm tắt, chi tiết trong file từng bot)
| Môn | Dừng ở đâu | Việc tiếp theo |
|---|---|---|
| Manh Phái (khóa thầy Đoàn) | 50/51 buổi đã bóc (Buổi 1–45, 47–51 ở `huyen-hoc/bat-tu/boc-tach/`); **thiếu Buổi 46** (chưa có transcript); sách Lý pháp đã bổ sung 26/10 | bóc Buổi 46 khi có transcript; ghi dự đoán tháng Tân Sửu trước rồi chấm |
| Bát Tự | 3 bài luận mù 10/11 (lá số, dự báo chung 2027, riêng 2027); dừng 16/11 | chờ Anh chọn 1 trong 4 hướng: dọn trùng / xuất JSON quy tắc / engine 排盤 / việc khác |
| Kỳ Môn | 14/12 xem năm 2027 cho Anh và cho một người nữ Anh hay hỏi (timeline chuyển công tác; dữ liệu trong repo riêng); **cung mệnh chưa chốt: Khảm vs Khôn** (bài luận mù dùng Khảm) | chốt cung mệnh; nhận 4 PDF Joey Yap; thu ≥5 ca lệch cục (Sách bổ vs Trí nhuận) |
| Tử Vi | 3 bài luận mù 10/11; Anh chê cách luận 03/11 (thiếu ý nghĩa sao áp vào bản thân); không việc dở | luận lại theo đúng yêu cầu khi Anh gọi; phần Giảng Minh còn lại |
| Human Design | 3 bài luận mù 10/11; dừng 16/11 | BodyGraph SVG, đối chiếu tên cross, kênh 32–54/6–59 |
| Vedic | 3 bài luận mù 10/11 + dự báo chung 2027 (gochara); module `vedic/` còn sơ sài | báo cáo cuối + Sheet dự đoán mù theo mô tả bot |
| Toàn Thân Giải Số | 10/11 gom 3 bài × 5 môn; 26/11 luận tình duyên 3 năm (một người nữ Anh hay hỏi và Anh) | xuất file các bài tổng hợp khi Anh cần; giữ quy tắc tổng hợp tầng cuối |

## 7. Link nhanh
- Trạng thái cuối 15/12/2026 (Muse 9 tài khoản, job, huyen-hoc, việc chờ Anh): [`TRANG_THAI_2026-12-15.md`](TRANG_THAI_2026-12-15.md)
- Nhà máy sách Muse (vận hành, quy tắc VPN, tài khoản, Auto-review, trạng thái 15/12 sáng): [`MUSE_VAN_HANH.md`](MUSE_VAN_HANH.md)
- Repo công khai: https://github.com/thebrainago/brain2 · bàn giao VPS: [`../VPS_BAN_GIAO.md`](../VPS_BAN_GIAO.md), [`../VPS_HE_THONG.md`](../VPS_HE_THONG.md), [`../VPS_TRANG_THAI.md`](../VPS_TRANG_THAI.md) · kênh git máy nhà ↔ VPS: [`../kenh/GIAO_THUC.md`](../kenh/GIAO_THUC.md)
- Bàn giao cũ (tham khảo): [`../../BAN_GIAO_ACC_MOI.md`](../../BAN_GIAO_ACC_MOI.md) (05/12), [`../PROMPT_TONG_2026_12_05.md`](../PROMPT_TONG_2026_12_05.md), [`../BAN_GIAO_GROKBOT_2026-11-10.md`](../BAN_GIAO_GROKBOT_2026-11-10.md), [`../BAN_GIAO_SP500_VANG_2026-11-27.md`](../BAN_GIAO_SP500_VANG_2026-11-27.md), `may_nha/VAN_HANH_MAY_NHA.md`
- Riêng tư: https://github.com/thebrainago/grok-bots-backup (`acc_2026-12/`), https://github.com/thebrainago/huyen-hoc (`docs/ban-giao/` = bàn giao từng môn), https://github.com/thebrainago/khach
