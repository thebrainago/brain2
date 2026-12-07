import re,shutil,subprocess
m=r"C:\Users\Administrator\AppData\Roaming\MetaQuotes\Terminal\D0E8209F77C8CF37AD8BF550E51FF075\MQL5"
p=m+r"\Scripts\he2911\HE2911_Launcher.mq5"
raw=open(p,"rb").read(); bom=raw.startswith(b"\xef\xbb\xbf"); s=raw.decode("utf-8-sig")
assert "AttachEA13" not in s
func='''// EA13 v2 (demo, 05/12/2026): mo 1 chart XAUUSDm M5 + gan EA13_v2 tu Files\\\\he2911\\\\ea13.tpl. Idempotent: bo qua neu da co chart EA13_v2 tren symbol.
void AttachEA13()
{
   if(!FileIsExist("he2911\\\\ea13.tpl")) return;
   string sym = "XAUUSDm";
   for(long c = ChartFirst(); c >= 0; c = ChartNext(c))
      if(ChartSymbol(c) == sym && ChartGetString(c, CHART_EXPERT_NAME) == "EA13_v2") { Print("HE2911_Launcher: EA13_v2 da co tren ", sym); return; }
   SymbolSelect(sym, true);
   long cid = ChartOpen(sym, PERIOD_M5);
   if(cid == 0) { PrintFormat("HE2911_Launcher: EA13 ChartOpen loi %d", GetLastError()); return; }
   if(!ChartApplyTemplate(cid, "\\\\Files\\\\he2911\\\\ea13.tpl")) { PrintFormat("HE2911_Launcher: EA13 template loi %d", GetLastError()); return; }
   PrintFormat("HE2911_Launcher: EA13_v2 -> chart %I64d %s M5", cid, sym);
}

void OnStart()'''
assert s.count("void OnStart()")==1
s=s.replace("void OnStart()",func,1)
anchor='   PrintFormat("HE2911_Launcher: mo %d, gan lai %d, da co %d, loi %d", mo, gan, bo, loi);'
assert s.count(anchor)==1
s=s.replace(anchor,anchor+"\n   AttachEA13();",1)
open(p,"wb").write((b"\xef\xbb\xbf" if bom else b"")+s.encode("utf-8"))
shutil.copy(p,r"C:\GrokWork\he_2911\mql5\HE2911_Launcher.mq5")
# ea13.tpl
inp=[("InpMagic","20261214"),("InpDirEma","55"),("InpTrendEma","200"),("InpTrendTF","16408"),("InpUseFilter","true"),("InpMaxHedgeLots","0.08"),("InpLot","0.01"),("InpMaxBuyLots","0.10"),("InpMaxSellLots","0.10"),("InpMaxTotalLots","0.10"),("InpDemoOnly","true")]
L=["<chart>","symbol=XAUUSDm","period_type=0","period_size=5","","<expert>","name=EA13_v2","path=Experts\\cuoi_tuan\\EA13_v2.ex5","expertmode=1","<inputs>"]+["%s=%s"%kv for kv in inp]+["</inputs>","</expert>","","<window>","height=100.000000","objects=0","","<indicator>","name=Main","path=","apply=1","show_data=1","scale_inherit=0","scale_line=0","scale_line_percent=50","scale_line_value=0.000000","scale_fix_min=0","scale_fix_min_val=0.000000","scale_fix_max=0","scale_fix_max_val=0.000000","expertmode=0","fixed_height=-1","</indicator>","</window>","</chart>",""]
open(m+r"\Files\he2911\ea13.tpl","w",encoding="utf-16",newline="").write("\r\n".join(L))
open(r"C:\GrokWork\he_2911\sets\ea13.set","w",encoding="utf-16",newline="").write("\r\n".join("%s=%s"%kv for kv in inp)+"\r\n")
print("patched")
