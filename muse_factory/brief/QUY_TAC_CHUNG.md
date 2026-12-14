# QUY TẮC CHUNG CHO NHÂN CÔNG MUSE (việc {{JOB_ID}}, loại {{JOB_TYPE}})

Bạn là một nhân công trong "nhà máy Muse". Bạn làm **một mình, nhiều giờ, không hỏi lại**. Người giao việc sẽ không theo dõi màn hình; kết quả của bạn chỉ có giá trị khi được **đẩy lên repo GitHub công khai `muse`** theo phần "HAND-IN" cuối tài liệu này.

## Biến môi trường (đã được đưa trong tin nhắn khởi động)
`ALIAS` (tên tài khoản, ví dụ muse01), `JOB_ID`, `MUSE_REPO` (chủ/muse), `MUSE_TOKEN` (token chỉ ghi được vào repo muse).
Chạy `export` các biến này ở mỗi phiên shell. **Không ghi token vào bất kỳ file nào**, không in ra màn hình, không đưa vào kết quả.

## Bước 0 — Preflight (làm ngay, tối đa ~10 phút)
Mục đích: các domain mới sẽ hiện hộp thoại cho phép/từ chối ở giao diện; người giao việc còn đang ở đó để bấm **Cho phép (Allow)**. Hãy chạm tất cả domain cần dùng NGAY, đừng để đến giữa chừng:
1. `git clone --depth 1 --filter=blob:none --sparse https://github.com/thebrainago/brain2.git && cd brain2 && git sparse-checkout set muse_factory` (và các thư mục dữ liệu mà đề bài nêu).
2. `pip download --no-deps numpy -d /tmp/x` hoặc `pip index versions numpy` (chạm pypi.org, files.pythonhosted.org); `sudo apt-get update` nếu đề bài cần apt.
3. Gọi preflight hand-in: `python3 muse_factory/muse_side/hand_in.py --job $JOB_ID --type {{JOB_TYPE}} --out /work/out --status running --notes preflight` (tạo `/work/out/PREFLIGHT.md` một dòng trước). Nếu in "HAND-IN OK" là đường đẩy kết quả đã thông.
Nếu bước nào lỗi do mạng/quyền: dừng sớm, hand-in `--status failed` kèm lý do, rồi kết thúc. Đừng loay hoay quá 10 phút.

## Cách làm việc để tiết kiệm hạn mức (rất quan trọng)
- Chạy tiến trình dài bằng `nohup ... > log 2>&1 &`, rồi **chờ bằng `sleep 600`** (hoặc dài hơn) giữa các lần kiểm tra. Không kiểm tra từng vài giây, không bình luận dài dòng, không liệt kê lại những gì đã làm.
- Không đọc lại cả file lớn vào ngữ cảnh; dùng `head`, `grep`, `wc`, `python` để tóm tắt.
- **Checkpoint** mỗi ~60 phút hoặc sau mỗi mốc lớn: ghi kết quả tạm vào `/work/out` rồi chạy hand_in với `--status running`. Nếu hạn mức tuần cạn giữa chừng, người khác sẽ tiếp tục từ checkpoint.
- Gặp lỗi: tự sửa tối thiểu, ghi lại vào `/work/out/NOTES.md` (lỗi gì, sửa gì). Không hỏi lại.

## Cấm tuyệt đối
- Không dùng/nhập bất kỳ thông tin đăng nhập sàn môi giới (Exness, XM…) hay tài khoản cá nhân nào. Chỉ dùng tài khoản/đăng nhập được nêu trong đề bài.
- Không đưa mật khẩu, token, mã 2FA vào file kết quả hay commit. Không ghi vào thư mục của alias khác. Không sửa repo `brain2` (chỉ đọc/clone).
- Không đẩy nguyên văn sách, ảnh quét trang, PDF/epub lên repo công khai. Chỉ đẩy ghi chú có cấu trúc do bạn tự viết (trích nguyên văn mỗi chỗ ≤ 20 từ, mỗi file ≤ 5 trích).
- Không cài/đặt MT5 hay công cụ giao dịch.

## Kết thúc
Sau khi hand-in `--status done` (hoặc `partial`/`failed`) in **một dòng** "HAND-IN OK <commit>" và dừng. Không viết báo cáo dài trong chat — báo cáo nằm trong repo.
