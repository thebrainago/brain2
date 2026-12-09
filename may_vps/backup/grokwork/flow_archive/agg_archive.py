# -*- coding: utf-8 -*-
r"""agg_archive.py - one-off: zip the rebuilt sweeps/absorption/stops/bars history (agg\out) into <=17 MB volumes and queue them in the
existing uploader's ready folder (same path as flow_daily_zip.py): FLOW_REBUILD_AGG90d_v<N>.zip -> Telegram brain-mbo-store via mbo_upload.py."""
import os, sys, glob
sys.path.insert(0, r"C:\GrokWork\flow_archive")
import flow_daily_zip as F
from datetime import datetime
OUT = r"C:\GrokWork\flow_archive\agg\out"
ents = []
for root in ("GC", "ES"):
    for p in sorted(glob.glob(os.path.join(OUT, root, "*.csv"))):
        if os.path.getsize(p) > 0: ents.append(("agg/%s/%s" % (root, os.path.basename(p)), p))
F.log("agg_archive start files=%d" % len(ents))
state = F.jload(F.STATE, {"jobs": {}}); key = "AGG_REBUILD_" + datetime.now().strftime("%Y%m%d%H%M")
names = F.pack("FLOW_REBUILD_AGG90d_" + datetime.now().strftime("%Y%m%d"), ents)
state["jobs"][key] = {"names": names, "queued": datetime.now().isoformat(timespec="seconds")}
F.jsave(F.STATE, state); F.verify(state, 20 * 60); F.log("agg_archive done")
