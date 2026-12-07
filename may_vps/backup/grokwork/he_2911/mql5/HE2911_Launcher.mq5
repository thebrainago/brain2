//+------------------------------------------------------------------+
//| HE2911_Launcher.mq5 - mo chart M1 va gan EA BRAIN_XuLiLenh_r5L cho tung he sach CAN BANG (29/11/2026)
//| Doc MQL5\Files\he2911\launch.txt (moi dong: he,symbol,magic) + template MQL5\Files\he2911\<he>.tpl (do he_lots.py sinh).
//| Idempotent: bo qua he da co chart (GlobalVariable he2911_chart_<magic> tro toi chart con song co EA r5L).
//| Neu co file he2911\reapply.flag: gan lai template len chart dang chay (cap nhat InpLot0 / InpCatLoPct),
//|    bo qua he dang co vi the mo (khong doi SL/lot cua lenh dang mo), roi xoa flag.
//| CHI chay tren tai khoan DEMO.
//+------------------------------------------------------------------+
#property script_show_inputs false

bool CoViThe(long magic)
{
   for(int i = PositionsTotal() - 1; i >= 0; i--)
   {
      if(PositionGetTicket(i) == 0) continue;
      if(PositionGetInteger(POSITION_MAGIC) == magic) return true;
   }
   return false;
}

// EA13 v2 (demo, 05/12/2026): mo 1 chart XAUUSDm M5 + gan EA13_v2 tu Files\\he2911\\ea13.tpl. Idempotent: bo qua neu da co chart EA13_v2 tren symbol.
// 06/12/2026: Anh chot go EA13. Dong chart EA13_v2 neu con, khong gan lai.
void DetachEA13()
{
   long ids[]; int n=0;
   for(long c = ChartFirst(); c >= 0; c = ChartNext(c))
      if(ChartGetString(c, CHART_EXPERT_NAME) == "EA13_v2")
      { ArrayResize(ids, n+1); ids[n++] = c; }
   for(int i=0;i<n;i++)
   {
      if(ChartClose(ids[i])) PrintFormat("HE2911_Launcher: da dong chart EA13_v2 %I64d", ids[i]);
      else PrintFormat("HE2911_Launcher: khong dong duoc chart EA13_v2 %I64d loi %d", ids[i], GetLastError());
   }
   if(n==0) Print("HE2911_Launcher: khong co chart EA13_v2");
}
void AttachEA13()
{
   if(!FileIsExist("he2911\\ea13.tpl")) return;
   string sym = "XAUUSDm";
   for(long c = ChartFirst(); c >= 0; c = ChartNext(c))
      if(ChartSymbol(c) == sym && ChartGetString(c, CHART_EXPERT_NAME) == "EA13_v2") { Print("HE2911_Launcher: EA13_v2 da co tren ", sym); return; }
   SymbolSelect(sym, true);
   long cid = ChartOpen(sym, PERIOD_M5);
   if(cid == 0) { PrintFormat("HE2911_Launcher: EA13 ChartOpen loi %d", GetLastError()); return; }
   if(!ChartApplyTemplate(cid, "\\Files\\he2911\\ea13.tpl")) { PrintFormat("HE2911_Launcher: EA13 template loi %d", GetLastError()); return; }
   PrintFormat("HE2911_Launcher: EA13_v2 -> chart %I64d %s M5", cid, sym);
}

// V19_Risk + BRAIN_IBS_R6b (demo, 05/12/2026): 1 chart rieng moi EA, template Files\he2911\<tpl>. Idempotent: bo qua neu da co chart cung symbol + cung EA.
bool g_reapply = false;
void AttachGeneric(string sym, ENUM_TIMEFRAMES tf, string tplname, string eaname, long magic = 0)
{
   if(!FileIsExist("he2911\\" + tplname)) return;
   for(long c = ChartFirst(); c >= 0; c = ChartNext(c))
      if(ChartSymbol(c) == sym && ChartGetString(c, CHART_EXPERT_NAME) == eaname && ChartPeriod(c) == tf)
      {
         // 06/12/2026 (m=1,9): co reapply.flag va he khong co vi the -> gan lai template de nhan lot moi
         if(g_reapply && magic > 0)
         {
            if(CoViThe(magic)) { PrintFormat("HE2911_Launcher: %s %s dang co vi the -> khong gan lai", eaname, sym); return; }
            if(ChartApplyTemplate(c, "\\Files\\he2911\\" + tplname)) PrintFormat("HE2911_Launcher: gan lai %s %s chart %I64d", eaname, sym, c);
            else PrintFormat("HE2911_Launcher: gan lai %s loi %d", eaname, GetLastError());
            return;
         }
         Print("HE2911_Launcher: ", eaname, " da co tren ", sym); return;
      }
   SymbolSelect(sym, true);
   long cid = ChartOpen(sym, tf);
   if(cid == 0) { PrintFormat("HE2911_Launcher: %s ChartOpen loi %d", eaname, GetLastError()); return; }
   if(!ChartApplyTemplate(cid, "\\Files\\he2911\\" + tplname)) { PrintFormat("HE2911_Launcher: %s template loi %d", eaname, GetLastError()); return; }
   PrintFormat("HE2911_Launcher: %s -> chart %I64d %s", eaname, cid, sym);
}

void OnStart()
{
   if(AccountInfoInteger(ACCOUNT_TRADE_MODE) != ACCOUNT_TRADE_MODE_DEMO) { Print("HE2911_Launcher: TU CHOI - khong phai tai khoan demo"); return; }
   bool reapply = FileIsExist("he2911\\reapply.flag"); g_reapply = reapply;
   int h = FileOpen("he2911\\launch.txt", FILE_READ | FILE_TXT | FILE_ANSI);
   if(h == INVALID_HANDLE) { Print("HE2911_Launcher: khong mo duoc launch.txt loi ", GetLastError()); return; }
   int mo = 0, bo = 0, loi = 0, gan = 0;
   while(!FileIsEnding(h))
   {
      string l = FileReadString(h); StringTrimLeft(l); StringTrimRight(l);
      if(l == "") continue;
      string o[]; if(StringSplit(l, ',', o) < 3) continue;
      string he = o[0], sym = o[1]; long magic = StringToInteger(o[2]);
      string gv = StringFormat("he2911_chart_%I64d", magic);
      if(GlobalVariableCheck(gv))
      {
         long id = (long)GlobalVariableGet(gv);
         if(ChartSymbol(id) == sym && ChartGetString(id, CHART_EXPERT_NAME) == "BRAIN_XuLiLenh_r5L")
         {
            if(reapply)
            {
               if(CoViThe(magic)) { PrintFormat("HE2911_Launcher: %s dang co vi the -> khong gan lai template", he); bo++; continue; }
               if(!ChartApplyTemplate(id, "\\Files\\he2911\\" + he + ".tpl")) { PrintFormat("HE2911_Launcher: gan lai template %s loi %d", he, GetLastError()); loi++; continue; }
               PrintFormat("HE2911_Launcher: gan lai %s chart %I64d", he, id);
               gan++; Sleep(700); continue;
            }
            bo++; continue;
         }
      }
      SymbolSelect(sym, true);
      long cid = ChartOpen(sym, PERIOD_M1);
      if(cid == 0) { PrintFormat("HE2911_Launcher: ChartOpen %s loi %d", sym, GetLastError()); loi++; continue; }
      if(!ChartApplyTemplate(cid, "\\Files\\he2911\\" + he + ".tpl")) { PrintFormat("HE2911_Launcher: template %s loi %d", he, GetLastError()); loi++; continue; }
      PrintFormat("HE2911_Launcher: %s -> chart %I64d %s", he, cid, sym);
      mo++;
      Sleep(700);
   }
   FileClose(h);
   if(reapply)
   {
      if(!FileDelete("he2911\\reapply.flag")) Print("HE2911_Launcher: khong xoa duoc reapply.flag loi ", GetLastError());
   }
   PrintFormat("HE2911_Launcher: mo %d, gan lai %d, da co %d, loi %d", mo, gan, bo, loi);
   DetachEA13(); // khong gan lai EA13
   AttachGeneric("XAUUSDm", PERIOD_H1, "v19.tpl", "V19_Risk", 20261219);
   AttachGeneric("US500m", PERIOD_D1, "ibs.tpl", "BRAIN_IBS_R6b", 20261220);
   AttachGeneric("XAUUSDm", PERIOD_D1, "ibs_xau.tpl", "BRAIN_IBS_R6b", 20261222);
   AttachGeneric("US500m", PERIOD_H1, "dow.tpl", "BRAIN_DOW", 20261230); // DOW demo 06/12/2026 magic 20261230
}
