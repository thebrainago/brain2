# Du lieu ngoai: VIX (CBOE), COT phan tach (CFTC) cho vang/bac/dau WTI, FOMC
import zipfile, glob, numpy as np, pandas as pd
EXT='/workspace/brain2-task/mr/ext'
def vix():
    v=pd.read_csv(f'{EXT}/VIX_History.csv'); v.index=pd.to_datetime(v.DATE,format='%m/%d/%Y'); return v.CLOSE
def cot():
    out=[]
    for f in sorted(glob.glob(f'{EXT}/cot_*.zip')):
        z=zipfile.ZipFile(f); d=pd.read_csv(z.open(z.namelist()[0]),low_memory=False)
        out.append(d[['Market_and_Exchange_Names','Report_Date_as_YYYY-MM-DD','Open_Interest_All','M_Money_Positions_Long_All','M_Money_Positions_Short_All','Prod_Merc_Positions_Long_All','Prod_Merc_Positions_Short_All']])
    d=pd.concat(out); d['t']=pd.to_datetime(d['Report_Date_as_YYYY-MM-DD'])
    res={}
    for k,pat in (('XAU','^GOLD - COMMODITY EXCHANGE'),('XAG','^SILVER - COMMODITY EXCHANGE'),('OIL','^(CRUDE OIL, LIGHT SWEET|WTI-PHYSICAL) - NEW YORK MERCANTILE')):
        x=d[d.Market_and_Exchange_Names.str.contains(pat,regex=True)].drop_duplicates('t').set_index('t').sort_index()
        mm=(x.M_Money_Positions_Long_All-x.M_Money_Positions_Short_All)/x.Open_Interest_All
        # so lieu thu Ba, cong bo thu Sau -> dung tu ngay giao dich thu Hai ke tiep (+6 ngay)
        mm.index=mm.index+pd.Timedelta(days=6); res[k]=mm
    return res
if __name__=='__main__':
    print(vix().tail(2)); c=cot()
    for k,v in c.items(): print(k,len(v),v.index.min().date(),v.index.max().date(),round(v.iloc[-1],3))
