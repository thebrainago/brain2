import re,os,glob
f=glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Fxaurum\platform\*\resources\app.asar"))[0]
t=open(f,"rb").read().decode("utf-8","replace")
for pat in ['rpc("recordSet"','recordWatchlist','setRecordWatchlist','recordPolicy','rpc("recStatus"','Ngừng ghi']:
    idx=[m.start() for m in re.finditer(re.escape(pat),t)]
    print("###",pat,len(idx))
    for i in idx[:4]: print("   >>",t[max(0,i-500):i+700].replace("\n"," ")); print()
