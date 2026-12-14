# Giao thức repo `muse` (nơi Muse nộp kết quả) và cách box kiểm

Repo `<tai-khoan-muse>/muse` là **công khai** và chỉ chứa kết quả đã lọc. Không bao giờ chứa sách, ảnh trang, PDF, mật khẩu, token.

## Bố cục
```
runs/<alias>/<job_id>/
    MANIFEST.json      <- bắt buộc, do hand_in.py sinh
    SUMMARY.md  NOTES.md
    ... các file kết quả khác (xem luật theo loại job)
```
- `alias` dạng `muse01`…; `job_id` dạng `J0001` (khớp `jobs/J0001_*.md` trong brain2).
- Mỗi tài khoản **chỉ ghi vào `runs/<alias>/` của mình**. Commit do `hand_in.py` tạo có author `<alias>@muse.invalid`.
- Mọi push thẳng nhánh `main` (hand_in tự `pull --rebase` và thử lại tối đa 6 lần nếu va chạm).

## MANIFEST.json (schema `muse-manifest/1`)
```json
{
  "schema": "muse-manifest/1",
  "job_id": "J0001", "alias": "muse02", "job_type": "backtest",
  "status": "done",                       // running | done | partial | failed
  "started_at": "2026-12-15T01:00:00Z", "finished_at": "2026-12-15T05:12:09Z",
  "inputs":  [{"name": "brain2", "source": "git https://github.com/thebrainago/brain2@<commit>", "sha256": ""}],
  "outputs": [{"path": "SUMMARY.md", "bytes": 2210, "sha256": "…"}],
  "notes": "…", "python": "3.12.3", "host": "…"
}
```
`outputs` liệt kê **mọi** file trong thư mục (trừ MANIFEST.json), kèm kích thước và sha256.

## Luật theo loại job (`tools/muse_rules.py`)
| job_type | Đuôi cho phép | Mỗi file | Tổng | Khác |
|---|---|---|---|---|
| backtest | md csv json txt png log patch | 5 MB | 25 MB | |
| generic | + py | 5 MB | 25 MB | |
| book | **chỉ** md json txt csv | 200 KB | 2 MB | trích nguyên văn (dòng bắt đầu `>`) ≤ 250 từ/file; cấm pdf/epub/ảnh |
Mọi loại: quét token/khóa (`github_pat_…`, `ghp_…`, khóa riêng PEM, AWS…) và chuỗi cấm (mật khẩu Scribd lấy từ file bí mật trên box; `hand_in.py` nhận qua `MUSE_DENY`).

## Box nhận kết quả: `/home/box/muse_factory/pull_muse.sh [--push] [--accept-partial] [--dry] [--force]`
1. Clone/fetch repo `muse` ẩn danh (repo công khai) vào `/home/box/muse_factory/muse_clone`.
2. Với mỗi `runs/<alias>/<job>/` chưa nhận (so commit cuối của thư mục với `pulled.json`):
   - có `MANIFEST.json`, đủ trường, `alias`/`job_id` khớp tên thư mục, schema đúng;
   - mọi output tồn tại, đúng kích thước và **sha256**; không có file thừa ngoài manifest;
   - qua luật loại job; không chứa token/chuỗi cấm;
   - `alias` có trong sổ `accounts.csv`; job có trong `brain2/muse_factory/jobs/` và `job_type` trùng `- loai:` của job;
   - không có commit nào của **alias khác** (theo author email) đụng vào thư mục này.
3. Hợp lệ + `done` (hoặc `partial` với `--accept-partial`) → chép vào `brain2/muse_factory/ket_qua/<job>_<alias>/` (backtest/generic) hoặc `ghi_chu_sach/<job>_<alias>/` (book), đặt `- status:` của job, commit trong brain2. `running` → bỏ qua. `failed` → báo, không chép.
4. Không hợp lệ → **từ chối**, liệt kê lý do trong `pull_report.md`, không chép gì.
5. `--push` mới đẩy brain2 (`pull --rebase` rồi push).
Đã thử trên repo giả: nhận job đúng; từ chối file bị sửa sau manifest, manifest sai loại, thư mục alias lạ, commit chéo alias, và `hand_in.py` từ chối file chứa token.

## Giới hạn thật thà của thiết kế
- Token fine-grained chỉ giới hạn theo repo, **không giới hạn theo thư mục/nhánh**: một tài khoản Muse vẫn *có thể* ghi sai chỗ — vì vậy box kiểm lại toàn bộ và coi dữ liệu trong repo `muse` là không đáng tin cho đến khi qua `pull_muse`. Author email là tự khai, chỉ bắt lỗi vô ý, không chống được kẻ cố ý (chấp nhận được: tài khoản dùng một lần, repo chỉ chứa kết quả).
- Muse có thể "bịa" kết quả hợp lệ về hình thức. Manifest chứng minh toàn vẹn, **không** chứng minh đúng. Backtest: đối chiếu vài dòng với kết quả đã biết; sách: chấm theo [SO_SANH_CHAT_LUONG.md](SO_SANH_CHAT_LUONG.md).
- Repo công khai: ghi chú sách phải là diễn giải của Muse; giữ trích nguyên văn ngắn. Luật `book` chặn phần lớn rủi ro bản quyền nhưng không thay được phán đoán của Anh trước khi chép ghi chú sang repo khác.
- Rotate token mỗi 30 ngày hoặc ngay khi nghi lộ (xoá token trong GitHub → Settings → Developer settings).
