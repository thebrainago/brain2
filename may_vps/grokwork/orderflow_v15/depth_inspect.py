# depth_inspect.py - READ-ONLY summary of Sierra Chart market depth files (C:\SierraChart\Data\MarketDepthData\*.depth). 18/11/2026 (UTC+7).
# Format (Sierra docs "Market Depth Data File Format"): 64-byte header (uint32 'SCDD', HeaderSize, RecordSize, Version, ...),
# 24-byte records: int64 DateTime (microseconds since 1899-12-30 UTC), uint8 Command, uint8 Flags, uint16 NumOrders, float Price, uint32 Quantity, uint32 Reserved.
# Commands: 1 CLEAR_BOOK, 2 ADD_BID, 3 ADD_ASK, 4 MODIFY_BID, 5 MODIFY_ASK, 6 DELETE_BID, 7 DELETE_ASK. Flag 1 = END_OF_BATCH.
import os, sys, glob, json, datetime as dt
import numpy as np
DIR = r"C:\SierraChart\Data\MarketDepthData"
EPOCH = dt.datetime(1899, 12, 30)
REC = np.dtype([("t", "<i8"), ("cmd", "u1"), ("flags", "u1"), ("no", "<u2"), ("px", "<f4"), ("q", "<u4"), ("r", "<u4")])
def loc(us): return (EPOCH + dt.timedelta(microseconds=int(us)) + dt.timedelta(hours=7)).strftime("%Y-%m-%d %H:%M:%S")
out = []
for f in sorted(glob.glob(os.path.join(DIR, "*.depth"))):
    with open(f, "rb") as fh: hdr = fh.read(64)
    magic = hdr[:4]; hs, rs, ver = np.frombuffer(hdr[4:16], "<u4")
    a = np.memmap(f, dtype=REC, mode="r", offset=int(hs))
    n = len(a); cmds = np.bincount(a["cmd"], minlength=8).tolist() if n else []
    out.append(dict(file=os.path.basename(f), size_mb=round(os.path.getsize(f) / 1e6, 1), magic=magic.decode("latin1"), header=int(hs), record=int(rs), version=int(ver),
                    records=n, first=loc(a["t"][0]) if n else None, last=loc(a["t"][-1]) if n else None, cmd_counts=cmds,
                    end_of_batch=int((a["flags"] & 1).sum()) if n else 0))
print(json.dumps(out, indent=1))
