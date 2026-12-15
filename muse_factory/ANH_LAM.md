# Việc Anh phải tự làm (từng bước)

> **Cập nhật 15/12/2026:** cách vận hành hiện tại (đề bài trong repo riêng `muse-inbox/jobs/`, deploy key từng tài khoản thay token, Muse không đăng nhập Scribd, không bấm Connect GitHub, nhiều profile Chrome VPN) xem [`ban_giao/grok_tiep_quan/MUSE_VAN_HANH.md`](../ban_giao/grok_tiep_quan/MUSE_VAN_HANH.md). Khi khác nhau, file đó đúng hơn.

Grok bot làm được mọi thứ còn lại. Chỉ những bước dưới đây cần Anh (tiền, mật khẩu, mã 2FA, quyền GitHub).

## 1. Tạo tài khoản GitHub riêng cho Muse (một lần, ~10 phút)
Mục đích: nếu token bị lộ thì chỉ lộ repo `muse`, không đụng `thebrainago/brain2`.
1. Mở https://github.com/signup bằng một email phụ. Đặt tên ví dụ `thebrain-muse` (tên tùy Anh).
2. Tạo repo: https://github.com/new → tên **`muse`**, **Public**, tích "Add a README file" (để có nhánh `main`).
3. Tạo token: https://github.com/settings/personal-access-tokens/new (Fine-grained token)
   - Token name: `muse-factory`; Expiration: 30 ngày (hết hạn thì tạo lại, rất rẻ).
   - Resource owner: tài khoản Muse vừa tạo.
   - Repository access: **Only select repositories → muse**.
   - Permissions → Repository permissions → **Contents: Read and write** (Metadata: Read-only tự có). Không cấp gì khác.
   - Generate token, sao chép chuỗi bắt đầu bằng `github_pat_`.
4. Gửi cho Grok bot: **tên tài khoản GitHub** + **token**. Grok sẽ ghi token vào `/home/box/muse_factory/secrets/muse_token` (chmod 600) và đặt `muse_repo` trong `/home/box/muse_factory/config.json`. Token không bao giờ vào repo brain2.
   (Cách thay thế chưa thử: bấm "Connect GitHub" trong giao diện Muse bằng đúng tài khoản này và cấp quyền repo `muse`; `hand_in.py` hiện dùng token nên token vẫn là đường chính.)

## 2. Mua tài khoản Muse
- Telegram @AISHOPKu_Bot → "Muse AI (1B)-BH 7D" (~5.000đ/tài khoản, bảo hành 7 ngày). Tải file thông tin tài khoản về thư mục Downloads của box (hoặc gửi cho Grok bot).
- Gợi ý đợt đầu: **3 tài khoản** (đủ để thử song song mà không tốn). Sau tuần đầu, dựa vào % dùng thực tế mới mua thêm (xem [CONG_SUAT.md](CONG_SUAT.md)).
- Grok đặt tên muse02, muse03… vào sổ (`muse_ctl.py add`).

## 3. Mã 2FA mỗi tài khoản mới
Lần đầu đăng nhập từng tài khoản, Grok sẽ báo "cần 2FA muse0N". Anh gõ `/2fa` trong bot AISHOP, gửi mã 6 số cho Grok (mã hết hạn nhanh, đừng để lâu). Profile Chrome riêng giữ phiên nên các lần sau không cần 2FA nữa.

## 4. Sách
- Chỉ đưa sách **Anh có quyền dùng hợp pháp** (đã mua / thư viện cá nhân). Đưa dưới dạng link tải trực tiếp (ví dụ link Drive "bất kỳ ai có link", gỡ sau khi xong) hoặc file trên box.
- Pilot Scribd (J0003): Grok đã có đăng nhập ở `/home/box/muse_factory/scribd.txt` (không commit). Lưu ý: Scribd có thể bắt captcha/xác minh khi đăng nhập từ IP lạ → job sẽ tự dừng ở trạng thái `failed` thay vì đi vòng; điều khoản Scribd cũng hạn chế tải/quét tự động — nếu tài khoản premium của Anh bị khóa thì rủi ro thuộc về Anh. Mật khẩu Scribd sẽ nằm trong tin nhắn khởi động trên máy Muse (máy dùng chung, tài khoản bán sẵn) — chỉ dùng cho tài khoản Scribd Anh chấp nhận rủi ro.

## 5. Mỗi tuần
- Cho Grok biết khi mua thêm/thay tài khoản. Grok đọc % dùng khi đăng nhập dán việc và ghi vào sổ.
- Nếu muốn chạy "liên tục": chỉ cần giữ hàng đợi `jobs/` có việc; Grok nhận việc theo lịch (Anh bảo lập routine thì mới lập).
