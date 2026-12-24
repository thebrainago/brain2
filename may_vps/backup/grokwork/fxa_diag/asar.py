import re,os,glob
f=glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Fxaurum\platform\*\resources\app.asar"))[0]
t=open(f,"rb").read().decode("latin1")
for pat in ["record.list","recordList","recSet","setRecord","autoRecord","flowRecs","FlowRecorder","heat.bin","@sweeps","@absorption","recCoverage","recHist","recordStart","startRecord","keepAlive","recorder"]:
    c=t.count(pat); print("###",pat,c)
    i=0
    for _ in range(min(c,2)):
        i=t.find(pat,i); print(re.sub(r"[^\x20-\x7e]",".",t[max(0,i-200):i+300])); i+=len(pat)
