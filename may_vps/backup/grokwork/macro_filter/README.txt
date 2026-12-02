XAU-MacroFilter (29/11/2026) — LOG-ONLY
Code:  C:\GrokWork\macro_filter\
Data:  E:\GrokWork\macro_filter\latest.json  (fallback D:\GrokWork_spill or C:\GrokWork_spill via storage_root.py)
Task:  XAU-MacroFilter  daily 05:30 and 13:00 UTC+7, StartWhenAvailable
Kill:  create C:\GrokWork\macro_filter\MACRO_OFF  to hide the info line immediately
       create C:\GrokWork\macro_filter\STOP       to skip the daily fetch
Rollback: powershell -File C:\GrokWork\macro_filter\rollback_macro_filter.ps1
Backup:   C:\GrokWork\backup_20261129_pre_macrofilter\
The line is appended only to pre-session snapshot TEXT (gold zone_snapshot, US500 idx_zone_snapshot).
It is not scored, does not change plan.json, does not send a new Telegram alert type.
