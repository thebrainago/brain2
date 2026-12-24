import re,os,glob
f=glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Fxaurum\platform\*\resources\app.asar"))[0]
t=open(f,"rb").read().decode("utf-8","replace")
for pat in ["recordEnable","recordHeatAll","recEnable","recHeat"]:
    ms=[m.start() for m in re.finditer(pat,t)]
    print("###",pat,len(ms))
    for i in ms[:5]: print("  >>",t[max(0,i-250):i+450].replace("\n"," ")); print()
