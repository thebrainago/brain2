# Bao tri VPS (WIN-2A331NBQ5CQ)

Script khong secret, dung de may chay on 1 nam. Khong reboot, khong dong Fxaurum / Rithmic / Edge / Grok Bot / MT5.

## File

- `harden_vps.ps1` — tat SysMain, Spooler, DiagTrack va dich vu thua; High performance; chan Windows Update tu reboot (NoAutoRebootWithLoggedOnUsers, gio hoat dong 00-23, hoan chat luong 7 ngay). Pagefile de Windows tu quan ly.
- `cleanup_wu_cache.ps1` — xoa cache tai `C:\Windows\SoftwareDistribution\Download` (lan do 01/12/2026 giai phong ~6,7 GB).
- `rotate_logs.ps1` — nen log/jsonl cu hon 14 ngay hoac lon hon 50 MB, giu ban nen 30 ngay. Khong dung state, secret, `vps_backup`, file feed `.scid`.
- `install_maintenance.ps1` — dang ky task `VPS-LogRotate` 03:30 hang ngay (sau `VPS-Backup` 03:00).

## Cai dat tren VPS

Chep thu muc nay vao `C:\GrokWork\maintenance\` roi chay:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File C:\GrokWork\maintenance\harden_vps.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File C:\GrokWork\maintenance\install_maintenance.ps1
```

## Feed .scid

`es_feed` / `gc_feed --days` chi dung de backfill luc bat dau, khong cat file `.scid`. File `ESZ6.CME.scid` va `GCG7.COMEX.scid` se to dan; can doi cung cap hoac sua feed sau, khong xoa file dang ghi.
