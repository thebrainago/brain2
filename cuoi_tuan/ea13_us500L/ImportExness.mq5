//+------------------------------------------------------------------+
//| ImportExness.mq5 - tao custom symbol tu tick Exness cong khai     |
//| File nhi phan MQL5\Files\exness\<SYM>_<YYYY>_<MM>.bin            |
//| (int64 time_msc UTC, double bid, double ask)                     |
//+------------------------------------------------------------------+
#property script_show_inputs
#property strict
input string InpSrc     = "US500m";      // ten goc trong file
input string InpCustom  = "US500m_EX";   // ten custom symbol
input int    InpDigits  = 2;
input double InpContract= 1.0;           // US500m: 1; XAUUSDm: 100
input double InpVolMin  = 0.01;
input double InpVolStep = 0.01;
input double InpSwapLong = -1.31;        // USD / lot / ngay (giong XM, Exness that chua biet)
input double InpSwapShort= -1.0;
input bool   InpRatesFirst = true;       // nap M1 lich su (<SYM>_rates.bin) truoc, de co du EMA/ATR khoi dong
input int    InpY0=2025, InpM0=8, InpY1=2026, InpM1=11;
struct ExT { long msc; double bid; double ask; };
void OnStart()
{
   if(!SymbolInfoInteger(InpCustom,SYMBOL_CUSTOM))
   {
      if(!CustomSymbolCreate(InpCustom,"Custom\\Exness")) { Print("CREATE FAIL ",GetLastError()); return; }
   }
   CustomSymbolSetInteger(InpCustom,SYMBOL_DIGITS,InpDigits);
   CustomSymbolSetDouble(InpCustom,SYMBOL_POINT,MathPow(10,-InpDigits));
   CustomSymbolSetDouble(InpCustom,SYMBOL_TRADE_TICK_SIZE,MathPow(10,-InpDigits));
   CustomSymbolSetDouble(InpCustom,SYMBOL_TRADE_TICK_VALUE,InpContract*MathPow(10,-InpDigits));
   CustomSymbolSetDouble(InpCustom,SYMBOL_TRADE_CONTRACT_SIZE,InpContract);
   CustomSymbolSetDouble(InpCustom,SYMBOL_VOLUME_MIN,InpVolMin);
   CustomSymbolSetDouble(InpCustom,SYMBOL_VOLUME_STEP,InpVolStep);
   CustomSymbolSetDouble(InpCustom,SYMBOL_VOLUME_MAX,1000);
   CustomSymbolSetInteger(InpCustom,SYMBOL_TRADE_CALC_MODE,SYMBOL_CALC_MODE_CFDLEVERAGE);
   CustomSymbolSetInteger(InpCustom,SYMBOL_TRADE_MODE,SYMBOL_TRADE_MODE_FULL);
   CustomSymbolSetInteger(InpCustom,SYMBOL_FILLING_MODE,SYMBOL_FILLING_FOK|SYMBOL_FILLING_IOC);
   CustomSymbolSetInteger(InpCustom,SYMBOL_ORDER_MODE,127);
   CustomSymbolSetString(InpCustom,SYMBOL_CURRENCY_BASE,"USD");
   CustomSymbolSetString(InpCustom,SYMBOL_CURRENCY_PROFIT,"USD");
   CustomSymbolSetString(InpCustom,SYMBOL_CURRENCY_MARGIN,"USD");
   CustomSymbolSetInteger(InpCustom,SYMBOL_SWAP_MODE,SYMBOL_SWAP_MODE_CURRENCY_DEPOSIT);
   CustomSymbolSetDouble(InpCustom,SYMBOL_SWAP_LONG,InpSwapLong);
   CustomSymbolSetDouble(InpCustom,SYMBOL_SWAP_SHORT,InpSwapShort);
   CustomSymbolSetInteger(InpCustom,SYMBOL_SWAP_ROLLOVER3DAYS,WEDNESDAY);
   CustomSymbolSetInteger(InpCustom,SYMBOL_SPREAD_FLOAT,true);
   for(int d=0; d<7; d++) { CustomSymbolSetSessionQuote(InpCustom,(ENUM_DAY_OF_WEEK)d,0,0,86400); CustomSymbolSetSessionTrade(InpCustom,(ENUM_DAY_OF_WEEK)d,0,0,86400); }
   SymbolSelect(InpCustom,true);
   if(InpRatesFirst)
   {
      int hr=FileOpen(StringFormat("exness\\%s_rates.bin",InpSrc),FILE_READ|FILE_BIN|FILE_SHARE_READ);
      if(hr!=INVALID_HANDLE)
      {
         int nb=(int)(FileSize(hr)/48); MqlRates rr[]; ArrayResize(rr,nb);
         for(int i=0;i<nb;i++){ rr[i].time=(datetime)FileReadLong(hr); rr[i].open=FileReadDouble(hr); rr[i].high=FileReadDouble(hr); rr[i].low=FileReadDouble(hr); rr[i].close=FileReadDouble(hr); rr[i].tick_volume=FileReadLong(hr); rr[i].spread=0; rr[i].real_volume=0; }
         FileClose(hr); int rc=CustomRatesUpdate(InpCustom,rr); PrintFormat("IMPORT rates %s: %d bars, ghi %d err %d",InpCustom,nb,rc,GetLastError());
      } else Print("IMPORT thieu file rates");
   }
   long total=0;
   for(int y=InpY0; y<=InpY1; y++) for(int m=(y==InpY0?InpM0:1); m<=(y==InpY1?InpM1:12); m++)
   {
      string fn=StringFormat("exness\\%s_%d_%02d.bin",InpSrc,y,m);
      int h=FileOpen(fn,FILE_READ|FILE_BIN|FILE_SHARE_READ);
      if(h==INVALID_HANDLE){ Print("thieu file ",fn," err ",GetLastError()); continue; }
      int n=(int)(FileSize(h)/24); ExT a[]; ArrayResize(a,n); int got=(int)FileReadArray(h,a,0,n); FileClose(h);
      MqlTick t[]; ArrayResize(t,got);
      for(int i=0;i<got;i++){ t[i].time=(datetime)(a[i].msc/1000); t[i].time_msc=a[i].msc; t[i].bid=a[i].bid; t[i].ask=a[i].ask; t[i].last=0; t[i].volume=0; t[i].volume_real=0; t[i].flags=TICK_FLAG_BID|TICK_FLAG_ASK; }
      long from=a[0].msc, to=a[got-1].msc;
      int r=CustomTicksReplace(InpCustom,from,to,t);
      total+=r; PrintFormat("IMPORT %s %d-%02d: doc %d, ghi %d",InpCustom,y,m,got,r);
   }
   PrintFormat("IMPORT DONE %s tong %I64d tick",InpCustom,total);
   TerminalClose(0);
}

