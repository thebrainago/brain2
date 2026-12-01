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

void OnStart()
{
   if(AccountInfoInteger(ACCOUNT_TRADE_MODE) != ACCOUNT_TRADE_MODE_DEMO) { Print("HE2911_Launcher: TU CHOI - khong phai tai khoan demo"); return; }
   bool reapply = FileIsExist("he2911\\reapply.flag");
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
}
