
import re
D = r"C:\Users\Administrator\AppData\Roaming\MetaQuotes\Terminal\D0E8209F77C8CF37AD8BF550E51FF075\MQL5\Experts"
def load(p):
    b = open(p, "rb").read(); bom = b[:3] == b"\xef\xbb\xbf"
    return (b[3:] if bom else b).decode("utf-8"), bom
def save(p, s, bom):
    open(p, "wb").write((b"\xef\xbb\xbf" if bom else b"") + s.encode("utf-8"))

p = D + r"\he2911\BRAIN_XuLiLenh_r5L.mq5"; s, bom = load(p)
old = "         if(k >= 0 && k <= 60 && !ViTheConMo(pid)) GlobalVariableSet(GVChan(c, k), (double)TimeCurrent());\n      }\n   }\n"
assert s.count(old) == 1
s = s.replace(old, old + "   HistoryDealSelect(tr.deal);\n")
save(p, s, bom)

p = D + r"\cuoi_tuan\V19_Risk.mq5"; s, bom = load(p)
nl = "\r\n" if "\r\n" in s else "\n"
old = "lot=MathMin(lot,InpMaxLot);"
assert s.count(old) == 1
s = s.replace(old, old + " lot=MathMax(SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_MIN),MathFloor(lot*0.5/st)*st); // GB-81 22/12/2026 Anh duyet: giam nua lot V17_19")
save(p, s, bom); print("V19", nl == "\r\n", bom)

p = D + r"\cuoi_tuan\BRAIN_IBS_R6b.mq5"; s, bom = load(p)
old = "   lot = MathFloor(lot / step) * step;"
assert s.count(old) == 1, s.count(old)
s = s.replace(old, "   if(InpMagic == 20261220) lot = lot * 0.5;   // GB-81 22/12/2026 Anh duyet: giam nua lot IBS_R6 US500 (khong doi IBS XAU)\n" + old)
save(p, s, bom); print("IBS ok", bom)

