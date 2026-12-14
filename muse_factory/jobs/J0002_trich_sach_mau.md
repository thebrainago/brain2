# J0002 — Trích tri thức từ một cuốn sách Anh đưa (OCR + ghi chú theo chương) — MẪU, chờ sách

- id: J0002
- loai: book
- status: blocked
- tai_khoan: 
- uu_tien: 3
- uoc_tinh_usage: 10-25% / 100 trang (ước, chưa đo)
- tao: 2026-12-14
- ket_qua_mong_doi: notes/NN_*.md theo chương + INDEX.md + THONG_TIN_SACH.md
- can: anh_dua_sach (URL tải được hoặc Anh gửi file)

## Mục tiêu
Từ một file sách PDF/epub mà Anh **đã có quyền sử dụng hợp pháp** (ví dụ sách đã mua), OCR và viết ghi chú tri thức có cấu trúc theo chương để học cá nhân. **Văn bản đầy đủ và ảnh quét ở lại máy Muse, không đưa lên repo công khai.**

## Đầu vào (điền khi giao việc)
- `INPUT_URL`: (đường dẫn tải trực tiếp — ví dụ link chia sẻ Google Drive "bất kỳ ai có link", Anh gỡ chia sẻ sau khi xong)
- `SACH`: tên sách / tác giả / ngôn ngữ (vie / eng / chi_sim / chi_tra)
- `PHAM_VI`: trang hoặc chương cần làm (mặc định: 60 trang đầu để đo chi phí)

## Các bước
1. Cài công cụ: `sudo apt-get install -y ocrmypdf tesseract-ocr tesseract-ocr-vie tesseract-ocr-eng poppler-utils` (thêm `tesseract-ocr-chi-sim tesseract-ocr-chi-tra` nếu sách có chữ Hán; epub: thêm `calibre` hoặc `pandoc`).
2. Tải sách về `/work/raw/` (`curl -L`). Ghi sha256 vào manifest (`--input "ten|nguon|sha256"`). Đừng đưa file này vào `/work/out`.
3. OCR phạm vi yêu cầu: `ocrmypdf --force-ocr -l vie+eng --jobs 2 --output-type pdf in.pdf /work/raw/ocr.pdf` (PDF có lớp chữ thì dùng `pdftotext -layout`; chỉ OCR khi chữ trống/lỗi). Với 1.5 CPU, 100 trang ≈ 15–40 phút — chạy nền, chờ `sleep 600`.
4. Tách theo chương (theo mục lục; nếu không có, theo cụm trang). Với mỗi chương viết `/work/out/notes/NN_<slug>.md` bằng **lời của bạn**, theo mẫu 5 mục trong mục "Mẫu ghi chú" dưới.
5. Viết `INDEX.md` (mục lục + 1 dòng/chương), `THONG_TIN_SACH.md` (tên, tác giả, ấn bản, số trang đã xử lý, chất lượng OCR ước tính 0–100%, công cụ), `SUMMARY.md`, `NOTES.md` (thời gian từng giai đoạn).
6. Hand-in loại `book`.

## Mẫu ghi chú mỗi chương
```
# <Tên chương> (tr. a–b)
## 1. Khái niệm — định nghĩa/thuật ngữ, kèm số trang
## 2. Cách làm / cách áp dụng — các bước đánh số
## 3. Ví dụ — tóm tắt ví dụ của sách (không chép nguyên văn)
## 4. Quy tắc tái sử dụng — bảng: mã (QT1, QT2…) | quy tắc | điều kiện
## 5. Chưa chắc — chỗ OCR nghi sai, chỗ sách mơ hồ; ghi rõ "chưa chắc" thay vì đoán
```

## Giới hạn bản quyền
Ghi chú = diễn giải của bạn. Trích nguyên văn ≤ 20 từ mỗi chỗ, ≤ 5 chỗ mỗi file, đặt trong dòng bắt đầu bằng `>`. Không chép nguyên bảng tra dài; mô tả cấu trúc bảng và cách tra thay vì chép số.
