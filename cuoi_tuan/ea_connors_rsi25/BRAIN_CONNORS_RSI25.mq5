//+------------------------------------------------------------------+
//| BRAIN_CONNORS_RSI25.mq5 - Connors "RSI 25" (High Probability ETF |
//| Trading, Connors/Alvarez 2009). Ung vien he 17 (CHUA vao so).    |
//| Khung D1, chi mua, 1 lenh, mac dinh khong SL/TP:                 |
//|   Vao: nen D1 vua dong co Close > SMA(200) va RSI(4) < 25.        |
//|   Thoat: nen D1 vua dong co RSI(4) > 55.                         |
//| Lenh dat o dau nen D1 moi (~ gia dong cua nen tin hieu).         |
//| Chi chay Strategy Tester / DEMO. Khong dung tai khoan that.      |
//+------------------------------------------------------------------+
#property copyright "brain2"
#property version   "1.00"
#property strict
#include <Trade\Trade.mqh>

input int    InpRsiPeriod   = 4;        // chu ky RSI (Wilder, gia dong cua)
input double InpRsiVao      = 25.0;     // vao khi RSI nen vua dong < nguong nay
input double InpRsiThoat    = 55.0;     // thoat khi RSI nen vua dong > nguong nay
input bool   InpDungMA      = true;     // true: chi vao khi Close nen vua dong > SMA (luat goc)
input int    InpMaPeriod    = 200;      // chu ky SMA loc xu huong
input int    InpMaxHold     = 0;        // >0: thoat sau toi da N nen D1 (0 = tat, luat goc)
input double InpStopPct     = 0.0;      // >0: stop tham hoa, % duoi gia vao (0 = tat, luat goc)
input double InpDanhNghia   = 10000.0;  // gia tri danh nghia moi lenh (USD), lot = DanhNghia / (gia * contract)
input double InpLotCoDinh   = 0.0;      // >0: dung lot co dinh thay cho danh nghia
input long   InpMagic       = 20261240; // magic (de xuat: US500m 20261240, XAUUSDm 20261241)
input bool   InpDemoOnly    = true;     // true: tu choi neu khong phai DEMO (Strategy Tester van chay)
input int    InpDeviation   = 50;       // truot toi da (diem)

CTrade   trade;
datetime g_lastBar  = 0;
int      g_hMA      = INVALID_HANDLE;
int      g_hRSI     = INVALID_HANDLE;
int      g_barsHeld = 0;
int      g_viec     = 0;   // 0 = khong co viec, 1 = can mua, 2 = can dong
double   g_rsi1     = 0.0;

int OnInit()
{
   if(InpDemoOnly && !MQLInfoInteger(MQL_TESTER) && AccountInfoInteger(ACCOUNT_TRADE_MODE) != ACCOUNT_TRADE_MODE_DEMO)
   { Print("BRAIN_CONNORS_RSI25: TU CHOI - khong phai tai khoan demo"); return INIT_FAILED; }
   if(InpRsiPeriod < 2 || InpMaPeriod < 2 || InpRsiVao >= InpRsiThoat)
   { Print("BRAIN_CONNORS_RSI25: tham so sai"); return INIT_PARAMETERS_INCORRECT; }
   trade.SetExpertMagicNumber(InpMagic);
   trade.SetDeviationInPoints(InpDeviation);
   trade.SetTypeFillingBySymbol(_Symbol);
   g_hMA  = iMA(_Symbol, PERIOD_D1, InpMaPeriod, 0, MODE_SMA, PRICE_CLOSE);
   g_hRSI = iRSI(_Symbol, PERIOD_D1, InpRsiPeriod, PRICE_CLOSE);
   if(g_hMA == INVALID_HANDLE || g_hRSI == INVALID_HANDLE) return INIT_FAILED;
   PrintFormat("BRAIN_CONNORS_RSI25 v1.00 %s magic=%I64d RSI(%d) vao<%.1f thoat>%.1f MA%d=%s hold=%d stop=%.2f%%",
               _Symbol, InpMagic, InpRsiPeriod, InpRsiVao, InpRsiThoat, InpMaPeriod, (InpDungMA ? "on" : "off"), InpMaxHold, InpStopPct);
   return INIT_SUCCEEDED;
}

void OnDeinit(const int reason)
{
   if(g_hMA  != INVALID_HANDLE) IndicatorRelease(g_hMA);
   if(g_hRSI != INVALID_HANDLE) IndicatorRelease(g_hRSI);
}

bool CoVitri(ulong &ticket)
{
   for(int i = PositionsTotal() - 1; i >= 0; i--)
   {
      ulong t = PositionGetTicket(i);
      if(t == 0) continue;
      if(PositionGetString(POSITION_SYMBOL) == _Symbol && PositionGetInteger(POSITION_MAGIC) == InpMagic)
      { ticket = t; return true; }
   }
   return false;
}

double TinhLot()
{
   double step = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_STEP);
   double vmin = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_MIN);
   double vmax = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_MAX);
   double lot  = InpLotCoDinh;
   if(lot <= 0.0)
   {
      double cs = SymbolInfoDouble(_Symbol, SYMBOL_TRADE_CONTRACT_SIZE);
      double px = SymbolInfoDouble(_Symbol, SYMBOL_ASK);
      if(px <= 0 || cs <= 0 || step <= 0) return 0.0;
      lot = InpDanhNghia / (px * cs);
   }
   lot = MathFloor(lot / step) * step;
   lot = MathMax(vmin, MathMin(vmax, lot));
   return NormalizeDouble(lot, 2);
}

void OnTick()
{
   datetime bar0 = iTime(_Symbol, PERIOD_D1, 0);
   if(bar0 != g_lastBar)
   {
      // Nen D1 moi mo: nen [1] la nen vua dong -> quyet dinh viec cua ngay.
      double rsi[1] = {0.0}, ma[1] = {0.0};
      if(Bars(_Symbol, PERIOD_D1) < InpMaPeriod + 5) { g_lastBar = bar0; return; }
      if(CopyBuffer(g_hRSI, 0, 1, 1, rsi) != 1) return;               // chi bao chua san sang: thu lai tick sau
      if(InpDungMA && CopyBuffer(g_hMA, 0, 1, 1, ma) != 1) return;
      g_lastBar = bar0;
      g_viec = 0;
      g_rsi1 = rsi[0];
      double c1 = iClose(_Symbol, PERIOD_D1, 1);
      ulong tk;
      if(CoVitri(tk))
      {
         g_barsHeld++;
         if(g_rsi1 > InpRsiThoat || (InpMaxHold > 0 && g_barsHeld >= InpMaxHold)) g_viec = 2;
      }
      else
      {
         g_barsHeld = 0;
         bool xuHuong = (!InpDungMA) || (c1 > ma[0]);
         if(xuHuong && g_rsi1 < InpRsiVao) g_viec = 1;
      }
   }

   if(g_viec == 0) return;
   ulong tk2;
   if(g_viec == 2)
   {
      if(!CoVitri(tk2)) { g_viec = 0; return; }
      if(trade.PositionClose(tk2))
      {
         PrintFormat("BRAIN_CONNORS_RSI25 THOAT %s RSI=%.2f giu=%d nen", _Symbol, g_rsi1, g_barsHeld);
         g_barsHeld = 0; g_viec = 0;
      }
   }
   else if(g_viec == 1)
   {
      if(CoVitri(tk2)) { g_viec = 0; return; }
      double lot = TinhLot();
      if(lot <= 0.0) return;
      double sl = 0.0;
      if(InpStopPct > 0.0)
      {
         double ask = SymbolInfoDouble(_Symbol, SYMBOL_ASK);
         sl = NormalizeDouble(ask * (1.0 - InpStopPct / 100.0), (int)SymbolInfoInteger(_Symbol, SYMBOL_DIGITS));
      }
      if(trade.Buy(lot, _Symbol, 0.0, sl, 0.0, "RSI25"))
      {
         PrintFormat("BRAIN_CONNORS_RSI25 VAO %s lot=%.2f RSI=%.2f sl=%.5f", _Symbol, lot, g_rsi1, sl);
         g_barsHeld = 0; g_viec = 0;
      }
   }
}
//+------------------------------------------------------------------+
