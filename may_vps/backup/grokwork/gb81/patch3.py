
P = r"C:\Users\Administrator\AppData\Roaming\MetaQuotes\Terminal\D0E8209F77C8CF37AD8BF550E51FF075\MQL5\Experts\he2911\BRAIN_XuLiLenh_r5L.mq5"
b = open(P, "rb").read()
bom = b[:3] == b"\xef\xbb\xbf"
s = b[3:].decode("utf-8") if bom else b.decode("utf-8")
assert "\r\n" not in s
def rep(old, new, cnt=1):
    global s
    n = s.count(old); assert n == cnt, (n, old[:90])
    s = s.replace(old, new)

helpers = r'''
// ---- GB-81 (22/12/2026, Anh duyet "Sua"): khong mo lai tang vua bi dong (he_trail cat tung tang -> EA nhoi lai gia xau hon)
// Ghi gio dong cua tung tang (theo chi so #k) vao GlobalVariable; chan mo lai tang do trong CHAN_MO_LAI_GIAY, hoac den khi ro dong het.
#define CHAN_MO_LAI_GIAY 3600
string GVChan(int chieu, int k) { return GV(chieu, "dong_t" + IntegerToString(k)); }
void XoaChan(int chieu) { for(int k = 0; k <= 60; k++) { string g = GVChan(chieu, k); if(GlobalVariableCheck(g)) GlobalVariableDel(g); } }
bool BiChanMoLai(int chieu, int k)
{
   string g = GVChan(chieu, k);
   if(!GlobalVariableCheck(g)) return false;
   double t = GlobalVariableGet(g);
   if((double)TimeCurrent() - t > CHAN_MO_LAI_GIAY) { GlobalVariableDel(g); return false; }
   return true;
}
datetime g_chan_log[2] = {0, 0};
void GhiChanMoLai(int chieu, int k)
{
   int i = chieu > 0 ? 0 : 1;
   if(TimeCurrent() - g_chan_log[i] < 300) return;
   g_chan_log[i] = TimeCurrent();
   GhiLog(StringFormat("%s;%s;chan_mo_lai_tang;0;0;%.5f;%.5f;%d;0;0;0;%s", TimeToString(TimeCurrent()), _Symbol,
          SymbolInfoDouble(_Symbol, SYMBOL_BID), SymbolInfoDouble(_Symbol, SYMBOL_ASK), (int)SymbolInfoInteger(_Symbol, SYMBOL_SPREAD), TagT(chieu, k)));
}
// comment cua vi the (deal mo) theo position id
string CommentViThe(long pos_id)
{
   if(!HistorySelectByPosition(pos_id)) return "";
   for(int i = 0; i < HistoryDealsTotal(); i++)
   {
      ulong d = HistoryDealGetTicket(i);
      if(HistoryDealGetInteger(d, DEAL_ENTRY) == DEAL_ENTRY_IN) return HistoryDealGetString(d, DEAL_COMMENT);
   }
   return "";
}
bool ViTheConMo(long pos_id)
{
   for(int i = PositionsTotal() - 1; i >= 0; i--)
   {
      ulong t = PositionGetTicket(i);
      if(t != 0 && PositionGetInteger(POSITION_IDENTIFIER) == pos_id) return true;
   }
   return false;
}
'''
rep('''void DongHet(int chieu, bool ca_hedge, string ly_do)''', helpers.lstrip("\n") + '''
void DongHet(int chieu, bool ca_hedge, string ly_do)''')

# weekend lock guard
rep('''         if(wv < 1e-9 && net > 1e-9) Mo(-c, net, wt);''',
'''          if(wv < 1e-9 && net > 1e-9)
          {
             // GB-81: bo qua khoa cuoi tuan khi ro dang lai, hoac da di >= 50 % quang duong toi TP ro
             double gt = c * ((c > 0 ? SymbolInfoDouble(_Symbol, SYMBOL_BID) : SymbolInfoDouble(_Symbol, SYMBOL_ASK)) - r.gia_tb);
             string ga2 = GV(c, "atr");
             double atr2 = GlobalVariableCheck(ga2) ? GlobalVariableGet(ga2) : Lay1(h_atr);
             if(atr2 == EMPTY_VALUE || atr2 < 0) atr2 = 0;
             double tp2 = InpTPPct > 0 ? InpTPPct * r.gia_tb : KhoangGia(InpTPGia, InpTPATR, atr2);
             bool bo_khoa = (r.loi > 0) || (tp2 > 0 && gt >= 0.5 * tp2);
             if(bo_khoa)
             {
                int iw = c > 0 ? 0 : 1;
                if(TimeCurrent() - g_wk_log[iw] >= 1800)
                {
                   g_wk_log[iw] = TimeCurrent();
                   GhiLog(StringFormat("%s;%s;bo_khoa_cuoi_tuan_ro_lai;%.2f;%.5f;%.5f;%.5f;%d;0;0;%.2f;lai_gia=%.3f tp=%.3f", TimeToString(TimeCurrent()), _Symbol,
                          net, SymbolInfoDouble(_Symbol, SYMBOL_BID), SymbolInfoDouble(_Symbol, SYMBOL_ASK), (int)SymbolInfoInteger(_Symbol, SYMBOL_SPREAD), r.loi, gt, tp2));
                }
             }
             else Mo(-c, net, wt);
          }''')
rep('''datetime g_chan_log[2] = {0, 0};''', '''datetime g_chan_log[2] = {0, 0};
datetime g_wk_log[2] = {0, 0};''')

# reopen guards at both DCA opens
rep('''      if(cham && DuocTran(LotTang(r.tang, chieu), "nhoi")) Mo(chieu, LotTang(r.tang, chieu), TagT(chieu, r.tang));''',
'''       if(cham && BiChanMoLai(chieu, r.tang)) GhiChanMoLai(chieu, r.tang);
       else if(cham && DuocTran(LotTang(r.tang, chieu), "nhoi")) Mo(chieu, LotTang(r.tang, chieu), TagT(chieu, r.tang));''')
rep('''   if(can && DuocTran(LotTang(r.tang, chieu), "nhoi")) Mo(chieu, LotTang(r.tang, chieu), TagT(chieu, r.tang));''',
'''   if(can && BiChanMoLai(chieu, r.tang)) { GhiChanMoLai(chieu, r.tang); return; }
   if(can && DuocTran(LotTang(r.tang, chieu), "nhoi")) Mo(chieu, LotTang(r.tang, chieu), TagT(chieu, r.tang));''')

# clear blocks when new basket opens
rep('''   GlobalVariableDel(GV(chieu, "tich"));
   GlobalVariableSet(GV(chieu, "so_khoa"), 0);
   g_so_ro++;''', '''   GlobalVariableDel(GV(chieu, "tich"));
   GlobalVariableSet(GV(chieu, "so_khoa"), 0);
   XoaChan(chieu);
   g_so_ro++;''')

# when basket empty in QuanLi
rep('''    if(!co)
    {
       if(r.n_hedge > 0) DongHedge(chieu);          // hedge mo coi (ro da dong) -> dong
       return;
    }''', '''    if(!co)
    {
       if(r.n_hedge > 0) DongHedge(chieu);          // hedge mo coi (ro da dong) -> dong
       XoaChan(chieu);                              // GB-81: ro dong het -> bo chan mo lai tang
       return;
    }''')

# record closes
rep('''    long vao = HistoryDealGetInteger(tr.deal, DEAL_ENTRY);
''', '''    long vao = HistoryDealGetInteger(tr.deal, DEAL_ENTRY);
    if(vao == DEAL_ENTRY_OUT || vao == DEAL_ENTRY_OUT_BY)          // GB-81: ghi lai tang ro vua bi dong (het hoac mot phan -> chi khi vi the da het)
    {
       long pid = HistoryDealGetInteger(tr.deal, DEAL_POSITION_ID);
       string cm = CommentViThe(pid);
       for(int c = -1; c <= 1 && cm != ""; c += 2)
       {
          if(StringFind(cm, Tag(c)) != 0 || StringFind(cm, TagH(c)) == 0) continue;
          int k = TangCua(cm);
          if(k >= 0 && k <= 60 && !ViTheConMo(pid)) GlobalVariableSet(GVChan(c, k), (double)TimeCurrent());
       }
    }
''')
open(P, "wb").write((b"\xef\xbb\xbf" if bom else b"") + s.encode("utf-8"))
print("EA patched", bom)

