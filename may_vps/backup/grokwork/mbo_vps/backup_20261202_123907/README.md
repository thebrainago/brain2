# mbo_vps (02/12/2026, UTC+7) - VPS MBO recorder + Telegram cold-storage uploader
- mbo_rec.py   : read-only client of local FXAURUM gateway ws://127.0.0.1:9001, streams <front>@mbo + @trade for GC/ES/NQ.
                 Hourly gzip JSONL per symbol -> data\open -> data\ready. Line: {"r":recv_ms,"k":"mbo"|"trade","d":...}
                 @mbo d = {"s","bids":[[px, n_orders, total_qty, [qty per order...]],...],"asks":[...]} (~70 levels/side, ~13/s/symbol)
                 Stop: create file STOP_REC. Disk guard: pauses writing below 5 GB free on C:.
- mbo_upload.py: idle until upload_cfg.json has "chat_id" of a PRIVATE channel (refuses alert chats / public / non-channel).
                 sendDocument silent -> needs ok+message_id+file_id -> index.csv row -> delete local. index.csv re-uploaded every 24 files/6h.
                 Stop: create file STOP_UP.
- Logs: mbo_rec.log, mbo_upload.log; status: mbo_rec_status.json, mbo_upload_status.json. Not started by fxa_supervisor; no scheduled task (restart manually after a VPS reboot).
- Restart: pythonw C:\GrokWork\mbo_vps\mbo_rec.py  /  pythonw C:\GrokWork\mbo_vps\mbo_upload.py (delete STOP_* first)

## 02/12/2026 10:54 (UTC+7) naming update (backup: backup_20261202_105328)
- File name: MBO_<GC|ES|NQ>_<YYYY-MM-DD>_<HH>h[_pN].jsonl.gz  (date/hour UTC+7; _pN only for 2nd+ chunk of the same hour, e.g. after restart or >45MB)
- Telegram caption: "<file name> | <MB> MB | <bytes> B"; index.csv: uploaded_local_utc7,file,bytes,size_mb,message_id,file_id,chat_id
- Index upload name: MBO_INDEX_<YYYY-MM-DD>_<HH>h<MM>.csv
- Generic reuse (e.g. home PC archive later): pythonw mbo_upload.py --ready <DIR> --index <CSV> --tag <TAG> [--ext .gz,.parquet,.zip,.7z,.csv]
