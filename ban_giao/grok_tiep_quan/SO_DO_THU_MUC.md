# Sơ đồ thư mục (14/12/2026)

## 1. brain2 (công khai) — https://github.com/thebrainago/brain2
```
ban_giao/            bàn giao: grok_tiep_quan/ (file này), VPS_BAN_GIAO/HE_THONG/TRANG_THAI.md, kenh/ (kênh git máy nhà↔VPS: hop_thu/, nhiem_vu/), quy_trinh_v3/
cuoi_tuan/           nghiên cứu cuối tuần: 03_TIEN_DO.md (sổ tiến độ), ea13/, ibs_*, lot_dd/, trailing_16he/, deploy_dh/ ...
may_vps/             backup/ (bản sao code VPS, grokwork/he_2911/...), he_2911/, tele_vps/, daily_report/, flow_archive/
may_nha/             VAN_HANH_MAY_NHA.md (đọc trước khi đụng máy nhà), tho_mt5.py
vang/  sp500/        module vàng / SP500: ma/ (code), ket_qua/, bao_cao/, ea/
nghien_cuu/          theory_catalog/, he17/, gex_ideas/, orderflow_ideas/, HUONG_MOI_2026_12.md
TRI_NHO/             trí nhớ dự án cũ (00_DOC_TRUOC.md, so_ket_qua/ket_qua.csv)
nhan/ tru/ mt5tools/ seeker/ seeker_unblock/ hang_doi/ reports/ nhat_ky/   đường ống nghiên cứu cũ (Seeker, QuantLab, vòng 2/3)
banker_bao_cao/      báo cáo bot Banker
tai_lieu/ docs/ so_do/ config/ ea_demo/ quant/ qwen/ phong_cach_tay/
```

## 2. huyen-hoc (riêng tư) — https://github.com/thebrainago/huyen-hoc (chỉ lý thuyết)
```
CHUAN-VAN-PHONG.md  QUY-TAC-KHACH.md  README.md
docs/ban-giao/       bàn giao từng môn: dieu-phoi-huyen-hoc.md, bat-tu.md, ky-mon.md, tu-vi.md, human-design.md, chiem-tinh.md, dai-luc-nham.md, duong-sinh.md
bat-tu/              boc-tach/ (Buoi-1..51 khóa Manh Phái, thiếu 46; sách), tong-hop/, sach/ly-phap/, luan-giai/, so-sanh/
ky-mon/              co-thu/, thay-doan/, joe-yap/, engine/, ban-nam/, mau-pdf/ (mẫu PDF mực tàu dấu son), tong-hop/
tu-vi/               co-thu/, engine/, kiem-nghiem/, sach-viet/, tong-hop/
human-design/        engine/, quy-tac/
vedic/               engine/ (gochara_nam.py)
chiem-tinh/ dai-luc-nham/ kinh-dich/ duong-sinh/ phong-thuy/ tuong-phap/ nen-tang/
du-bao-nam/2027/     dự báo chung năm theo từng môn
tong-hop-lien-mon/   quy trình đối chiếu liên môn
thu-vien/            sách nguồn theo môn
```

## 3. khach (riêng tư) — https://github.com/thebrainago/khach (hồ sơ người)
```
_mau-khach/          mẫu tạo hồ sơ mới
<ten-nam>/co-ban/    thong-tin-sinh.md + lá số, bài luận mù theo môn  (chế độ mù chỉ đọc phần này)
<ten-nam>/chuyen-sau/ tự thuật, dòng thời gian, kiểm nghiệm  (chỉ khi Anh gọi chế độ sâu)
vanh/co-ban/         bat-tu/ ky-mon/ tu-vi/ human-design/ vedic/ que-menh/ tong-hop/ tong-hop-lien-mon/ xuat-file/
```
Danh sách người: xem `grok-bots-backup/acc_2026-12/NGUOI_HAY_HOI.md` (riêng tư).

## 4. grok-bots-backup (riêng tư) — https://github.com/thebrainago/grok-bots-backup
`bots.md` (bot acc đầu), `memory-notes.md`, `accounts.md`, `acc_2026-12/` (acc này: người hay hỏi, tài khoản chi tiết).

## 5. Repo khác
- `thebrainago/the-brain` (công khai, chỉ đọc tham khảo). Repo cũ `thebrainago/M-c` đã đổi tên thành `huyen-hoc`.

## 6. VPS WIN-2A331NBQ5CQ — `C:\GrokWork\`
```
he_2911        he_run.py, he_config.json, he_trail.py, he_layer.py, he_lots.json, restart_demo.ps1  (sổ demo 16 hệ)
common         tg_full.jsonl (mọi tin Telegram, dùng cho lệnh "1"), regime_config.json, data_gaps.json, hedge_guard_status.txt
alerts_v2 engine engine_ES feeds fxa orderflow_v15 shadow_v13 zonewatch zone_snapshot walls_history idx_alerts macro_filter regime   tín hiệu, tường options, order flow
mbo_vps        ghi MBO GC/ES, đẩy lên kho Telegram (index.csv)
tg_cmd tg_outbox   lệnh/tin Telegram
real_dca anh_review_ro gap_nhoi trail16_ro   công cụ tài khoản real (đa số đã dừng; chỉ chạy khi Anh bảo)
vps_backup maintenance logs daily_report flow_archive research_live watch data roll shotssecrets        KHÔNG đọc, KHÔNG in
```
Chi tiết tiến trình, task và cách gỡ: [`../VPS_HE_THONG.md`](../VPS_HE_THONG.md).

## 7. Máy nhà DESKTOP-05PNLGF
`E:\brain2_grok` (KHÔNG đụng) · `E:\mt5_tester\(p4,p5,g1,g2...)` slot MT5 tester · `D:\grok_vps_bt` backtest (≈19 worker, ưu tiên thấp) · `D:\cuoi_tuan\` · `C:\SierraChart` · `E:\backtests\sp500_sys\`. Đọc `may_nha/VAN_HANH_MAY_NHA.md` trước.

## 8. Box (máy Grok, mất khi đổi acc)
`/workspace/brain2*` (clone/worktree brain2), `/workspace/huyen-hoc`, `/workspace/repos/khach`, `/workspace/vedic/`, `/workspace/muse/`, `/workspace/vpn/`, `/workspace/handover/`, `/workspace/vps_full_backup_do_not_commit` (bản backup VPS, không đẩy git). Python: `/workspace/venv/bin/python`.

## 9. Google Drive
"Project Mệnh và Báo cáo" (báo cáo Kỳ Môn, MASTER, bộ quy tắc, dự báo, Hiến pháp v4 Project Mệnh, file "Tự thuật"), "Project Mệnh/Khách", báo cáo cũ "BÁO CÁO CUỐI – Human Design – v1 Phần 1/2, 2/2"; backup VPS (bản không mật khẩu).
