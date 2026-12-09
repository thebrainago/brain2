import os, sys, numpy as np, pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
rr={'GC':'3/3','ES':'2/2'}
D=pd.concat([pd.read_csv(f'ideas_{r}.csv').assign(root=r) for r in ('GC','ES')])
F=pd.read_csv('family_tests.csv'); PT=pd.read_csv('pilot_tests.csv')
IDEA={'A':'(tham chiếu) sweep đi tiếp','B':'(tham chiếu) absorption','C':'Ý 1/9 proxy: sweep vào absorption + M5 reclaim','D':'Ý 8: stop-hunt fade (proxy giá)','D3':'Ý 8: stop-hunt + cascade stops thật','E':'Ý 7: sweep + cascade stops cùng phía','P1':'Ý 1/9: sweep vào iceberg đối diện + reclaim','P2':'Ý 2: tường thanh khoản (executed/pulled)','P3':'Ý 3: iceberg'}
def g(r,part):
    x=D[(D.set==r.set)&(D.root==r.root)&(D.sess=='ALL')&(D.part==part)]; return x.iloc[0] if len(x) else None
def f(v,d=2): return '' if pd.isna(v) else (f'{v:.{d}f}'.replace('.',','))
out=[]
out.append('| Ý | Root | Bộ lọc (rút gọn) | n | ngày | thắng% | TB net (điểm/lệnh) | PF | p (TP/SL) | excess 15p (điểm) | p 15p | nửa đầu / nửa sau (excess 15p) | Kết luận |')
out.append('|---|---|---|---|---|---|---|---|---|---|---|---|---|')
for fam in ['C','P1','E','D','D3','P2','P3','A','B']:
    for root in ('GC','ES'):
        for _,r in D[(D.part=='ALL')&(D.sess=='ALL')&(D.family==fam)&(D.root==root)].sort_values('set').iterrows():
            k=rr[root]; a=g(r,'first60'); b=g(r,'last40')
            win=r.get('win%_'+k); avg=r.get('avgnet_'+k); pf=r.get('pf_'+k); ptp=r.get('p_ex'+k.replace('/','_')); e15=r.get('excess_r15'); p15=r.get('p_r15')
            e1=a.get('excess_r15') if a is not None else np.nan; e2=b.get('excess_r15') if b is not None else np.nan
            sig=(pd.notna(p15) and p15<0.05) or (pd.notna(ptp) and ptp<0.05)
            same=pd.notna(e1) and pd.notna(e2) and np.sign(e1)==np.sign(e2)==np.sign(e15)
            pil=bool(r.pilot)
            if sig and e15>0 and (same or pil): v='WATCH (mẫu nhỏ)' if pil else 'WATCH'
            elif sig and e15<0: v='Reject (ngược hướng)'
            else: v='Reject'
            name=r.set.replace(' PILOT-6sess','').replace(' PILOT','')[:70].replace('|','/')
            out.append(f"| {IDEA[fam]} | {root} | {name} | {int(r.N)} | {f(r.get('ndays'),0)} | {f(win,1)} | {f(avg,3)} | {f(pf)} | {f(ptp,3)} | {f(e15,3)} | {f(p15,3)} | {f(e1,2)} / {f(e2,2)} | {v} |")
open('table_md.txt','w').write('\n'.join(out))
print('\n'.join(out)[:200]); print(len(out))
# family stats
fam=F[~F.pilot]
print('tests',len(fam),'raw p<.05',int((fam.p<.05).sum()),'BH<.05',int((fam.p_bh<.05).sum()),'Holm<.05',int((fam.p_holm<.05).sum()),'exp',round(.05*len(fam),1))
