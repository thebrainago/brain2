//+------------------------------------------------------------------+
//| BRAIN_DOW.mq5 - mua theo ngay trong tuan (mac dinh: thu Hai)       |
//| Vao lenh mua khi gio server = InpGioVao cua ngay InpThu,           |
//| dong sau InpGioGiu gio. Lot = DanhNghia / (gia * contract).        |
//| Chi chay tren tai khoan DEMO khi InpDemoOnly = true.               |
//+------------------------------------------------------------------+
#property strict
#include <Trade\Trade.mqh>
input int    InpThu        = 1;        // 0=CN,1=T2,...,5=T6 (theo gio server)
input int    InpGioVao     = 0;        // gio server vao lenh (0 = dau ngay)
input int    InpPhutVao    = 5;        // phut vao lenh
input int    InpGioGiu     = 24;       // so gio giu lenh
input double InpDanhNghia  = 10000.0;  // danh nghia moi lenh (USD)
input double InpLotCoDinh  = 0.0;      // >0: lot co dinh
input long   InpMagic      = 20261230; // magic
input bool   InpDemoOnly   = true;     // tu choi neu khong phai tai khoan DEMO
input int    InpDeviation  = 50;
CTrade tr; datetime lastEntryDay=0;
int OnInit()
{
   if(InpDemoOnly && AccountInfoInteger(ACCOUNT_TRADE_MODE)!=ACCOUNT_TRADE_MODE_DEMO && !MQLInfoInteger(MQL_TESTER))
   { Print("BRAIN_DOW TU CHOI: khong phai tai khoan DEMO"); return INIT_FAILED; }
   tr.SetExpertMagicNumber(InpMagic); tr.SetDeviationInPoints(InpDeviation); return INIT_SUCCEEDED;
}
bool HasPos(datetime &opent)
{
   for(int i=PositionsTotal()-1;i>=0;i--){ ulong t=PositionGetTicket(i); if(t==0) continue;
      if(PositionGetString(POSITION_SYMBOL)==_Symbol && PositionGetInteger(POSITION_MAGIC)==InpMagic){ opent=(datetime)PositionGetInteger(POSITION_TIME); return true; } }
   return false;
}
double Lot()
{
   double v=InpLotCoDinh;
   if(v<=0){ double p=SymbolInfoDouble(_Symbol,SYMBOL_ASK), cs=SymbolInfoDouble(_Symbol,SYMBOL_TRADE_CONTRACT_SIZE); v=InpDanhNghia/(p*cs); }
   double st=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_STEP), mn=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_MIN), mx=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_MAX);
   v=MathFloor(v/st)*st; return MathMax(mn,MathMin(mx,v));
}
void OnTick()
{
   datetime now=TimeCurrent(), ot; MqlDateTime d; TimeToStruct(now,d);
   if(HasPos(ot))
   {
      if(now-ot>=InpGioGiu*3600)
         for(int i=PositionsTotal()-1;i>=0;i--){ ulong t=PositionGetTicket(i); if(t==0) continue;
            if(PositionGetString(POSITION_SYMBOL)==_Symbol && PositionGetInteger(POSITION_MAGIC)==InpMagic) tr.PositionClose(t); }
      return;
   }
   datetime day=now-(now%86400);
   if(d.day_of_week==InpThu && (d.hour*60+d.min)>=(InpGioVao*60+InpPhutVao) && day!=lastEntryDay)
   {
      if(tr.Buy(Lot(),_Symbol,0,0,0,"BRAIN_DOW")) lastEntryDay=day;
   }
}
