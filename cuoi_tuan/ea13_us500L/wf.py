import sys, numpy as np, pandas as pd
df=pd.read_parquet(sys.argv[1] if len(sys.argv)>1 else 'sweep1.parquet'); YRS=[2022,2023,2024,2025,2026]
P=['trend','dir','chase','trail','lock','slatr','slpct','eod','brk']
df['net_all']=sum(df[f'net{y}'] for y in YRS); df['dd_max']=df[[f'dd{y}' for y in YRS]].max(axis=1)
df['yr_pos']=sum((df[f'net{y}']>0).astype(int) for y in YRS); df['worst']=df[[f'net{y}' for y in YRS]].min(axis=1)
pd.set_option('display.width',250); pd.set_option('display.max_columns',40)
print(len(df),'bo; so bo lai ca 5 nam:',(df.yr_pos==5).sum(),' lai >=4 nam:',(df.yr_pos>=4).sum())
print('\nTop 15 theo nam te nhat (ben vung):'); print(df.sort_values(['worst'],ascending=False).head(15)[P+[f'net{y}' for y in YRS]+['net_all','dd_max']].round(0).to_string(index=False))
# walk-forward: chon bo tot nhat tren cac nam truoc (tong net / DD max), test nam sau
print('\nWalk-forward (chon tren cac nam truoc theo tong net/DD max; chi bo co it nhat 20 lenh/nam):')
tot=0
for i,y in enumerate(YRS[1:],1):
    tr=YRS[:i]; s=df[[f'net{t}' for t in tr]].sum(axis=1)/df[[f'dd{t}' for t in tr]].max(axis=1).clip(lower=100)
    ok=(df[[f'n{t}' for t in tr]].min(axis=1)>=20)
    b=df[ok].loc[s[ok].idxmax()]; tot+=b[f'net{y}']
    print(y,'chon',dict(b[P]),'| IS diem %.2f | OOS net %.0f DD %.0f PF %.2f lenh %d'%(s[ok].max(),b[f'net{y}'],b[f'dd{y}'],b[f'pf{y}'],b[f'n{y}']))
print('Tong OOS 2023-2026:',round(tot))
