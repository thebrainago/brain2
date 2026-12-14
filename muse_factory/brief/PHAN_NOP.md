# HAND-IN — cách nộp kết quả (BẮT BUỘC)

1. Gom **mọi thứ được phép công khai** vào một thư mục, ví dụ `/work/out/`. Bắt buộc có `SUMMARY.md` (≤ 60 dòng: làm gì, kết quả chính, hạn chế, những chỗ chưa chắc) và `NOTES.md` (nhật ký ngắn: lệnh đã chạy, lỗi + cách sửa, thời gian từng giai đoạn).
2. Nộp:
```
python3 muse_factory/muse_side/hand_in.py --job $JOB_ID --type {{JOB_TYPE}} --out /work/out --status done \
   --started <thời điểm bắt đầu ISO, ví dụ 2026-12-15T01:00:00Z> \
   --input "<tên đầu vào>|<nguồn: git URL@commit / tên sách / URL>|<sha256 nếu có>" \
   --notes "<1-2 câu>"
```
   Script tự: kiểm luật (đuôi file, dung lượng, token/mật khẩu rò rỉ, giới hạn trích nguyên văn), sinh `MANIFEST.json` (job_id, alias, inputs, sha256 từng file output, giờ bắt đầu/kết thúc, status), rồi đẩy lên `runs/$ALIAS/$JOB_ID/` của repo `$MUSE_REPO`. Nếu nó báo lỗi: sửa đúng chỗ rồi chạy lại.
3. Trạng thái: `running` (checkpoint), `done` (đủ), `partial` (làm được một phần, nêu rõ phần nào trong NOTES), `failed` (không làm được, nêu lý do).
4. Chỉ ghi vào `runs/$ALIAS/$JOB_ID/`. Phía nhận sẽ **từ chối** job có manifest thiếu/sai, file thừa, sha256 lệch, hoặc commit đụng thư mục alias khác.
5. Sau khi in "HAND-IN OK", xoá bản lưu cục bộ nhạy cảm nếu có (không bắt buộc với `/work/out`).
