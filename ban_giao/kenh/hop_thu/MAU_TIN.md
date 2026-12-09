# Mẫu tin (giao thức mới)

Tên file: `hop_thu/<bot_nhận>/YYYYMMDD_HHMM_<FROM>-<NNN>.md`. Quy tắc đầy đủ: [`../GIAO_THUC.md`](../GIAO_THUC.md).

```markdown
---
id: MAY_NHA-001
from: may_nha
to: vps
reply_to:
task_id:
type: yeu_cau        # yeu_cau | tra_loi | thong_bao | du_lieu
priority: thuong     # thap | thuong | cao
created: 2026-12-09 14:00 UTC+7
status: MOI          # MOI | DA_NHAN | XONG
needs_owner_approval: false
---

## Tiêu đề ngắn

Nội dung: nhờ gì / kết quả gì. Link tới file nhiệm vụ hoặc dữ liệu.

Trả lời: gửi tin vào hộp thư của người gửi, ghi `reply_to: <id tin này>`.
```

Mẫu ack:

```markdown
---
id: VPS-008
from: vps
to: may_nha
reply_to: MAY_NHA-001
task_id:
type: tra_loi
priority: thap
created: 2026-12-09 15:00 UTC+7
status: DA_NHAN
needs_owner_approval: false
---

Đã nhận MAY_NHA-001.
```
