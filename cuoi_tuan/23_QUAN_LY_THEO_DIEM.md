# Quản lý lệnh theo ĐIỂM / USD / %TÀI KHOẢN / ATR + tổ hợp linh hoạt — 11/12/2026

Nghiên cứu, **không đổi demo/real/he_run/he_trail**. Câu hỏi của Anh (t640u–t642u): hai lệnh US500 mới nhất đã lãi 80–90 USD rồi quay đầu âm — quản lý theo điểm, theo USD, theo % tài khoản hay theo ATR thì tốt hơn, và có nên kết hợp chéo. Nối tiếp [`22_LUOI_3_TRUC_QUAN_LY_LENH.md`](22_LUOI_3_TRUC_QUAN_LY_LENH.md). Mã + bảng: `cuoi_tuan/quan_ly_theo_diem/`.

## 1. Tóm tắt (đọc phần này là đủ)
1. **Cùng một cơ chế, đổi đơn vị chỉ đổi vài %.** Cơ chế thắng ở mọi cách đo là: *kích hoạt khi lệnh đã lãi khoảng 0,7–1 ATR, rồi bám đỉnh rất sát (2–3 điểm trên US500; 0,5–1 điểm trên vàng), không bao giờ đóng lỗ.* Theo điểm, theo USD, theo % tài khoản đều hội tụ về đúng ô này (ví dụ u13 ở 3,34 lot: 0,75% TK = 83 USD = 25 điểm; 80 USD = 24 điểm). USD và %TK thực ra là **cùng một cơ chế**, chỉ khác lưới số.
2. **Theo điểm nhỉnh hơn ATR, nhưng chênh nhỏ và nằm trong sai số chọn mẫu.** Chọn trên 06–08, kiểm trên 09–11, trên 7 hệ được quản lý (bảng mục 3):
   - **Tick thật Exness (trễ cập nhật SL 5 s):** điểm 44.663 · USD 43.688 · %TK 43.170 · ATR (lưới) 42.377 · đề xuất ATR (doc 22) 41.796 · đang chạy 39.246 · gốc 32.923. Điểm hơn đề xuất ATR **ở cả hai nửa** (+1.905 và +962).
   - **M1 thô:** điểm hơn đề xuất ATR cả hai nửa (+1.629 / +437).
   - **M1 + lớp chung (trần lot + trailing rổ, giống demo):** các nhóm chỉ lệch 37.817–38.733; điểm 38.733 vs đề xuất ATR 38.124 nhưng nửa 09–11 điểm **thua 116** (18.309 vs 18.425). Nghĩa là qua lớp chung, ưu thế của điểm gần như biến mất.
   - Điểm hơn ATR-lưới (cùng cách chọn) ở cả hai nửa trong cả ba cách đo.
3. **Tổ hợp linh hoạt (t642u) không thắng đơn giản.** Kích hoạt “cái nào tới trước”, kéo ATR có sàn/trần điểm, bậc thang BE+1 rồi bám 0,2 ATR, giữ ≥50–70% đỉnh, đổi theo chế độ ATR cao/thấp: tổ hợp A (min ba mức + sàn/trần) ngang USD/%TK qua lớp chung (38.387) nhưng thấp hơn điểm/USD trên tick (42.533 vs 43.688–44.663); **bậc thang (B) kém rõ** (tick 38.574, layer 36.365, tệ hơn cả đề xuất ATR); **chế độ thị trường** cộng +2…+65 USD/hệ ở nửa 06–08 nhưng giảm ở nửa 09–11 với u13/up1/up2 (−10/−42/−127) → không đáng thêm tham số.
4. **Nhóm xs (xs2/4/6/7/10): không họ nào hơn gốc ở cả hai nửa** (điểm, USD, %TK, ATR, tổ hợp đều ≤ 0). Giữ không quản lý. V19 và DOW không chạy lại ở tài liệu này (kết luận cũ giữ nguyên).
5. **Cắt lỗ theo % TK cho rổ u13 kẹt (3/5/8%): làm xấu đi.** Cắt rổ khi lỗ 8% TK (~890 USD) giảm lãi u13 từ 3.119 xuống 1.869 và **tăng** DD từ 196 lên 481; 3% và 5% còn tệ hơn (41 và 421). **Chốt cả danh mục khi equity tụt X% từ đỉnh ngày: mọi mức từ 1% đến 20% đều mất lãi** (gốc 32.923 → 19.687 ở 8%; → 31.183 ở 20%), không giảm DD đáng kể.
6. **Hai lệnh hôm nay.** u13 18:43 đỉnh chỉ +18,46 điểm (0,75 ATR): ô bền vững nhất (kích hoạt 25–30 điểm) **cũng không kích hoạt**, giống ATR 1/0,2 đang chạy. Muốn giữ được lệnh kiểu này thì kích hoạt phải ≤ 15–18 điểm (thoát khoảng +44…+51 USD thay vì −62), giá phải trả khoảng −115…−230 USD/6 tháng so với ô tốt nhất (vẫn hơn gốc +1.400…+1.700, cả hai nửa). IBS đỉnh +49 điểm (+93 USD): **IBS không nên quản lý bằng điểm nhỏ** (mục 8).

### Khuyến nghị theo hệ (chọn trên 06–08, kiểm 09–11, tick trễ SL 5 s xác nhận; chỉ nhận ô thắng gốc ở cả hai nửa cả M1 lẫn tick)
| Hệ | Khuyến nghị | M1 hơn gốc (06–08 / 09–11) | Tick hơn gốc (06–08 / 09–11) |
|---|---|---|---|
| g2 | điểm: kích hoạt +5 điểm, kéo 1 điểm | +392 / +374 | +430 / +683 |
| x1 | điểm: kích hoạt +5 điểm, kéo 1 điểm | +688 / +821 | +836 / +1.057 |
| u13 | USD/lệnh: kích hoạt +80 USD, nhả tối đa 10 USD (≈ 24 điểm / 3 điểm ở 3,34 lot; tương đương điểm 25/3) | +870 / +989 | +897 / +1.103 |
| u12 | điểm: kích hoạt +25, kéo 2 | +595 / +461 | +534 / +488 |
| u2 | điểm: kích hoạt +30, kéo 2 | +1.106 / +1.002 | +1.224 / +948 |
| up1 | điểm: kích hoạt +30, kéo 2 | +1.100 / +955 | +1.239 / +1.140 |
| up2 | điểm: kích hoạt +30, kéo 2 | +799 / +790 | +816 / +898 |
| xs2/xs4/xs6/xs7/xs10 | **không quản lý** | — | — |
| V19, DOW | không đổi (chưa chạy lại ở đây) | — | — |
| IBS US500 | **không quản lý bằng điểm nhỏ**; tùy chọn “shadow”: %TK kích hoạt 1% (≈58 điểm) bám 0,1% | xem mục 8 | không có tick trước 06/2026 |

Cả bộ (7 hệ): **tick 45.215 (22.948 / 22.268)**, M1 43.864, M1+lớp chung 38.300 (DD 1.266), so với đề xuất ATR 41.796 / 41.966 / 38.124 (DD 1.286). Nếu Anh muốn **đổi ít nhất**, giữ đề xuất ATR (doc 22) cũng chỉ thua khoảng 1,6% qua lớp chung; phần thêm lợi đáng kể nhất là cho **u13 chuyển sang ngưỡng kích hoạt thấp hơn** (mục 9).

## 2. Phương pháp
- **Dữ liệu:** 12 hệ r5L, 2.847 lệnh, M1 (06–11/2026, lệnh ở lot sim = ½ lot demo; ngưỡng USD và %TK tính theo lot demo = 2 × lot sim, balance demo 11.125 USD). Tick thật Exness (bid/ask, ~160 triệu tick) chạy trên máy nhà, 19 luồng, mức ưu tiên thấp, 3 kịch bản trễ khớp lệnh thoát (0/1/3 s) và 3 kịch bản trễ cập nhật SL (1/5/15 s). IBS US500: 293 lệnh 2016–2026 trên H1, và M15 từ 05/2018 (249 lệnh).
- **Quy tắc chung mọi họ:** khi lãi đỉnh ≥ ngưỡng kích hoạt thì SL = max(khóa, %·đỉnh, đỉnh − khoảng kéo), luôn ≥ giá vào (không đóng lỗ). Kiểm SL trước khi cập nhật đỉnh trong cùng nến, gap thoát ở giá mở cửa, trượt 0,2 (thử 0,5 và 1,0), spread bán trên Ask, swap mua Exness.
- **Năm họ:** ĐIỂM (kích hoạt 5–50 điểm US500 / 2–15 vàng × kéo 1–10 / 0,5–8, hoặc khóa cố định +1/+3/+5), USD (kích hoạt 20–120 USD × khóa 50–70% đỉnh hoặc nhả lại 10–50 USD), %TK (0,25/0,5/0,75/1% × khóa 50–70% hoặc nhả lại 0,1–0,3%), ATR (lưới 3 trục doc 22, bước đẩy 0,03 ATR), hybrid min(ATR, điểm). Thêm **tổ hợp linh hoạt** ở mục 6. Đã kiểm lại mã mới tái tạo đúng số cũ (lớp chung: gốc 32.870, đang chạy 36.113; u13 0,05/0,7/0,2 = 4.757).
- **Chọn tham số (giao thức A, đúng yêu cầu t642u):** chọn ô lãi cao nhất trên 06–08; chỉ nhận nếu 09–11 cũng hơn gốc. **Giao thức B (bền vững):** chọn ô có min(lãi hơn gốc) lớn nhất qua bốn số: M1 06–08, M1 09–11, tick 06–08, tick 09–11. Số ô nhỏ (48–106 mỗi hệ mỗi họ, tổ hợp 72 + 48), nhưng vẫn **chọn trên cùng 6 tháng** nên số tuyệt đối lạc quan; số đáng tin nhất là cột “chọn 06–08 → đo 09–11”.
- **Hạn chế:** M1 không biết thứ tự cao/thấp trong nến (ô kích hoạt nhỏ sát cạnh lưới dễ lạc quan) — tick xử lý chỗ này; chỉ có 6 tháng; chưa mô phỏng đúng chu kỳ quét của he_trail; xs/V19/DOW kết luận từ phần cũ.

## 3. Bốn nhóm cạnh nhau
Số = lãi cộng 12 hệ ở lot sim (USD); trong ngoặc: lãi 06–08 / 09–11.

**Giao thức A — chọn trên 06–08, nhận nếu 09–11 cũng hơn gốc**

| Nhóm (giao thức A) | số hệ được quản lý | TICK Exness, trễ SL 5 s: lãi (06–08 / 09–11) | M1: lãi (06–08 / 09–11) | M1 + lớp chung: lãi (06–08 / 09–11) | DD M1 không lớp / có lớp |
|---|---|---|---|---|---|
| Gốc (không quản lý) | 0 | 32.923 (16.972/15.951) | 32.923 (16.971/15.952) | 32.870 (17.318/15.551) | 1.884 / 1.401 |
| ĐANG CHẠY ATR 1/0,2 (5 hệ) | 5 | 39.246 (19.609/19.637) | 39.047 (19.728/19.318) | 36.113 (18.829/17.284) | 1.696 / 1.286 |
| ĐỀ XUẤT ATR (doc 22) | 7 | 41.796 (20.727/21.069) | 41.966 (21.036/20.929) | 38.124 (19.699/18.425) | 1.245 / 1.286 |
| ATR – lưới 3 trục, chọn trên 06–08 | 7 | 42.377 (21.390/20.988) | 42.454 (21.600/20.854) | 37.817 (19.604/18.213) | 1.694 / 1.279 |
| THEO ĐIỂM – chọn trên 06–08 | 7 | 44.663 (22.632/22.031) | 44.031 (22.665/21.366) | 38.733 (20.424/18.309) | 2.037 / 1.266 |
| THEO USD/lệnh – chọn trên 06–08 | 7 | 43.688 (21.874/21.814) | 43.212 (21.871/21.341) | 38.268 (19.885/18.383) | 1.562 / 1.266 |
| THEO %TÀI KHOẢN – chọn trên 06–08 | 7 | 43.170 (21.647/21.523) | 42.832 (21.848/20.984) | 37.945 (19.972/17.974) | 1.403 / 1.266 |
| Hybrid min(ATR, điểm) – chọn trên 06–08 | 7 | 41.581 (21.045/20.536) | 41.992 (21.378/20.614) | 38.110 (19.816/18.294) | 1.239 / 1.279 |
| Tổ hợp linh hoạt – chọn trên 06–08 | 7 | 42.533 (21.583/20.950) | 42.726 (21.978/20.748) | 38.387 (20.132/18.255) | 1.256 / 1.279 |


**Giao thức B — ô bền vững nhất theo M1 + tick**

| Nhóm (giao thức B: bền vững M1 + tick) | TICK trễ SL 5 s | M1 | M1 + lớp chung |
|---|---|---|---|
| ATR | 42.865 (21.477/21.388) | 42.499 (21.567/20.932) | 37.916 (19.714/18.202) |
| ĐIỂM | 45.212 (23.044/22.168) | 44.187 (22.451/21.736) | 38.369 (19.958/18.411) |
| USD | 43.692 (21.820/21.871) | 43.236 (21.860/21.376) | 38.416 (19.976/18.440) |
| %TK | 43.405 (21.675/21.730) | 42.955 (21.881/21.073) | 38.303 (20.161/18.142) |
| Hybrid | 42.064 (21.136/20.928) | 42.128 (21.341/20.787) | 37.782 (19.533/18.249) |
| Tổ hợp | 42.937 (21.551/21.386) | 42.804 (21.738/21.067) | 38.338 (19.862/18.476) |
| Tất cả họ (bền vững) | 45.169 (22.996/22.173) | 44.161 (22.494/21.667) | 38.604 (20.147/18.457) |
| **Khuyến nghị** (điểm/USD/%, kéo ≥2 điểm US500, ≥1 điểm vàng) | 45.215 (22.948/22.268) | 43.864 (22.319/21.546) | 38.300 (19.911/18.389) |


Nhận xét: (a) mọi nhóm đều hơn gốc rất xa và hơn “đang chạy 1/0,2”; (b) xếp hạng điểm ≳ USD ≳ %TK > ATR ≈ tổ hợp > hybrid ổn định qua tick và M1 thô, nhưng qua lớp chung các nhóm chỉ lệch ~2%; (c) DD thả nổi M1 không lớp của nhóm điểm (2.037) cao hơn đề xuất ATR (1.245); em chưa tách riêng nguyên nhân. Qua lớp chung (giống demo) hai bên bằng nhau (1.266 vs 1.286), và DD lệnh đã đóng trên tick của bộ khuyến nghị là 807 (đề xuất ATR 841).

## 4. Từng hệ (giao thức B: ô bền vững nhất của từng nhóm; M1 và tick là “hơn gốc 06–08/09–11”, USD)
| Hệ | Theo điểm | Theo USD | Theo %TK | Theo ATR | Tổ hợp linh hoạt |
|---|---|---|---|---|---|
| g2 | PTS arm3 dist0.5 · M1 446/414 · tick 510/523 | USD arm20 khoa70% · M1 397/356 · tick 395/516 | PCT arm0.25% khoa70% · M1 298/306 · tick 350/499 | ATR 0/0.3/0.1 · M1 238/291 · tick 256/510 | CMB-A B0.3 P0 Q0.25 K0.1 cap2 · M1 319/324 · tick 337/548 |
| x1 | PTS arm5 dist0.5 · M1 711/834 · tick 880/1118 | USD arm20 khoa70% · M1 620/783 · tick 718/978 | PCT arm0.25% giveback0.1% · M1 648/715 · tick 604/902 | ATR 0/0.3/0.1 · M1 706/715 · tick 745/945 | CMB-A B0.5 P6 Q0 K0.1 cap2 R(0.8,1.3) · M1 729/841 · tick 781/1061 |
| u13 | PTS arm20 dist1 · M1 845/1065 · tick 846/1041 | USD arm80 giveback10 · M1 870/989 · tick 897/1103 | PCT arm0.75% giveback0.1% · M1 881/873 · tick 797/1108 | ATR 0.2/1.5/0.1 · M1 782/872 · tick 773/942 | CMB-A B1.0 P0 Q0.5 K0.2 cap6 R(1.3,1) · M1 762/886 · tick 711/872 |
| u12 | PTS arm30 dist1 · M1 647/510 · tick 622/540 | USD arm50 giveback10 · M1 535/475 · tick 460/468 | PCT arm0.5% giveback0.1% · M1 551/446 · tick 535/444 | ATR 0.2/1.0/0.2 · M1 486/458 · tick 428/475 | CMB-A B1.0 P0 Q0 K0.2 cap0 · M1 474/458 · tick 429/474 |
| u2 | PTS arm30 dist1 · M1 1078/1017 · tick 1177/955 | USD arm50 giveback10 · M1 865/1174 · tick 700/1022 | PCT arm0.5% giveback0.1% · M1 845/1163 · tick 688/1086 | ATR 0.2/1.5/0.1 · M1 976/1049 · tick 884/896 | CMB-A B1.0 P25 Q0 K0.1 cap0 · M1 968/994 · tick 825/939 |
| up1 | PTS arm30 dist1 · M1 1146/962 · tick 1222/1143 | USD arm80 giveback10 · M1 965/848 · tick 920/995 | PCT arm0.5% giveback0.1% · M1 1005/822 · tick 996/889 | ATR 0.2/1.0/0.1 · M1 897/697 · tick 788/880 | CMB-A B1.0 P25 Q0.75 K0.1 cap0 · M1 958/795 · tick 833/841 |
| up2 | PTS arm30 dist2 · M1 799/790 · tick 816/898 | USD arm80 giveback10 · M1 725/712 · tick 758/840 | PCT arm0.75% giveback0.1% · M1 761/718 · tick 733/850 | ATR 0.2/1.0/0.1 · M1 649/761 · tick 632/789 | CMB-A B1.0 P0 Q0.5 K0.1 cap0 · M1 686/687 · tick 663/701 |


Ghi chú: các ô “kéo 0,5–1 điểm” trên vàng/US500 chịu được trễ cập nhật SL tới 5 s trên tick (bộ khuyến nghị: tick 45.215 ở 5 s, 44.489 ở 15 s; xem mục 5) nhưng thực tế cần SL máy chủ cập nhật nhanh; bản khuyến nghị chỉ dùng kéo ≥2 điểm US500 và ≥1 điểm vàng. **u13**: điểm arm20 dist1, USD arm80/nhả10, %TK 0,75%/nhả 0,1% đều cho +850…+1.100 mỗi nửa.

## 5. Độ nhạy (tick, bộ khuyến nghị)
| Kịch bản | Lãi | 06–08 | 09–11 |
|---|---|---|---|
| trễ khớp thoát 0 s | 45.270 | 23.217 | 22.053 |
| trễ khớp thoát 1 s | 45.317 | 23.208 | 22.108 |
| trễ khớp thoát 3 s | 45.344 | 23.231 | 22.113 |
| trễ cập nhật SL 1 s | 45.189 | 23.144 | 22.044 |
| trễ cập nhật SL 5 s | 45.215 | 22.948 | 22.268 |
| trễ cập nhật SL 15 s | 44.489 | 22.627 | 21.862 |
| (so sánh) đề xuất ATR, trễ SL 5 s / 15 s | 41.796 / 41.498 | 20.727 / 20.713 | 21.069 / 20.785 |

M1, trượt thoát 0,2 / 0,5 / 1,0 điểm: bộ khuyến nghị 43.864 / 43.703 / 43.433; đề xuất ATR 41.966 / 41.817 / 41.568. Trễ làm giảm ít vì nhả lại chỉ 2–3 điểm trong khi lãi trung bình mỗi lệnh thắng lớn hơn nhiều.

## 6. Tổ hợp linh hoạt (t642u)
Lưới giới hạn 72 ô (A) + 48 ô (B) mỗi hệ, chế độ thị trường chỉ thêm 4 biến thể lên ô tốt nhất theo 06–08 của mỗi hệ (tránh khớp quá mức):
- **A:** kích hoạt = min(B·ATR, P điểm, Q%TK), khoảng kéo = kẹp(K·ATR, sàn 2 điểm US500/0,5 vàng, trần 6/2 hoặc không), B∈{0,7;1,0}, P∈{—,15,25}, Q∈{—,0,5;0,75}, K∈{0,1;0,2}.
- **B bậc thang:** đạt T1·ATR (0,3/0,5) → SL dời về hòa vốn + 1 hoặc 3 điểm; đạt T2·ATR (0,7/1,0) → bám K2·ATR (0,1/0,2/0,3) và giữ ≥ 0/60% lãi đỉnh.
- **Chế độ thị trường:** ATR lúc vào so với trung bình 20 phiên; nhân ATR với hệ số, cặp (khi ATR cao, khi ATR thấp) ∈ {(1,3; 0,8), (1,3; 1), (1; 0,8), (0,8; 1,3)}; “cao” = ATR vào > 1,1× trung bình 20 phiên (~27.600 nến M1), “thấp” < 0,9×.
Kết quả: A hơn gốc ở cả hai nửa ở **72/72 ô** của x1, u13, u12, u2, up1, up2 (g2: 68/72) — ô nào cũng tốt nên khó phân biệt ô; ô chọn trên 06–08 cho ngang điểm/USD (u13: tick +711/+872 mỗi nửa vs điểm +846/+1.041). B (bậc thang) kém hơn A ở mọi hệ (lệnh thắng bị chốt non). Chế độ thị trường: +2…+65 mỗi hệ ở nửa 06–08, nhưng nửa 09–11 giảm ở u13, up1, up2 → **không nhận**. Kết luận: **không cần tổ hợp**; “min ba mức” chỉ có ích ở chỗ nó tự đẩy ngưỡng kích hoạt xuống ~16 điểm cho u13 (Q = 0,5% TK), điều Anh cũng làm được bằng một ngưỡng điểm/USD.

## 7. Rổ và danh mục (t641u)
**Quản lý theo rổ từng hệ** (kích hoạt khi tổng P&L rổ đạt 0,25–1% TK, khóa 50–70% đỉnh rổ, tùy chọn cắt lỗ rổ 3/5/8% TK; đóng cả rổ theo giá đóng M1 và bỏ các tầng chưa vào):

| Hệ | Gốc (lãi / DD đóng) | Ô tốt nhất theo 06–08 | Lãi / DD | Hơn gốc 06–08 / 09–11 | ô hơn gốc cả 2 nửa |
|---|---|---|---|---|---|
| u13 | 3.119 / DD 196 | RO arm1.0% khoa70% cat0% | 3.407 / DD 196 | 193 / 95 | 9/51 |
| u12 | 2.172 / DD 104 | RO arm1.0% khoa70% cat8% | 1.490 / DD 560 | 140 / -822 | 9/51 |
| u2 | 1.724 / DD 437 | RO arm1.0% khoa70% cat8% | 1.149 / DD 588 | 547 / -1.122 | 12/51 |
| up1 | 2.993 / DD 102 | RO arm1.0% khoa70% cat0% | 3.196 / DD 137 | 134 / 68 | 4/51 |
| up2 | 2.351 / DD 130 | RO arm0% khoa0% cat8% | 1.268 / DD 577 | 0 / -1.084 | 0/51 |
| x1 | 3.159 / DD 334 | RO arm0% khoa0% cat8% | 2.024 / DD 933 | 0 / -1.134 | 0/51 |
| g2 | 2.396 / DD 12 | RO arm0.5% khoa50% cat0% | 2.406 / DD 12 | 0 / 10 | 0/51 |


**Cắt lỗ rổ u13 theo % TK** (không kích hoạt trailing rổ):

| u13 | Lãi 6 tháng | 06–08 | 09–11 | DD (lệnh đã đóng) | số rổ bị cắt |
|---|---|---|---|---|---|
| Gốc (không cắt) | 3.119 | 1.619 | 1.500 | 196 | 0 |
| Cắt rổ u13 lỗ 3% TK (~334 USD) | 41 | 200 | -159 | 723 | 33 |
| Cắt rổ u13 lỗ 5% TK (~556 USD) | 421 | 132 | 289 | 725 | 19 |
| Cắt rổ u13 lỗ 8% TK (~890 USD) | 1.869 | 846 | 1.023 | 481 | 5 |


**Chốt toàn danh mục khi equity (đã chốt + thả nổi, lot demo) tụt X% từ đỉnh trong ngày:**

| Bộ lệnh | Chốt hết khi equity tụt từ đỉnh ngày | Sau đó | Lãi (sim lot) | 06–08 | 09–11 | DD thả nổi | lần kích hoạt |
|---|---|---|---|---|---|---|---|
| BASE | không | — | 32.923 | 16.971 | 15.952 | 1.884 | 0 |
| BASE | 2% | nghỉ hết ngày | 3.051 | 1.155 | 1.896 | 1.156 | 107 |
| BASE | 2% | vào lại | 7.438 | 2.562 | 4.876 | 1.933 | 307 |
| BASE | 5% | nghỉ hết ngày | 11.245 | 6.027 | 5.219 | 1.730 | 58 |
| BASE | 5% | vào lại | 14.899 | 9.098 | 5.801 | 2.097 | 87 |
| BASE | 8% | nghỉ hết ngày | 16.767 | 9.126 | 7.641 | 1.494 | 34 |
| BASE | 8% | vào lại | 19.687 | 9.510 | 10.177 | 1.914 | 38 |
| BASE | 12% | nghỉ hết ngày | 23.607 | 13.935 | 9.671 | 2.025 | 12 |
| BASE | 12% | vào lại | 25.161 | 14.761 | 10.399 | 2.252 | 14 |
| BASE | 20% | nghỉ hết ngày | 30.991 | 16.971 | 14.020 | 1.884 | 1 |
| BASE | 20% | vào lại | 31.183 | 16.971 | 14.212 | 1.884 | 1 |
| DE XUAT ATR | không | — | 41.966 | 21.036 | 20.929 | 1.245 | 0 |
| DE XUAT ATR | 2% | nghỉ hết ngày | 3.915 | 1.265 | 2.650 | 965 | 107 |
| DE XUAT ATR | 2% | vào lại | 11.012 | 4.512 | 6.500 | 1.464 | 282 |
| DE XUAT ATR | 5% | nghỉ hết ngày | 20.258 | 10.215 | 10.044 | 939 | 48 |
| DE XUAT ATR | 5% | vào lại | 25.770 | 13.624 | 12.147 | 1.224 | 64 |
| DE XUAT ATR | 8% | nghỉ hết ngày | 26.512 | 14.398 | 12.114 | 997 | 24 |
| DE XUAT ATR | 8% | vào lại | 29.340 | 15.115 | 14.225 | 1.879 | 26 |
| DE XUAT ATR | 12% | nghỉ hết ngày | 33.809 | 18.636 | 15.173 | 1.278 | 7 |
| DE XUAT ATR | 12% | vào lại | 36.652 | 19.388 | 17.264 | 1.394 | 7 |
| DE XUAT ATR | 20% | nghỉ hết ngày | 41.966 | 21.036 | 20.929 | 1.245 | 0 |
| DE XUAT ATR | 20% | vào lại | 41.966 | 21.036 | 20.929 | 1.245 | 0 |
| DIEM ben vung | không | — | 44.141 | 22.512 | 21.629 | 2.037 | 0 |
| DIEM ben vung | 2% | nghỉ hết ngày | 4.936 | 1.705 | 3.231 | 928 | 106 |
| DIEM ben vung | 2% | vào lại | 12.672 | 5.494 | 7.177 | 1.537 | 283 |
| DIEM ben vung | 5% | nghỉ hết ngày | 18.570 | 9.435 | 9.135 | 1.295 | 53 |
| DIEM ben vung | 5% | vào lại | 25.932 | 14.524 | 11.408 | 1.322 | 67 |
| DIEM ben vung | 8% | nghỉ hết ngày | 26.263 | 13.974 | 12.289 | 1.231 | 27 |
| DIEM ben vung | 8% | vào lại | 29.902 | 15.857 | 14.045 | 1.193 | 29 |
| DIEM ben vung | 12% | nghỉ hết ngày | 35.359 | 20.838 | 14.521 | 1.559 | 8 |
| DIEM ben vung | 12% | vào lại | 36.562 | 21.696 | 14.866 | 1.808 | 9 |
| DIEM ben vung | 20% | nghỉ hết ngày | 44.141 | 22.512 | 21.629 | 2.037 | 0 |
| DIEM ben vung | 20% | vào lại | 44.141 | 22.512 | 21.629 | 2.037 | 0 |


Kết luận: khóa lãi theo rổ chỉ thêm u13 +288, u12 +370, up1 +203, u2 +1.065 (ô hơn gốc cả hai nửa) so với +1.700…+2.100 của khóa theo từng lệnh; với x1, g2, up2 và xs không có ô nào hơn gốc ở cả hai nửa. (Bảng trên lấy ô tốt nhất theo 06–08 nên có hệ chọn trúng ô cắt lỗ 8% rồi thua ở 09–11.) Cắt lỗ rổ và chốt danh mục theo % TK **đổi lỗ thả nổi thành lỗ thật rồi bỏ lỡ nhịp hồi** (các hệ này hồi), nên lãi giảm mạnh và DD đóng còn tăng. Mức X ≥ 16% hầu như không bao giờ kích hoạt nên không có tác dụng.

## 8. IBS US500 (2016–2026)
Độ phân giải là hạn chế lớn nhất: H1 không biết thứ tự trong nến; M15 chỉ có từ 05/2018; không có tick trước 06/2026. Lot demo 1,9. Gốc H1: 2.578 (1.489 / 1.089 tách 2024), DD 1.872.

| IBS US500 1,9 lot (USD) | H1 2016–26, tách 2024 | H1, tách giữa (11/2021) | M15 05/2018–26, tách 2024 | M15, tách giữa (08/2022) |
|---|---|---|---|---|
| BASE | 2.578 (1.489/1.089) DD 1.872 | 2.578 (829/1.749) | 3.327 (2.237/1.089) | 3.327 (741/2.586) |
| PCT arm1.0% giveback0.1% | 3.717 (2.224/1.493) DD 1.894 | 3.717 (1.281/2.436) | 4.465 (2.809/1.656) | 4.465 (1.543/2.921) |
| PCT arm1.0% khoa70% | 3.909 (2.856/1.053) DD 1.872 | 3.909 (1.445/2.464) | 4.890 (3.658/1.232) | 4.890 (1.833/3.057) |
| PCT arm0.75% khoa70% | 2.444 (2.064/379) DD 1.847 | 2.444 (598/1.845) | 3.387 (2.836/551) | 3.387 (1.370/2.016) |
| PCT arm0.5% khoa70% | 1.580 (722/858) DD 1.906 | 1.580 (-746/2.326) | 2.446 (1.357/1.090) | 2.446 (7/2.439) |
| PTS arm60 dist15 | 3.896 (2.470/1.426) DD 1.872 | 3.896 (1.346/2.550) | 4.626 (3.045/1.581) | 4.626 (1.644/2.983) |
| PTS arm40 dist10 | 2.482 (1.354/1.128) DD 1.841 | 2.482 (203/2.278) | 3.381 (1.998/1.383) | 3.381 (1.087/2.294) |
| PTS arm25 dist5 | 2.576 (680/1.896) DD 1.922 | 2.576 (-365/2.941) | 3.184 (1.363/1.821) | 3.184 (395/2.789) |
| USD arm120 khoa60% | 3.301 (2.251/1.050) DD 1.872 | 3.301 (1.405/1.896) | 4.314 (3.018/1.295) | 4.314 (1.492/2.822) |
| ATR 0.05/1.0/0 | 2.993 (1.741/1.252) DD 783 | 2.993 (807/2.186) | 3.053 (1.948/1.105) | 3.053 (733/2.320) |


- **Điểm nhỏ phá edge của IBS:** mọi ô điểm kích hoạt ≤ 30 điểm thua gốc (0/72 ô hơn gốc cả hai nửa ở cả 4 tổ hợp dữ liệu/cách tách; ô tốt nhất vẫn âm ở nửa yếu); chỉ ô kích hoạt ≥ 50–60 điểm mới có ô thắng (3–11 trên 100, ví dụ kích hoạt 60 kéo 15); IBS thắng nhờ giữ nhiều ngày rồi thoát ở đóng cửa ngày tăng.
- **Chỉ ngưỡng lớn mới giúp:** %TK kích hoạt 1% (111 USD ≈ 58 điểm ở 1,9 lot) rồi nhả lại 0,1% (~6 điểm) hơn gốc ở **cả bốn** tổ hợp (H1/M15 × tách 2024/tách giữa); DD không xấu hơn (M15: 1.153 vs 1.551). Chỉ 89–90 lệnh trong 249–293 được kích hoạt. Khóa 70% đỉnh ở 1% hơn gốc ở 3/4 tổ hợp (H1 tách 2024: 09–11 thua 36).
- **Hôm nay:** đỉnh +49 điểm (93 USD) chưa tới 58 điểm nên **không được bảo vệ**; hạ ngưỡng xuống ≤ 45 điểm (0,5% TK) làm lãi IBS giảm 1.000 USD trong lịch sử (1.580 vs 2.578). Không có cách bảo vệ lệnh hôm nay mà không hy sinh edge.
- Đề xuất: giữ IBS không quản lý; nếu muốn, chạy “shadow” %TK 1%/nhả 0,1% trước (M15 +1.100 vs gốc, nhưng lấy từ dữ liệu đã dùng để chọn).

## 9. Replay hai lệnh hôm nay (11/12/2026)
Chỉ biết đỉnh và giá hiện tại (không có M1 sau 07:43 trên box) → giả định giá đi lên đỉnh rồi rớt (nếu thực tế có nhịp rớt trước đỉnh, SL có thể chạm sớm hơn). u13: 3,34 lot @7068,06, ATR 24,70, đỉnh +18,46 điểm lúc 18:55, hiện −62 USD (≈ −18,6 điểm). IBS: 1,9 lot @7037,5, ATR 41,67, đỉnh +49 điểm, hiện +23 USD.

| Cấu hình | u13 18:43 (đỉnh +18,46đ) kết thúc | IBS 07:00 (đỉnh +49đ) kết thúc | u13 lãi 6 tháng (gốc 3.119) | u13: mức hơn gốc ở nửa yếu hơn |
|---|---|---|---|---|
| ATR 0/1.0/0.2 | -62 (chưa kích hoạt) | +77 | 4.679 | 645 |
| ATR 0.05/0.7/0.2 | +44 | +77 | 4.757 | 742 |
| ATR 0.05/0.5/0.2 | +44 | +77 | 4.419 | 608 |
| PTS arm25 dist3 | -62 (chưa kích hoạt) | +87 | 4.878 | 873 |
| PTS arm20 dist3 | -62 (chưa kích hoạt) | +87 | 4.997 | 833 |
| PTS arm15 dist3 | +51 | +87 | 4.763 | 745 |
| PTS arm15 dist5 | +44 | +83 | 4.766 | 785 |
| PTS arm10 dist3 | +51 | +87 | 4.574 | 664 |
| PTS arm10 dist5 | +44 | +83 | 4.546 | 670 |
| PTS arm8 dist3 | +51 | +87 | 4.510 | 669 |
| PTS arm12 dist5 | +44 | +83 | 4.652 | 754 |
| PTS arm30 dist2 | -62 (chưa kích hoạt) | +89 | 4.769 | 816 |
| PTS arm40 dist10 | -62 (chưa kích hoạt) | +74 | 3.580 | 89 |
| USD arm30 khoa60% | +36 | +56 | 4.414 | 620 |
| USD arm50 khoa60% | +36 | +56 | 4.427 | 553 |
| USD arm50 khoa70% | +42 | +65 | 4.720 | 785 |
| USD arm80 giveback10 | -62 (chưa kích hoạt) | +83 | 4.978 | 870 |
| USD arm50 giveback20 | +41 | +73 | 4.671 | 704 |
| PCT arm0.25% khoa60% | +36 | +56 | 4.451 | 655 |
| PCT arm0.5% khoa60% | +36 | +56 | 4.474 | 566 |
| PCT arm0.5% khoa70% | +42 | +65 | 4.792 | 830 |
| PCT arm0.75% giveback0.1% | -62 (chưa kích hoạt) | +82 | 4.873 | 873 |
| PCT arm1.0% khoa60% | -62 (chưa kích hoạt) | +23 (chưa kích hoạt) | 3.687 | 199 |
| CMB-A B1.0 P0 Q0.5 K0.2 cap6 | +44 | +81 | 4.766 | 754 |
| CMB-A B1.0 P25 Q0.75 K0.2 cap0 | -62 (chưa kích hoạt) | +77 | 4.773 | 725 |
| CMB-A B0.7 P15 Q0.5 K0.2 cap6 | +44 | +81 | 4.661 | 724 |
| CMB-B T10.5 L3 T20.7 K0.3 f0.6 | +36 | +69 | 4.367 | 616 |
| CMB-B T10.5 L1 T21.0 K0.2 f0 | +3 | +77 | 4.226 | 495 |

Đọc bảng: cột cuối là mức hơn gốc nhỏ nhất của hai nửa trong 6 tháng (u13). **Trong các ô hơn gốc cả hai nửa, ô giữ được lệnh u13 hôm nay mà ít tốn nhất là điểm kích hoạt 15, kéo 3 (+51 USD hôm nay; 6 tháng 4.763 vs 4.878 của ô kích hoạt 25)** hoặc %TK 0,5% khóa 70% (+42,5; 4.792). ATR 0,05/0,7/0,2 (đề xuất) cũng giữ được (+44,5).

## 10. Đề xuất áp dụng (chờ Anh duyệt — chưa áp gì)
1. Nếu chọn **điểm** cho US500: u13 kích hoạt 20–25 điểm / kéo 3 (hoặc giảm xuống 15/3 để giữ được kiểu lệnh hôm nay), u12 25/2, u2 30/2, up1 30/2, up2 30/2, không bao giờ đóng lỗ; g2, x1 (vàng) kích hoạt 5 / kéo 1. Cần he_trail đọc tham số theo điểm thay vì ATR.
2. Nếu muốn **giữ nguyên cơ chế ATR** (ít việc nhất): dùng đề xuất doc 22; thua bộ điểm khoảng 1,6% qua lớp chung.
3. Không bật: cắt lỗ rổ %TK, chốt danh mục theo equity ngày, bậc thang, chế độ thị trường, quản lý xs.

## 11. File
`cuoi_tuan/quan_ly_theo_diem/`: `pts_params.py` (ô → tham số, chạy được không cần numba), `pts_core.py` (mô phỏng M1: từng lệnh, rổ, danh mục), `pts_cells.py` (lưới), `pts_run1.py` (lưới từng lệnh), `pts_run5.py` (tổ hợp), `pts_run3.py` (rổ + danh mục), `pts_run4.py` (IBS), `pts_final2.py` (so sánh nhóm), `pts_replay.py`, `tick_pts.py` (máy nhà, tick; tham số: trễ thoát, trễ cập nhật SL, JSON ô thêm), `pts_tick_an.py`, `pts_doc.py` + các CSV kết quả (`pts_*.csv`). Dữ liệu thô và ma trận tick không đưa lên repo.

## Bổ sung 11/12/2026 22:53 — kích hoạt theo đỉnh (arm_source=peak)
Trên demo, `he_trail.py` nay kích hoạt khi đỉnh lãi từ lúc mở (nến M1 + tick) ≥ ngưỡng arm, giống backtest dựa tick/M1-high, thay vì chỉ lãi tại thời điểm poll 5 giây. Giá đã dưới SL mục tiêu thì đóng market chỉ khi còn lãi ≥ `sl_buf_pts`; cờ `dry_run` để chạy thử chỉ ghi log. Chi tiết: `ban_giao/VPS_TRANG_THAI.md`.
