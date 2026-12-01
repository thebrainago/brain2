# -*- coding: utf-8 -*-
"""Gộp 12 hệ sách Cân bằng 29/11 trên MỘT dòng thời gian (mark-to-market M1).
Nguồn lệnh: deals MT5 100% real ticks (XM, GOLD.i# / US500Cash#) từng hệ, nhánh grok/scenarios-v3,
grok_systems/v3/r4/deals. Scale lot tuyến tính y như 29/11: USD = lợi_nhuận_deal * lot_cent / lot_chạy / 100.
Giá M1 để tính lãi/lỗ thả nổi: HistData M1 (đến 09/10/2026) + Dukascopy BID M1 (từ 01/10/2026),
hiệu chỉnh basis theo giá khớp của chính các deal (trung vị trượt). Không có bar XM gốc trên máy box.
"""
import os, sys, glob, lzma, struct, json, itertools
import numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__))
DEALS=os.environ.get('DEALS', os.path.join(HERE,'deals'))
DUKA=os.environ.get('DUKA','/workspace/gop2911/duka')
HD={'XAU':'/workspace/quet_intraday/dot3/m1/xauusd.parquet','US500':'/workspace/quet_intraday/dot3/m1/spxusd.parquet'}
DK={'XAU':'XAUUSD','US500':'USA500IDXUSD'}
PV={'XAU':100.0,'US500':1.0}
SPR={'XAU':0.25,'US500':0.6}   # spread giả định (giá) để tính bên mua lại của lệnh bán
# hệ: (file deals, lot chạy MT5, lot cent sách Cân bằng)
SYS={'g2':('v5_G30_g2_003',.03,.02),'x1':('v5_G30_x1_004',.04,.01),'xs2':('v5_G30_xs2_095',.95,.06),
     'xs4':('v6_xs4_03',.3,.05),'xs6':('v6_xs6_03',.3,.05),'xs7':('v6_xs7_03',.3,.08),'xs10':('v7_xs10_03',.3,.08),
     'u13':('v5_n_u13_30',3.0,1.11),'u12':('v5_n_u12_30',3.0,.86),'u2':('v5_G30_u2_03',.3,.70),
     'up1':('v7_up1_20',2.0,.94),'up2':('v7_up2_20',2.0,1.07)}
def asset(k): return 'US500' if k.startswith('u') else 'XAU'
def scale(k): f,l0,l=SYS[k]; return l/l0/100.0

def load_deals(k):
    d=pd.read_csv(os.path.join(DEALS,SYS[k][0]+'.csv'))
    t=pd.to_datetime(d.time,format='%Y.%m.%d %H:%M:%S').dt.tz_localize('Europe/Athens',ambiguous=False,nonexistent='shift_forward').dt.tz_convert('UTC').dt.tz_localize(None)
    d['t']=t; d['net']=d.profit+d.swap+d.comm; return d

EXG=os.environ.get('EXG','/workspace/gop2911/xauusdc_m1_exness.csv')
def load_bars(a):
    """XAU: HistData M1 đến 30/09 + Exness XAUUSDc M1 (giờ server UTC) từ 01/10.
       US500: HistData M1 đến 30/09 + Dukascopy USA500IDXUSD BID M1 (UTC) từ 01/10."""
    h=pd.read_parquet(HD[a])[['open','high','low','close']]
    h.index=h.index-pd.Timedelta(hours=1)   # HistData (EST cố định +5) lệch 1h so với UTC trong mùa EDT; kiểm bằng giá deal: 99,6% deal nằm trong nến
    h=h.loc['2026-05-25':'2026-09-30 23:59']
    if a=='XAU':
        e=pd.read_csv(EXG); e.index=pd.to_datetime(e.t,unit='s'); k=e[['open','high','low','close']]
    else:
        rows=[]
        for f in sorted(glob.glob(os.path.join(DUKA,DK[a]+'_*.bi5'))):
            y,m,dd=os.path.basename(f)[:-4].split('_')[-3:]
            day=pd.Timestamp(int(y),int(m)+1,int(dd)); b=lzma.decompress(open(f,'rb').read())
            for i in range(0,len(b),24):
                s,o,c,l,hh,v=struct.unpack('>iiiiif',b[i:i+24])
                if v>0: rows.append((day+pd.Timedelta(seconds=s),o/1e3,hh/1e3,l/1e3,c/1e3))
        k=pd.DataFrame(rows,columns=['t','open','high','low','close']).set_index('t')
    k=k.loc['2026-10-01':]
    D=pd.concat([h,k]).sort_index(); D=D[~D.index.duplicated(keep='last')]
    return D

def basis(a,D,deals_list,shift):
    """basis = giá deal XM - giá giữa nến nguồn ngoài, trung vị trượt 50 deal."""
    rec=[]
    ix=D.index.values
    for d in deals_list:
        tt=(d.t+pd.Timedelta(hours=shift)).values; j=np.searchsorted(ix,tt,side='right')-1
        ok=(j>=0)&((tt-ix[np.clip(j,0,None)])<np.timedelta64(120,'s'))
        mid=(D.high.values[j]+D.low.values[j])/2
        rec.append(pd.DataFrame({'t':d.t.values[ok],'b':(d.price.values-mid)[ok],
              'inr':((d.price.values>=D.low.values[j]-SPR[a]-2)&(d.price.values<=D.high.values[j]+SPR[a]+2))[ok]}))
    r=pd.concat(rec).sort_values('t').drop_duplicates('t')
    return r

def system_curve(k,D,bser):
    """Đường vốn theo nến M1 (USD sách cent): ec = equity giá đóng nến, ew = equity xấu nhất trong nến, bal = số dư."""
    a=asset(k); pv=PV[a]; d=load_deals(k); sc=scale(k)
    ix=D.index; n=len(ix); H=D.high.values; L=D.low.values; C=D.close.values
    b=bser.reindex(ix,method='ffill').bfill().values; sp=SPR[a]
    bi=np.searchsorted(ix.values,d.t.values,side='right')-1
    ec=np.zeros(n); ew=np.zeros(n); bl=np.zeros(n)
    def fl(s,e,st):
        A,B,Cc,Dd=st; hb=H[s:e]+b[s:e]; lb=L[s:e]+b[s:e]; cb=C[s:e]+b[s:e]
        return pv*(A*lb-B+Dd-Cc*(hb+sp)), pv*(A*cb-B+Dd-Cc*(cb+sp))
    st=(0.,0.,0.,0.); bal=0.; prev=0
    ev=list(zip(bi,d.type,d.dir,d.vol,d.price,d.profit,d.net))+[(n,None,None,0,0,0,0)]
    for j,tp,dr,vol,price,prof,net in ev:
        j=int(max(0,min(j,n)))
        if j>prev:
            w,c=fl(prev,j,st); ew[prev:j]=bal+w; ec[prev:j]=bal+c; bl[prev:j]=bal; prev=j
        if tp is None: break
        A,B,Cc,Dd=st
        if dr=='in':
            if tp=='buy': A+=vol; B+=vol*price
            else: Cc+=vol; Dd+=vol*price
        else:
            if tp=='sell': e=price-prof/(vol*pv); A-=vol; B-=vol*e
            else: e=price+prof/(vol*pv); Cc-=vol; Dd-=vol*e
        st=(max(A,0.),B if A>1e-9 else 0.,max(Cc,0.),Dd if Cc>1e-9 else 0.); bal+=net
        if j<n:
            w1,c1=fl(j,j+1,st); ew[j]=min(ew[j],bal+w1[0]) if prev>j else bal+w1[0]
    return pd.DataFrame({'ec':ec*sc,'ew':ew*sc,'bal':bl*sc},index=ix), d

def dd_stats(ec,ew,idx):
    pk=np.maximum.accumulate(ec); ddv=pk-ew; i=int(ddv.argmax())
    return float(ddv.max()), idx[i]

def trade_stats(d,sc):
    o=d[d.dir=='out']; p=o.net*sc   # mỗi deal ra = một lệnh đóng (giỏ đóng nhiều deal)
    gp=p[p>0].sum(); gl=-p[p<0].sum()
    return dict(so_lenh_dong=int(len(o)),so_lenh_vao=int((d.dir=='in').sum()),pf=float(gp/gl) if gl>0 else float('inf'),tb_lenh=float(p.mean()),thang=float((p>0).mean()))

def basis_series(a,D,ks):
    r=basis(a,D,[load_deals(k) for k in ks],0)
    s=r.set_index('t').b.rolling(51,center=True,min_periods=5).median()
    return s, float(r.inr.mean()), r

def main(out=None):
    out=out or os.path.join(HERE,'ket_qua'); os.makedirs(out,exist_ok=True)
    G=[k for k in SYS if asset(k)=='XAU']; U=[k for k in SYS if asset(k)=='US500']
    cur={}; deals={}; info={}
    for a,ks in (('XAU',G),('US500',U)):
        D=load_bars(a); bs,inr,r=basis_series(a,D,ks)
        info[a]=dict(bars=len(D),bar_from=str(D.index[0]),bar_to=str(D.index[-1]),deal_in_bar_range=inr,basis_p05_p50_p95=[float(x) for x in r.b.quantile([.05,.5,.95])])
        for k in ks: cur[k],deals[k]=system_curve(k,D,bs)
    idx=cur[G[0]].index
    for k in U: idx=idx.union(cur[k].index)
    EC={k:c.ec.reindex(idx).ffill().fillna(0) for k,c in cur.items()}
    EW={k:c.ew.reindex(idx).ffill().fillna(0) for k,c in cur.items()}
    ECv=np.vstack([EC[k].values for k in SYS]); EWv=np.vstack([EW[k].values for k in SYS]); K=list(SYS)
    def combo(ks):
        ii=[K.index(k) for k in ks]; ec=ECv[ii].sum(0); ew=EWv[ii].sum(0); dd,t=dd_stats(ec,ew,idx); return ec,ew,dd,t
    # A) từng hệ
    rows=[]
    for k in SYS:
        c=cur[k]; dd,t=dd_stats(c.ec.values,c.ew.values,c.index); ts=trade_stats(deals[k],scale(k))
        rows.append(dict(he=k,tai_san=asset(k),lot_cent=SYS[k][2],lai_usd=round(float(c.ec.iloc[-1]),2),dd_usd=round(dd,2),
            ngay_dd_utc7=str((t+pd.Timedelta(hours=7)))[:16],pf=round(ts['pf'],2),so_lenh_vao=ts['so_lenh_vao'],so_lenh_dong=ts['so_lenh_dong'],
            tb_moi_lenh_dong_usd=round(ts['tb_lenh'],3),ty_le_thang=round(ts['thang'],3),lai_tren_dd=round(float(c.ec.iloc[-1])/dd,2)))
    T=pd.DataFrame(rows).sort_values('lai_tren_dd',ascending=False); T.insert(0,'hang',range(1,len(T)+1)); T.to_csv(f'{out}/tung_he.csv',index=False)
    # Sách
    res={}
    for nm,ks in (('vang',G),('spx',U),('gop12',K)):
        ec,ew,dd,t=combo(ks); s=pd.Series(ec,index=idx); mon=s.groupby(idx.strftime('%Y-%m')).last(); mn=mon.diff(); mn.iloc[0]=mon.iloc[0]
        sumdd=sum(dd_stats(EC[k].values,EW[k].values,idx)[0] for k in ks)
        res[nm]=dict(he=ks,lai_usd=round(float(ec[-1]),2),dd_usd=round(dd,2),ngay_dd_utc7=str(t+pd.Timedelta(hours=7))[:16],tong_dd_tung_he=round(sumdd,2),
                     thang={m:round(float(v),2) for m,v in mn.items()})
        pd.DataFrame({'thoi_gian_utc':idx,'equity_dong_nen':ec,'equity_xau_nhat':ew}).iloc[::15].to_csv(f'{out}/equity_{nm}_m15.csv',index=False,float_format='%.4f')
    # B) tập con 2-4 hệ
    tot=res['gop12']['lai_usd']; sub=[]
    for r_ in (2,3,4):
        for ks in itertools.combinations(K,r_):
            ec,ew,dd,t=combo(ks); sub.append(dict(he='+'.join(ks),so_he=r_,lai_usd=round(float(ec[-1]),2),dd_usd=round(dd,2),lai_tren_dd=round(float(ec[-1])/dd,2),ty_le_lai_so_voi_12=round(float(ec[-1])/tot,3),ngay_dd_utc7=str(t+pd.Timedelta(hours=7))[:16]))
    S=pd.DataFrame(sub).sort_values('lai_tren_dd',ascending=False); S.to_csv(f'{out}/tap_con_2_4.csv',index=False)
    json.dump(dict(nguon=info,sach=res,khung='deals 01/06–25/11/2026 (giờ server XM -> UTC)'),open(f'{out}/tong_hop.json','w'),ensure_ascii=False,indent=1)
    return T,res,S
if __name__=='__main__':
    T,res,S=main(); print(T.to_string()); print(json.dumps(res,ensure_ascii=False,indent=1)); print(S.head(15).to_string())
