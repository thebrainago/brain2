import sys
sys.path.insert(0, r"C:\GrokWork\tg_cmd")
import tg_cmd as T
for a in ("XAU","US500"):
    print(T.report(a)); print("="*20)
