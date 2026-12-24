
import json
C = r"C:\GrokWork\he_2911\he_config.json"
raw = open(C, encoding="utf-8", newline="").read()
assert raw.count('"xs2": 0.17') == 1
raw = raw.replace('"xs2": 0.17', '"xs2": 0.09')
json.loads(raw)
open(C, "w", encoding="utf-8", newline="").write(raw)
S = r"C:\GrokWork\he_2911\sets\xs2.set"
b = open(S, "rb").read()
enc = "utf-16" if b[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8"
t = b.decode(enc)
assert t.count("InpLot0=0.17") == 1
t = t.replace("InpLot0=0.17", "InpLot0=0.09")
open(S, "wb").write(t.encode(enc))
print("ok", enc)

