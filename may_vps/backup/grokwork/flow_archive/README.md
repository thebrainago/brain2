# flow_archive (09/12/2026, UTC+7) - VPS order-flow archive + off-VPS backup
Recorder  : flow_rec.py (task VPS-FlowRec, pythonw, restart: schtasks /Run /TN VPS-FlowRec; stop: create STOP_FLOW).
            Read-only gateway client ws://127.0.0.1:9001, GC+ES front months, streams @sweeps @stops @iceberg @absorption @liquidity.
            Output C:\GrokWork\data\flow_archive\<YYYYMMDD>\<ROOT>_<kind>.jsonl (day = box clock UTC+7); previous days gzipped; kept 120 days locally.
            Line: {"r":recv_ms,"s":"GCG7","k":kind,"d":gateway data}. Iceberg non-closed records carry nev instead of the events timeline.
            Disk guard: pauses below 3 GB free on C:. Status flow_rec_status.json, log flow_rec.log.
Backup    : flow_daily_zip.py (task VPS-FlowDailyZip, daily 00:30 UTC+7, StartWhenAvailable). For every finished day dir not yet queued it builds
            FLOW_ARCHIVE_<YYYYMMDD>_v<N>.zip (volumes <=17 MB, each an independent valid zip, entries <YYYYMMDD>/<ROOT>_<kind>.jsonl[.gz]) in
            C:\GrokWork\mbo_vps\data\ready\. The EXISTING uploader mbo_upload.py (task VPS-MboUpload) ships them silently to the private Telegram
            channel brain-mbo-store (token/chat id stay in its own config; this job never reads them), writes index.csv, moves to mbo_vps\sent (pruned 3-7 d).
            The job then polls mbo_upload.log up to 25 min for "ok <volume> msg=<id>" and logs UPLOAD_OK / UPLOAD_PENDING / FAIL.
            Log C:\GrokWork\flow_archive\flow_daily.log ; state flow_daily_state.json (days already queued + msg ids). Pending days are re-verified next run.
            Check: findstr "UPLOAD_ FAIL" C:\GrokWork\flow_archive\flow_daily.log   |  Re-run now: schtasks /Run /TN VPS-FlowDailyZip
            Force re-send a day: delete its key in flow_daily_state.json, then run the task. If the uploader (VPS-MboUpload) is down, zips just wait in data\ready.
            Note: STOP_UP in mbo_vps stops the uploader for MBO and FLOW alike. Do not run a second uploader instance (mbo_upload.py's single-instance guard matches by script name).
One-off   : 09/12/2026 22:54 FLOW_HISTORY_FlowDb_to_20261209_v1/v2.zip (old FlowDb ice/liquidity/sweeps/stops/absorption + extract csv.gz + coverage) uploaded, msg 451,452.
Restore   : download all volumes of a day from the channel (index.csv has message_id/file_id per file), unzip into one folder, gunzip *.gz.
