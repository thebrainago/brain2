DE XUAT VA (07/12/2026) - chua ap dung, he_run.py / he_cfd.py that khong bi sua
Goc loi: he_cfd.connect() do off_h = round((tick.time - utc)/3600) tu tick CUOI cua symbol. Luc he_run start (06/12 03:16 +7 = Thu7 20:16 UTC, san dong cua) tick cuoi = Thu6 21:59 -> off_h = -22 (that: server = GMT+0).
Moi nen M1 bi cong +22h -> nen moi cua Thu2 nam trong tuong lai, bi loc (index <= last_closed) -> mai 'cho_nen_moi'. Offset khong bao gio do lai khi ket noi con song.
Cache state\cfd_XAU.pkl / cfd_US500.pkl da hong (nen tu Thu6 21:00 UTC tro di bi lech, co ca nen tuong lai).
Cac file:  he_cfd.py, he_run.py (ban va, da py_compile OK), make_patch.py (tao lai ban va), diag_mt5.py / diag_cache.py (chi doc).
Ap dung (can Anh dong y):
 1) dung he_run (taskkill pid) -> Task HE2911-Watch (5 phut) tu bat lai; hoac he_run.py bang pythonw
 2) copy he_cfd.py + he_run.py de len C:\GrokWork\he_2911\ (giu .bak), xoa state\cfd_XAU.pkl va cfd_US500.pkl (he_run tu dung lai tu MT5), tuy chon xoa state\he_state.json de khong xu ly lai nen cu
 3) KHONG can restart_demo.ps1 (script do chi khoi dong lai terminal MT5 demo).
