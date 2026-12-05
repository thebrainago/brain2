//+------------------------------------------------------------------+
//| BRAIN_IBS_R6b.mq5 - IBS R6 (v1.01: them InpExitMode): mua khi IBS < 0,2, thoat khi dong cua |
//| cao hon dinh ngay hom truoc (toi da InpMaxHold ngay).            |
//| Khung D1, chi mua, 1 lenh, khong SL. Co cong tat loc MA200.      |
//| Chi chay Strategy Tester / DEMO. Khong dung tai khoan that.      |
//+------------------------------------------------------------------+
#property copyright "brain2"
#property version   "1.02"
#property strict
#include <Trade\Trade.mqh>

input double InpIbsMax      = 0.20;     // vao khi IBS (nen D1 vua dong) < nguong nay
input bool   InpDungMA200   = false;    // true: chi vao khi dong cua nen vua dong > SMA200
input int    InpMaPeriod    = 200;      // chu ky SMA
input int    InpMaxHold     = 10;       // so ngay giu toi da
input int    InpExitMode    = 0;        // 0: thoat khi dong cua > dinh hom truoc (goc); 1: thoat khi dong cua > dong cua hom truoc (nen tang dau tien)
input double InpDanhNghia   = 10000.0;  // gia tri danh nghia moi lenh (USD), lot = DanhNghia / (gia * contract)
input double InpLotCoDinh   = 0.0;      // >0: dung lot co dinh thay cho danh nghia
input long   InpMagic       = 20261205; // magic
input bool   InpDemoOnly    = true;     // true: OnInit tu choi neu khong phai tai khoan DEMO
input int    InpDeviation   = 50;       // truot toi da (diem)

CTrade   trade;
datetime g_lastBar = 0;
int      g_hMA     = INVALID_HANDLE;
int      g_barsHeld = 0;

int OnInit()
{
   if(InpDemoOnly && AccountInfoInteger(ACCOUNT_TRADE_MODE) != ACCOUNT_TRADE_MODE_DEMO){ Print("BRAIN_IBS_R6b: TU CHOI - khong phai tai khoan demo"); return INIT_FAILED; }
   trade.SetExpertMagicNumber(InpMagic);
   trade.SetDeviationInPoints(InpDeviation);
   trade.SetTypeFillingBySymbol(_Symbol);
   g_hMA = iMA(_Symbol, PERIOD_D1, InpMaPeriod, 0, MODE_SMA, PRICE_CLOSE);
   if(g_hMA == INVALID_HANDLE) return INIT_FAILED;
   return INIT_SUCCEEDED;
}

void OnDeinit(const int reason){ if(g_hMA != INVALID_HANDLE) IndicatorRelease(g_hMA); }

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
      if(px <= 0 || cs <= 0) return 0.0;
      lot = InpDanhNghia / (px * cs);
   }
   lot = MathFloor(lot / step) * step;
   lot = MathMax(vmin, MathMin(vmax, lot));
   return NormalizeDouble(lot, 2);
}

// 0 = khong co viec, 1 = can mua, 2 = can dong. Thi truong CFD co the dong cua luc 00:00 gio server
// (nen D1 moi mo), nen lenh duoc thu lai moi tick trong ngay cho den khi khop.
int g_viec = 0;

void OnTick()
{
   datetime bar0 = iTime(_Symbol, PERIOD_D1, 0);
   if(bar0 != g_lastBar)
   {
      // Nen D1 moi mo: nen [1] la nen vua dong -> quyet dinh viec cua ngay.
      g_lastBar = bar0;
      g_viec = 0;
      if(Bars(_Symbol, PERIOD_D1) < InpMaPeriod + 5) return;

      double h1 = iHigh(_Symbol, PERIOD_D1, 1), l1 = iLow(_Symbol, PERIOD_D1, 1), c1 = iClose(_Symbol, PERIOD_D1, 1);
      double h2 = iHigh(_Symbol, PERIOD_D1, 2), c2 = iClose(_Symbol, PERIOD_D1, 2);
      ulong tk;
      if(CoVitri(tk))
      {
         g_barsHeld++;
         // Thoat: dong cua nen vua dong > dinh nen truoc do, hoac het so ngay giu toi da.
         bool up = (InpExitMode == 1) ? (c1 > c2) : (c1 > h2);
         if(up || g_barsHeld >= InpMaxHold) g_viec = 2;
      }
      else
      {
         g_barsHeld = 0;
         double rg = h1 - l1;
         if(rg > 0.0 && (c1 - l1) / rg < InpIbsMax)
         {
            bool ok = true;
            if(InpDungMA200)
            {
               double ma[1];
               ok = (CopyBuffer(g_hMA, 0, 1, 1, ma) == 1 && c1 > ma[0]);
            }
            if(ok) g_viec = 1;
         }
      }
   }

   if(g_viec == 0) return;
   ulong tk2;
   if(g_viec == 2)
   {
      if(!CoVitri(tk2)) { g_viec = 0; return; }
      if(trade.PositionClose(tk2)) { g_barsHeld = 0; g_viec = 0; }
   }
   else if(g_viec == 1)
   {
      if(CoVitri(tk2)) { g_viec = 0; return; }
      double lot = TinhLot();
      if(lot <= 0.0) return;
      if(trade.Buy(lot, _Symbol, 0.0, 0.0, 0.0, "IBS_R6")) { g_barsHeld = 0; g_viec = 0; }
   }
}
//+------------------------------------------------------------------+
