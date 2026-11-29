# HANDOFF – Hệ thống giao dịch Vàng + SP500 (chốt khung 29/11/2026, cập nhật tối 29/11, UTC+7)

Bộ tài liệu bàn giao cho phiên chat / AI sau. Viết bằng tiếng Việt. Mọi giờ là **giờ Việt Nam (Asia/Saigon, UTC+7)** nếu không ghi khác. Số liệu chỉ lấy từ kết quả thật; chỗ nào chưa đo ghi **KHÔNG CÓ**.

## Đọc theo thứ tự
| # | File | Nội dung |
|---|---|---|
| 0 | `AI_README.md` | Lối vào cho AI chạy trên máy nhà (Claude Code, Grok…): đọc gì, đường dẫn chính, luật an toàn, kiểm tra sức khoẻ hệ thống |
| 1 | `01_lich_su_phien.md` | Dòng thời gian quyết định + những lần anh sửa/định chính |
| 2 | `02_he_thong.md` | Kiến trúc máy nhà: gateway Fxaurum, TickDb, MT5, task XAU-*, Telegram, backup/rollback/kill-switch |
| 3 | `03_he_giao_dich.md` | Sách giao dịch đã chốt (7 hệ vàng + 5 hệ SP500), lot, kết quả, luật chấm điểm, mẫu tin |
| 4 | `04_quy_trinh_nghien_cuu.md` | Cách làm nghiên cứu, tiêu chí nhận/loại, những gì đã loại và vì sao |
| 5 | `05_rang_buoc_an_toan.md` | Toàn bộ ràng buộc an toàn (bắt buộc đọc trước khi chạm máy) |
| 6 | `06_viec_con_mo.md` | Việc còn mở, có hạn ngày |
| 7 | `07_vi_mo_va_dca.md` | HB QuantFlow (không mua), rà nguồn vĩ mô, backtest hướng, XAU-MacroFilter, bảng DCA/TP đã duyệt |
| – | `macro_bt_REPORT.md`, `macro_dca_REPORT.md` | Báo cáo backtest đầy đủ (hướng vĩ mô; DCA/TP theo biến động) |

## Bắt đầu nhanh cho phiên sau
1. Đọc `05_rang_buoc_an_toan.md` trước. Không đặt lệnh, không gửi Telegram thử, không in bí mật.
2. Đọc `06_viec_con_mo.md` để biết việc tiếp theo (gần nhất: anh kiểm tra tài khoản Rithmic rp=13; routine 30/11 07:30; đo lại SP500 phiên 24/5 trong tuần). Xem `07_vi_mo_va_dca.md` nếu cần bộ lọc vĩ mô / bảng DCA.
3. Kiểm tra sức khoẻ theo mục "Kiểm tra sức khoẻ" trong `AI_README.md`.
4. Bản chốt dạng trang: https://cursor.com/canvas/store-6d2e954a-c6cd-474b-b156-2f4f0a4f489b/102dca02-904d-4d80-b7ae-6c920d9846b7

## Nơi lưu bộ tài liệu này
- Máy nhà: `C:\GrokWork\HANDOFF\` (bản chính) và `E:\GrokWork\HANDOFF\` (bản sao).
- Con trỏ cho AI máy nhà: `C:\GrokWork\CLAUDE.md`, `C:\GrokWork\AGENTS.md` → trỏ về `C:\GrokWork\HANDOFF\AI_README.md`.
- Box của Grok Bot: `/workspace/handoff/`.
- Git: repo `thebrainago/brain2`, nhánh `grok/handoff-20261129`, thư mục `grok_handoff/`. **Repo đang PUBLIC** nên link mời kênh Telegram, chat_id, token đều bị che.

## Tài liệu cũ liên quan (vẫn đúng ở phần lịch sử)
- `C:\GrokWork\HANDOFF_XAU-System.md` – nhật ký bàn giao cũ 16/11–23/11 (thời còn Sierra). Phần Sierra đã lỗi thời.
- Nhánh git `grok/he-thong-da-loc-2026-11-28` – hệ đã lọc 28/11 (bản USD 10k, trước khi đổi sang cent).
- Nhánh git `grok/scenarios-v3` – kịch bản v3, PDF tóm tắt, EA `BRAIN_XuLiLenh_r5.mq5`.
