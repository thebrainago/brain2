
import sys; sys.argv=['x']
exec(open(r"D:\theory_lo\eng_base.py",encoding="utf-8").read())
OUT2=r"D:\theory_lo\out_hm"; os.makedirs(OUT2,exist_ok=True)
SPLIT=np.datetime64("2021-07-01")
def nydates(sym):
    T=S[sym][0]; di=pd.DatetimeIndex(T).tz_localize("UTC").tz_convert(NY)
    d=pd.Series(di.date).value_counts(); d=d[d>=100]
    return sorted([x for x in d.index if x.weekday()<5])
def px(sym,days,h,m): return price_at(sym,Lv(days,h,m,NY))
def momentum(sym,days,sig_prev,sig_now,win,wins_pl,eid):
    days=[d for d in days if d<=ENDD]
    p0=np.r_[np.nan,px(sym,days,*sig_prev)[:-1]]
    p1=px(sym,days,*sig_now)
    side=np.sign(p1-p0)
    def leg(h,m):
        a=px(sym,days,h,m); b=price_at(sym,Lv(days,h,m,NY)+30*MIN)
        return a,b
    pe,pxx=leg(*win)
    pre=price_at(sym,Lv(days,*win,NY)-30*MIN)
    ok=np.isfinite(p0)&np.isfinite(p1)&np.isfinite(pe)&np.isfinite(pxx)&(side!=0)
    r=np.full(len(days),np.nan); r[ok]=trade_bp(sym,side[ok],pe[ok],pxx[ok],np.zeros(ok.sum()))
    condb=ok&np.isfinite(pre)&(np.sign(pe-pre)==side)
    Mx=np.full((len(days),len(wins_pl)),np.nan)
    for j,(h,m) in enumerate(wins_pl):
        a,b=leg(h,m); k=ok&np.isfinite(a)&np.isfinite(b)
        Mx[k,j]=trade_bp(sym,side[k],a[k],b[k],np.zeros(k.sum()))
    dd=np.array(days,dtype="datetime64[D]"); fl=np.zeros(len(days),bool)
    ra=np.where(ok,r,np.nan); record(eid,"a","",ra,dd,fl,SPLIT,draw_matrix(Mx,ok))
    rb=np.where(condb,r,np.nan); record(eid,"b","",rb,dd,fl,SPLIT,draw_matrix(Mx,condb))
# H1 US500
du=nydates("US500")
momentum("US500",du,(16,0),(10,0),(15,30),[(10,30),(11,0),(11,30),(12,0),(12,30),(13,0),(13,30),(14,0),(14,30),(15,0)],"H1")
# H2 GOLD
dg=nydates("GOLD")
momentum("GOLD",dg,(13,30),(9,0),(13,0),[(9,30),(10,0),(10,30),(11,0),(11,30),(12,0),(12,30)],"H2")
# H3 pre-holiday
def easter(y):
    a=y%19;b=y//100;c=y%100;d=b//4;e=b%4;f=(b+8)//25;g=(b-f+1)//3;h=(19*a+b-d-g+15)%30;i=c//4;k=c%4;l=(32+2*e+2*i-h-k)%7;m=(a+11*h+22*l)//451;mo=(h+l-7*m+114)//31;da=(h+l-7*m+114)%31+1
    return dt.date(y,mo,da)
def nth(y,mo,wd,n):
    d=dt.date(y,mo,1); d+=dt.timedelta((wd-d.weekday())%7); return d+dt.timedelta(7*(n-1))
def last(y,mo,wd):
    d=dt.date(y,mo+1,1)-dt.timedelta(1); return d-dt.timedelta((d.weekday()-wd)%7)
def obs(d,satfri=True):
    if d.weekday()==5: return d-dt.timedelta(1) if satfri else None
    if d.weekday()==6: return d+dt.timedelta(1)
    return d
H=set()
for y in range(2015,2027):
    for d in [obs(dt.date(y,1,1),False),nth(y,1,0,3),nth(y,2,0,3),easter(y)-dt.timedelta(2),last(y,5,0),obs(dt.date(y,7,4)),nth(y,9,0,1),nth(y,11,3,4),obs(dt.date(y,12,25))]+([obs(dt.date(y,6,19))] if y>=2022 else []):
        if d: H.add(d)
tds=[d for d in du if d<=ENDD and d not in H]; tset=set(tds)
idx={d:i for i,d in enumerate(tds)}
p55=px("US500",tds,15,55)
pre=[]; 
for h in sorted(H):
    d=h-dt.timedelta(1)
    while d.weekday()>=5 or d in H: d-=dt.timedelta(1)
    if d in idx and idx[d]+1<len(tds) and tds[idx[d]+1]>h: pre.append(idx[d])
pre=np.array(sorted(set(pre)))
def hold1(ii):
    ii=np.asarray(ii); ii=ii[ii+1<len(tds)]
    pe=p55[ii]; pxx=p55[ii+1]
    te=Lv([tds[i] for i in ii],15,55,NY); tx=Lv([tds[i+1] for i in ii],15,55,NY)
    n=nights("US500",srvday(te),srvday(tx))
    ok=np.isfinite(pe)&np.isfinite(pxx)
    r=np.full(len(ii),np.nan); r[ok]=trade_bp("US500",1.0,pe[ok],pxx[ok],n[ok]); return ii,r
allii,allr=hold1(np.arange(len(tds)))
poolmask=~np.isin(allii,pre); pool=allr[poolmask]
ii,r=hold1(pre); dd=np.array([tds[i] for i in ii],dtype="datetime64[D]")
record("H3","a","",r,dd,np.zeros(len(ii),bool),SPLIT,draw_pool(pool,int(np.isfinite(r).sum())))
pb=np.array([p55[i]<p55[i-5] if i>=5 else False for i in ii])
rb=np.where(pb,r,np.nan)
record("H3","b","",rb,dd,np.zeros(len(ii),bool),SPLIT,draw_pool(pool,int(np.isfinite(rb).sum())))

iic=pre[pre>=1]-1
ii3,r3=hold1(iic); dd3=np.array([tds[i] for i in ii3],dtype="datetime64[D]")
pool3=allr[~np.isin(allii,np.r_[pre,iic])]
record("H3","c","",r3,dd3,np.zeros(len(ii3),bool),SPLIT,draw_pool(pool3,int(np.isfinite(r3).sum())))

R=pd.DataFrame(RES)
p=R.placebo_p.values; o=np.argsort(p); m=len(p); adj=np.empty(m); run=0
for k,i in enumerate(o): run=max(run,min(1,(m-k)*p[i])); adj[i]=run
R["holm_p"]=adj
R["G1"]=(R.old_net>0)&(R.new_net>0)&(R.old_pf>1.10)&(R.new_pf>1.10)
R["G2"]=R.placebo_p<0.05; R["G3"]=R.holm_p<0.05; R["pass"]=R.G1&R.G2&R.G3
R["net_usd_10k"]=R.net_pct*100
R.to_csv(OUT2+r"\ket_qua.csv",index=False)
pd.set_option("display.width",250)
print(R[["effect","ver","n","net_pct","pf","dd_pct","mean_bp","old_n","old_net","old_pf","new_n","new_net","new_pf","placebo_p","placebo_mean","holm_p","G1","G2","G3","pass","first","last"]].round(3).to_string())
for k,v in TR.items():
    v["year"]=pd.to_datetime(v.date).dt.year; print(k, v.dropna().groupby("year").bp.sum().round(0).to_dict())
