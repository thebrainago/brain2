//+------------------------------------------------------------------+
//| V19_Risk.mq5 - V17_19_Breakout + loc D1 EMA + lot theo rui ro    |
//| Ban dich tu vang/ma/tin_hieu.py + mo_phong.py:                   |
//|  - 1 vi the mot luc, tin hieu tai nen H1 vua dong, vao o mo nen sau|
//|  - Donchian N: dong cua > max high N nen truoc (khong gom nen tin hieu)|
//|  - Fractal: dong cua > fractal high Williams 5 nen gan nhat da xac nhan|
//|  - Loc EMA (0 = tat): mua khi close H1 > EMA, ban khi < EMA      |
//|  - SL/TP = k * ATR14 Wilder cua nen tin hieu                     |
//+------------------------------------------------------------------+
#property version "1.02"
#include <Trade/Trade.mqh>
input long   InpMagic   = 20261217;
input int    InpMode    = 0;     // 0 Donchian, 1 Fractal
input int    InpChanN   = 20;    // chu ky Donchian
input int    InpEma     = 55;    // loc EMA H1 (0 = tat)
input double InpSlAtr   = 2.0;
input double InpTpAtr   = 4.0;
input double InpLot     = 0.05;  // lot co dinh (InpRiskPct = 0)
input double InpRiskPct = 0.0;   // >0: lot = balance*risk%/(SL*100)
input int    InpD1Ema   = 0;     // loc D1 EMA (0 = tat): mua khi close D1 hom qua > EMA D1, ban khi <
input double InpMaxLot  = 5.0;   // tran lot
input bool   InpDemoOnly = true; // true: OnInit tu choi neu khong phai tai khoan DEMO
CTrade tr; datetime lastH1=0; int hEma=INVALID_HANDLE, hD1=INVALID_HANDLE;
int OnInit(){ if(InpDemoOnly && AccountInfoInteger(ACCOUNT_TRADE_MODE)!=ACCOUNT_TRADE_MODE_DEMO){ Print("V19_Risk: TU CHOI - khong phai tai khoan demo"); return INIT_FAILED; } tr.SetExpertMagicNumber(InpMagic); tr.SetTypeFillingBySymbol(_Symbol); if(InpEma>0) hEma=iMA(_Symbol,PERIOD_H1,InpEma,0,MODE_EMA,PRICE_CLOSE); if(InpD1Ema>0) hD1=iMA(_Symbol,PERIOD_D1,InpD1Ema,0,MODE_EMA,PRICE_CLOSE); return INIT_SUCCEEDED; }
bool HasPos(){ for(int i=PositionsTotal()-1;i>=0;i--){ ulong t=PositionGetTicket(i); if(PositionGetInteger(POSITION_MAGIC)==InpMagic && PositionGetString(POSITION_SYMBOL)==_Symbol) return true; } return false; }
double AtrW(int shift){ int n=14, L=400; MqlRates r[]; ArraySetAsSeries(r,false); if(CopyRates(_Symbol,PERIOD_H1,shift,L+1,r)<L+1) return 0;
   double a=0; for(int i=1;i<=L;i++){ double trv=MathMax(r[i].high-r[i].low,MathMax(MathAbs(r[i].high-r[i-1].close),MathAbs(r[i].low-r[i-1].close))); a = (i==1)? trv : a+(trv-a)/n; } return a; }
int Signal(){ double c=iClose(_Symbol,PERIOD_H1,1);
   if(InpMode==0){ int ih=iHighest(_Symbol,PERIOD_H1,MODE_HIGH,InpChanN,2), il=iLowest(_Symbol,PERIOD_H1,MODE_LOW,InpChanN,2); if(ih<0||il<0) return 0;
      if(c>iHigh(_Symbol,PERIOD_H1,ih)) return 1; if(c<iLow(_Symbol,PERIOD_H1,il)) return -1; return 0; }
   double fh=0, fl=0; for(int j=3;j<500 && (fh==0||fl==0);j++){ double h=iHigh(_Symbol,PERIOD_H1,j), l=iLow(_Symbol,PERIOD_H1,j);
      if(fh==0 && h>iHigh(_Symbol,PERIOD_H1,j+1) && h>iHigh(_Symbol,PERIOD_H1,j+2) && h>iHigh(_Symbol,PERIOD_H1,j-1) && h>iHigh(_Symbol,PERIOD_H1,j-2)) fh=h;
      if(fl==0 && l<iLow(_Symbol,PERIOD_H1,j+1) && l<iLow(_Symbol,PERIOD_H1,j+2) && l<iLow(_Symbol,PERIOD_H1,j-1) && l<iLow(_Symbol,PERIOD_H1,j-2)) fl=l; }
   if(fh>0 && c>fh) return 1; if(fl>0 && c<fl) return -1; return 0; }
void OnTick(){ datetime t=iTime(_Symbol,PERIOD_H1,0); if(t==lastH1) return; lastH1=t; if(HasPos()) return;
   int s=Signal(); if(s==0) return;
   if(InpEma>0){ double e[1]; if(CopyBuffer(hEma,0,1,1,e)<1) return; double c=iClose(_Symbol,PERIOD_H1,1); if(s==1 && !(c>e[0])) return; if(s==-1 && !(c<e[0])) return; }
   if(InpD1Ema>0){ double d[1]; if(CopyBuffer(hD1,0,1,1,d)<1) return; double dc=iClose(_Symbol,PERIOD_D1,1); if(s==1 && !(dc>d[0])) return; if(s==-1 && !(dc<d[0])) return; }
   double a=AtrW(1); if(a<=0) return; double sl=InpSlAtr*a, tp=InpTpAtr*a;
   double lot=InpLot; if(InpRiskPct>0){ lot=AccountInfoDouble(ACCOUNT_BALANCE)*InpRiskPct/100.0/(sl*100.0); }
   double st=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_STEP); lot=MathMax(SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_MIN),MathFloor(lot/st)*st); lot=MathMin(lot,InpMaxLot);
   int dg=(int)SymbolInfoInteger(_Symbol,SYMBOL_DIGITS);
   if(s==1){ double p=SymbolInfoDouble(_Symbol,SYMBOL_ASK); tr.Buy(lot,_Symbol,p,NormalizeDouble(p-sl,dg),NormalizeDouble(p+tp,dg),"V17_19"); }
   else    { double p=SymbolInfoDouble(_Symbol,SYMBOL_BID); tr.Sell(lot,_Symbol,p,NormalizeDouble(p+sl,dg),NormalizeDouble(p-tp,dg),"V17_19"); } }
