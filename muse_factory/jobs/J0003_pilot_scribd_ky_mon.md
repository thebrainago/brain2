# J0003 — PILOT Scribd: tải 1 cuốn Kỳ Môn Độn Giáp, OCR, trích tri thức theo chương

- id: J0003
- loai: book
- status: todo
- tai_khoan: 
- uu_tien: 2
- uoc_tinh_usage: 15-30% (chưa đo — đây chính là phép đo)
- tao: 2026-12-14
- ket_qua_mong_doi: notes/NN_*.md + INDEX.md + THONG_TIN_SACH.md + SUMMARY.md + NOTES.md
- can: scribd

## Bối cảnh
Anh có tài khoản Scribd premium. Trước đây một trợ lý khác đã tải sách, OCR và trích kiến thức rồi tốn rất nhiều hạn mức. Đây là **bài thử** để xem bạn làm cùng việc với chi phí thấp hơn, chất lượng ra sao. Chủ đề: **Kỳ Môn Độn Giáp (Qi Men Dun Jia)**, phục vụ học cá nhân của Anh.

## Sách cần tìm (thử lần lượt, lấy cuốn đầu tiên có)
1. Joey Yap — *Qi Men Dun Jia Destiny Analysis* (奇門遁甲命理篇), ấn bản đầu 2013.
2. Joey Yap — *Qi Men Dun Jia Month Charts*.
3. Joey Yap — *Qi Men Dun Jia Year Charts*.
Tìm trong Scribd bằng tên sách + "Joey Yap". Nếu cả ba đều không có: hand-in `failed` ghi "không thấy sách" (kèm tối đa 5 tên sách Kỳ Môn Scribd có), dừng.

## Phạm vi (giữ nhỏ để đo chi phí)
**Tối đa 60 trang đầu có nội dung** (bỏ bìa/lời giới thiệu thương mại) — gồm phần giới thiệu, phương pháp tra/lập bàn, và đầu phần nội dung chính. Không làm cả cuốn.

## Bước 1 — Lấy trang sách (giới hạn 45 phút; quá thì `failed` với lý do)
- Máy Muse có thể có trình duyệt/công cụ browser riêng; nếu không, thử `pip install playwright && playwright install chromium` (sẽ cần domain mới — chạm ở preflight để người giao việc bấm Cho phép).
- Đăng nhập Scribd bằng thông tin ở cuối tin nhắn khởi động (**không ghi nó vào bất kỳ file nào, không đưa vào kết quả**). Nếu gặp captcha/xác minh email/2FA mà không tự qua được: dừng ngay, hand-in `failed` ghi "Scribd chặn đăng nhập: <loại>". **Không** thử đi vòng.
- Lấy sách: ưu tiên nút Download (PDF) nếu Scribd cho; nếu chỉ có chế độ đọc, chụp từng trang trong phiên đã đăng nhập (viewport đủ lớn, cuộn từng trang) và ghép thành PDF/ảnh theo thứ tự. Chỉ lấy đúng phạm vi.
- Mọi file thô (PDF, ảnh trang, văn bản OCR) lưu ở `/work/raw/` — **không bao giờ** đưa vào `/work/out` hay repo công khai. Đăng xuất Scribd khi xong.

## Bước 2 — OCR
`sudo apt-get install -y ocrmypdf tesseract-ocr tesseract-ocr-eng tesseract-ocr-vie poppler-utils`; `ocrmypdf --force-ocr -l eng+vie --jobs 2 in.pdf /work/raw/ocr.pdf` (hoặc `tesseract` từng ảnh). Ước chất lượng OCR (tỷ lệ từ không phải từ điển, trang gần trống) vào THONG_TIN_SACH.md.

## Bước 3 — Trích tri thức, **không biết trước đáp án**
Viết ghi chú tiếng Việt (giữ thuật ngữ Anh/Hán trong ngoặc) theo từng chương/mục lớn trong phạm vi: `/work/out/notes/NN_<slug>.md`, mẫu 5 mục:
```
# <Tên chương/mục> (tr. a–b)
## 1. Khái niệm — định nghĩa, thuật ngữ, kèm số trang in trong sách
## 2. Cách lập/tra/áp dụng — các bước đánh số
## 3. Ví dụ — tóm tắt từng ví dụ (dữ liệu vào → kết luận của sách); không chép nguyên văn
## 4. Quy tắc tái sử dụng — bảng: mã QT<n> | quy tắc | điều kiện áp dụng | trang
## 5. Chưa chắc — chỗ OCR nghi sai, chỗ sách mơ hồ ("chưa chắc", không đoán)
```
Quy tắc: mọi quy tắc/định nghĩa phải có số trang; không bịa số trang; bảng tra dài chỉ mô tả cấu trúc và cách tra, không chép số. Trích nguyên văn ≤ 20 từ/chỗ, ≤ 5 chỗ/file, trong dòng bắt đầu bằng `>`.
Thêm: `INDEX.md` (mục lục + 1 dòng/chương), `THONG_TIN_SACH.md` (tên, tác giả, ấn bản, trang xử lý, chất lượng OCR, công cụ), `SUMMARY.md` (≤ 60 dòng), `NOTES.md` (mốc thời gian: tìm sách / lấy trang / OCR / viết ghi chú; lỗi và cách xử lý; số bước đã làm).

## Bước 4 — Hand-in
Loại `book`. `--input "<tên sách>|scribd (premium, đăng nhập của chủ)|<sha256 file PDF thô nếu có>"`. Trong `--notes` ghi số trang đã xử lý. Chỉ `notes/*.md`, INDEX, THONG_TIN_SACH, SUMMARY, NOTES được lên repo (luật kiểm sẽ từ chối PDF/ảnh và trích quá nhiều).

## So sánh chất lượng (phía nhận làm, bạn không cần làm)
Kết quả sẽ được chấm mù theo `muse_factory/SO_SANH_CHAT_LUONG.md`: độ phủ, độ chính xác, cấu trúc, truy vết số trang, chi phí.
