# TRẠNG THÁI 15/12/2026 — ảnh chụp cuối ngày cho acc Grok kế tiếp

Lập: 15/12/2026 khoảng 23:00 (UTC+7), đêm cuối của acc Grok hiện tại. Cửa vào: [`00_DOC_TRUOC.md`](00_DOC_TRUOC.md).
Repo brain2 **công khai**: file này chỉ ghi alias, luật, trạng thái và **đường dẫn** chỗ cất bí mật trên box; không có email, mật khẩu, token, khóa, link gist, số tài khoản.

Thứ tự đọc khi tiếp quản: file này → [`MUSE_VAN_HANH.md`](MUSE_VAN_HANH.md) (quy tắc Muse đầy đủ) → [`../VPS_BAN_GIAO.md`](../VPS_BAN_GIAO.md) → [`../VPS_TRANG_THAI.md`](../VPS_TRANG_THAI.md) → [`../VPS_KINH_NGHIEM_VAN_HANH.md`](../VPS_KINH_NGHIEM_VAN_HANH.md).

**Chỉ thị mới của Anh (15/12 tối):** "Muse thật sự là quá rẻ, ép công suất chúng hết cỡ đi." Từ 15/12 13:01 Anh yêu cầu tiết kiệm token Grok: đẩy việc sang Muse, ít đánh thức, ít báo cáo, không chấm điểm từng job bằng Grok.

---

## 1. Đội Muse: 9 tài khoản muse01–muse09 (gói Free)
- Thông tin đăng nhập, mã 2FA và khóa: `/home/box/muse_factory/` (sổ `accounts.csv`, `secrets/` gồm `secrets/museNN.txt` và `secrets/keys_index.md`, bản riêng `BAN_GIAO_RIENG.md`). **Chỉ ghi đường dẫn, không chép nội dung.**
- Đăng nhập: email + mật khẩu → chọn đăng nhập bằng mã → gửi `/2fa` cho bot Telegram @AISHOPKu_Bot (qua Chrome thường của box).
- Trang cài đặt Muse mở bằng **Ctrl+,** (gõ `/settings` trên thanh địa chỉ trả về 404). Usage và ngày reset tuần nằm ở Settings › General › Usage. Outbound SSH và Other TCP phải BẬT.

### Usage lúc 20:28 ngày 15/12/2026 (UTC+7)
| Tài khoản | Đã dùng | Còn lại hạn mức tuần | Reset tuần | Token phụ (Additional tokens) |
|---|---|---|---|---|
| muse01 | 44% | 56% | 21/12 | ~1B |
| muse02 | 100% | 0% | 22/12 | ~994M |
| muse03 | 93% | 7% | 22/12 | ~1B |
| muse04 | 100% | 0% | 22/12 | ~992M |
| muse05 | 67% | 33% | 22/12 | ~1B |
| muse06 | 2% | 98% | 22/12 | ~1B |
| muse07 | 5% | 95% | 22/12 | ~1B |
| muse08 | 10% | 90% | 22/12 | ~1B |
| muse09 | 2% | 98% | 22/12 | ~1B |

- Gói Free chỉ hiện phần trăm, không hiện trần tuần bằng số token. Trang chỉ ghi ngày reset, không ghi giờ. Không thấy giới hạn theo ngày.
- **Token phụ** tách riêng khỏi hạn mức tuần và **không bao giờ hết hạn**: chạm 100% hạn mức tuần thì Muse tự chạy tiếp bằng token phụ. Thực tế muse04 chạm 100% vẫn đẩy tiếp J0047 và J0068 lúc 17:43–17:53. Vì vậy ghi chú cũ "khi usage 100% job bị chặn, tài khoản gần 100% thì không giao thêm" (trong `VPS_KINH_NGHIEM_VAN_HANH.md` mục 7) **đã lỗi thời**: vẫn giao việc được cho muse02 và muse04.
- **muse02** trước đó được dặn bỏ qua tới reset 22/12 vì hết hạn mức tuần; với token phụ thì quy tắc này không còn cần thiết, nhưng nếu giao thì kiểm tra nó có nhận không.
- Profile Chrome VPN: `vpn-us` cho muse01, `muse02`…`muse09` theo alias.

## 2. Quy tắc Muse (bắt buộc)
1. **Không bao giờ vào Muse từ IP Việt Nam** (tài khoản bị ban). Trước mỗi lần: `/workspace/vpn/vpn_check.sh`; nước thoát rỗng hoặc VN thì `/workspace/vpn/vpn_up.sh`. Chỉ mở Muse bằng `/workspace/vpn/browser_vpn.sh <url> <profile>`. Không dùng Chrome thường của box cho Muse (Chrome thường chỉ cho Telegram @AISHOPKu_Bot, Scribd, tải Drive).
2. **Chỉ muse01–muse05 nhận việc dùng khóa** (clone/push bằng deploy key riêng từng tài khoản). Khi giao việc qua điều khiển trình duyệt có khóa, ghi rõ đó là deploy key riêng từng tài khoản trong luồng Anh đã duyệt.
3. **muse06–muse09 chỉ nhận việc dán thẳng nguồn công khai**, bỏ mọi dòng khóa, clone, push. Kết quả nằm trong workspace Muse của từng tài khoản (`/work/out/<job>/`), thu về **một lượt đọc gộp**.
4. Không bấm nút GitHub "Connect", không bấm Upgrade/Subscribe.
5. Không đưa tài khoản broker thật, không đưa token chính thebrainago lên Muse; chỉ dữ liệu công khai và log demo đã làm sạch.
6. Muse không đăng nhập Scribd. Mọi đề phải ghi **đẩy kết quả không cần xác nhận**. Muse hỏi quyền mạng: "Always allow"; hỏi micro: "Never allow".
7. Mua thêm tài khoản (≈ 5.000đ/tài khoản, bảo hành 7 ngày) cần Anh nạp tiền và duyệt; số dư hiện là 0đ.
8. Launcher và hàng đợi trên box: `/home/box/muse_factory/launchers/` (`QUEUE.md`, `RESEARCH_MSGS.md`, `MODULE2_MSGS.md`, các chuỗi khác; `MAX_BATCH_MSGS.md` đang được soạn cho lô "ép hết cỡ"). Tin nhắn đã gửi lô 17:30: `/workspace/muse_msgs/`; đề dán muse06–09: `/workspace/muse_paste/`.

## 3. Bản đồ job Muse
| Mã | Nội dung | Tình trạng cuối 15/12 |
|---|---|---|
| J0004–J0033 | bóc tách sách | đã làm và gộp vào huyen-hoc (trừ J0009) |
| J0009 | tổng hợp sâu Manh Phái liên sách | chưa làm |
| J0034–J0051 | cổ thư Vedic (Brihat Jataka hai bản dịch, Jataka Parijata tập 1–2) | đã có J0036, J0037, J0038, J0041, J0042, J0043, J0046, J0047, J0048, J0051; **còn thiếu 8 phần: J0034, J0035, J0039, J0040, J0044, J0045, J0049, J0050** |
| J0052–J0063 | Tượng pháp thực chiến | xong, đã gộp |
| J0064–J0067 | dữ liệu Bính Ngọ / tương quan thế sự (muse06–09) | xem workspace muse06–09 |
| J0068 | gộp lý thuyết chung (muse04) | **đã thay thế** bằng bản gộp của Grok trong huyen-hoc; muse04 vẫn tự nộp J0068 lúc 17:53, chỉ tham khảo |
| J0069–J0072 | Module 2 nghiệm lý thực chứng (muse06–09) | J0070 (muse07) và J0072 (muse09) đã gửi lại lúc ~17:30; kết quả chưa thu |
| J0073 | backtest sửa tín hiệu (muse01) | **xong**, `thebrainago/muse: runs/muse01/J0073/` (17:29) |
| J0074 | danh sách công cụ thay Seeker (muse05) | **xong**, `runs/muse05/J0074/` (17:45) |
| J0075 | kho dữ liệu options lịch sử (muse07) | trong workspace muse07, **chưa thu** |
| J0076 | xếp hạng vòng 2 EA/signal (muse08) | trong workspace muse08, **chưa thu** |
| J0077 | soát code he_run/he_trail/engine (muse01) | **xong**, `runs/muse01/J0077/` (17:32); bản vá chỉ là đề xuất, chưa áp dụng |
| J0078A / J0078B | mùa vụ trong ngày vàng/ES (muse06) / gamma dealer và iceberg (muse09) | trong workspace muse06, muse09, **chưa thu** |
| J0079 trở đi | lô mới "ép hết cỡ" | đang soạn/giao đêm 15/12; ưu tiên: ca thật kiểm chứng cho 3 môn, chiêm tinh Tây, 8 phần Vedic còn thiếu, J0009. Kiểm tra `QUEUE.md` và repo `thebrainago/muse` để biết đã giao tới đâu |

Repo kết quả `thebrainago/muse`: lần đẩy cuối 18:00 ngày 15/12, sau đó chưa có thêm.

### Kết quả J0073 và kế hoạch tín hiệu Telegram
- Baseline dựng lại: 62 lệnh, thắng 46.8%, +70.5 điểm, sụt tối đa −18.4.
- **Bỏ vàng phiên Mỹ**: 43 lệnh, thắng 53.5%, +89.4 điểm, sụt tối đa −12.3. Riêng 19 lệnh vàng phiên Mỹ: −18.9 điểm.
- Muse khuyên không bỏ hẳn breakout, chỉ dồn lot cho lệnh vùng ⭐ và DCA. Mẫu mới có 2 tuần, cần theo dõi thêm.
- Anh chốt 15/12: **sau tuần này (từ khoảng 21/12) cho đánh lệnh Telegram vào demo**, dùng **một số lot riêng làm ký hiệu** để sau bóc tách. Lot ký hiệu chọn lúc triển khai, khác mọi lot đang chạy, rồi ghi vào `VPS_TRANG_THAI.md`. Chưa sửa gì trên demo. Áp dụng "bỏ vàng phiên Mỹ" cần Anh OK.

## 4. Kho huyền học (huyen-hoc)
- Repo `/workspace/huyen-hoc` (remote thebrainago/huyen-hoc, **riêng tư**): từ 15/12 22:52 Anh cho phép push (`git pull --rebase --autostash` rồi push). Vẫn không đưa PDF hay chữ gốc của sách lên.
- Gộp 15/12 chiều: 42 job mới chép, xếp theo môn (Manh Phái/Bát Tự 8, Kỳ Môn 10, Vedic 16, Tượng pháp 12; tính cả 4 job có từ trước là 46). Bảng job → thư mục: `tong-hop-lien-mon/MANIFEST.md`.
- Tổng kết lý thuyết: `bat-tu/LY_THUYET_MANH_PHAI.md`, `ky-mon/LY_THUYET_KY_MON.md`, `vedic/LY_THUYET_VEDIC.md`, `tuong-phap/LY_THUYET_TUONG_PHAP.md`; `chiem-tinh/LY_THUYET_CHIEM_TINH.md` ghi chiêm tinh Tây **chưa có nguồn Muse**.
- 6 phần Vedic chiều nay (J0037, J0038, J0042, J0043, J0047, J0048) đã chép vào `vedic/boc-tach/muse/` và đưa vào `LY_THUYET_VEDIC.md` nhưng **chưa commit** lúc 23:00.
- Đang viết đêm 15/12: các file đào sâu `DAO_SAU_*.md` (giải mâu thuẫn giữa các sách, ví dụ luận mẫu) và `QUY_TRINH_LUAN_LAI_LA_SO.md`. Tìm bằng `find /workspace/huyen-hoc -name 'DAO_SAU_*' -o -name 'QUY_TRINH_LUAN*'`.
- Lỗ hổng lớn: không môn nào có ca thật kiểm chứng độc lập; chiêm tinh Tây trống.
- **Yêu cầu của Anh (15/12):** khi đủ chỗ dựa thì luận **một lá số mới cho Anh** và so sánh với lá cũ. Mốc "đủ chỗ dựa": cả ba môn chính (Manh Phái, Kỳ Môn, Vedic) có ca thật kiểm chứng kèm tỷ lệ trúng so với nền, và đã gộp đủ 8 phần Vedic còn thiếu. Khi đạt: luận lại theo file lý thuyết mới, đặt cạnh báo cáo cũ trong thư mục Drive "Project Mệnh và Báo cáo", chỉ rõ chỗ giữ nguyên, chỗ đổi và vì sao; **báo Anh trước khi bắt tay**.

## 5. Việc đang chờ Anh quyết
1. Xóa các mục "chưa chắc" trên VPS (tổng khoảng 3 GB, chủ yếu TickDb ≈ 3,3 GB, `tmp_b2`, bản Edge/WebView2 cũ…) để ổ C: đủ trống cho flow_rec/MBO ghi lại. Danh sách: [`../VPS_KINH_NGHIEM_VAN_HANH.md`](../VPS_KINH_NGHIEM_VAN_HANH.md) mục 2.4.
2. OK cho các ứng viên cải tiến 3, 4, 6 (sửa lỗi tin đóng SL/BE; giải trần lot US500 bị u13 chiếm; thử x1 TP 5 điểm limit) và vụ **trần lot / u13**. Danh sách ứng viên: cùng file, mục "Ứng viên cải tiến".
3. Nạp tiền để mua thêm 5 tài khoản Muse (≈ 25.000đ).
4. Giữ hay bỏ các ghi chú Vedic lấy từ bản dịch còn bản quyền (ghi chú tự viết của Muse, không kèm nguyên văn).
5. "Zebra" là gì: chưa rõ ý Anh, cần hỏi lại.

## 6. Demo (15/12 21:05 UTC+7)
- 3 lệnh US500, tổng 10.02/11.40 lot (6 × 1.67, lot cũ của u13), thả nổi khoảng −2.393 USD. x1 và u13 chưa nhận lot mới. `he_run` vẫn chạy.
- Tài khoản real: Anh tự quản, không tự động quản lý lệnh.

## 7. File cũ cần lưu ý
- [`MUSE_VAN_HANH.md`](MUSE_VAN_HANH.md) (11:15) và bảng đội tài khoản trong đó còn ghi thiếu muse06–muse09 và mục "tài khoản thứ 6 chưa có đăng nhập"; nay là 9 tài khoản.
- [`../VPS_KINH_NGHIEM_VAN_HANH.md`](../VPS_KINH_NGHIEM_VAN_HANH.md) mục 7 ghi "mã job tiếp theo J0073" và "usage 100% thì không giao thêm": đã lỗi thời (xem mục 1 và 3 ở trên).
- Dòng "Cập nhật lần cuối" đầu [`../VPS_TRANG_THAI.md`](../VPS_TRANG_THAI.md) vẫn ghi 00:15, nhưng đầu file có mục mới 22:46 về J0073 và kế hoạch lệnh Telegram.
