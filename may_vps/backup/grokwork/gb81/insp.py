
P = r"C:\Users\Administrator\AppData\Roaming\MetaQuotes\Terminal\D0E8209F77C8CF37AD8BF550E51FF075\MQL5\Experts\he2911\BRAIN_XuLiLenh_r5L.mq5"
L = open(P, encoding="utf-8-sig").read().split("\n")
for n in (477, 478, 479, 480, 481, 556, 562):
    print(n, repr(L[n-1]))

