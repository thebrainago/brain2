2026-12-11 13:30-13:37 (VN) fxa recorder fix - authorized by Anh (pt629u)
ROOT CAUSE: gateway recorder master switches were OFF: RPC domRecord={domRecord:false}, heatRecord={recordAll:false}, setRecordWatchlist={recordWatchlist:false}, recordSet list empty (recStatus on=false). sweeps/stops/absorption/heat only get written for symbols in record.list while domRecord is on (or while the Fxaurum Platform app has the symbol open).
CHANGES (all via WS RPC on 127.0.0.1:9001, no process restarted, no config file edited):
 1) recordSet add COMEX.GCG7  -> FlowDb\record.list
 2) domRecord on=true          -> FlowDb\dom.record (=1)
 3) recordSet add CME.ESH7
UNDO: RPC domRecord {on:false}; recordSet {add:[],remove:["COMEX.GCG7","CME.ESH7"]}  (or delete FlowDb\record.list + dom.record only with API stopped)
NOT changed: heatRecord (off), setRecordWatchlist (off).
Probe scripts: C:\GrokWork\fxa_diag\probe*.py
