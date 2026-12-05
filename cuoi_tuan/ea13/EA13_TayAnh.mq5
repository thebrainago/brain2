//+------------------------------------------------------------------+
//| EA13_TayAnh.mq5 - EA thu 13: tai hien cach danh tay cua Anh      |
//| Khong SL co dinh, tran lot, nhoi theo trend (buoc gia + gian     |
//| thoi gian), nhoi lui vung hoi, hedge SELL chi khi breakdown,     |
//| tia lenh lo bang lai lenh thang, dong ca ro theo tong P&L,       |
//| trailing SL tren lenh dang lai. Mot symbol / mot chart.          |
//+------------------------------------------------------------------+
#property copyright "brain2 / cuoi_tuan"
#property version   "1.00"
#property strict
#include <Trade/Trade.mqh>

input long   InpMagic        = 20261213;
input double InpLot          = 0.01;   // lot moi lenh
input double InpMaxBuyLots   = 0.25;   // tran tong lot BUY
input double InpMaxSellLots  = 0.25;   // tran tong lot SELL (hedge + trend sell)
// --- trend / nhoi duoi
input int    InpEmaFast      = 50;     // EMA H1 nhanh
input int    InpEmaSlow      = 200;    // EMA H1 cham
input double InpChaseStep    = 10.0;   // gia phai vuot lenh BUY cao nhat bao nhieu (USD vang)
input int    InpChaseGapMin  = 15;     // gian toi thieu giua 2 lenh nhoi (phut)
input int    InpChaseMax     = 8;      // so lenh nhoi duoi toi da / ro
// --- nhoi lui (DCA, khong SL)
input double InpDcaStep      = 20.0;   // gia thap hon lenh BUY thap nhat bao nhieu
input int    InpDcaGapMin    = 30;
input int    InpDcaMax       = 4;
// --- trailing lenh lai
input double InpTrailGap     = 14.0;   // SL = dinh - gap
input double InpLockMin      = 5.0;    // chi dat SL khi SL >= gia vao + lockmin
// --- hedge SELL chi khi breakdown
input bool   InpHedge        = true;
input int    InpBrkBars      = 24;     // H1 dong duoi day thap nhat N nen H1 truoc
input double InpHedgeStep    = 12.0;   // them lenh sell khi gia thap hon sell cuoi
input int    InpHedgeGapMin  = 10;
input double InpSellArm      = 12.0;   // bat trailing sell khi lai >= arm
input double InpSellTrail    = 14.0;
input double InpSellRevUp    = 30.0;   // gia hoi tren gia vao TB sell + rev -> dong het sell
// --- dong ro, tia lo
input double InpBasketTPpct  = 3.0;    // dong ca ro khi tong P&L >= % balance (0 = tat)
input double InpBasketSLpct  = 5.0;    // cat ca ro khi tong P&L <= -% balance (0 = tat, dung kieu tay Anh)
input bool   InpSellTrend    = true;   // cho mo ro SELL khi H1 giam (doi xung)
input double InpTrimRatio    = 1.5;    // tia: lai cac lenh thang >= ratio * lo lenh te nhat -> dong ca hai
input double InpTrimMinLoss  = 15.0;   // chi tia lenh lo >= so diem nay
// --- an toan
input double InpMinEquityPct = 60.0;   // equity < % balance dau -> ngung vao lenh moi
input double InpMinMarginLvl = 2000.0; // margin level % toi thieu de vao lenh

CTrade trade;
int hFast=INVALID_HANDLE, hSlow=INVALID_HANDLE;
double startBal=0;
datetime lastChase=0, lastDca=0, lastSell=0;
double peakBid=0, lowAsk=0;   // dinh/day tu khi lenh mo (dung chung cho ca ro)

double Buf(int h,int sh){ double b[]; if(CopyBuffer(h,0,sh,1,b)!=1) return 0; return b[0]; }

struct Book { double buyLots, sellLots, hiBuy, loBuy, loSell, avgSell, pl; int nBuy, nSell, nChase, nDca; };

void Scan(Book &b)
{
   ZeroMemory(b); b.loBuy=DBL_MAX; b.loSell=DBL_MAX; double sw=0;
   for(int i=PositionsTotal()-1;i>=0;i--)
   {
      ulong t=PositionGetTicket(i); if(!PositionSelectByTicket(t)) continue;
      if(PositionGetString(POSITION_SYMBOL)!=_Symbol || PositionGetInteger(POSITION_MAGIC)!=InpMagic) continue;
      double v=PositionGetDouble(POSITION_VOLUME), o=PositionGetDouble(POSITION_PRICE_OPEN);
      b.pl+=PositionGetDouble(POSITION_PROFIT)+PositionGetDouble(POSITION_SWAP);
      string c=PositionGetString(POSITION_COMMENT);
      if(PositionGetInteger(POSITION_TYPE)==POSITION_TYPE_BUY)
      { b.buyLots+=v; b.nBuy++; b.hiBuy=MathMax(b.hiBuy,o); b.loBuy=MathMin(b.loBuy,o);
        if(StringFind(c,"chase")>=0) b.nChase++; if(StringFind(c,"dca")>=0) b.nDca++; }
      else { b.sellLots+=v; b.nSell++; b.loSell=MathMin(b.loSell,o); sw+=v; b.avgSell+=o*v; }
   }
   if(sw>0) b.avgSell/=sw;
}

bool SafeToOpen()
{
   double eq=AccountInfoDouble(ACCOUNT_EQUITY), m=AccountInfoDouble(ACCOUNT_MARGIN);
   if(eq < startBal*InpMinEquityPct/100.0) return false;
   if(m>0 && AccountInfoDouble(ACCOUNT_MARGIN_LEVEL) < InpMinMarginLvl) return false;
   return true;
}

void CloseAll(string why)
{
   for(int i=PositionsTotal()-1;i>=0;i--)
   { ulong t=PositionGetTicket(i); if(!PositionSelectByTicket(t)) continue;
     if(PositionGetString(POSITION_SYMBOL)==_Symbol && PositionGetInteger(POSITION_MAGIC)==InpMagic) trade.PositionClose(t); }
   PrintFormat("EA13 dong ca ro: %s", why); peakBid=0; lowAsk=0;
}

void CloseSide(ENUM_POSITION_TYPE side)
{
   for(int i=PositionsTotal()-1;i>=0;i--)
   { ulong t=PositionGetTicket(i); if(!PositionSelectByTicket(t)) continue;
     if(PositionGetString(POSITION_SYMBOL)==_Symbol && PositionGetInteger(POSITION_MAGIC)==InpMagic &&
        PositionGetInteger(POSITION_TYPE)==side) trade.PositionClose(t); }
}

// Trailing: BUY theo dinh bid, SELL theo day ask. Chi dich SL theo huong co loi.
void Trail(double bid,double ask)
{
   peakBid=MathMax(peakBid,bid); lowAsk=(lowAsk==0?ask:MathMin(lowAsk,ask));
   for(int i=PositionsTotal()-1;i>=0;i--)
   {
      ulong t=PositionGetTicket(i); if(!PositionSelectByTicket(t)) continue;
      if(PositionGetString(POSITION_SYMBOL)!=_Symbol || PositionGetInteger(POSITION_MAGIC)!=InpMagic) continue;
      double o=PositionGetDouble(POSITION_PRICE_OPEN), sl=PositionGetDouble(POSITION_SL), tp=PositionGetDouble(POSITION_TP);
      if(PositionGetInteger(POSITION_TYPE)==POSITION_TYPE_BUY)
      { double n=NormalizeDouble(peakBid-InpTrailGap,_Digits);
        if(n>=o+InpLockMin && n>sl+0.5*_Point*10 && n<bid-1.0) trade.PositionModify(t,n,tp); }
      else
      { if(o-lowAsk < InpSellArm) continue;
        double n=NormalizeDouble(lowAsk+InpSellTrail,_Digits);
        if(n<o && (sl==0 || n<sl-_Point) && n>ask+1.0) trade.PositionModify(t,n,tp); }
   }
}

// Tia lo: neu tong lai cac lenh thang >= ratio * lo cua lenh te nhat thi dong lenh te nhat + cac lenh thang.
void Trim(double bid,double ask)
{
   double win=0, worst=0; ulong wt=0;
   for(int i=PositionsTotal()-1;i>=0;i--)
   {
      ulong t=PositionGetTicket(i); if(!PositionSelectByTicket(t)) continue;
      if(PositionGetString(POSITION_SYMBOL)!=_Symbol || PositionGetInteger(POSITION_MAGIC)!=InpMagic) continue;
      double p=PositionGetDouble(POSITION_PROFIT)+PositionGetDouble(POSITION_SWAP);
      double o=PositionGetDouble(POSITION_PRICE_OPEN);
      bool buy=PositionGetInteger(POSITION_TYPE)==POSITION_TYPE_BUY;
      double pts= buy? bid-o : o-ask;
      if(p>0) win+=p; else if(pts<=-InpTrimMinLoss && p<worst){ worst=p; wt=t; }
   }
   if(wt==0 || win < -worst*InpTrimRatio) return;
   trade.PositionClose(wt);
   for(int i=PositionsTotal()-1;i>=0;i--)
   { ulong t=PositionGetTicket(i); if(!PositionSelectByTicket(t)) continue;
     if(PositionGetString(POSITION_SYMBOL)==_Symbol && PositionGetInteger(POSITION_MAGIC)==InpMagic &&
        PositionGetDouble(POSITION_PROFIT)+PositionGetDouble(POSITION_SWAP)>0) trade.PositionClose(t); }
   PrintFormat("EA13 tia lo: lo %.2f, lai thang %.2f", worst, win);
}

int OnInit()
{
   trade.SetExpertMagicNumber(InpMagic); trade.SetDeviationInPoints(30);
   hFast=iMA(_Symbol,PERIOD_H1,InpEmaFast,0,MODE_EMA,PRICE_CLOSE);
   hSlow=iMA(_Symbol,PERIOD_H1,InpEmaSlow,0,MODE_EMA,PRICE_CLOSE);
   if(hFast==INVALID_HANDLE || hSlow==INVALID_HANDLE) return INIT_FAILED;
   startBal=AccountInfoDouble(ACCOUNT_BALANCE);
   return INIT_SUCCEEDED;
}

void OnTick()
{
   double bid=SymbolInfoDouble(_Symbol,SYMBOL_BID), ask=SymbolInfoDouble(_Symbol,SYMBOL_ASK);
   Book b; Scan(b);
   if(b.nBuy+b.nSell==0){ peakBid=bid; lowAsk=ask; }
   Trail(bid,ask);
   // dong ca ro theo tong P&L
   if(InpBasketTPpct>0 && b.nBuy+b.nSell>0 && b.pl >= AccountInfoDouble(ACCOUNT_BALANCE)*InpBasketTPpct/100.0)
   { CloseAll(StringFormat("tong P&L %.2f",b.pl)); return; }
   if(InpBasketSLpct>0 && b.nBuy+b.nSell>0 && b.pl <= -AccountInfoDouble(ACCOUNT_BALANCE)*InpBasketSLpct/100.0)
   { CloseAll(StringFormat("cat ro %.2f",b.pl)); return; }
   Trim(bid,ask);
   // sell dao chieu: gia hoi qua gia vao TB + rev -> dong het sell
   if(b.nSell>0 && ask > b.avgSell+InpSellRevUp) { CloseSide(POSITION_TYPE_SELL); Print("EA13 dong sell: gia hoi dao chieu"); }

   static datetime lastBar=0; datetime m5=iTime(_Symbol,PERIOD_M5,0);
   if(m5==lastBar) return; lastBar=m5;          // logic vao lenh 1 lan / nen M5
   if(!SafeToOpen()) return;
   Scan(b);
   double o1=iOpen(_Symbol,PERIOD_M5,1), c1=iClose(_Symbol,PERIOD_M5,1), c2=iClose(_Symbol,PERIOD_M5,2);
   double ef=Buf(hFast,1), es=Buf(hSlow,1), h1c=iClose(_Symbol,PERIOD_H1,1);
   bool up = ef>es && h1c>ef;
   datetime now=TimeCurrent();
   bool room = b.buyLots+InpLot <= InpMaxBuyLots+1e-9;
   // 1) mo ro / nhoi duoi theo trend
   if(room && up && c1>o1 && c1>=c2 && now-lastChase>=InpChaseGapMin*60)
   {
      bool first = b.nBuy==0;
      bool next  = b.nBuy>0 && bid>=b.hiBuy+InpChaseStep && b.nChase<InpChaseMax;
      if(first || next){ if(trade.Buy(InpLot,_Symbol,ask,0,0,first?"base":"chase")) lastChase=now; }
   }
   // 2) nhoi lui (khong SL) khi da co ro, gia hoi sau, nen M5 tang, xu huong H1 chua gay
   Scan(b); room = b.buyLots+InpLot <= InpMaxBuyLots+1e-9;
   if(room && b.nBuy>0 && b.nDca<InpDcaMax && bid<=b.loBuy-InpDcaStep && c1>o1 && ef>es && now-lastDca>=InpDcaGapMin*60)
   { if(trade.Buy(InpLot,_Symbol,ask,0,0,"dca")) lastDca=now; }
   // 2b) ro SELL theo trend giam (doi xung), chi khi khong co BUY
   Scan(b); bool dn = ef<es && h1c<ef;
   if(InpSellTrend && b.nBuy==0 && dn && c1<o1 && b.sellLots+InpLot<=InpMaxSellLots+1e-9 && now-lastSell>=InpChaseGapMin*60)
   { if(b.nSell==0 || bid<=b.loSell-InpChaseStep){ if(trade.Sell(InpLot,_Symbol,bid,0,0,"trend_sell")) lastSell=now; } }
   // 3) hedge SELL chi khi breakdown: H1 dong duoi day N nen truoc + M5 dong giam
   if(InpHedge && b.nBuy>0)
   {
      int il=iLowest(_Symbol,PERIOD_H1,MODE_LOW,InpBrkBars,2); double lowN=iLow(_Symbol,PERIOD_H1,il);
      bool brk = h1c < lowN && c1<o1 && ef<=es*1.002;
      bool sroom = b.sellLots+InpLot <= InpMaxSellLots+1e-9;
      bool sfirst = b.nSell==0, snext = b.nSell>0 && bid<=b.loSell-InpHedgeStep;
      if(brk && sroom && (sfirst||snext) && now-lastSell>=InpHedgeGapMin*60)
      { if(trade.Sell(InpLot,_Symbol,bid,0,0,"hedge_brk")) lastSell=now; }
   }
}
