# -*- coding: utf-8 -*-
"""he_lots.py - quy doi lot sach CAN BANG (lot cent, von 100 USD) sang lot tai khoan DEMO Exness Standard (USD) cung % rui ro,
roi sinh template EA (.tpl), danh sach launcher va he_lots.json. CHI DOC MT5 (balance, thong so symbol).
Cong thuc (von tham chieu 100 USD = 10.000 cent):
  VANG : 1 lot cent = 1 oz. So oz o von B = lot_cent x B/100. Lot std = oz / contract_size(100 oz)  => lot = lot_cent x B/100 / contract
  US500: gia dinh ban chot 1 lot cent = 0,01 USD/diem. USD/diem o von B = lot_cent x 0,01 x B/100; lot = USD/diem / (contract x 1 USD)
  Lam tron nua len theo volume_step (0,015 -> 0,02; 1,665 -> 1,67), khong duoi volume_min (neu duoi min -> ghi canh bao, dung min).
  he_config.json: lot_mult (mac dinh 1) nhan vao lot sau quy doi; lot_ref_balance (neu co) dung lam von B khi tinh lot, de lot khong doi theo P/L hang ngay. CatLoPct van tinh theo so du live.
  Scalp: InpCatLoPct = SL_gia x lot x contract / B_live x 100  (% balance)."""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from he_systems import SYSTEMS
import he_cfd as C
REF_USD = 100.0
NGHI_LE = "2026.12.25,2027.01.01,2027.01.18,2027.02.15"   # ngay le My sap toi (gio server Exness = UTC)
KHOA_GIO_UTC = 19   # = 21:00 gio server XM = 14:00 gio New York mua dong. EA r5L tu lui 1 gio khi New York dang DST (InpTuanKhoaTheoNY=true) -> luon 14:00 New York

def rnd(v, step, vmin):
    # nua len theo buoc (tranh banker's rounding cua round(): 1.665 -> 1.67, 0.015 -> 0.02)
    if step <= 0:
        return max(v, vmin), v < vmin
    n = math.floor(v / step + 0.5 + 1e-12)
    x = round(n * step, 8)
    return max(x, vmin), x < vmin

def inputs(nm, p, lot, B, contract):
    base = dict(InpTranLotVang=CAP_XAU, InpTranLotSpx=CAP_US500, InpVao=4, InpTF=1, InpN=50, InpNguongZ=2.0, InpRsiThap=30, InpRsiCao=70, InpChieuKhongTin=1, InpChoNen=30, InpLot0=lot,
                InpFileCsv="he2911\\%s.csv" % nm, InpCsvChung="true", InpCsvMa="", InpCsvTreGiay=120, InpXuatGia="false",
                InpCsvLive="true", InpMotRo="true",
                InpNhoi=1, InpBuocGia=0, InpBuocATR=0, InpGianBuoc=1.4, InpKieuLot=0, InpHeSoLot=1.5, InpMaxTang=1, InpBuocPct=0,
                InpTPGia=0, InpTPATR=0, InpTrailKichGia=0, InpTrailKichATR=0, InpTrailKhoangGia=0, InpTrailKhoangATR=0.5, InpGiuToiDaNen=0,
                InpTPPct=0, InpTrailKichPct=0, InpTrailKhoangPct=0,
                InpHedgeKhiLoPct=0, InpHedgeTiLe=1.0, InpMoKhoaGia=0, InpMoKhoaATR=1.0, InpGoTien=0, InpHedgeMaxLan=3, InpMoKhoaPct=0, InpKhoaLaiKhongMoc="false",
                InpMarginMin=0, InpCatLoPct=0, InpGioCamTu=0, InpGioCamDen=0, InpSpreadMaxGia=0,
                InpTuanKhoaGio=0, InpNghiLe="",
                InpAdxMin=0, InpAdxMax=0, InpAtrPctNen=500, InpAtrPctMin=0, InpAtrPctMax=100, InpTinNFP="false", InpTinGio=15, InpTinPhut=30,
                InpFileTin="", InpTinTruocPhut=60, InpTinSauPhut=60, InpMagic=p["magic"], InpFileLog="he2911\\log_%s.csv" % nm, InpLogChung="true")
    if p["type"] == "basket":
        base.update(InpNhoi=1, InpBuocGia=p["gap"], InpMaxTang=p["maxN"], InpTPGia=p["btp"], InpTuanKhoaGio=KHOA_GIO_UTC, InpNghiLe=NGHI_LE)
    else:
        base.update(InpNhoi=0, InpMaxTang=1, InpTPGia=p["tp"], InpGiuToiDaNen=p["hold"], InpChoNen=0,
                    InpCatLoPct=round(p["sl"] * lot * contract / B * 100, 3))
    return base

def tpl(sym, prm):
    L = ["<chart>", "symbol=%s" % sym, "period_type=0", "period_size=1", "", "<expert>", "name=BRAIN_XuLiLenh_r5L",
         "path=Experts\\he2911\\BRAIN_XuLiLenh_r5L.ex5", "expertmode=%d" % EXPERTMODE, "<inputs>"]
    L += ["%s=%s" % (k, v) for k, v in prm.items()]
    L += ["</inputs>", "</expert>", "", "<window>", "height=100.000000", "objects=0", "", "<indicator>", "name=Main", "path=", "apply=1",
          "show_data=1", "scale_inherit=0", "scale_line=0", "scale_line_percent=50", "scale_line_value=0.000000", "scale_fix_min=0",
          "scale_fix_min_val=0.000000", "scale_fix_max=0", "scale_fix_max_val=0.000000", "expertmode=0", "fixed_height=-1", "</indicator>", "</window>", "</chart>", ""]
    return "\r\n".join(L)

CAP_XAU, CAP_US500 = 0.40, 12.0
EXPERTMODE = int(os.environ.get("HE_EXPERTMODE", "1"))
def lot_raw(p, B, ct, mult):
    if p["asset"] == "XAU": raw = p["lot_cent"] * B / REF_USD / ct
    else: raw = p["lot_cent"] * 0.01 * B / REF_USD / ct
    return raw * mult

def main():
    c = json.load(open(os.path.join(HERE, "he_config.json"), encoding="utf-8"))
    m = C.connect(int(c["demo_login"]), list(c["symbols"].values()))
    if m is None: print("MT5 demo chua san sang:", C._m.get("err")); sys.exit(1)
    a = m.account_info(); B_live = float(a.balance); ti = m.terminal_info()
    if a.login != int(c["demo_login"]) or a.trade_mode != 0:
        print("TU CHOI: khong phai demo cau hinh"); sys.exit(1)
    global CAP_XAU, CAP_US500
    CAP_XAU = float(c["layer"]["cap_XAU"]); CAP_US500 = float(c["layer"]["cap_US500"])   # tran EA = tran lop chung (06/12/2026, m=1,9)
    mult = float(c.get("lot_mult", 1.0) or 1.0)
    B_lot = float(c["lot_ref_balance"]) if c.get("lot_ref_balance") not in (None, "") else B_live
    out = dict(balance=B_live, currency=a.currency, login=a.login, ref_usd=REF_USD, he_so=B_lot / REF_USD,
               lot_mult=mult, lot_ref_balance=B_lot, equity=float(a.equity), lots={}, chi_tiet={}, vi_the=[])
    for p in (m.positions_get() or ()):
        out["vi_the"].append(dict(ticket=int(p.ticket), symbol=p.symbol, type=int(p.type), volume=float(p.volume),
                                  price=float(p.price_open), profit=float(p.profit), magic=int(p.magic), comment=p.comment))
    fdir = os.path.join(ti.data_path, "MQL5", "Files", "he2911"); os.makedirs(fdir, exist_ok=True)
    launch = []
    for nm, p in SYSTEMS.items():
        sym = c["symbols"][p["asset"]]; si = m.symbol_info(sym); ct = si.trade_contract_size
        raw = lot_raw(p, B_lot, ct, mult)
        lot, below = rnd(raw, si.volume_step, si.volume_min)
        ov = (c.get("lot_override") or {}).get(nm)          # lot dat truc tiep (x2, 02/12/2026): thang lot_mult
        if ov: lot, below = rnd(float(ov), si.volume_step, si.volume_min); raw = float(ov)
        prm = inputs(nm, p, lot, B_live, ct)
        out["lots"][nm] = lot
        out["chi_tiet"][nm] = dict(symbol=sym, lot_cent=p["lot_cent"], lot_tho=round(raw, 5), lot=lot, duoi_min=below, contract=ct, step=si.volume_step, vmin=si.volume_min,
                                   magic=p["magic"], cat_lo_pct=prm["InpCatLoPct"], type=p["type"])
        with open(os.path.join(fdir, nm + ".tpl"), "w", encoding="utf-16", newline="") as f: f.write(tpl(sym, prm))
        with open(os.path.join(HERE, "sets", nm + ".set"), "w", encoding="utf-16", newline="") if os.path.isdir(os.path.join(HERE, "sets")) else open(os.devnull, "w") as f:
            f.write("\r\n".join("%s=%s" % kv for kv in prm.items()))
        launch.append("%s,%s,%d" % (nm, sym, p["magic"]))
    with open(os.path.join(fdir, "launch.txt"), "w", encoding="ascii", newline="") as f: f.write("\r\n".join(launch) + "\r\n")
    json.dump(out, open(os.path.join(HERE, "he_lots.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
