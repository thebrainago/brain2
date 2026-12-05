import numpy as np, pandas as pd
df=pd.read_parquet('sweep2.parquet'); YRS=[2022,2023,2024,2025,2026]
P=['trend','dir','bo','chase','trail','slatr','eod','win']
df['net_all']=sum(df[f'net{y}'] for y in YRS); df['dd_max']=df[[f'dd{y}' for y in YRS]].max(axis=1)
df['yr_pos']=sum((df[f'net{y}']>0).astype(int) for y in YRS); df['worst']=df[[f'net{y}' for y in YRS]].min(axis=1)
df['nmin']=df[[f'n{y}' for y in YRS]].min(axis=1)
pd.set_option('display.width',250); pd.set_option('display.max_columns',40)
d=df[df.nmin>=20]
print(len(df),'bo; >=20 lenh/nam:',len(d),'; lai ca 5 nam:',(d.yr_pos==5).sum())
print(d[d.yr_pos==5].sort_values('net_all',ascending=False).head(20)[P+[f'net{y}' for y in YRS]+['net_all','dd_max','nmin']].round(0).to_string(index=False))
tot=0
for i,y in enumerate(YRS[1:],1):
    tr=YRS[:i]; s=d[[f'net{t}' for t in tr]].sum(axis=1)/d[[f'dd{t}' for t in tr]].max(axis=1).clip(lower=100)
    b=d.loc[s.idxmax()]; tot+=b[f'net{y}']
    print(y,'chon',list(b[P]),'| IS %.2f | OOS net %.0f DD %.0f PF %.2f lenh %d'%(s.max(),b[f'net{y}'],b[f'dd{y}'],b[f'pf{y}'],b[f'n{y}']))
print('Tong OOS 2023-2026:',round(tot))
# do on dinh: trung vi OOS cua top 20 IS moi nam
for i,y in enumerate(YRS[1:],1):
    tr=YRS[:i]; s=d[[f'net{t}' for t in tr]].sum(axis=1)/d[[f'dd{t}' for t in tr]].max(axis=1).clip(lower=100)
    top=d.loc[s.nlargest(20).index]; print(y,'top20 IS -> OOS net trung vi %.0f, so bo lai %d/20'%(top[f'net{y}'].median(),(top[f'net{y}']>0).sum()))
