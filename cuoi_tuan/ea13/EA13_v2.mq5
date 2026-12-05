//+------------------------------------------------------------------+
//| EA13_v2.mq5 - EA thu 13 (v2: huong theo HedgeEMA H1 + loc EMA200): tai hien cach danh tay cua Anh      |
//| Khong SL co dinh, tran lot, nhoi theo trend (buoc gia + gian     |
//| thoi gian), nhoi lui vung hoi, hedge SELL chi khi breakdown,     |
//| tia lenh lo bang lai lenh thang, dong ca ro theo tong P&L,       |
//| trailing SL tren lenh dang lai. Mot symbol / mot chart.          |
//+------------------------------------------------------------------+
#property copyright "brain2 / cuoi_tuan"
#property version   "1.02"
#property strict
#include <Trade/Trade.mqh>

input long   InpMagic        = 20261214;
input int    InpDirEma       = 55;     // EMA H1 huong (HedgeEMA: dong H1 tren EMA55 = BUY)
input int    InpTrendEma     = 200;    // loc xu huong: EMA200
input ENUM_TIMEFRAMES InpTrendTF = PERIOD_D1; // khung loc (D1 = ban khuyen nghi; H1 kem hon)
input bool   InpUseFilter    = true;   // chi nhoi cung huong EMA200
input double InpMaxHedgeLots = 0.08;   // tran lot lenh hedge nguoc huong
input double InpLot          = 0.01;   // lot moi lenh
input double InpMaxBuyLots   = 0.25;   // tran tong lot BUY
input double InpMaxSellLots  = 0.25;   // tran tong lot SELL (hedge + trend sell)
input double InpMaxTotalLots = 0.10;   // TRAN CUNG tong lot moi huong + hedge cua EA (magic nay). 0 = tat. v1.01
input double InpAdxMin      = 0;      // v1.02: loc di ngang - ADX(H1) toi thieu de vao core/nhoi (0 = tat)
input int    InpAdxPeriod   = 14;     // chu ky ADX H1
input double InpEmaDistMin  = 0;      // v1.02: |dong H1 - EMA55|/ATR(H1) toi thieu de vao core/nhoi (0 = tat)
input int    InpAtrPeriod   = 14;     // chu ky ATR H1
input bool   InpDemoOnly     = true;   // true: tu choi chay neu tai khoan khong phai DEMO. v1.01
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

struct Book { int dir; double coreLots, hedgeLots, hi, lo, hedgeAvg, pl; int nCore, nHedge, nChase, nDca; double hedgeExt; };

void Scan(Book &b)
{
   ZeroMemory(b); b.hi=0; b.lo=DBL_MAX; double hv=0;
   for(int i=PositionsTotal()-1;i>=0;i--)
   {
      ulong t=PositionGetTicket(i); if(!PositionSelectByTicket(t)) continue;
      if(PositionGetString(POSITION_SYMBOL)!=_Symbol || PositionGetInteger(POSITION_MAGIC)!=InpMagic) continue;
      double v=PositionGetDouble(POSITION_VOLUME), o=PositionGetDouble(POSITION_PRICE_OPEN);
      int ty=(PositionGetInteger(POSITION_TYPE)==POSITION_TYPE_BUY)?1:-1;
      b.pl+=PositionGetDouble(POSITION_PROFIT)+PositionGetDouble(POSITION_SWAP);
      string c=PositionGetString(POSITION_COMMENT);
      if(StringFind(c,"hedge")>=0){ b.hedgeLots+=v; b.nHedge++; hv+=v; b.hedgeAvg+=o*v; b.hedgeExt = (b.hedgeExt==0)? o : (ty<0? MathMin(b.hedgeExt,o):MathMax(b.hedgeExt,o)); }
      else { b.dir=ty; b.coreLots+=v; b.nCore++; b.hi=MathMax(b.hi,o); b.lo=MathMin(b.lo,o);
             if(StringFind(c,"chase")>=0) b.nChase++; if(StringFind(c,"dca")>=0) b.nDca++; }
   }
   if(hv>0) b.hedgeAvg/=hv;
}

double TotLots()
{
   double v=0;
   for(int i=PositionsTotal()-1;i>=0;i--)
   { ulong t=PositionGetTicket(i); if(!PositionSelectByTicket(t)) continue;
     if(PositionGetString(POSITION_SYMBOL)==_Symbol && PositionGetInteger(POSITION_MAGIC)==InpMagic) v+=PositionGetDouble(POSITION_VOLUME); }
   return v;
}
bool TotOK(){ return InpMaxTotalLots<=0 || TotLots()+InpLot<=InpMaxTotalLots+1e-9; }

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

int hDir=INVALID_HANDLE, hTr=INVALID_HANDLE, hAdx=INVALID_HANDLE, hAtr=INVALID_HANDLE;
int OnInit()
{
   if(InpDemoOnly && AccountInfoInteger(ACCOUNT_TRADE_MODE)!=ACCOUNT_TRADE_MODE_DEMO){ Print("EA13: TU CHOI - tai khoan khong phai DEMO"); return INIT_FAILED; }
   trade.SetExpertMagicNumber(InpMagic); trade.SetDeviationInPoints(30);
   hDir=iMA(_Symbol,PERIOD_H1,InpDirEma,0,MODE_EMA,PRICE_CLOSE);
   hTr =iMA(_Symbol,InpTrendTF,InpTrendEma,0,MODE_EMA,PRICE_CLOSE);
   if(InpAdxMin>0)     hAdx=iADX(_Symbol,PERIOD_H1,InpAdxPeriod);
   if(InpEmaDistMin>0) hAtr=iATR(_Symbol,PERIOD_H1,InpAtrPeriod);
   if(hDir==INVALID_HANDLE || hTr==INVALID_HANDLE) return INIT_FAILED;
   if((InpAdxMin>0 && hAdx==INVALID_HANDLE) || (InpEmaDistMin>0 && hAtr==INVALID_HANDLE)) return INIT_FAILED;
   startBal=AccountInfoDouble(ACCOUNT_BALANCE);
   return INIT_SUCCEEDED;
}

datetime lastRev=0;
void OnTick()
{
   double bid=SymbolInfoDouble(_Symbol,SYMBOL_BID), ask=SymbolInfoDouble(_Symbol,SYMBOL_ASK);
   Book b; Scan(b);
   if(b.nCore+b.nHedge==0){ peakBid=bid; lowAsk=ask; }
   Trail(bid,ask);
   if(InpBasketTPpct>0 && b.nCore+b.nHedge>0 && b.pl >= AccountInfoDouble(ACCOUNT_BALANCE)*InpBasketTPpct/100.0)
   { CloseAll(StringFormat("tong P&L %.2f",b.pl)); return; }
   if(InpBasketSLpct>0 && b.nCore+b.nHedge>0 && b.pl <= -AccountInfoDouble(ACCOUNT_BALANCE)*InpBasketSLpct/100.0)
   { CloseAll(StringFormat("cat ro %.2f",b.pl)); return; }
   Trim(bid,ask);
   // hedge dao chieu: gia hoi nguoc hedge qua rev -> dong het hedge (1 lan/phut)
   if(b.nHedge>0 && TimeCurrent()-lastRev>=60)
   {
      bool hsell = (b.dir>0);
      if((hsell && ask>b.hedgeAvg+InpSellRevUp) || (!hsell && bid<b.hedgeAvg-InpSellRevUp))
      { lastRev=TimeCurrent();
        for(int i=PositionsTotal()-1;i>=0;i--){ ulong t=PositionGetTicket(i); if(!PositionSelectByTicket(t)) continue;
          if(PositionGetString(POSITION_SYMBOL)==_Symbol && PositionGetInteger(POSITION_MAGIC)==InpMagic && StringFind(PositionGetString(POSITION_COMMENT),"hedge")>=0) trade.PositionClose(t); } }
   }

   static datetime lastBar=0; datetime m5=iTime(_Symbol,PERIOD_M5,0);
   if(m5==lastBar) return; lastBar=m5;
   if(!SafeToOpen()) return;
   Scan(b);
   double o1=iOpen(_Symbol,PERIOD_M5,1), c1=iClose(_Symbol,PERIOD_M5,1), c2=iClose(_Symbol,PERIOD_M5,2);
   double ed=Buf(hDir,1), et=Buf(hTr,1), h1c=iClose(_Symbol,PERIOD_H1,1), tc=iClose(_Symbol,InpTrendTF,1);
   // huong HedgeEMA: dong H1 tren/duoi EMA55; loc: dong khung loc cung phia EMA200
   int dirH = h1c>ed ? 1 : (h1c<ed ? -1 : 0);
   int trD  = tc>et ? 1 : (tc<et ? -1 : 0);
   int dir  = (dirH!=0 && (!InpUseFilter || trD==dirH)) ? dirH : 0;
   // v1.02: loc di ngang - chi chan vao lenh core/nhoi/dca moi, KHONG chan quan ly lenh va hedge
   bool sideOK=true;
   if(InpAdxMin>0 && Buf(hAdx,1)<InpAdxMin) sideOK=false;
   if(InpEmaDistMin>0){ double at=Buf(hAtr,1); if(at<=0 || MathAbs(h1c-ed)/at<InpEmaDistMin) sideOK=false; }
   datetime now=TimeCurrent();
   bool m5ok = (dir>0 && c1>o1 && c1>=c2) || (dir<0 && c1<o1 && c1<=c2);
   double cap = (dir>0)? InpMaxBuyLots : InpMaxSellLots;
   // 1) mo ro / nhoi duoi: chi theo huong, chi khi ro hien tai cung huong (hoac chua co ro)
   if(dir!=0 && sideOK && m5ok && (b.nCore==0 || b.dir==dir) && b.coreLots+InpLot<=cap+1e-9 && TotOK() && now-lastChase>=InpChaseGapMin*60)
   {
      bool first = b.nCore==0;
      bool next  = !first && b.nChase<InpChaseMax && ((dir>0 && bid>=b.hi+InpChaseStep) || (dir<0 && ask<=b.lo-InpChaseStep));
      if(first || next){ bool ok = dir>0? trade.Buy(InpLot,_Symbol,ask,0,0,first?"base":"chase") : trade.Sell(InpLot,_Symbol,bid,0,0,first?"base":"chase"); if(ok) lastChase=now; }
   }
   // 2) nhoi lui (khong SL) khi con cung huong va khoang gia da lui InpDcaStep so voi lenh xa nhat
   Scan(b);
   if(dir!=0 && sideOK && b.nCore>0 && b.dir==dir && b.coreLots+InpLot<=cap+1e-9 && TotOK() && b.nDca<InpDcaMax && now-lastDca>=InpDcaGapMin*60 && m5ok)
   {
      bool back = dir>0 ? (bid<=b.lo-InpDcaStep) : (ask>=b.hi+InpDcaStep);
      if(back){ bool ok = dir>0? trade.Buy(InpLot,_Symbol,ask,0,0,"dca") : trade.Sell(InpLot,_Symbol,bid,0,0,"dca"); if(ok) lastDca=now; }
   }
   // 3) hedge nguoc huong ro, CHI khi breakdown (dong H1 pha day/dinh N nen H1 truoc theo huong nguoc)
   if(InpHedge && b.nCore>0)
   {
      bool brk=false, bear=(b.dir>0);
      if(bear){ int il=iLowest(_Symbol,PERIOD_H1,MODE_LOW,InpBrkBars,2); brk = h1c<iLow(_Symbol,PERIOD_H1,il) && c1<o1 && h1c<ed; }
      else    { int ih=iHighest(_Symbol,PERIOD_H1,MODE_HIGH,InpBrkBars,2); brk = h1c>iHigh(_Symbol,PERIOD_H1,ih) && c1>o1 && h1c>ed; }
      bool room = b.hedgeLots+InpLot <= InpMaxHedgeLots+1e-9 && TotOK();
      bool first=b.nHedge==0, nx=!first && (bear ? bid<=b.hedgeExt-InpHedgeStep : ask>=b.hedgeExt+InpHedgeStep);
      if(brk && room && (first||nx) && now-lastSell>=InpHedgeGapMin*60)
      { bool ok = bear? trade.Sell(InpLot,_Symbol,bid,0,0,"hedge_brk") : trade.Buy(InpLot,_Symbol,ask,0,0,"hedge_brk"); if(ok) lastSell=now; }
   }
}
