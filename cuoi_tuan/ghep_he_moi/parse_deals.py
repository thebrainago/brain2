import sys,re,csv
# Doc bang Deals trong bao cao Strategy Tester (htm UTF-16) -> csv: time,type,dir,vol,price,comm,swap,profit,bal
h=open(sys.argv[1],encoding='utf-16').read()
i=h.index('>Deals<'); rows=re.findall(r'<tr[^>]*>(.*?)</tr>',h[i:],re.S)
out=[]
for r in rows:
    c=[re.sub(r'<[^>]+>','',x).replace('&nbsp;',' ').strip() for x in re.findall(r'<td[^>]*>(.*?)</td>',r,re.S)]
    if len(c)>=13 and re.match(r'\d{4}\.\d\d\.\d\d',c[0]) and c[4] in('in','out'):
        n=lambda s: float(s.replace(' ','') or 0)
        out.append([c[0],c[3],c[4],n(c[5]),n(c[6]),n(c[8]),n(c[9]),n(c[10]),n(c[11])])
w=csv.writer(open(sys.argv[2],'w',newline='')); w.writerow(['time','type','dir','vol','price','comm','swap','profit','bal']); w.writerows(out)
print(len(out),'deals',sum(o[7]+o[6]+o[5] for o in out))
