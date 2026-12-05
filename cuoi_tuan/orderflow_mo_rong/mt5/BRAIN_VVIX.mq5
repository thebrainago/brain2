//+------------------------------------------------------------------+
//| BRAIN_VVIX.mq5 - mua chi so sau ngay "so hai" (VVIX cao)           |
//| Doc file CSV (ngay,VVIX dong cua CBOE) trong MQL5\Files.           |
//| Moi ngay server luc InpGioVao:InpPhutVao: lay VVIX phien My gan    |
//| nhat truoc ngay hom nay; neu >= InpNguong -> mua, giu InpNgayGiu    |
//| ngay (gia han neu tin hieu lap lai). Chi DEMO khi InpDemoOnly.      |
//| Can cap nhat CSV hang ngay sau 16:15 ET (CBOE VVIX_History.csv).   |
//+------------------------------------------------------------------+
#property strict
#property tester_file "brain_vvix.csv"
#include <Trade\Trade.mqh>
input string InpFile       = "brain_vvix.csv";
input double InpNguong     = 120.77;   // phan vi 90% VVIX giai doan IS 2016-2023
input int    InpNgayGiu    = 1;
input int    InpGioVao     = 0;
input int    InpPhutVao    = 5;
input int    InpTuoiToiDa  = 4;        // so ngay toi da du lieu VVIX duoc phep cu (bo qua neu cu hon)
input double InpDanhNghia  = 10000.0;
input double InpLotCoDinh  = 0.0;
input long   InpMagic      = 20261232;
input bool   InpDemoOnly   = true;
input int    InpDeviation  = 50;
CTrade tr; datetime dts[]; double vals[]; int nrow=0; datetime lastDay=0, holdUntil=0;
bool LoadCsv()
{
   int h=FileOpen(InpFile,FILE_READ|FILE_CSV|FILE_ANSI,','); if(h==INVALID_HANDLE){ Print("BRAIN_VVIX: khong mo duoc ",InpFile); return false; }
   nrow=0; ArrayResize(dts,0); ArrayResize(vals,0);
   while(!FileIsEnding(h)){ string s=FileReadString(h); if(FileIsEnding(h) && s=="") break; string v=FileReadString(h);
      datetime t=StringToTime(s); if(t<=0) continue; ArrayResize(dts,nrow+1); ArrayResize(vals,nrow+1); dts[nrow]=t; vals[nrow]=StringToDouble(v); nrow++; }
   FileClose(h); Print("BRAIN_VVIX: nap ",nrow," dong"); return nrow>0;
}
int OnInit()
{
   if(InpDemoOnly && AccountInfoInteger(ACCOUNT_TRADE_MODE)!=ACCOUNT_TRADE_MODE_DEMO && !MQLInfoInteger(MQL_TESTER))
   { Print("BRAIN_VVIX TU CHOI: khong phai tai khoan DEMO"); return INIT_FAILED; }
   tr.SetExpertMagicNumber(InpMagic); tr.SetDeviationInPoints(InpDeviation);
   return LoadCsv()?INIT_SUCCEEDED:INIT_FAILED;
}
double SignalFor(datetime day,datetime &src)   // VVIX ngay gan nhat < day
{
   for(int i=nrow-1;i>=0;i--) if(dts[i]<day){ src=dts[i]; return vals[i]; }
   src=0; return 0;
}
bool HasPos(){ for(int i=PositionsTotal()-1;i>=0;i--){ ulong t=PositionGetTicket(i); if(t==0) continue;
   if(PositionGetString(POSITION_SYMBOL)==_Symbol && PositionGetInteger(POSITION_MAGIC)==InpMagic) return true; } return false; }
void CloseAll(){ for(int i=PositionsTotal()-1;i>=0;i--){ ulong t=PositionGetTicket(i); if(t==0) continue;
   if(PositionGetString(POSITION_SYMBOL)==_Symbol && PositionGetInteger(POSITION_MAGIC)==InpMagic) tr.PositionClose(t); } }
double Lot()
{
   double v=InpLotCoDinh;
   if(v<=0){ double p=SymbolInfoDouble(_Symbol,SYMBOL_ASK), cs=SymbolInfoDouble(_Symbol,SYMBOL_TRADE_CONTRACT_SIZE); v=InpDanhNghia/(p*cs); }
   double st=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_STEP), mn=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_MIN), mx=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_MAX);
   v=MathFloor(v/st)*st; return MathMax(mn,MathMin(mx,v));
}
void OnTick()
{
   datetime now=TimeCurrent(); MqlDateTime d; TimeToStruct(now,d);
   datetime day=now-(now%86400);
   if(day==lastDay || (d.hour*60+d.min)<(InpGioVao*60+InpPhutVao)) return;
   lastDay=day;
   if(!MQLInfoInteger(MQL_TESTER)) LoadCsv();
   datetime src; double v=SignalFor(day,src);
   bool sig = (src>0 && (day-src)<=InpTuoiToiDa*86400 && v>=InpNguong);
   bool has=HasPos();
   if(has && now>=holdUntil && !sig) { CloseAll(); has=false; }
   if(sig)
   {
      holdUntil=day+InpGioVao*3600+InpPhutVao*60+InpNgayGiu*86400-60;
      if(!has) tr.Buy(Lot(),_Symbol,0,0,0,"BRAIN_VVIX "+DoubleToString(v,1));
   }
}
