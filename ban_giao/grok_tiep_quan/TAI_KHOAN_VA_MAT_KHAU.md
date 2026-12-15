# Tài khoản và chỗ cất mật khẩu ("link dẫn pass") — bản CÔNG KHAI

Cập nhật 14/12/2026 (UTC+7). Anh xác nhận các tài khoản dự án đều là tài khoản mới, dùng cho dự án. Dù vậy repo này **công khai**, nên ở đây **chỉ ghi dịch vụ, ai dùng và mật khẩu cất ở đâu**. Bản đầy đủ (login/username, số tài khoản) ở repo **riêng tư** `thebrainago/grok-bots-backup` → `acc_2026-12/TAI_KHOAN_CHI_TIET.md`. Không bao giờ dán mật khẩu, token, mã 2FA hay mã khôi phục vào chat, báo cáo hay git.

| Dịch vụ | Bot dùng | Mật khẩu / bí mật cất ở đâu |
|---|---|---|
| GitHub thebrainago | mọi bot | Anh giữ; box: `gh auth login` (token trong `~/.config/gh/hosts.yml` của box, không đọc ra) |
| Google (Gmail/Drive) thebrainago | mọi bot | Anh giữ; nối bằng OAuth connector |
| Vault Grok Bot (web login: HB QuantFlow, DSGEX, Facebook, FXStat, MQL5, Myfxbook...) | Seeker, Banker, XAUUSD | Vault của **acc Grok cũ** — acc mới không đọc được → Anh nhập lại vào Vault mới |
| Telegram (tài khoản thebrainago + bot gửi tin) | VPS bot | token bot chỉ trên VPS `C:\GrokWork\secrets\` (**không đọc/in**); chat ID trong cấu hình trên VPS |
| MT5 Exness real cent (Anh tự quản) | VPS bot (chỉ đọc) | mật khẩu lưu trong terminal MT5 trên VPS; số tài khoản ở file riêng |
| MT5 Exness demo (sổ 16 hệ, `he_run`) | VPS bot | lưu trong terminal demo trên VPS (`C:\Program Files\MetaTrader 5\`) |
| MT5 XM Micro / demo (backtest, đo phí) | SP500, máy nhà | lưu trong các terminal máy nhà (`E:\mt5_tester\...`). **Lưu ý:** 27/11 một mật khẩu MT5 đã bị dán vào chat bot SP500 – brain2 → nên đổi |
| Rithmic / Fxaurum Rithmic API ("Rithmic Paper Trading · Tokyo") | VPS bot | lưu trong phần mềm trên VPS; **không đọc** `E:\api.txt`, file `.dat`, `license.key`, bí mật RithmicUI |
| Sierra Chart (bản FXAURUM) | máy nhà | lưu trong phần mềm máy nhà |
| VPS WIN-2A331NBQ5CQ (Remote Desktop) | Anh | Anh giữ (nhà cung cấp VPS); bot vào qua app Grok cài trên VPS |
| UltraViewer (máy nhà) | Anh | Anh giữ |
| ai-box.vn (API dịch EA, đang tắt) | máy nhà | file cấu hình trên máy nhà `config/qwen.json` (không commit khóa) |
| Muse AI (muse.ai, mua qua bot Telegram @AISHOPKu_Bot, ~5.000đ/acc, dùng rồi bỏ) | VPS bot | sổ `/home/box/muse_factory/accounts.csv`, từng tài khoản `/home/box/muse_factory/secrets/museNN.txt` (bản cũ `/workspace/muse/`); mã 2FA lấy bằng `/2fa` ở bot; **không dùng mã khôi phục**. Vận hành: [`MUSE_VAN_HANH.md`](MUSE_VAN_HANH.md) |
| VPN cho Muse (VPN Gate) | VPS bot | box `/workspace/vpn/auth*.txt`; chạy `/workspace/vpn/browser_vpn.sh <url> <profile>` (không dùng Tor) |
| Khóa deploy của từng tài khoản Muse (đẩy `muse`, đọc `muse-inbox`) | VPS bot | `/home/box/muse_factory/secrets/<alias>_push`, `<alias>_inbox_read`; bảng + link gist: `secrets/keys_index.md` |
| Bản bàn giao riêng có số tài khoản, mã máy | mọi bot giao dịch | VPS `C:\GrokWork\BAN_GIAO_PRIVATE.md`, box `/workspace/handover/BAN_GIAO_PRIVATE.md`, máy nhà `D:\BAN_GIAO_PRIVATE.md` |
| Scribd Premium (tài khoản mới 15/12, chỉ Chrome thường của box, đăng nhập một lần, nhập mật khẩu tối đa một lần) | VPS bot | `/home/box/muse_factory/secrets/scribd2.txt`; tài khoản cũ `/home/box/muse_factory/scribd.txt` đã bị khóa. **Muse không bao giờ đăng nhập Scribd** |

## Lưu ý box mới
Box của acc mới là **máy khác**: các file trên box cũ (`/workspace/muse/`, `/workspace/vpn/`, `/workspace/handover/`) **không tự sang**. Trước khi bỏ acc cũ, Anh cần tự chép các file đó (hoặc mua acc Muse mới). Vault cũng không sang.
