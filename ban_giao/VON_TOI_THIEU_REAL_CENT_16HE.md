# Vốn tối thiểu chạy sổ 16 hệ trên Exness cent real (06/12/2026 03:35 giờ Việt Nam)

VPS (chỉ đọc terminal real, không gắn EA, không đặt lệnh). Không có số tài khoản. Sổ 16 hệ = 12 r5L + V19 + IBS US500 + IBS vàng + DOW. JP225 **đã bỏ hẳn** (cent không có JP225); EA13 đã gỡ.

## 1. Thông số cent real đọc được (chỉ đọc)

| | XAUUSDc | US500c |
|---|---|---|
| Contract | 1 oz | 0,01 |
| Lot min / bước / max | **0,01** / 0,01 / 200 | **0,14** / 0,01 / 1.000 |
| Tick (giá trị 1 tick, tính bằng USC) | 0,001 giá = 0,1 USC | 0,01 điểm = 0,01 USC |
| 1 USD giá chạy 1 lot cent | 100 USC = 1 USD | 1 USC |
| Swap mua | −469,2 điểm = −0,469 USD/oz/đêm (T4 ×3) | −157,8 điểm = −0,0158 USD/lot cent/đêm (T6 ×3) |
| Swap bán | 0 | 0 |
| Spread (điểm tick) | 220 = 0,22 USD | 40 = 0,40 điểm |
| Ký quỹ 1 lot (đòn bẩy 2000 theo tính toán) | 189,7 USC (1,9 USD) | 3,65 USC |
| Ký quỹ lot min | 1,9 USC | 0,51 USC |

- Tài khoản tiền **USC**: 1 USC = 0,01 USD, 100 USC = 1 USD. Đòn bẩy tài khoản 2000, mức gọi ký quỹ 60%, dừng 0%.
- **Quy đổi:** 100 lot cent = 1 lot chuẩn demo, cho cả vàng (1 oz × 100 = 100 oz) lẫn US500 (0,01 × 100 = 1). Lot cent của hệ = `DEMO_LOT` (lot sim, vốn tham chiếu 10.000 USD) × K / 100, với **K = m × vốn USD**. Chỉ K quyết định lot; vốn chỉ quyết định m = K / vốn.
- Lot min vàng 0,01 oz ≈ 37,9 USD danh nghĩa; lot min US500c 0,14 ≈ 10,2 USD danh nghĩa. **Lot min US500c 0,14 không phải điểm nghẽn**: hệ nhỏ nhất bị chặn là vàng.
- Mã cent có trên real (MN-002, đọc chỉ đọc; 56 mã trong danh sách, 36 mã hậu tố c có thể giao dịch: 35 đầy đủ, BTCUSDTc chỉ đóng lệnh): FX 26 cặp, XAUUSDc, XAGUSDc, USOILc, UKOILc, US30c, US500c, USTECc, BTCUSDc, ETHUSDc. **Không có** JP225c, DE30c. Lot min: XAU 0,01; XAG 0,01; USOIL/UKOIL 0,01; US30 0,05; US500 0,14; USTEC 0,05; BTC 0,01; ETH 0,1. Swap mua âm ở XAU/XAG/US30/US500/USTEC/BTC/ETH.

## 2. Phương pháp (lot_dd, hệ số bảo thủ ×1,73)

- DD 12 hệ r5L lấy từ `lot_dd_grid.csv` (đã tính làm tròn xuống bước 0,01 và lot min). Với cùng bộ lot thì **DD (USD) không phụ thuộc vốn**, chỉ phụ thuộc K. DD% = DD_USD / vốn.
- Ba hệ thêm tính theo notional thực: IBS vàng DD 8,6% notional, IBS US500 21,0%, V19 11,3% (rủi ro 1%), DOW 7,9% (M1 2019–2026, spread lịch sử). Tương quan ≈ 0,0–0,1 → cộng căn bậc hai tổng bình phương. Cận trên cộng thẳng ghi riêng.
- IBS US500 lot cent = 1,0 × K/100 (lot cố định 1,0 ở 10.000 USD), IBS vàng notional = K, DOW notional = 0,5642 × K, V19 rủi ro 0,01 × K USD mỗi lệnh (SL ≈ 15 USD, **ước lượng**). Trần lớp chung (he_layer) = 0,20 × K/100 lot vàng, 6 × K/100 lot US500.
- Ghi chú m: m = 1,9 cho DD bảo thủ 61,9% (lot lý tưởng, IBS US500 theo lot cố định) và 67,5% (quy ước bảng 8.3, IBS US500 notional = vốn × m). m = 1,0 → 32,6% / 35,6%. m = 0,5 → 16,3% / 17,8%.

## 3. Lot tối thiểu và K tối thiểu từng hệ

K tối thiểu = K nhỏ nhất để lot lý tưởng ≥ lot min (không bị ép lên):

| Hệ | K min | | Hệ | K min |
|---|---|---|---|---|
| x1 | **50,0** | | u2 | 13,3 |
| IBS vàng | **37,9** | | IBS US500 | 14,0 |
| g2 | **33,3** | | DOW | 18,1 |
| xs4, xs6 | 12,5 | | V19 (ước) | 15 |
| xs2 | 11,1 | | up1 / up2 / u12 / u13 | 9,9 / 8,7 / 10,9 / 8,4 |
| xs7, xs10 | 8,3 | | | |

- **K min cho cả 16 hệ = 50** (x1 quyết định). Ở K = 50 mọi hệ ≥ lot min, nhưng làm tròn xuống làm g2 lệch −33%, IBS vàng −24%, xs2 −11%; các hệ còn lại ≈ đúng.
- m_min theo vốn: **m_min = 50 / vốn USD**. Vốn 26 USD → 1,9; 36 → 1,4; 50 → 1,0; 59 → 0,85; 100 → 0,5.
- Phương án ép lot min (không dùng K ≥ 50): g2/x1 bị đẩy lên 0,01. Từ lưới `lot_dd_grid.csv` (12 hệ): vốn 100, m = 0,5 chạy đúng → DD bảo thủ 12,3%; vốn 30, m = 0,5 (g2, x1 ép min) → **34,8%**; vốn 30, m = 1,0 → 46,8% (so với 24,6% khi đúng lot). **Ép lot min thêm khoảng +22 điểm % DD** (do g2, x1 lớn gấp 3–5 lần lot lý tưởng, mà lot vàng 0,01 = 38 USD danh nghĩa so với vốn vài chục USD). Không nên ép, nên bỏ hệ thay vì ép.

## 4. Lot cent từng hệ

| Hệ | K = 50 (min) | K = 100 (m = 1 ở 100 USD) | K = 190 (m = 1,9 ở 100 USD) |
|---|---|---|---|
| g2 | 0,01 | 0,03 | 0,05 |
| x1 | 0,01 | 0,02 | 0,03 |
| xs2 | 0,04 | 0,09 | 0,17 |
| xs4 | 0,04 | 0,08 | 0,15 |
| xs6 | 0,04 | 0,08 | 0,15 |
| xs7 | 0,06 | 0,12 | 0,22 |
| xs10 | 0,06 | 0,12 | 0,22 |
| u13 | 0,83 | 1,67 | 3,17 |
| u12 | 0,64 | 1,29 | 2,45 |
| u2 | 0,52 | 1,05 | 1,99 |
| up1 | 0,70 | 1,41 | 2,67 |
| up2 | 0,80 | 1,61 | 3,05 |
| IBS US500 | 0,50 | 1,00 | 1,90 |
| IBS vàng | 0,01 | 0,02 | 0,05 |
| DOW US500c | 0,38 | 0,77 | 1,46 |
| V19 (ước, SL ≈ 15 USD) | 0,03 | 0,06 | 0,12 |
| Trần lớp chung vàng / US500 | 0,10 / 3,0 | 0,20 / 6,0 | 0,38 / 11,4 |

## 5. DD (USD) và vốn tối thiểu theo DD

DD_USD bảo thủ (lot đã làm tròn), cộng căn bậc hai; "cận trên" = cộng thẳng cả 5 nhóm xấu cùng lúc. Vốn tối thiểu = DD_USD / mức DD.

| K (lot) | DD_USD | cận trên | vốn cho DD ≤ 70% | ≤ 50% | ≤ 30% |
|---|---|---|---|---|---|
| 50 (lot min) | 15,9 (lý tưởng 16,3–17,8) | 30,5 | **22,6** (23–25) | 31,7 | 52,8 |
| 100 | 31,7 (32,6–35,6) | 61,1 | 45,3 | 63,4 | 105,7 |
| 190 (m = 1,9 ở 100 USD) | 58,5 (61,9–67,5) | 117 | 83,6 (88–96) | 117 | 195 |

Đọc bảng: chạy K = 50 trên vốn **26 USD** là m = 1,9 → DD mô hình 60–68% (sát trần 70%). Vốn 22,6 USD là mức thấp nhất còn ≤ 70% theo mô hình, không có đệm.

## 6. Ký quỹ và swap

- Ký quỹ tối đa cùng lúc (trần lớp chung đầy + IBS + DOW + V19): K = 50 → 0,41 USD nếu đòn bẩy 2000 như tính toán. **Lệnh vàng tay đang mở trên real có ký quỹ thực cao hơn tính toán khoảng 4,6 lần** (≈ đòn bẩy hiệu dụng 1:440), nên lấy mức dự phòng 1,9 USD cho K = 50 (≈ 7–8% vốn 26 USD); K = 190 → 7,2 USD. Ký quỹ không phải ràng buộc, DD mới là ràng buộc.
- Swap mua (đã nằm trong backtest IBS/DOW; r5L giữ trong ngày, swap thực đo ≈ 0 ở cả demo và real): nếu cả 4 hệ IBS vàng, IBS US500, DOW, V19 cùng giữ lệnh mua, tốn khoảng 0,00072 × K USD mỗi đêm (K = 50: 0,036 USD ≈ 0,14% vốn 26 USD/đêm); thứ Tư vàng ×3, thứ Sáu US500 ×3. Một lệnh IBS US500 giữ tối đa 5 ngày qua cuối tuần tốn khoảng 0,055 USD (0,2% vốn). Thực tế thấp hơn nhiều vì các hệ không luôn cùng giữ lệnh.

## 7. Các phương án

| Phương án | K | Hệ | DD_USD | Vốn DD ≤ 70% | ≤ 50% | ≤ 30% | Vốn để m = 1,9 |
|---|---|---|---|---|---|---|---|
| (a) đủ 16 hệ, lot min | 50 | 16 | 15,9 | **22,6** | 31,7 | 52,8 | 26,3 |
| (b1) bỏ x1 (g2 ≈ min) | 38–40 | 15 | ≈ 13,9 | ≈ 19,9 | 27,9 | 46,5 | ≈ 20 |
| (b2) bỏ x1, g2, IBS vàng | 25 | 13 | ≈ 7,4 | ≈ 10,5 | 14,7 | 24,6 | ≈ 13 |
| (c1) chỉ vàng (7 r5L vàng + IBS vàng + V19) | 50 | 9 | 15,8 | 22,6 | 31,6 | 52,7 | 26,3 |
| (c2) chỉ US500 (5 r5L US500 + IBS US500 + DOW) | 20 | 7 | 5,1 | **7,3** | 10,2 | 17,0 | 10,5 |

- (b) không phải US500 mà là **vàng nhỏ** (x1, g2, IBS vàng) làm vốn tối thiểu cao; bỏ ba hệ này cho vốn ≈ nửa.
- (c1) không giảm vốn vì DD của riêng vàng cao hơn cả sổ (1.687 so với 1.401 ở m = 1, file 10).
- (c2) rẻ nhất, hạt lot US500 nhỏ nên làm tròn ít méo. Nhưng file 10 ghi chọn tập con là overfit trong mẫu 131 ngày; chỉ dùng như cách chạy thử vốn nhỏ.
- (b2) K = 25: xs2/xs4/xs6 chỉ 0,02, xs7/xs10 0,03, bước 0,01 thô.

## 8. Khuyến nghị

1. **Vốn tối thiểu kỹ thuật cho 16 hệ ở DD ≤ 70%: ≈ 23–26 USD** (K = 50, m ≈ 1,9–2,2). Đây là sát trần, không có đệm.
2. **Khuyến nghị: ≥ 50 USD** với K = 50 (m = 1,0): DD mô hình 32–36%, còn đệm cho trượt giá, mẫu 131 ngày và lệnh tay. Ở vốn 36 USD (m = 1,4) DD khoảng 45–50%.
3. Nếu chỉ có ~25 USD: chạy (a) với **không giữ lệnh vàng tay song song**, hoặc (b2)/(c2).
4. Chạy thật nên bắt đầu bằng K = 50 cố định và tăng K khi vốn tăng (K = m × vốn), không đặt lại m theo vốn nhỏ.

## 9. Rủi ro

- **Lệnh tay trên cùng tài khoản.** Real đang có vị thế vàng mua tay (0,05 lot, magic 0); lớp chung he_run chỉ đếm magic 2026112901..99, nên trần 0,10 lot vàng của sổ KHÔNG tính lệnh tay, và DD ở trên chưa tính nó. Mỗi 100 USD vàng giảm, 0,05 lot mất 5 USD. Hedge/nhồi tay còn dùng chung ký quỹ.
- **Trượt giá real:** đã đo ≈ 0 ở 48 lệnh vàng (không có mẫu lúc tin mạnh, US500c chưa có lệnh). Backtest nhạy với trượt giá (file 10: 1 USD vàng / 2 điểm US500 còn lãi nhưng kém hơn nhiều).
- **Spread cent so với demo:** cùng nguồn giá, vàng 0,20–0,22 USD, US500 0,40 điểm, giống nhau trong mẫu 6 ngày.
- **Làm tròn bước 0,01** làm lệch tỉ lệ giữa các hệ vàng nhỏ ở K thấp (g2 −33%, IBS vàng −24% ở K = 50).
- **DD bảo thủ** dựa trên hệ số 1,73 và mẫu 131 ngày (một chế độ thị trường); V19 và DOW có DD riêng dựa trên mẫu ngắn hơn; V19 lot là ước lượng.
- Không đo được trượt giá US500c real, DOW và IBS US500 chưa chạy thật.
