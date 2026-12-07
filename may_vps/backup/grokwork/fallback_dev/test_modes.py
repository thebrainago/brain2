import os, sys
sys.stdout.reconfigure(encoding="utf-8")
os.environ["FALLBACK_STATE_DIR"] = r"C:\GrokWork\fallback_dev"
sys.path.insert(0, r"C:\GrokWork\common")
import fallback_mode as F
print("flag OFF test:")
open(F.OFF_FLAG, "w").close()
try: print("  active:", F.active("XAU"), "text:", F.text("XAU"))
finally: os.remove(F.OFF_FLAG)
print("  sau khi xoa co:", F.active("XAU"))
F.flow_age = lambda a, t=None: 30.0
os.remove(F.MODE_ST) if os.path.exists(F.MODE_ST) else None
print("feed khoe (30s):", F.active("XAU"), F.text("XAU"))
F.flow_age = lambda a, t=None: 700.0; print("feed 700s:", F.active("XAU"))
F.flow_age = lambda a, t=None: 300.0; print("feed 300s sau khi dang du phong (hysteresis giu):", F.active("XAU"))
F.flow_age = lambda a, t=None: 60.0; print("feed hoi 60s:", F.active("XAU"))
F.market_open = lambda t=None: False; F.flow_age = lambda a, t=None: 9999.0; print("thi truong dong:", F.active("XAU"), F.text("XAU"))
# trend flat / up sample bang du lieu gia lap
F.market_open = lambda t=None: True
d = F.fetch("XAU"); an = F.analyse("XAU", d)
for tr in ("up", "flat"):
    an2 = dict(an); an2["trend"] = tr; print(F.build_text("XAU", an2, "phiên Á", F.now())); print("-")