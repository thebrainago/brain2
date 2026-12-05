//+------------------------------------------------------------------+
//| EA13_US500L.mq5 - EA13 ban rieng cho US500: CHI MUA, theo trend  |
//| Vao: D1 dong tren EMA dai (va H1 tren EMA huong). Nhoi duoi theo  |
//| ATR H1, nhoi lui tuy chon. Thoat: trailing ATR, SL ro theo ATR D1 |
//| hoac % von, gay trend H1, dong trong ngay (ne swap) tuy chon.     |
//| Viet lai tu dau (05/12/2026), khong dung tham so vang.           |
//+------------------------------------------------------------------+
#property copyright "brain2 / cuoi_tuan"
#property version   "1.00"
#property strict
#include <Trade/Trade.mqh>

input long   InpMagic        = 20261221;
input int    InpTrendEma     = 200;    // EMA D1 loc trend (0 = tat)
input int    InpDirEma       = 55;     // EMA H1 huong (0 = tat)
input int    InpAtrH1        = 14;     // ATR H1 (buoc nhoi, trailing)
input int    InpAtrD1        = 14;     // ATR D1 (SL ro)
input double InpLot          = 1.0;    // lot moi lenh (US500Cash#: 1 lot = 1 USD/diem)
input double InpMaxLots      = 10.0;   // tran tong lot BUY
input double InpChaseAtr     = 1.0;    // nhoi duoi khi gia > lenh cao nhat + k*ATR H1 (0 = tat)
input int    InpChaseMax     = 4;      // so lenh nhoi duoi toi da
input int    InpChaseGapMin  = 60;     // gian toi thieu giua 2 lenh nhoi (phut)
input double InpDcaAtr       = 0.0;    // nhoi lui khi gia < lenh thap nhat - k*ATR H1 (0 = tat)
input int    InpDcaMax       = 0;
input double InpTrailAtr     = 2.0;    // trailing: SL = dinh - k*ATR H1 (0 = tat)
input double InpLockAtr      = 1.0;    // chi trailing khi lai >= k*ATR H1
input double InpBasketSlAtr  = 1.5;    // cat ro khi gia < gia vao TB - k*ATR D1 (0 = tat)
input double InpBasketSLpct  = 3.0;    // cat ro khi P&L ro <= -% balance (0 = tat)
input double InpBasketTPpct  = 0.0;    // chot ro khi P&L ro >= % balance (0 = tat)
input bool   InpExitTrendBrk = true;   // dong ro khi H1 dong duoi EMA huong va D1 duoi EMA dai
input int    InpCloseHour    = -1;     // gio server dong het trong ngay (-1 = giu qua dem)
input int    InpCloseMin     = 50;
input int    InpStartHour    = 1;      // gio server bat dau cho phep vao lenh
input int    InpEndHour      = 22;     // sau gio nay khong vao lenh moi
input bool   InpNewDayOnly   = false;  // chi vao lenh base 1 lan / ngay
input double InpMinEquityPct = 60.0;   // equity < % balance dau -> ngung vao lenh
input bool   InpDemoOnly     = true;   // ngoai tester: chi chay tai khoan DEMO

CTrade trade;
int hEmaD1=INVALID_HANDLE, hEmaH1=INVALID_HANDLE, hAtrH1=INVALID_HANDLE, hAtrD1=INVALID_HANDLE;
double startBal=0; datetime lastAdd=0, lastBaseDay=0;

int OnInit()
{
   if(InpDemoOnly && !MQLInfoInteger(MQL_TESTER) && AccountInfoInteger(ACCOUNT_TRADE_MODE)!=ACCOUNT_TRADE_MODE_DEMO)
   { Print("EA13_US500L: TU CHOI - khong phai tai khoan DEMO"); return INIT_FAILED; }
   trade.SetExpertMagicNumber(InpMagic); trade.SetTypeFillingBySymbol(_Symbol);
   if(InpTrendEma>0) hEmaD1=iMA(_Symbol,PERIOD_D1,InpTrendEma,0,MODE_EMA,PRICE_CLOSE);
   if(InpDirEma>0)   hEmaH1=iMA(_Symbol,PERIOD_H1,InpDirEma,0,MODE_EMA,PRICE_CLOSE);
   hAtrH1=iATR(_Symbol,PERIOD_H1,InpAtrH1); hAtrD1=iATR(_Symbol,PERIOD_D1,InpAtrD1);
   startBal=AccountInfoDouble(ACCOUNT_BALANCE);
   return INIT_SUCCEEDED;
}
double Buf(int h,int sh){ double v[]; if(h==INVALID_HANDLE) return 0; if(CopyBuffer(h,0,sh,1,v)!=1) return 0; return v[0]; }

struct Bk { int n; double lots, hi, lo, avg, pnl; };
void Scan(Bk &b)
{
   b.n=0; b.lots=0; b.hi=0; b.lo=0; b.avg=0; b.pnl=0; double w=0;
   for(int i=PositionsTotal()-1;i>=0;i--)
   {
      ulong t=PositionGetTicket(i); if(t==0) continue;
      if(PositionGetString(POSITION_SYMBOL)!=_Symbol || PositionGetInteger(POSITION_MAGIC)!=InpMagic) continue;
      double p=PositionGetDouble(POSITION_PRICE_OPEN), v=PositionGetDouble(POSITION_VOLUME);
      b.n++; b.lots+=v; w+=p*v; b.pnl+=PositionGetDouble(POSITION_PROFIT)+PositionGetDouble(POSITION_SWAP);
      if(b.hi==0||p>b.hi) b.hi=p; if(b.lo==0||p<b.lo) b.lo=p;
   }
   if(b.lots>0) b.avg=w/b.lots;
}
void CloseAll(string why)
{
   for(int i=PositionsTotal()-1;i>=0;i--)
   {
      ulong t=PositionGetTicket(i); if(t==0) continue;
      if(PositionGetString(POSITION_SYMBOL)!=_Symbol || PositionGetInteger(POSITION_MAGIC)!=InpMagic) continue;
      trade.PositionClose(t);
   }
}
void Trail(double atr, double bid)
{
   if(InpTrailAtr<=0 || atr<=0) return;
   for(int i=PositionsTotal()-1;i>=0;i--)
   {
      ulong t=PositionGetTicket(i); if(t==0) continue;
      if(PositionGetString(POSITION_SYMBOL)!=_Symbol || PositionGetInteger(POSITION_MAGIC)!=InpMagic) continue;
      double op=PositionGetDouble(POSITION_PRICE_OPEN), sl=PositionGetDouble(POSITION_SL);
      if(bid-op < InpLockAtr*atr) continue;
      double nsl=NormalizeDouble(bid-InpTrailAtr*atr,_Digits);
      if(nsl>op && (sl==0 || nsl>sl+_Point*10)) trade.PositionModify(t,nsl,0);
   }
}
void OnTick()
{
   double bid=SymbolInfoDouble(_Symbol,SYMBOL_BID), ask=SymbolInfoDouble(_Symbol,SYMBOL_ASK);
   datetime now=TimeCurrent(); MqlDateTime dt; TimeToStruct(now,dt);
   double atrH=Buf(hAtrH1,1), atrD=Buf(hAtrD1,1); if(atrH<=0||atrD<=0) return;
   Bk b; Scan(b);
   // --- thoat
   if(b.n>0)
   {
      double bal=AccountInfoDouble(ACCOUNT_BALANCE);
      if(InpCloseHour>=0 && (dt.hour>InpCloseHour || (dt.hour==InpCloseHour && dt.min>=InpCloseMin))) { CloseAll("eod"); return; }
      if(InpBasketSLpct>0 && b.pnl<=-InpBasketSLpct/100.0*bal) { CloseAll("slpct"); return; }
      if(InpBasketTPpct>0 && b.pnl>=InpBasketTPpct/100.0*bal) { CloseAll("tppct"); return; }
      if(InpBasketSlAtr>0 && bid<=b.avg-InpBasketSlAtr*atrD) { CloseAll("slatr"); return; }
      Trail(atrH,bid);
   }
   // --- tin hieu tren nen H1 da dong
   static datetime lastH1=0; datetime h1t=iTime(_Symbol,PERIOD_H1,0);
   double c1=iClose(_Symbol,PERIOD_H1,1), d1c=iClose(_Symbol,PERIOD_D1,1);
   double eD=Buf(hEmaD1,1), eH=Buf(hEmaH1,1);
   bool upD = InpTrendEma<=0 || (eD>0 && d1c>eD);
   bool upH = InpDirEma<=0 || (eH>0 && c1>eH);
   if(h1t!=lastH1)
   {
      lastH1=h1t;
      if(b.n>0 && InpExitTrendBrk && !upH && !upD) { CloseAll("trendbrk"); return; }
   }
   // --- vao
   if(dt.hour<InpStartHour || dt.hour>=InpEndHour) return;
   if(InpCloseHour>=0 && dt.hour>=InpCloseHour) return;
   if(AccountInfoDouble(ACCOUNT_EQUITY) < InpMinEquityPct/100.0*startBal) return;
   if(!(upD && upH)) return;
   Scan(b);
   if(b.lots+InpLot > InpMaxLots+1e-9) return;
   datetime day=now-now%86400;
   if(b.n==0)
   {
      if(InpNewDayOnly && day==lastBaseDay) return;
      if(now-lastAdd < InpChaseGapMin*60) return;
      if(trade.Buy(InpLot,_Symbol,ask,0,0,"base")) { lastAdd=now; lastBaseDay=day; }
      return;
   }
   if(now-lastAdd < InpChaseGapMin*60) return;
   int extra=b.n-1;
   if(InpChaseAtr>0 && extra<InpChaseMax+InpDcaMax && ask>=b.hi+InpChaseAtr*atrH)
   { if(trade.Buy(InpLot,_Symbol,ask,0,0,"chase")) lastAdd=now; return; }
   if(InpDcaAtr>0 && InpDcaMax>0 && extra<InpChaseMax+InpDcaMax && ask<=b.lo-InpDcaAtr*atrH)
   { if(trade.Buy(InpLot,_Symbol,ask,0,0,"dca")) lastAdd=now; return; }
}
