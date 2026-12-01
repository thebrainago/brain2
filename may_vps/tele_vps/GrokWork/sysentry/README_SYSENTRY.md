# SysEntry - engine tin hieu scalp xs1-xs10 (PREVIEW ONLY)
Thu muc: C:\GrokWork\sysentry   |  Preview: C:\GrokWork\alerts_v2\preview\sysentry_preview.log (.jsonl)
Khong gui Telegram, khong dat lenh, khong co duong gui. Bat gui that = viec rieng, can user dong y.

Chay: task XAU-SysEntry (luc dang nhap) + XAU-SysEntryWatch (5 phut/lan: bat lai engine neu chet/treo, bat lai feeder XM quotes neu chet).
Nguon: nen M1 GOLD.i# tu XM MT5 (chi doc) + Fxaurum TickDb (chi doc). State: state\sysentry_state.json. Log: sysentry.log, state\status.json, state\watch.log.
Cau hinh: sysentry.json (stale_min=5: tin vao lenh cu hon 5 phut khi bat lai bi danh dau BO LO), events.json (NFP/FOMC, cap nhat dinh ky).
Kiem chung: python se_replay.py match|crash|causal ... (ghi vao replay_out).

Rollback: schtasks /End /TN XAU-SysEntry ; Disable-ScheduledTask XAU-SysEntry, XAU-SysEntryWatch ; copy lai C:\GrokWork\backup_20261128_pre_cfdfix\* (alert_fmt, av2, av2_sysentry, xm_basis, idx_basis).
