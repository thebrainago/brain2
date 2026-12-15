# Nhà máy Muse (muse_factory)

> **Cập nhật 15/12/2026:** cách vận hành hiện tại (đề bài trong repo riêng `muse-inbox/jobs/`, deploy key từng tài khoản thay token, Muse không đăng nhập Scribd, không bấm Connect GitHub, nhiều profile Chrome VPN) xem [`ban_giao/grok_tiep_quan/MUSE_VAN_HANH.md`](../ban_giao/grok_tiep_quan/MUSE_VAN_HANH.md). Khi khác nhau, file đó đúng hơn.

Dùng các tài khoản **Muse AI** (muse.ai, đại lý AI của Meta có máy ảo Ubuntu riêng) như nhân công giá rẻ chạy việc dài cho brain2. Mỗi tài khoản mua ~5.000đ (bot Telegram @AISHOPKu_Bot, "Muse AI (1B)-BH 7D"), hỏng thì thay.

## Nguyên tắc vàng
1. **Không bao giờ mở Muse từ IP Việt Nam** (tài khoản sẽ bị khóa). Chỉ mở bằng `/workspace/vpn/browser_vpn.sh` (từ chối chạy nếu exit là VN).
2. **Không điều khiển Muse từng bước bằng trình duyệt** — tốn hạn mức Grok (~4 USD / buổi chiều). Mô hình đúng: *một đề bài dài → Muse tự làm nhiều giờ → kết quả tự về qua git → Grok đọc đúng một lần*.
3. Không đưa tài khoản sàn thật (Exness/XM) lên Muse. Không MT5 trên Muse (đã thử, tester không đồng bộ được máy chủ).
4. Không commit mật khẩu / 2FA / token / sổ tài khoản. Sổ tài khoản chỉ ở trên box: `/home/box/muse_factory/accounts.csv`.

## Vai trò
| Ai | Làm gì |
|---|---|
| **Anh** | Mua tài khoản Muse; đọc mã 2FA qua `/2fa` của bot khi Grok báo; tạo tài khoản GitHub riêng + repo công khai `muse` + token (xem [ANH_LAM.md](ANH_LAM.md)); đưa sách hợp pháp |
| **Grok bot** | Chọn tài khoản rảnh, mở đúng profile Chrome qua VPN, đăng nhập (nếu chưa), dán **tin nhắn khởi động ngắn**, bấm Cho phép các domain mới ở 10 phút đầu, kiểm preflight đã đẩy được lên git, rồi **rời đi**. Sau vài giờ chạy `pull_muse.sh` đọc kết quả một lần |
| **Muse** | Clone brain2 (công khai), làm việc một mình theo đề bài, checkpoint, nộp kết quả + MANIFEST lên repo `muse` |

## Luồng
```
jobs/J000X_*.md  --build-briefs-->  brief_san/J000X.md (công khai, không bí mật)
        |  muse_ctl.py brief J000X --alias museNN  -> launcher (có token, chmod 600, chỉ trên box)
        v
Grok: VPN + Chrome(profile museNN) -> dán launcher -> bấm Allow -> kiểm preflight -> thoát
        v
Muse: clone brain2 -> đọc brief_san/J000X.md -> làm việc -> hand_in.py (checkpoint ... done)
        v   runs/museNN/J000X/ + MANIFEST.json   (repo công khai "muse")
Box:  pull_muse.sh -> kiểm manifest/sha256/luật -> chép vào brain2/muse_factory/{ket_qua|ghi_chu_sach}/ -> commit
```

## Bản đồ thư mục
- [ANH_LAM.md](ANH_LAM.md) — việc Anh phải tự làm, từng bước.
- [GIAO_THUC_MUSE_REPO.md](GIAO_THUC_MUSE_REPO.md) — cấu trúc repo `muse`, MANIFEST, luật kiểm, an toàn khi nhiều tài khoản.
- [CONG_SUAT.md](CONG_SUAT.md) — ước tính số việc / tài khoản / tuần, nên chạy tuần tự hay song song.
- [VAN_HANH_BOX.md](VAN_HANH_BOX.md) — sổ tay cho Grok bot: VPN, nhiều profile Chrome, lệnh hằng ngày.
- [SO_SANH_CHAT_LUONG.md](SO_SANH_CHAT_LUONG.md) — cách chấm Muse so với kho tri thức sẵn có (pilot Scribd).
- `jobs/` — hàng đợi việc (`J000X_*.md`, trạng thái ở dòng `- status:`), `jobs/_MAU_job.md` là mẫu.
- `brief/` — QUY_TAC_CHUNG, PHAN_NOP (hand-in), LAUNCHER (tin nhắn khởi động).
- `brief_san/` — đề bài dán sẵn đã dựng (J0001 quét vàng D1; J0002 mẫu trích sách; J0003 pilot Scribd Kỳ Môn).
- `muse_side/hand_in.py` — chạy TRÊN Muse để nộp kết quả. `tools/` — chạy trên box: `muse_ctl.py` (sổ + brief), `pull_muse.py/.sh`, `muse_rules.py` (luật dùng chung), `box/browser_vpn.sh` (bản có tham số profile).

## Lệnh hằng ngày (trên box)
```
cd /workspace/brain2_muse/muse_factory/tools      # hoặc clone brain2 sạch bất kỳ
python3 muse_ctl.py list                          # tài khoản, % dùng, hạn bảo hành
python3 muse_ctl.py next                          # tài khoản rảnh tiếp theo
python3 muse_ctl.py jobs                          # hàng đợi
python3 muse_ctl.py assign muse02 J0001
python3 muse_ctl.py brief J0001 --alias muse02    # -> /home/box/muse_factory/launchers/muse02_J0001_launcher.txt
/home/box/muse_factory/pull_muse.sh [--push]      # nhận kết quả đã kiểm
```
Thêm việc mới: copy `jobs/_MAU_job.md` thành `jobs/J00NN_ten.md`, điền, chạy `muse_ctl.py build-briefs`, commit + push (Muse đọc brief từ GitHub).

## Chưa kiểm chứng (cần thử ở lần chạy thật đầu tiên)
- Đóng cửa sổ trình duyệt thì Muse có **tiếp tục chạy** không (kỳ vọng: có, vì chạy phía máy chủ).
- Token 1B "bổ sung" có bị trừ sau khi hết hạn mức tuần không.
- Muse có ghi lên GitHub qua token bằng `git push` được không (preflight sẽ trả lời ngay).
- Nhiều tài khoản cùng IP VPN Nhật có bị gộp/khóa không — nên so le thời điểm mở.
