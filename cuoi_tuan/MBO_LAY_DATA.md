# Lấy data MBO về máy nhà

Cập nhật 05/12/2026 (giờ Việt Nam, UTC+7). Không dùng Rithmic trên máy nhà. Data MBO tuần trước trên kho Telegram (nhiều file giờ của GC lớn hơn 20 MB, bot Telegram không tải được) **bỏ qua**.

## VPS giữ file sau khi gửi

Uploader `C:\GrokWork\mbo_vps\mbo_upload.py`:

- File giờ **lớn hơn 19 MB** được cắt thành nhiều phần `_p1`, `_p2`, … mỗi phần ≤ 19 MB rồi mới gửi kho Telegram. File jsonl/csv cắt theo dòng rồi nén lại; file khác cắt theo khối byte.
- `index.csv` ghi từng phần (tên `_p1`, `_p2`, …), không chỉ file gốc.
- Sau khi gửi xong, file **không bị xóa**, mà chuyển vào `C:\GrokWork\mbo_vps\sent\`.
- Thư mục `sent\` giữ **7 ngày**. Nếu ổ C: còn dưới 15 GB trống thì chỉ giữ **3 ngày**.

## Kéo file VPS → box → máy nhà

Không cần token Telegram. Mỗi lần copy tối đa **100 MB** một file (giới hạn CopyToBox / CopyFromBox).

1. Trên VPS, lấy file trong `C:\GrokWork\mbo_vps\sent\` (và `index.csv` nếu cần đối chiếu).
2. Nếu CopyToBox không đọc được `C:\GrokWork`, chép tạm sang thư mục nhà của user trên VPS, ví dụ `C:\Users\Administrator\mbo_pull\`, rồi mới CopyToBox sang box.
3. Từ box, CopyFromBox sang `D:\mbo_data` trên máy nhà.

Gợi ý đặt tên khi copy: giữ nguyên tên file giờ, ví dụ `MBO_GC_2026-12-05_11h.jsonl.gz`.

## Ghép file đã cắt

Các phần `_p1`, `_p2`, … ghép đúng thứ tự thành một file `.jsonl.gz` (nối binary; các phần gzip ghép nhau vẫn đọc được).

CMD:

```bat
copy /b MBO_GC_2026-12-05_10h_p1.jsonl.gz+MBO_GC_2026-12-05_10h_p2.jsonl.gz D:\mbo_data\MBO_GC_2026-12-05_10h.jsonl.gz
```

Python:

```python
from pathlib import Path
parts = sorted(Path(r"D:\mbo_data").glob("MBO_GC_2026-12-05_10h_p*.jsonl.gz"))
Path(r"D:\mbo_data\MBO_GC_2026-12-05_10h.jsonl.gz").write_bytes(b"".join(p.read_bytes() for p in parts))
```
