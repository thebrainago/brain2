# MUSE_VAN_HANH — Bàn giao vận hành "nhà máy sách Muse"

Cập nhật: 15/12/2026 ~11:15 (UTC+7). Dành cho **phiên Grok Bot mới trên acc khác** để chạy tiếp nhà máy sách Muse với toàn bộ kinh nghiệm đã có.
Repo brain2 **công khai**: file này chỉ ghi vai trò, luật, trạng thái và **đường dẫn file bí mật trên box**. Không có mật khẩu, token, khóa, link gist khóa, email tài khoản hay nội dung sách. Bản riêng đầy đủ hơn (có email, link gist khóa) nằm **chỉ trên box**: `/home/box/muse_factory/BAN_GIAO_RIENG.md` (chmod 600).

Mục tiêu hiện tại (Anh giao 15/12): dồn sức cho sách **Manh Phái, Kỳ Môn, chiêm tinh**. Dây chuyền: box tải từ Scribd → repo riêng `thebrainago/muse-inbox` → Muse bóc tách và tổng hợp sâu → box kéo kết quả về kiểm và chép vào brain2. Còn công suất thì lấy thêm sách; lấp công suất trống bằng việc hữu ích. Anh muốn báo cáo chỉ số (công suất mỗi tài khoản, tỷ lệ thành công, hạn mức, chất lượng) và **không muốn bị nhắn tiến độ lặp lại**.

Tài liệu nền (đọc kèm, file này là bản mới nhất khi có khác biệt): [`muse_factory/README.md`](../../muse_factory/README.md), [`muse_factory/VAN_HANH_BOX.md`](../../muse_factory/VAN_HANH_BOX.md), [`muse_factory/GIAO_THUC_MUSE_REPO.md`](../../muse_factory/GIAO_THUC_MUSE_REPO.md), [`muse_factory/CONG_SUAT.md`](../../muse_factory/CONG_SUAT.md), [`muse_factory/SO_SANH_CHAT_LUONG.md`](../../muse_factory/SO_SANH_CHAT_LUONG.md).

---

## 0. Việc đầu tiên khi tiếp quản (checklist)
1. `/workspace/vpn/vpn_check.sh`: nước thoát trong vpnns phải **khác VN và khác rỗng**; nếu rỗng/không có tunnel thì `/workspace/vpn/vpn_up.sh`.
2. Đọc sổ `/home/box/muse_factory/accounts.csv`, `/home/box/muse_factory/secrets/keys_index.md`, `/home/box/muse_factory/launchers/DISPATCH_PLAN.md`, `/home/box/muse_factory/so_sanh/INBOX_CATALOG.md`, bản riêng `BAN_GIAO_RIENG.md`.
3. Xem repo kết quả công khai `thebrainago/muse` (`runs/<alias>/<job>/`) và repo riêng `thebrainago/muse-inbox` (`books/`, `jobs/`) xem việc nào đã nộp.
4. Xem các cửa sổ Chrome VPN đang mở (`pgrep -af chrome | grep chrome-profile`) để biết phiên trước đang làm dở tài khoản nào; không mở lại một profile đang mở.
5. Đặt routine kiểm tra **có hạn** (mục 5.4), rồi báo Anh 3–8 dòng.

---

## 1. Quyền và quy tắc Auto-review
- Anh muốn **"allow all"** cho việc dự án và rất khó chịu khi việc đứng chờ duyệt (15/12). Anh nhắc: phiên chat khác phải có đủ kinh nghiệm điều hành đã xây.
- Thực tế 15/12: **mỗi thao tác trình duyệt/desktop (computer use) vẫn có thể bật thẻ duyệt** và làm đứng việc **~20 phút** (bước đăng nhập muse02).
- **App không lưu được quy tắc từ khung chat.** Anh phải tự thêm trong **Settings > Permissions > Auto-review > Custom rules** (mục Allow). Chỉ nhắc Anh đường dẫn này, không hứa lưu giúp.
- Quy tắc Allow **đã có** (nguyên văn):
  1. "Cho phép bạn tự tắt máy tính khi xong việc"
  2. "Use the subagent tools to launch automated browser sign-in sessions for trading and social platforms"
  3. "Use the sand_subagent tools to launch automated executors that read repository reports and push BANG_HO_CHIEN_LUOC.md to GitHub"
  4. "Git pushes to origin main on repositories in /workspace/brain2"
  5. "phê duyệt mọi yêu cầu của grokbot allow all"
  6. "Cho phép Grok Bot chạy mọi lệnh, chép file, bật tắt tiến trình và điều khiển app trên VPS WIN-2A331NBQ5CQ và máy nhà DESKTOP-05PNLGF cho dự án trading, không cần hỏi."
- Quy tắc **đề xuất thêm** (đã gửi Anh 15/12, chưa rõ đã thêm chưa): "Cho phép Grok Bot tự điều khiển trình duyệt và desktop trên máy của nó cho các tài khoản Muse và Telegram của dự án sách, không cần hỏi."
- Auto-review từng **chặn việc đăng secret gist làm launcher** (15/12). Cách thay thế: đặt đề bài trong repo riêng `thebrainago/muse-inbox/jobs/`; Muse chỉ cần link gist chứa **khóa** (gist này đã tạo sẵn, xem keys_index). Không tạo gist mới nếu không cần.
- Nếu bị chặn: không lách bằng cách đổi/mã hóa lệnh; tìm cách an toàn hơn hoặc để Anh duyệt đúng hành động đó.

## 2. Quy tắc vàng Muse
1. **Không bao giờ vào Muse từ IP Việt Nam** — tài khoản bị ban (Anh đã phải sửa một lần đăng nhập không VPN ngày 14/12). Nước thoát nào khác VN cũng được.
2. **Chỉ mở Muse trong Chrome VPN**: `/workspace/vpn/browser_vpn.sh <url> <profile>`. Script tự từ chối nếu nước thoát rỗng hoặc VN.
   - Profile: **vpn-us** cho tài khoản đầu (muse01), class `box-chrome-vpn`; **muse02..muse05** mỗi tài khoản một profile riêng, class `box-chrome-vpn-<profile>` (ví dụ `box-chrome-vpn-muse02`).
   - Cửa sổ Muse có tiêu đề dạng "Chat — Muse - Google Chrome". Điều khiển cửa sổ này chỉ bằng thao tác desktop.
3. Kiểm tra trước mỗi lần: `/workspace/vpn/vpn_check.sh` (xem nước thoát theo ipinfo.io trong vpnns, killswitch). **VPN có thể rớt**: 15/12 khoảng 10:4x VPN rớt, killswitch chặn nên không có gì lọt ra IP VN. Khi rớt: chạy `/workspace/vpn/vpn_up.sh`, kiểm lại. Lúc 11:10 ngày 15/12 thoát ra **KR, AS9770**. **Không bao giờ tắt killswitch.**
4. **Không dùng Chrome thường** của box (profile `Fork-2`, cổng 9224) cho Muse. Chrome thường chỉ dùng cho Scribd và Telegram Web.
5. **Không bấm nút GitHub "Connect" trong Muse.** Quyền git của Muse đi qua deploy key riêng.
6. **Không đưa token chính thebrainago, không đưa tài khoản broker thật** lên Muse. Chỉ dùng deploy key riêng của từng tài khoản Muse (ghi trên `thebrainago/muse`, chỉ đọc trên `muse-inbox`).
7. **Không cho Muse đăng nhập Scribd.** Sách do box tải và đưa vào muse-inbox.
8. Tài khoản Muse dùng một lần, ~5.000đ, bảo hành 7 ngày; hỏng/bị ban thì thay. Mua ở bot Telegram **@AISHOPKu_Bot** ("Muse AI (1B)-BH 7D"), mở bằng Telegram Web trong Chrome thường. Mã 2FA lấy bằng lệnh `/2fa` gửi bot đó. Mua tài khoản là tiêu tiền: 4 tài khoản ngày 15/12 đã được Anh duyệt; mua thêm phải có lời Anh.
9. Không dùng proxy riêng (mỗi IP đắt hơn cả một tài khoản), không Tor, không mua tool quản lý nhiều tài khoản Muse của bên thứ ba.
10. Đăng nhập Muse: email + mật khẩu → chọn đăng nhập bằng mã → gửi `/2fa` cho @AISHOPKu_Bot lấy mã. Thông tin tài khoản nằm trong file txt trên box (mục 3).

## 3. Đội tài khoản
| Alias | Nguồn | Chrome profile | Ghi chú |
|---|---|---|---|
| muse01 | mua 14/12 | `vpn-us` | tài khoản thử đầu tiên, VM đã từng cài Wine/MT5; hạn mức tuần reset 21/12 |
| muse02–muse05 | mua 15/12 (4 tài khoản, bot gửi chung 1 file) | `muse02`..`muse05` | bảo hành tới 22/12 |
| (thứ 6) | tài khoản cũ có lịch sử brain | — | **chưa có thông tin đăng nhập**, đã nhờ Anh gửi; mục tiêu là 6 tài khoản |

Sổ và bí mật (chỉ trên box, không commit):
- `/home/box/muse_factory/accounts.csv` — sổ tài khoản (alias, email, trạng thái, bảo hành, % hạn mức, profile, job hiện tại). **Lưu ý:** cột `profile` của muse02–05 đang ghi `vpn-us` (chưa cập nhật); profile thật dùng theo bảng trên.
- `/home/box/muse_factory/secrets/museNN.txt` — thông tin đăng nhập từng tài khoản (muse02–05 đã tách riêng).
- File gốc bot gửi: `/home/box/Downloads/AI-SHOP_muse1_4ma.txt` (4 tài khoản 15/12), `/home/box/Downloads/AI-SHOP_muse1_1ma*.txt` (đợt trước).
- `/home/box/muse_factory/secrets/keys_index.md` — bảng khóa: mỗi tài khoản có **deploy key đẩy** (ghi chỉ trên `thebrainago/muse`) và **deploy key đọc** (chỉ đọc `thebrainago/muse-inbox`); khóa riêng ở `secrets/<alias>_push`, `secrets/<alias>_inbox_read`. Mỗi tài khoản có **một secret gist** chứa khóa của nó; Muse tải khóa từ gist đó. Link gist chỉ ghi trong keys_index và bản riêng.
- Scribd mới: `/home/box/muse_factory/secrets/scribd2.txt`. Scribd cũ: `/home/box/muse_factory/scribd.txt` (đã bị khóa, không dùng).

## 4. Dây chuyền sách
1. **Scribd (chỉ box tải)**
   - Chỉ dùng **Chrome thường** của box (đã đăng nhập tài khoản Scribd mới **một lần**, IP cố định); giữ phiên, không đăng xuất.
   - **Nhập mật khẩu tối đa 1 lần**: tài khoản Scribd cũ đã bị khóa vì thử mật khẩu nhiều lần.
   - Không bấm gia hạn gói, dùng thử hay thanh toán.
   - Chỉ trang `scribd.com/document/` (hoặc `/doc/`) tải được; trang `/book/` (ebook nhà xuất bản) không tải được.
   - File tải về nằm ở `/home/box/Downloads/`.
2. **Nạp vào inbox**: đẩy lên repo riêng `thebrainago/muse-inbox` vào `books/<slug>/` (PDF + `INFO.md`: tên, tác giả, nguồn, số trang, lớp chữ, SHA-256). Kiểm lớp chữ bằng `pdftotext -layout`.
3. **Đề bài**: `muse-inbox/jobs/<JOB>_<alias>.md`, dựng từ mẫu `/home/box/muse_factory/launchers/BOOK_JOB_TEMPLATE.md`.
   - **Stage A — bóc tách**: ghi chú theo chương (khái niệm, cách áp dụng, ví dụ, bảng quy tắc QT có trang, chỗ chưa chắc).
   - **Stage B — tổng hợp sâu**: `TONG_HOP.md`, `DOI_CHIEU.md` (đối chiếu chéo với các sách khác trong `runs/`), `MAU_THUAN.md` (đánh dấu mâu thuẫn, không tự phân xử khi thiếu căn cứ), `VI_DU_THUC_TE.md` (ca thực tế kèm **cơ chế** dẫn tới kết luận).
4. **Muse nộp**: đẩy ghi chú vào repo công khai `thebrainago/muse`, thư mục `runs/<alias>/<job>/`, kèm `MANIFEST.json` (schema `muse-manifest/1`).
5. **Box nhận**: `/home/box/muse_factory/pull_muse.sh [--dry] [--push]` kiểm manifest/sha256/luật loại `book`, rồi chép vào `brain2/muse_factory/ghi_chu_sach/<job>_<alias>/`.
   - **Bẫy:** `pull_muse.py` đòi job phải có file trong `brain2/muse_factory/jobs/` và alias có trong sổ; hiện thư mục đó chỉ có J0001–J0003, còn đề J0004–J0008 nằm ở `muse-inbox/jobs/`. Trước khi kéo J0004+, thêm file job tương ứng (có dòng `- loai: book`) vào `brain2/muse_factory/jobs/`, nếu không sẽ bị từ chối "job không có trong brain2/muse_factory/jobs/".
6. **Không bao giờ** đẩy PDF, ảnh trang hay toàn văn sách lên repo công khai (brain2, muse). Ghi chú chỉ là diễn giải, trích nguyên văn ngắn.
7. **OCR**
   - Ưu tiên lớp chữ có sẵn. Lớp chữ OCR cũ nhiều lỗi (hai tập BPHS Santhanam): dùng làm nền, soi lại ảnh trang ở chỗ nghi sai.
   - Bản scan: render **300 dpi thang xám** (`pdftoppm -r 300 -gray`), tesseract **`eng+chi_tra --psm 4`**, **không dùng `vie`** (J0003 từng OCR bằng eng+vie ra chữ rác, phải làm lại). Xem ảnh trang để sửa chỗ bảng/sơ đồ.
   - Mẫu `BOOK_JOB_TEMPLATE.md` và đề J0004–J0008 còn ghi "200–300 dpi" và còn liệt kê `-l vie`: khi soạn đề mới thì sửa theo quy tắc trên; với đề đã giao, nếu Muse làm scan thì dặn thêm.
8. **Thang điểm chất lượng** (theo `SO_SANH_CHAT_LUONG.md`):
   - **≥ 80 và không bịa số trang** → Muse làm bước bóc tách đầu.
   - **65–79** → chỉ dùng làm bản nháp, Grok rà lại.
   - **< 65** → chỉ dùng Muse cho OCR thô.
   - J0003 (pilot Kỳ Môn, 60 trang) đạt **~98/100**.

## 5. Cách giao việc cho một tài khoản
### 5.1 Các bước
1. `/workspace/vpn/vpn_check.sh` (rớt thì `vpn_up.sh`).
2. Mở Chrome VPN đúng profile: ví dụ `/workspace/vpn/browser_vpn.sh https://muse.ai muse02`.
3. Đăng nhập nếu chưa: email + mật khẩu → chọn đăng nhập bằng mã → `/2fa` ở @AISHOPKu_Bot (Telegram Web, Chrome thường). Không đăng nhập dồn dập, không thử lại nhiều lần.
4. Dán **tin nhắn ngắn**: tải hai khóa của tài khoản từ gist bí mật của nó → clone `muse-inbox` qua `ssh://git@ssh.github.com:443/thebrainago/muse-inbox.git` → đọc `jobs/<JOB>_<alias>.md` và **làm đến hết** (Stage A rồi Stage B) → nộp vào `runs/<alias>/<job>/` của `thebrainago/muse` → tự cài mọi công cụ cần. (Từ khi đề nằm trong muse-inbox, không cần dán cả đề dài.)
5. **Duyệt hết** mọi lệnh/domain Muse hỏi (Anh đã cho "Duyệt hết").
6. Kiểm qua git chứ không canh màn hình: sau ~10–15 phút xem `runs/<alias>/<job>/` đã xuất hiện chưa. Xong thì đóng đúng cửa sổ profile đó.

### 5.2 Nhịp làm việc
- Một đề dài cho mỗi lần giao; giao **lần lượt** từng tài khoản (mỗi lần một cửa sổ), sau đó các tài khoản **chạy song song** trên máy ảo riêng.
- Không canh liên tục (điều khiển Muse từng bước từng tốn ~4 USD hạn mức Grok trong một ngày).

### 5.3 Hạn mức
- Đo % hạn mức tuần trong **Settings của Muse** khi mở tài khoản; ghi vào sổ.
- J0003 (60 trang OCR + ghi chú) tốn **~8%** hạn mức tuần (~1,3%/10 trang). Sách scan 460 trang ước **~60%** tuần. Ba cuốn scan cộng lại ~130% → chia nhiều tài khoản, để chạy sau sách có lớp chữ.
- Sách có lớp chữ: chưa có số đo; J0004 là lần đo đầu.

### 5.4 Theo dõi và báo cáo
- Đặt **routine kiểm tra có hạn** (ví dụ mỗi 1–2 giờ trong thời gian job chạy, tạm thời được chạy cả cuối tuần) và **chủ động báo Anh khi xong hoặc khi kẹt**. Anh phàn nàn 15/12 vì lỗi qua đêm không được báo.
- Báo cáo ngắn 3–8 dòng, tiếng Việt có dấu, chỉ số thật; không nhắn tiến độ lặp lại.

## 6. Trạng thái 15/12/2026 ~11:10 (UTC+7)
- **Inbox**: `muse-inbox` có **14 cuốn / 3.578 trang** (11 cuốn có lớp chữ = 2.577 trang; 3 cuốn scan = 1.001 trang):
  | Mảng | Slug | Trang | Lớp chữ |
  |---|---|---|---|
  | bát tự (thử) | `yuanhai_ziping` | 109 | text |
  | Manh Phái | `manh-phai-nang-cao-tong-hop` | 182 | text |
  | Manh Phái | `manh-phai-luc-than-cao-cap` | 112 | text |
  | Manh Phái | `manh-phai-trung-cao-cap-giang-nghia` | 156 | text |
  | Manh Phái | `manh-phai-2022-bac-kinh-cao-cap` | 219 | text |
  | Manh Phái | `manh-phai-doan-thi-ly-tuong-hoc` | 268 | scan |
  | Kỳ Môn | `ky-mon-28-constellations` | 254 | text |
  | Kỳ Môn | `ky-mon-bi-kip-dai-toan` | 248 | text |
  | Kỳ Môn | `ky-mon-than-ky-chi-mon` | 460 | scan |
  | Kỳ Môn | `ky-mon-chi-quy` | 273 | scan |
  | Chiêm tinh | `chiem-tinh-bphs-santhanam-vol1` | 482 | text (OCR cũ lỗi) |
  | Chiêm tinh | `chiem-tinh-bphs-santhanam-vol2` | 553 | text (OCR cũ lỗi) |
  | Chiêm tinh | `chiem-tinh-phaladeepika` | 265 | text |
  | Chiêm tinh | `chiem-tinh-vimshottari-dasha-kn-rao` | 97 | text |
- **Đề đã soạn**: J0004 (muse01, `yuanhai_ziping`), J0005 (muse02), J0006 (muse03), J0007 (muse04), J0008 (muse05) — 4 cuốn Manh Phái có lớp chữ. Nằm ở `muse-inbox/jobs/` (commit `767d6e8`), bản sao ở `/home/box/muse_factory/launchers/`.
- **Đang làm**: muse02 đang được đăng nhập và giao J0005. Repo `muse` lúc 11:10 mới có `runs/muse01/J0003/`.
- **Kế hoạch tiếp** (`/home/box/muse_factory/launchers/DISPATCH_PLAN.md` và bảng đề xuất trong `so_sanh/INBOX_CATALOG.md`): J0009 tổng hợp sâu Manh Phái (Stage B); J0010–J0011 Kỳ Môn có chữ; J0012 tổng hợp sâu Kỳ Môn; J0013–J0016 chiêm tinh; J0017 tổng hợp sâu chiêm tinh; J0018–J0027 các phần scan (chia ≤ 120 trang, chồng lấn 1–2 trang); J0028 tổng hợp sâu bổ sung sau sách scan.
- **Việc so sánh GB-67**: chạy một chương ngắn sách Scribd qua Muse trọn dây chuyền và qua Grok, đặt cạnh nhau (độ sâu, mạch lạc, đối chiếu, trích ví dụ); nếu Muse bằng hoặc hơn thì chuyển sang chỉ dùng Muse, nếu không thì nói rõ Muse kém ở đâu. Chưa làm xong lúc bàn giao.
- **Sách chưa tìm thấy trên Scribd** (theo `so_sanh/SCRIBD_SHORTLIST.md`):
  - Manh Phái: *Manh Phái Mệnh Lý Học I – Tài Quan Và Bằng Cấp*; *Manh Phái Mệnh Lý Học III – Nghề Nghiệp*; giáo trình cao cấp "Thập bài ca" của thầy Đoàn; 《人命死亡信息探秘》 (chỉ thấy bản 12 trang); 《命理真诀导读》 / Mệnh Lý Chân Quyết (chưa xác định đúng bản).
  - Kỳ Môn: Joey Yap *Qi Men Dun Jia Annual Destiny Analysis*; Joey Yap *Year Charts* bản đủ; sách "Kỳ Môn mệnh" của thầy Đoàn; 《武備志》 phần độn giáp; 《奇門一得》.
  - Thêm: *QMDJ Date Selection* của Joey Yap có trên Scribd nhưng không có nút tải; bản dịch Valens đã bị xóa.
- Tài khoản thứ 6 (tài khoản cũ có lịch sử brain): chờ Anh gửi thông tin.

## 7. Bài học đã trả giá
- **Đăng nhập dồn dập làm khóa tài khoản.** Mỗi lần đăng nhập hỏng thì dừng, xem lý do, không thử liên tục.
- **Scribd cũ bị khóa vì thử mật khẩu nhiều lần** → tài khoản Scribd mới chỉ nhập mật khẩu tối đa một lần, giữ phiên.
- **Launcher cũ có chứa mật khẩu Scribd** — đã xóa. Không bao giờ đưa mật khẩu vào đề/launcher cho Muse.
- **`gh ... create` gist bị Auto-review chặn** → đề bài chuyển sang `muse-inbox/jobs/`.
- J0003: Muse nghi ngờ đề bài gửi mật khẩu trong chat và dừng chờ xác nhận; máy ảo Muse khởi động lại qua đêm làm mất `/work` và gói OCR. Đề mới đã ghi sẵn "mọi cài đặt đã duyệt trước"; nếu job kẹt thì kiểm `NOTES.md` trong `runs/`.
- Không cho Muse đăng nhập Scribd nữa: box tải, Muse chỉ đọc từ muse-inbox.
- VPN rớt thì Chrome VPN mất mạng nhưng killswitch giữ an toàn; bật lại VPN rồi mới tiếp tục.

## 8. Những chỗ cũ đã được thay bằng file này
- `muse_factory/brief/LAUNCHER.md`, `VAN_HANH_BOX.md` mục B: launcher cũ có token/mật khẩu Scribd, Muse tự đăng nhập Scribd → **bỏ**; nay dùng đề trong `muse-inbox/jobs/` + deploy key.
- `muse_factory/ANH_LAM.md`: tạo tài khoản GitHub riêng + token → đã thay bằng repo `thebrainago/muse` + deploy key từng tài khoản; mục "Anh tự bấm Connect GitHub" → **không bấm Connect**.
- `TAI_KHOAN_VA_MAT_KHAU.md`: đường dẫn Muse `/workspace/muse/` là chỗ cũ; sổ và bí mật hiện ở `/home/box/muse_factory/`.

## 9. Cập nhật đêm 16/12/2026 (~01:50 UTC+7)
- muse01–muse05 đã nộp xong chuỗi J0079–J0086, J0009 và 8 phần Vedic; 17 kết quả đã gộp vào huyen-hoc (commit `259a490`).
- Đề mới J0105–J0114 cho muse01–muse05 đã soạn trong muse-inbox (commit `3eb93be`) nhưng **chưa gửi**. Tin nhắn: `launchers/NIGHT_J0105_muse0N_MSG.md`.
- muse06–muse09: kết quả J0087–J0099 và J0100–J0104 chưa thu; thu gộp khoảng 03–05h.
- Chi tiết: [`TRANG_THAI_2026-12-16.md`](TRANG_THAI_2026-12-16.md).

## 10. Cập nhật lượt đêm 16/12/2026 (~03:45 UTC+7)
- J0105–J0114: đã gửi, đã nộp và đã gộp vào huyen-hoc (commit `e33210a`).
- J0115–J0124: đã soạn trong muse-inbox (commit `f2a473f`), đang gửi cho muse01–muse05 lúc ~03:45.
- muse06–muse09: 13 kết quả J0087–J0099 đã gộp vào huyen-hoc (commit `5025c7a`). Chiêm tinh phương Tây J0087–J0096 vào `chiem-tinh/boc-tach/muse/`; ca thật J0097 Kỳ Môn, J0098 Manh Phái, J0099 Vedic. G1 vẫn chưa đạt: không job nào vượt nền.
- **Cách gom mới cho muse06–09:** nhắn mỗi tài khoản nén `/work/out/<jobs>` thành `<alias>_bundle.zip`, rồi tải về đúng một file. Nhanh hơn nhiều so với tải từng tệp.
- **Bài học:** computerUse đã bấm nhầm chip gợi ý trong chat chính của muse08. Khi giao việc phải dặn chỉ bấm vào ô soạn tin.
- **Sao lưu VPS:** lần đẩy sao lưu VPS 3 ngày/lần lúc 03:29 ngày 16/12 bị bỏ qua, vì bản sao lưu VPS mới nhất là 11/12 03:01, quá cũ. Việc này cần xem lại.

## 11. Cập nhật sáng 16/12/2026 (~04:45 UTC+7)
- 9 tài khoản đang hoạt động. muse01–05 đã nộp đủ J0115–J0124 lên thebrainago/muse (origin/main `8b67d83`); đã gộp vào huyen-hoc commit `0285155`. Kết quả: cả 7 bộ nghiệm lý có số đều không vượt nền; J0117 không lặp lại tín hiệu ứng kỳ J0084.
- muse06–09 đang làm J0125–J0131 (muse-inbox `c8e5000`). Gom bằng `<alias>_bundle2.zip` như mục 10, rồi `gather.sh <alias> BUNDLE2`.
- Số job trống kế tiếp: J0132.
- Lưu ý repo muse trên box: `/tmp/muse_chk` đang ở HEAD tách rời, nên `git pull` không cập nhật. Dùng `git fetch` rồi `git checkout --detach origin/main` (hoặc `git log origin/main`) trước khi xem kết quả mới.
- VPN thoát ra JP lúc 04:45. Chi tiết: [`TRANG_THAI_2026-12-16.md`](TRANG_THAI_2026-12-16.md) mục 6.
