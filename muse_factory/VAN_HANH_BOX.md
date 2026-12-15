# Sổ tay vận hành trên box (dành cho Grok bot)

> **Cập nhật 15/12/2026:** cách vận hành hiện tại (đề bài trong repo riêng `muse-inbox/jobs/`, deploy key từng tài khoản thay token, Muse không đăng nhập Scribd, không bấm Connect GitHub, nhiều profile Chrome VPN) xem [`ban_giao/grok_tiep_quan/MUSE_VAN_HANH.md`](../ban_giao/grok_tiep_quan/MUSE_VAN_HANH.md). Khi khác nhau, file đó đúng hơn.

## A. VPN và trình duyệt (Muse CHỈ mở qua đây)
Các script nằm ở `/workspace/vpn/` (chỉ trên box, không thuộc git; bản `browser_vpn.sh` mới có copy ở `tools/box/`):
| Script | Việc |
|---|---|
| `vpn_up.sh [idx]` | Dựng tunnel OpenVPN (VPN Gate, ưu tiên máy chủ Nhật) **bên trong network namespace `vpnns`**, thử server cuối cùng chạy được (`vg_working`), quét danh sách nếu hỏng, rồi bật kill switch và chạy `vpn_check.sh`. Chỉ namespace đi qua VPN, phần còn lại của box vẫn ra bằng IP VN. |
| `vpn_check.sh` | In giao diện tunnel, **nước thoát thấy bởi ipinfo.io trong vpnns**, nước thoát trực tiếp của box (VN, bình thường), và số chuỗi `policy drop` của kill switch. |
| `vpn_down.sh` | Gỡ tunnel + namespace (các Chrome VPN đang mở mất mạng). |
| `killswitch_on.sh / killswitch_off.sh` | Quy tắc nft trong vpnns: cấm ra ngoài trừ qua tunnel (vpn_up đã bật sẵn). |
| `browser_vpn.sh [url] [profile]` | Mở **một Chrome riêng** trong vpnns, màn hình `:2`, không proxy, WebRTC chặn rò IP; **từ chối chạy nếu nước thoát rỗng hoặc VN**. `profile` mặc định `vpn-us`. |
Chỉ xác minh IP bằng **ipinfo.io** (`1.1.1.1/cdn-cgi/trace` và ipify bị chặn/can thiệp).

### Nhiều profile (một profile / một tài khoản Muse)
`browser_vpn.sh https://muse.ai museNN` — profile là thư mục `/home/box/chrome-profile/museNN` (tự tạo lần đầu); cửa sổ có class `box-chrome-vpn-museNN` (profile `vpn-us` giữ class cũ `box-chrome-vpn` để không phá thói quen). Tên profile chỉ gồm `a-z 0-9 _ -`. `DRY=1` để chỉ kiểm exit mà không mở Chrome. Việc từ chối khi exit là VN **giữ nguyên**.
muse01 hiện nằm ở profile `vpn-us` (cột `profile` trong sổ); tài khoản mới dùng profile trùng alias.
Mỗi lần chỉ một cửa sổ. Xong thì đóng đúng cửa sổ mình mở: `pkill -f 'user-data-dir=/home/box/chrome-profile/museNN'` (không chạm Chrome thường của box).

## B. Quy trình giao một việc (≈ 5–8 phút, không quan sát thêm)
1. `muse_ctl.py next` → alias (hoặc chỉ định). `muse_ctl.py jobs` → chọn job `todo`.
2. `muse_ctl.py assign <alias> <job>`.
3. `muse_ctl.py brief <job> --alias <alias>` → file launcher (`/home/box/muse_factory/launchers/…`, chmod 600; có token, và mật khẩu Scribd nếu job cần). Chưa có token ⇒ làm [ANH_LAM.md](ANH_LAM.md) mục 1 trước.
4. `/workspace/vpn/vpn_check.sh` (hoặc `vpn_up.sh` nếu chưa có tunnel) → `browser_vpn.sh https://muse.ai <profile>`.
5. Đăng nhập nếu chưa (email + mật khẩu; 2FA: nhờ Anh `/2fa`). **Không** ghi mật khẩu/mã vào chat hay báo cáo.
6. Đọc % hạn mức đang hiển thị → `muse_ctl.py set <alias> usage_pct=<n> weekly_reset=<ngày>`.
7. Dán nội dung launcher vào ô chat của Muse, gửi. Trong ~10 phút đầu Muse sẽ chạm các domain mới → hộp thoại cho phép/từ chối → **Cho phép**.
8. Kiểm preflight **qua git, không qua màn hình**: chờ ~5–10 phút rồi `git ls-remote https://github.com/<chủ>/muse.git` hoặc `pull_muse.sh --dry` thấy `runs/<alias>/<job>` ở trạng thái `running`. Nếu sau 15 phút chưa có → xem nhanh màn hình MỘT lần, sửa (thường là domain chưa Allow hoặc token sai), không ở lại quan sát.
9. Đóng cửa sổ. (Lần đầu tiên: xác nhận Muse **vẫn chạy** sau khi đóng — checkpoint tiếp theo xuất hiện trên git.)
10. Vài giờ sau (hoặc lịch 3–4 lần/ngày do Anh yêu cầu): `pull_muse.sh` (+ `--push` khi Anh đồng ý đẩy brain2) → đọc `SUMMARY.md` một lần → `muse_ctl.py release <alias> --usage <n>` nếu biết, cập nhật CONG_SUAT.md.

## C. Khi hỏng
- Muse kẹt/hết hạn mức giữa chừng: checkpoint `running` trên git vẫn còn → giao job cho tài khoản khác với dòng "tiếp tục từ runs/<alias_cũ>/<job>/" (thêm vào đề bài), hoặc đợi reset.
- Tài khoản bị khóa/đăng nhập lỗi: `muse_ctl.py set <alias> status=banned`, báo Anh mua thay (5.000đ), **không** thử đăng nhập lại từ IP VN.
- VPN rớt: `browser_vpn.sh` tự từ chối. Chạy `vpn_up.sh`. Không bao giờ tắt kill switch để "cho nhanh".
- Token hết hạn/sai: `hand_in` báo lỗi push; Anh tạo token mới (ANH_LAM.md), thay file `secrets/muse_token`.

## D. Dữ liệu trên box (riêng tư, không commit)
`/home/box/muse_factory/`: `accounts.csv` (sổ), `config.json`, `secrets/muse_token`, `scribd.txt`, `launchers/`, `so_sanh/` (checklist chấm), `muse_clone/`, `pulled.json`, `pull_report.md`, `pull_muse.sh` (liên kết tới `tools/pull_muse.sh` của clone brain2 `/workspace/brain2_muse`; đổi `brain2_dir` trong config nếu chuyển clone).
Khi đổi Grok account/box: đọc file này + README, chép lại thư mục trên (qua Drive riêng/vault, **không qua git**).
