import sys; sys.argv=['x','0']
exec(open('r5l.py').read().split("if __name__")[0])
import json
df=pd.read_csv('r5l_all.csv'); G=df[df.cell=='G']
def build2(assign,slip):
    ex=p_ex.copy(); net=p_net.copy()
    for s,cfg in assign.items():
        e,n,_,h=mgc(s,cfg,slip); m=p_sys==s; ex[m]=e[m]; net[m]=n[m]
    return (tmin,cl,lo,hi,av,atr,p_dir,p_vol,p_pin.copy(),net,p_sys,p_ast,p_ent,ex,p_ep,ep_first,NE)
def pick(s,mode):
    g=G[(G.sys==NAMES[s])]
    if mode=='best':   t=g[(g.ok==1)&(g.stab>=0.6)]; t=t.sort_values(['d_net','K'],ascending=[False,False])
    elif mode=='safe': t=g[(g.ok==1)&(g.stab>=0.6)&(g.K>=0.2)]; t=t.sort_values(['d_net'],ascending=False)
    elif mode=='wf':   t=g[(g.d_IS>0)&(g.IS_DD<=df[(df.sys==NAMES[s])&(df.cell=='BASE')].IS_DD.iloc[0])]; t=t.sort_values('d_IS',ascending=False)
    if len(t)==0: return None
    r=t[t.A==0.05] if (t.A==0.05).any() and mode!='wf' else t
    # prefer A=0.05 row among ties with same d_net
    top=t.iloc[0]; tt=t[(t.d_net==top.d_net)&(t.K==top.K)&(t.B==top.B)&(t.S==top.S)]
    r=tt[tt.A==0.05].iloc[0] if (tt.A==0.05).any() else tt.iloc[0]
    return (float(r.A),float(r.B),float(r.K),float(r.S))
sets={}
sets['0 BASE (sin trail tung lenh)']={}
L=(0.0,1.0,0.2,0.03)
sets['1 LIVE 1/0.2 x1,u13,u12,up1,up2']={s:L for s in (1,7,8,10,11)}
sets['2 1/0.2 cho 12 he']={s:L for s in range(12)}
rec={0:(0,.3,.2,.03),1:(0,.5,.1,.03),7:(0,.7,.1,.03),8:L,10:L,11:L}
sets['3 REC 20_TRAILING (g2,x1,u13,u12,up1,up2)']=rec
for mode,name in (('best','4 LUOI MOI best (ok,stab>=0.6)'),('safe','5 LUOI MOI an toan (K>=0.2)'),('wf','6 WF (chon IS)')):
    a={}
    for s in range(12):
        c=pick(s,mode)
        if c: a[s]=c
    sets[name]=a
# global single cell
bestg=None
for c in cells(GRID_ATR):
    a,b,k,st=c[4:]; r=evalA(build({s:(a,b,k,st) for s in range(12)}))
    if bestg is None or r['net']>bestg[0]['net'] and r['DD']<=1401*1.02: bestg=(r,(a,b,k,st))
sets['7 1 o duy nhat cho 12 he (best net, DD<=base)']={s:bestg[1] for s in range(12)}
rows=[]; picks={}
for nm,a in sets.items():
    row={'bo':nm}
    for sl in (0.2,0.5,1.0):
        r=evalA(build2(a,sl)); 
        if sl==0.2: row.update(r)
        else: row[f'net_slip{sl}']=r['net']; row[f'DD_slip{sl}']=r['DD']
    rows.append(row); picks[nm]={NAMES[s]:v for s,v in a.items()}
out=pd.DataFrame(rows); out.to_csv('r5l_portfolio.csv',index=False); json.dump(picks,open('picks.json','w'),indent=1)
pd.set_option('display.width',300); print(out.to_string(index=False)); print(json.dumps(picks,indent=0))
# extra: WF restricted to 7 systems, ok/IS-based
wf=picks_wf={s:pick(s,'wf') for s in (0,1,7,8,9,10,11)}
wf={s:c for s,c in wf.items() if c}
r=evalA(build2(wf,0.2)); print('WF7',r,{NAMES[s]:c for s,c in wf.items()})
r2=evalA(build2({s:(0.05,0.3,0.2,0.03) if False else c for s,c in {**{s:pick(s,'safe') for s in (0,1,7,8,9,10,11)}}.items() if c},0.2)); print('SAFE7',r2)
json.dump({'WF7':{NAMES[s]:c for s,c in wf.items()},'WF7_res':r},open('wf7.json','w'))
