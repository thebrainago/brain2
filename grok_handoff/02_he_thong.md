# 02 – Hệ thống trên máy nhà (trạng thái 29/11/2026 12:30, UTC+7)

Máy nhà: Windows, user `DUNG`, 20 nhân, 32GB RAM. Ổ: C (hệ thống + app), D (game, pagefile), E (dữ liệu/nghiên cứu, ưu tiên lưu).

## 1. Nguồn dữ liệu
| Thành phần | Vai trò | Ghi chú |
|---|---|---|
| **Fxaurum Platform + gateway** `FxaurumRithmicApi_v1.13.5.exe` (Desktop) | Dữ liệu CME qua Rithmic: tick, MBO, DOM, options/GEX, tracker iceberg/sweep | JSON-RPC/WS tại `ws://127.0.0.1:9001/`. Dữ liệu app ở `C:\Users\DUNG\AppData\Local\FxaurumRithmic\` |
| TickDb / BarDb | Lịch sử tick/bar do gateway giữ | `...\FxaurumRithmic\TickDb`, `BarDb` – **không xoá, không syncTicks/syncHistory** |
| FlowDb | Kho ghi DOM/MBO per-tick của Platform + heat/sweeps/stops | `...\FxaurumRithmic\FlowDb` (trên **C**; không có cài đặt đổi chỗ) |
| OptionsDb | Kho options | Junction → `E:\GrokWork\FxaurumRithmic\OptionsDb` (~9,8GB, phình do bảng options NQ) |
| **MT5 XM** `C:\Program Files\XM Global MT5\terminal64.exe` | Giá CFD (GOLD, US500Cash…) cho tin; Strategy Tester | PID đổi mỗi lần khởi động (29/11: 12628). Slot tester của Grok: `E:\mt5_tester\p4` (GOLD), `p6` (US500) |
| Sierra Chart `C:\SierraChart` | **Sắp bỏ.** Còn cấp CL | Tick đã sao lưu: `E:\GrokWork\sierra_archive_20261129` (40 file .scid/.depth, 12,24GB, nén NTFS ~3,6GB) |
| Kênh Telegram công khai (t.me/s) | Nguồn bổ sung: akorderflow, gc_signals, firmtape, livegexlevels… | Đọc bởi `XAU-ExtPoller`, dịch bằng `ext_rules.py` |

**Kết luận công cụ (t203u):** Fxaurum Platform đủ dùng; **không cần ATAS, Sierra, Bookmap, Deepchart**. Riêng CL phải làm `cl_feed` trước khi hủy Sierra.

### Nguồn GEX dự phòng (miễn phí, thêm 29/11 chiều)
| Nguồn | Nội dung | Cách dùng |
|---|---|---|
| **DS GEX** – https://dsgex.ai/main (web "DS Terminal") | Gói free 30 phút/ngày (reset nửa đêm ET). GC + SPX: Net GEX, Gamma Flip 1DTE, Gamma Gravity (điểm hút), biên dự kiến trong ngày, nhãn R/S. Chưa thấy chức năng xuất dữ liệu | Truy cập bằng trình duyệt trên box của Grok (không qua máy nhà). Login lưu trong vault Grok. Dùng trong báo cáo "1" làm nguồn dự phòng, đối chiếu với FlashAlpha |
| ApexVol – https://apexvol.com/gex/spx | GEX SPX, cập nhật ~30 phút | Chỉ đối chiếu, **không tính điểm** |
| Barchart | GEX trễ | Chỉ đối chiếu, **không tính điểm** |

## 2. Hợp đồng đang dùng và roll
- GC: **GCG7** (đã roll 27/11 18:15). Trạng thái: `C:\GrokWork\roll\gc_active.json`, `gc_roll_status.json`; task `XAU-GcRoll`, `XAU-GcFeed`.
- ES/NQ: Z6 → **tự roll sang H7 lúc 00:00 ngày 11/12/2026**. Resolver: `C:\GrokWork\roll\idx_active.py`, `es_active.py`, `nq_active.py`. Feed: `roll\es_feed.py` (`XAU-EsFeed`), `roll\nq_feed.py` (`XAU-NqFeed`).
- Volume từ gateway ≈ 63% Sierra (ES), ≈ 84% (NQ) → ngưỡng engine ES/NQ cần chỉnh lại.

## 3. Task lập lịch XAU-* (Task Scheduler)
Chạy bằng `pythonw.exe` (Python 3.12) hoặc PowerShell ẩn. Trạng thái 29/11 12:18.

| Task | Script | Vai trò | Trạng thái |
|---|---|---|---|
| XAU-Engine | `engine\xau_engine.py` (start_engine.ps1) | Engine vàng (điểm C/E, tin VÀO LỆNH) | chạy |
| XAU-Engine-ES / -NQ | `engine_ES\idx_engine.py`, `engine_NQ\idx_engine.py` | Engine chỉ số | chạy |
| XAU-Watchdog | `watch\watchdog.py` | Vòng canh cú chạy lớn | chạy |
| XAU-ZoneWatch | `zonewatch\zonewatch.py` | Cảnh báo chạm vùng / phá mức (vàng) | chạy |
| XAU-IdxAlerts-Watch | `idx_alerts\idx_watchdog.py` | Tin US500 (+ dòng phá IB) | chạy (khởi động lại 29/11 10:53) |
| XAU-IdxMt5-Quotes | `idx_alerts\idx_mt5_quotes.py` | Giá CFD từ MT5 | chạy |
| XAU-IdxOpt-Levels | `idx_alerts\idx_opt.py` | Mức options chỉ số | chạy |
| XAU-ExtPoller | `watch\ext_poller.py` + `ext_rules.py` | Đọc kênh Telegram công khai | chạy |
| XAU-ExtGrade | `extgrade\extgrade.py` | Chấm nguồn ngoài (log) | chạy |
| XAU-LevelLogger | `level_logger\level_logger.py` | Ghi mức GEX/options để kiểm định | chạy |
| XAU-MacroFeeds | `macro\macro_feeds.py` | Macro (log-only) | chạy |
| XAU-FxaLevels / FxaFlowWatch | `fxa\fxa_levels.py`, `fxa\fxa_flow_watch.py` | Mức & tracker từ Fxaurum | chạy |
| XAU-FxaSupervisor | `fxa\fxa_supervisor.py` | Tự khởi động lại FxaLevels/FlowWatch | chạy |
| XAU-FxaAutoOpen | `fxa\fxa_autoopen.ps1` | Tự mở Fxaurum | chạy |
| XAU-FxaCleanup | `fxa\fxa_cleanup.py` | Ngân sách dữ liệu nghiên cứu trên E (xoá khi E < 15GB) | ~2,5h/lần |
| XAU-FxaHistSync | `fxa\fxa_hist_sync.py` | **KHÔNG ĐỤNG** | – |
| XAU-MboRecorder | `mbo_recorder\mbo_rec.py` | Recorder MBO riêng | **Disabled 29/11** (Platform thay) |
| XAU-MboShadow | `mbo_shadow\mbo_shadow.py` | Ghi sự kiện tracker GC gần mức | chạy |
| XAU-Shadow13-GC/ES/NQ | `shadow_v13\*\shadow_engine.py` | Engine shadow v1.3 | chạy |
| XAU-ShadowF4, XAU-ShadowFwd | `shadow_f4`, `shadow_fwd` | Forward-test giả thuyết (log) | chạy |
| XAU-OrderflowV15 | `orderflow_v15\of_live.py` | Orderflow log-only (báo lỗi CL – CL chỉ có trên Sierra) | chạy |
| XAU-ResearchSignals | `research_live\research_signals.py` | Tín hiệu nghiên cứu (log) | chạy |
| XAU-SysEntry / SysEntryWatch | `sysentry\se_run.py`, `se_watch.py` | Sysentry xs1–xs10 **preview** | chạy |
| XAU-AlertGrader, XAU-FvTape-ES | `alert_grader\...` | Chấm tin đã gửi | chạy |
| XAU-EarlyShadow, XAU-EarlyGrade-1305 | `early\...` | Shadow sớm | chạy |
| XAU-ExpFeed | `exp_feed\exp_feed.py` | Feed thử nghiệm | chạy |
| XAU-DcaWatch | `common\dca_watch.py` | Theo dõi DCA | chạy |
| XAU-CotWeekly | `cot\cot_weekly.py` | COT hàng tuần | lịch |
| XAU-MacroFilter | `macro_filter\macro_filter.py` | Vĩ mô + DCA/TP log-only, 05:30 và 13:00 giờ VN | lịch |
| XAU-ZoneSnap-*/IdxSnap-*/BtcSnap-* | `*_zone_snapshot.py --session asia/eu/us` | Tóm tắt vùng 3 lần/ngày | lịch |
| XAU-BtcAlerts-Watch | `btc_alerts\btc_watchdog.py` | BTC (tin đã **tắt**) | chạy |
| XAU-TelegramSender(-ES/-NQ/-Shadow13-*) | `C:\Users\DUNG\GrokWork\tg_sender*.ps1` | Hàng đợi gửi Telegram | chạy |
| XAU-TgRouteDetect | `common\tg_route.py detect-loop` | Định tuyến kênh | chạy |
| XAU-LaunchSierra, XAU-AsiaWindowRevert, XAU-UIAgent | – | Cũ | không dùng |

## 4. Telegram
- Định tuyến: `C:\GrokWork\common\tg_route.py`, cấu hình `common\tg_routes.json` (backup `.bak_20261129_0920`).
- Kênh **the brain-xau** (tin vàng) chat_id `-100…9553`; kênh **the brain-sp500** (tin SP500) chat_id `-100…4851`; tin system → chat cũ. Bot `@thebrain_point_bot` admin cả hai. (Link mời: xem trên máy nhà, không đưa lên git public.)
- NAS100 và BTC: **tắt tin**. Loại tin live mới phải được anh duyệt.

## 5. Các thay đổi 29/11 (đều có backup + rollback)
| Thay đổi | File / cách tắt nhanh | Backup | Rollback |
|---|---|---|---|
| Dịch nguồn bổ sung | `C:\GrokWork\watch\ext_rules.py`, vá `ext_poller.py`. Tắt: tạo `C:\GrokWork\watch\EXT_RULES_OFF` | `C:\GrokWork\backup_20261129_extrules\` | `powershell -File C:\GrokWork\backup_20261129_extrules\rollback_ext_rules.ps1` |
| Chuyển ES/NQ khỏi Sierra | resolver + feed + vá alert_grader, idx_engine, shadow_engine, rlib_live, shadow_fwd | `C:\GrokWork\backup_20261129_sierra_to_feed\` | `rollback_sierra_to_feed.ps1` (trong thư mục backup) |
| Dòng "phá IB" tin US500 | `idx_alerts\ib_tracker.py`, vá `idx_watchdog.py`. Log `C:\GrokWork\idx_alerts\ib_events.jsonl`. Tắt: tạo `C:\GrokWork\idx_alerts\IB_OFF` | `C:\GrokWork\backup_20261129_pre_ibline\` | `C:\GrokWork\idx_alerts\rollback_ibline.ps1` |
| Tắt recorder MBO riêng | Task Disabled + file `E:\GrokWork\mbo_data\STOP` | `C:\GrokWork\backup_20261129_mbo_off\` (script + XML task) | `rollback_mbo_off.ps1` trong đó |
| Ưu tiên lưu E→D→C | `C:\GrokWork\common\storage_root.py` (`pick_root`, sàn E15/D10/C15 GB); `fxa_cleanup.py` MIN_FREE_E_GB 30→15 | `C:\GrokWork\backup_20261129_storage_prio\` | `rollback_storage_prio.ps1` trong đó |
| Pagefile D | 49152 cố định → 4096–16384 MB (hiệu lực sau khởi động lại) | `backup_20261129_storage_prio\pagingfiles_before.txt` | đặt lại giá trị cũ trong registry `Memory Management\PagingFiles` |
| Nguồn điện | High performance → **Balanced**; AC: không ngủ, không ngủ đông, không tắt ổ | – | `powercfg /setactive SCHEME_MIN` |
| Bộ lọc vĩ mô + dòng DCA/TP (LOG-ONLY) | Task `XAU-MacroFilter`; dữ liệu `E:\GrokWork\macro_filter\latest.json`. Tắt dòng: `C:\GrokWork\macro_filter\MACRO_OFF`. Dừng job: `...\STOP` | `C:\GrokWork\backup_20261129_pre_macrofilter\` (cả cụm), `backup_20261129_pre_dcaline\` (chỉ dòng DCA) | `C:\GrokWork\macro_filter\rollback_macro_filter.ps1` (trả script về trước dòng DCA) |

## 6. Ghi sổ lệnh Fxaurum (Platform recorder)
- Bật `domRecord`; `heatRecord` (ghi tất cả) **tắt**; watchlist **tắt**. Danh sách ghi (`recordSet`): **COMEX.GCG7, CME.ESZ6, CME.ESH7** – gateway tự giữ dữ liệu các mã này, không cần mở bảng.
- Dữ liệu ghi: snapshot, depth, BBO, trade, **MBO từng lệnh** (oid, thứ tự ưu tiên, New/Change/Delete/Fill, µs). Đọc qua RPC `recHist` / `recExport` / `recCoverage` / `recBook`.
- Giữ dữ liệu: `minFreeGb 12` (C), `keepGb 8`, `keepDays 30`, nén sau 3 ngày (`FlowDb\retention.cfg`).
- Công cụ: `E:\GrokWork\fxa_rec\fxa_rec_rpc.py '[["recStatus",{}]]'` (allowlist RPC ghi, che khoá bí mật; trên PowerShell phải escape `\"`).
- Dung lượng/ngày: **KHÔNG CÓ** số đo (cuối tuần chưa ghi). Tham khảo: MBO nén 28/11 GC ~10MB, ES ~36MB.

## 7. Lưu trữ
- Ưu tiên **E → D → C** cho output mới (`storage_root.pick_root`). Script live hiện vẫn ghi thẳng E như cũ.
- Dung lượng trống sau dọn 29/11 12:15: C 34,9GB, D 15,8GB (≈48GB sau khởi động lại), E 95,9GB.
- `C:\SierraChart` (12,4GB): xoá sau khi hủy Sierra + có cl_feed.

## 8. Hiệu năng
- Gateway Fxaurum ăn ~12 nhân CPU liên tục (từ 09:03 29/11, trước mọi thay đổi): dựng lại sổ GC liên tục + đăng ký hàng loạt chuỗi options NQ. Cách giảm: đóng các bảng options NQ trong app (bot không được sửa Fxaurum).
