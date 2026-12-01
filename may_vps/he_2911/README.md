# he_2911 — "Hệ giao dịch đã chốt 29/11/2026" (sách CÂN BẰNG) chạy tự động trên DEMO Exness (VPS)

**Chỉ tài khoản DEMO** Exness Standard 434592421 (Exness-MT5Trial7), terminal `C:\Program Files\MetaTrader 5`.
Không đụng terminal `MetaTrader 5 EXNESS` (tài khoản real, chỉ theo dõi) và terminal XM. EA và launcher tự từ chối nếu tài khoản không phải demo; bộ đọc giá Python từ chối nếu login khác cấu hình.

## Luồng
1. Fxaurum/Rithmic ghi tick GC/ES vào TickDb `%LOCALAPPDATA%\FxaurumRithmic\TickDb` (chỉ đọc).
2. `he_feat.py` đọc TickDb **tăng dần** (khối 150k bản ghi, chỉ phần mới), dùng nguyên văn `se_feat.process` → đặc trưng order-flow theo phút.
   TickDb trên VPS chỉ được Fxaurum ghi ra đĩa theo đợt (~25 phút/lần), nên phần sau tick cuối của TickDb được bù bằng file scid live của `gc_feed`/`es_feed` (`C:\GrokWork\feeds\GCG7.COMEX.scid`, `ESZ6.CME.scid`; chỉ đọc). Đo 40 phút chồng nhau ngày 01/12: ES khớp 100% (5.322 hợp đồng, 4.679 lệnh khớp); GC lệch ~1% (2.990 so với 2.961) vì scid gán phía theo quy tắc tick cho các lệnh mà TickDb để sd=0 (bị lọc bỏ). Khi TickDb ghi đợt mới, phần đó được thay bằng TickDb.
3. `he_cfd.py` đọc nến M1 CFD **XAUUSDm / US500m từ chính terminal demo Exness** (thay cho XM GOLD.i# / US500Cash). Giờ server Exness = GMT+0 (đo bằng tick).
4. `se_table.build_table` (nguyên văn research) dựng bảng đặc trưng trên lưới M1 CFD, cửa sổ 10 ngày.
5. `se_signals` / `se_sig_v3` (nguyên văn research) → tín hiệu 12 hệ (`he_systems.py`), lọc ADX/phiên/tin tức + `fut_ok`; cổng như engine Python: 1 rổ/hệ, giỏ nghỉ 30 phút sau khi đóng, bỏ tin trễ > 150 s, khởi động dữ liệu ≥ 1440 phút futures.
6. Ghi CSV `thoi_gian,ma,chieu,gia,nguon,lot` (giờ server) vào `Common\Files\he2911\<hệ>.csv`.
7. EA `BRAIN_XuLiLenh_r5L` (r5 + đọc lại CSV mỗi 5 s, nhớ dòng đã xử lí bằng GlobalVariable, chỉ 1 rổ mỗi lúc) vào lệnh trên chart M1 của từng hệ.

## Lot (quy đổi giữ nguyên % rủi ro so với vốn 100 USD)
- Vàng: 1 lot cent = 1 oz → lot = lot_cent × B/100 / 100 oz. Với B = 10.000 USD: hệ số ×1,00.
- US500: giả định bản chốt 1 lot cent = 0,01 USD/điểm → lot US500m (contract 1) = lot_cent × 0,01 × B/100. B = 10.000: ×1,00.
- Làm tròn theo volume_step 0,01; US500m min 0,14 (mọi hệ đều ≥ 0,70).
- Scalp: `InpCatLoPct = SL × lot × contract / B × 100`.
- `he_lots.py` đọc balance + thông số symbol từ MT5 demo, sinh `he_lots.json`, template `MQL5\Files\he2911\<hệ>.tpl`, `launch.txt`.

| Hệ | Symbol | Kiểu | Lot cent | Lot demo | Quản lý |
|---|---|---|---|---|---|
| g2 | XAUUSDm | giỏ | 0,02 | 0,02 | bước 4, 3 tầng, TP 2 |
| x1 | XAUUSDm | giỏ | 0,01 | 0,01 | 8 / 4 / 4 |
| xs2 | XAUUSDm | scalp | 0,06 | 0,06 | SL 8 TP 13 giữ 90' (CatLo 0,48%) |
| xs4 | XAUUSDm | scalp | 0,05 | 0,05 | 8 / 10 / 90 (0,40%) |
| xs6 | XAUUSDm | scalp | 0,05 | 0,05 | 10 / 13 / 90 (0,50%) |
| xs7 | XAUUSDm | scalp | 0,08 | 0,08 | 8 / 18 / 30 (0,64%) |
| xs10 | XAUUSDm | scalp | 0,08 | 0,08 | 10 / 18 / 30 (0,80%) |
| u13 | US500m | giỏ | 1,11 | 1,11 | 60 / 3 / 6 |
| u12 | US500m | giỏ | 0,86 | 0,86 | 60 / 4 / 8 |
| u2 | US500m | giỏ | 0,70 | 0,70 | 60 / 4 / 8 |
| up1 | US500m | giỏ | 0,94 | 0,94 | 60 / 4 / 8 |
| up2 | US500m | giỏ | 1,07 | 1,07 | 60 / 4 / 8 |

Giỏ: giãn bước ×1,4, lot đều, không SL, khoá W thứ Sáu từ **19:00 UTC** (= 21:00 giờ server XM mùa đông, giờ chuẩn của research) và trước ngày lễ `2026.12.25, 2027.01.01, 2027.01.18, 2027.02.15`. Mùa hè (XM GMT+3) phải đổi `KHOA_GIO_UTC` thành 18.

## Chạy / cài
- `python he_lots.py` → lot + template. `powershell -File restart_demo.ps1` → khởi động lại CHỈ terminal demo với config (Algo Trading bật, MaxBars 20000, chạy script `he2911\HE2911_Launcher` mở 12 chart M1 và gắn EA; idempotent).
- `install_tasks.ps1`: `HE2911-Run` (đăng nhập +2'), `HE2911-Watch` (5 phút/lần + đăng nhập), `HE2911-MT5Demo` (đăng nhập +1'). Chỉ chạy khi Administrator đã đăng nhập (MT5 cần phiên desktop).
- Kiểm tra khô: `python he_run.py --dry 24 [--warm 300]` → `dry\*.csv` + `dry\signals_dry.jsonl`, không đụng CSV live.
- Trạng thái: `state\status.json`, `state\signals.jsonl`, `he_run.log`, `state\watch.log`. Log EA: `Common\Files\he2911\log_<hệ>.csv`, Journal MQL5.

## Dừng / rollback
`Disable-ScheduledTask HE2911-Run,HE2911-Watch,HE2911-MT5Demo`; dừng pythonw `he_run.py`; trong terminal demo tắt Algo Trading hoặc đóng 12 chart. Không ảnh hưởng engine/Telegram khác.

## Còn chưa chắc
- US500: giả định 1 lot cent = 0,01 USD/điểm là của bản chốt (US500c không có thông số chính thức). Demo dùng US500m contract 1 → lot bằng số lot cent.
- Kiểm định MT5 của bản chốt chạy trên CFD XM; chưa chạy lại Tester trên Exness (spread XAUUSDm ~0,20 USD).
- TickDb VPS chỉ có từ 30/11 → z-score đầu tiên lấy mẫu ngắn; ADX/EMA55 H1 tính trên ≤ 10 ngày nến CFD.
