import json,re
h=r"C:\GrokWork\he_2911"
# he_lots.json: lots.u2 + chi_tiet.u2 (he_run chi doc ["lots"], hot reload)
p=h+r"\he_lots.json"; o=json.load(open(p,encoding="utf-8"))
assert o["lots"]["u2"]==2.1
o["lots"]["u2"]=1.05; o["chi_tiet"]["u2"]["lot_tho"]=1.05; o["chi_tiet"]["u2"]["lot"]=1.05
json.dump(o,open(p+".tmp","w",encoding="utf-8"),ensure_ascii=False,indent=1); import os; os.replace(p+".tmp",p)
p=h+r"\he_config.json"; s=open(p,encoding="utf-8").read()
assert s.count('"u2":  2.1')==1; s=s.replace('"u2":  2.1','"u2":  1.05'); open(p,"w",encoding="utf-8").write(s)
json.load(open(p,encoding="utf-8"))
E=r"C:\Users\Administrator\AppData\Roaming\MetaQuotes\Terminal\D0E8209F77C8CF37AD8BF550E51FF075\MQL5\Files\he2911\u2.tpl"
for p in (h+r"\sets\u2.set",E):
    s=open(p,encoding="utf-16").read(); assert "InpLot0=2.1" in s
    open(p,"w",encoding="utf-16",newline="").write(s.replace("InpLot0=2.1","InpLot0=1.05"))
print("ok")
