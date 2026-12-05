import csv
S={'g2':('v5_G30_g2_003','GOLD.i#','B',dict(InpBuocGia=4,InpTPGia=2,InpMaxTang=3)),
'x1':('v5_G30_x1_004','GOLD.i#','B',dict(InpBuocGia=8,InpTPGia=4,InpMaxTang=4)),
'xs2':('v5_G30_xs2_095','GOLD.i#','S',dict(InpTPGia=13,InpCatLoPct=2.533,InpGiuToiDaNen=90)),
'xs4':('v6_xs4_03','GOLD.i#','S',dict(InpTPGia=10,InpCatLoPct=0.8,InpGiuToiDaNen=90)),
'xs6':('v6_xs6_03','GOLD.i#','S',dict(InpTPGia=13,InpCatLoPct=1.0,InpGiuToiDaNen=90)),
'xs7':('v6_xs7_03','GOLD.i#','S',dict(InpTPGia=18,InpCatLoPct=0.8,InpGiuToiDaNen=30)),
'xs10':('v7_xs10_03','GOLD.i#','S',dict(InpTPGia=18,InpCatLoPct=1.0,InpGiuToiDaNen=30)),
'u13':('v5_n_u13_30','US500Cash#','B',dict(InpBuocGia=60,InpTPGia=6,InpMaxTang=3)),
'u12':('v5_n_u12_30','US500Cash#','B',dict(InpBuocGia=60,InpTPGia=8,InpMaxTang=4)),
'u2':('v5_G30_u2_03','US500Cash#','B',dict(InpBuocGia=60,InpTPGia=8,InpMaxTang=4)),
'up1':('v7_up1_20','US500Cash#','B',dict(InpBuocGia=60,InpTPGia=8,InpMaxTang=4)),
'up2':('v7_up2_20','US500Cash#','B',dict(InpBuocGia=60,InpTPGia=8,InpMaxTang=4))}
rows=[]
for k,(f,sym,kind,p) in S.items():
    rows.append((k+'_base',f,sym,''))
    for key,v in p.items():
        if key=='InpMaxTang': vs=[('m1',v-1),('p1',v+1)]
        elif key=='InpGiuToiDaNen': vs=[('h05',int(v*0.5)),('h2',int(v*2))]
        else: vs=[('x075',round(v*0.75,3)),('x125',round(v*1.25,3))]
        tag={'InpBuocGia':'buoc','InpTPGia':'tp','InpMaxTang':'tang','InpCatLoPct':'sl','InpGiuToiDaNen':'giu'}[key]
        for t,val in vs: rows.append((f'{k}_{tag}_{t}',f,sym,f'{key}={val}'))
# xen ke vang / US500 cho deu tai
gold=[r for r in rows if r[2]=='GOLD.i#']; us=[r for r in rows if r[2]!='GOLD.i#']
mix=[]; 
while gold or us:
    if us: mix.append(us.pop(0))
    if gold: mix.append(gold.pop(0))
    if gold: mix.append(gold.pop(0))
w=csv.writer(open(r'D:\cuoi_tuan\bts\jobs.csv','w',newline='')); w.writerow(['name','set','sym','ovr']); w.writerows(mix); print(len(mix))
