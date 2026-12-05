import glob, os, numpy as np, pandas as pd
rows=[]
for f in sorted(glob.glob('e?_h*.csv')):
    n=os.path.basename(f)[:-4]; d=pd.read_csv(f)
    if d.empty: continue
    d['t']=pd.to_datetime(d.time,format='%Y.%m.%d %H:%M:%S'); o=d[d.dir=='out'].copy(); o['p']=o.profit+o.swap+o.comm
    o['y']=o.t.dt.year
    r={'name':n,'em':int(n[1]),'hold':int(n.split('_h')[1].split('_')[0]),'ma':int(n.split('_m')[1][0]),'ibs':float('0.'+n.split('_i')[1])}
    for y in range(2016,2027):
        x=o[o.y==y].p; r[f'y{y}']=x.sum(); r[f'n{y}']=len(x)
    b=10000+o.p.cumsum(); r['net']=o.p.sum(); r['n']=len(o); gp=o.p[o.p>0].sum(); gl=-o.p[o.p<0].sum(); r['pf']=gp/gl if gl else 99
    r['dd']=(np.maximum.accumulate(np.r_[10000,b.values])[1:]-b.values).max(); rows.append(r)
df=pd.DataFrame(rows); Y=list(range(2016,2027)); df['yrpos']=sum((df[f'y{y}']>0).astype(int) for y in Y)
pd.set_option('display.width',250); pd.set_option('display.max_columns',40)
print(len(df),'bo')
base=df[df.name=='e1_h5_m0_i2'].iloc[0]; print('BASELINE R6b (tang,5 ngay,IBS0.2,MA off):',round(base.net),'PF %.2f'%base.pf,'DD %.0f'%base.dd,'n',base.n,'nam lai',base.yrpos,'/11')
print('theo nam:',[round(base[f'y{y}']) for y in Y])
df['nd']=df.net/df.dd
print('\nTop 8 theo net/DD:'); print(df.sort_values('nd',ascending=False).head(8)[['name','net','pf','dd','n','yrpos','nd']].round(2).to_string(index=False))
for k in ('em','ma','hold','ibs'): print('\nTrung vi theo',k); print(df.groupby(k)[['net','pf','dd','yrpos']].median().round(2).to_string())
print('\nWalk-forward theo nam (chon bo co tong net cac nam truoc / (tong lo cac nam lo + 1000) cao nhat):')
tot=0; totb=0
for y in range(2019,2027):
    tr=[t for t in Y if t<y]; s=df[[f'y{t}' for t in tr]].sum(axis=1)/(df[[f'y{t}' for t in tr]].clip(upper=0).abs().sum(axis=1)+1000)
    b=df.loc[s.idxmax()]; tot+=b[f'y{y}']; totb+=base[f'y{y}']
    print(y,'chon',b['name'],'-> OOS %.0f (n %d) | baseline %.0f (n %d)'%(b[f'y{y}'],b[f'n{y}'],base[f'y{y}'],base[f'n{y}']))
print('Tong OOS 2019-2026: WF %.0f vs baseline %.0f'%(tot,totb))
print('\nBo lai >=10/11 nam:'); print(df[df.yrpos>=10][['name','net','pf','dd','n','yrpos']].round(2).to_string(index=False))
print('\nMA200 on vs off (trung vi net theo nam):')
for y in Y: print(y,'off %.0f on %.0f'%(df[df.ma==0][f'y{y}'].median(),df[df.ma==1][f'y{y}'].median()))
df.to_csv('ibs_wf_summary.csv',index=False)
