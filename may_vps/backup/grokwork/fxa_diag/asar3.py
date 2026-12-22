import re,os,glob
f=glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Fxaurum\platform\*\resources\app.asar"))[0]
t=open(f,"rb").read().decode("utf-8","replace")
i=t.find("Gateway recorder: DOM/HEAT/MBO")
print(t[i-1500:i+3500].replace("\n"," "))
print("=========== kC")
j=t.find("kC=")
print(t[j-200:j+800].replace("\n"," "))
print("=========== setRecordPolicy callers")
for m in re.finditer(r"setRecordPolicy\(",t):
    print(t[max(0,m.start()-300):m.start()+300].replace("\n"," ")); print('--')
