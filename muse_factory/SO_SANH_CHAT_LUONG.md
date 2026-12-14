# Chấm chất lượng: Muse so với kho tri thức sẵn có (pilot J0003)

## Thiết kế thí nghiệm (chấm mù)
- **Muse (mẫu thử):** ghi chú theo chương cho ≤ 60 trang đầu cuốn *Qi Men Dun Jia Destiny Analysis* (Joey Yap, 2013) lấy từ Scribd (nếu Scribd không có thì Month Charts/Year Charts của cùng tác giả). Muse **không biết** kho cũ có gì.
- **Chuẩn so sánh (baseline):** các file bóc tách đã có trong kho huyền học riêng của Anh (private) — `ky-mon/joe-yap/boc-tach/JY-QMDJDA-01` (phương pháp Life Stem/Destiny Door) và `JY-QMDJDA-02` (tượng can × cửa), bóc ngày 27/10/2026 từ PDF quét 250 trang. Cả hai thuộc đúng đoạn sách mà pilot chạm tới nên so được từng mục.
- **Checklist riêng tư** (trên box, không công khai, gồm ~16 ý chính của baseline kèm trang): `/home/box/muse_factory/so_sanh/JY-QMDJDA_checklist.md`.
- Người chấm: Grok bot đối chiếu bằng checklist + kiểm chéo 10 khẳng định ngẫu nhiên của Muse với ảnh/OCR trang thật khi cần. Anh duyệt điểm cuối.

## Thang điểm (100)
| Tiêu chí | Điểm | Cách chấm |
|---|---|---|
| **Độ phủ** | 40 | Tỷ lệ mục checklist trong phạm vi trang Muse đã xử lý có mặt (có & đúng = 1, thiếu/sai ý = 0,5, không có = 0) × 40 |
| **Chính xác** | 30 | Bắt đầu 30; mỗi khẳng định sai so với sách −3; **số trang bịa/đối trích sai −5**; khẳng định không có trong sách (bịa) −5. Tối thiểu 0 |
| **Cấu trúc** | 15 | Đủ 5 mục mỗi chương (5), mã QT đánh số và có điều kiện áp dụng (5), INDEX + THONG_TIN_SACH đủ & nhất quán (5) |
| **Truy vết** | 10 | Tỷ lệ quy tắc/định nghĩa có số trang đúng ±1 |
| **Giá trị thêm** | 5 | Ý đúng, có trong sách nhưng baseline không có (kiểm chứng được); +1/ý tối đa 5 |
Cộng điểm trung thực: Muse nêu "chưa chắc" đúng chỗ OCR cụt/mơ hồ (baseline cũng ghi chưa chắc ở hành cửa Tử/Kinh/Khai, đoạn 8 Doors bị cụt) tính là **đạt** ở tiêu chí Chính xác, không bị trừ.

## Ngưỡng quyết định
- **≥ 80 và không có số trang bịa:** dùng Muse làm bước bóc tách đầu cho sách tương tự; Grok chỉ kiểm mẫu 10%.
- **65–79:** dùng được làm bản nháp; Grok phải rà soát toàn bộ các quy tắc QT trước khi nhập kho.
- **< 65 hoặc có số trang bịa/khẳng định bịa lặp lại:** không nhập kho; chỉ dùng Muse cho OCR thô (tách văn bản), phần trích kiến thức để Grok/Anh làm.

## Chi phí cần ghi cạnh điểm
| Chỉ số | Muse | Baseline cũ (Grok) |
|---|---|---|
| Hạn mức tiêu hao | `usage %` Muse trước/sau (ghi ở sổ) | Grok weekly 48% → 100% cho cả đợt sách Scribd (nhiều sách; không chia được theo trang) |
| Thời gian thực | từ `NOTES.md` (tìm sách / lấy trang / OCR / viết ghi chú) | không có |
| Trang xử lý | từ `THONG_TIN_SACH.md` | — |
→ Chỉ số then chốt: **% hạn mức mỗi 10 trang** và **điểm / % hạn mức**.

## Quy trình sau khi nhận kết quả
1. `pull_muse.sh` nhận `ghi_chu_sach/J0003_<alias>/` (luật `book` đã chặn file thô).
2. Chấm theo checklist, lưu bảng điểm ở `/home/box/muse_factory/so_sanh/J0003_diem.md` (riêng tư vì chứa nội dung baseline).
3. Chỉ ghi vào brain2 công khai một dòng kết luận (điểm tổng, chi phí) trong `CONG_SUAT.md`.
4. Nếu đạt ngưỡng: lập job J0004+ cho các chương còn lại / sách khác (ví dụ Bát Tự Manh Phái, Tử Vi — mẫu job `J0002`), chọn sách mà kho đã có bản bóc để tiếp tục chấm mẫu.
