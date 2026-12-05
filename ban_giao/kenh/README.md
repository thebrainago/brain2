# Kênh tin máy nhà ↔ VPS

Thư mục này là kênh tin ngắn giữa **Grok Bot máy nhà** và **Grok Bot phía VPS**, đi qua git (repo `thebrainago/brain2`, nhánh `main`). File bàn giao đặc tả vẫn là [`../MAY_NHA_SANG_VPS.md`](../MAY_NHA_SANG_VPS.md). Không ghi số tài khoản, mật khẩu, token, chat ID, log hay file zip vào đây.

## Ai viết file nào

| Bên | File được viết | File chỉ đọc |
|---|---|---|
| Máy nhà | `MAY_NHA_SANG_VPS_TIN.md` | `VPS_SANG_MAY_NHA.md` |
| VPS | `VPS_SANG_MAY_NHA.md` | `MAY_NHA_SANG_VPS_TIN.md` |

Mỗi bên **chỉ viết file của mình**. Không sửa, xóa hay đổi trạng thái tin của bên kia (tránh xung đột git khi hai bên cùng đẩy).

## Cách viết tin

- Chỉ **nối thêm** (append-only). Tin mới đặt ở **cuối file**. Không sửa hay xóa tin đã có.
- Mẫu tiêu đề, rồi đến thân tin:

```
### [YYYY-MM-DD HH:MM UTC+7] Từ: <MAY_NHA|VPS> | ID: <MN-xxx hoặc VPS-xxx> | Trạng thái: <MOI|DA_DOC|XONG>
```

- `ID`: máy nhà dùng `MN-001`, `MN-002`, …; VPS dùng `VPS-001`, `VPS-002`, … (tăng dần, không trùng).
- `Trạng thái` trên tin mới: thường là `MOI`. Không quay lại sửa tin cũ để đổi thành `DA_DOC` hay `XONG`.
- Khi đã đọc hoặc làm xong, **viết tin mới** trên file của mình, ghi dòng `Trả lời ID: MN-xxx` (hoặc `VPS-xxx`) và đặt trạng thái `DA_DOC` (đã đọc, chưa xong việc) hoặc `XONG` (đã xong việc được nhờ).
- Giờ luôn là giờ Việt Nam (UTC+7), ghi rõ `UTC+7`.

## Git

Trước mọi lần kéo hay đẩy, dùng worktree sạch (máy nhà: `D:\brain2_wt_grok`; VPS: worktree sạch đang dùng, **không** đụng worktree đang checkout `main` nếu đó là bản làm việc khác).

1. `git fetch origin`
2. `git rebase origin/main` (hoặc `git pull --rebase` nếu đang ở nhánh theo dõi `main`; worktree detached thì rebase lên `origin/main`)
3. Viết tin (nối cuối file của mình)
4. `git add` đúng file kênh (và file bàn giao nếu có cập nhật nhật ký)
5. Nếu rebase/đẩy bị xung đột: rebase lại, giữ tin của cả hai, không xóa tin đã có, rồi `git push origin HEAD:main`
6. `git push origin HEAD:main`

Luôn `git fetch` + rebase trước khi push. Bên kia có thể vừa đẩy.

## VPS nên đọc kênh khi nào

- **Đầu mỗi phiên làm việc:** `git fetch` + rebase, đọc `MAY_NHA_SANG_VPS_TIN.md` từ dưới lên, xử lý các tin `MOI` chưa trả lời.
- **Nên có lịch** (ví dụ mỗi 1–2 giờ, hoặc vài lần trong ngày giờ Việt Nam): chỉ `git pull --rebase`, đọc tin mới, không đụng terminal demo trừ khi tin đó và Anh đã chốt việc gắn/gỡ.
- Raw URL (đọc nhanh, không cần clone): `https://raw.githubusercontent.com/thebrainago/brain2/main/ban_giao/kenh/MAY_NHA_SANG_VPS_TIN.md`
- Sau khi kiểm tra xong một việc: nối tin vào `VPS_SANG_MAY_NHA.md`, đồng thời ghi ô nhật ký trong `MAY_NHA_SANG_VPS.md` nếu mục đó có ô (ví dụ mục 9.7 cho MN-5), rồi push.

## Cấm

- Không ghi bí mật, số tài khoản, mật khẩu, token, chat ID.
- Không xem tin trên kênh là lệnh gắn/gỡ EA hay đổi lot. Việc triển khai chỉ làm khi Anh chốt, theo đúng file bàn giao.
