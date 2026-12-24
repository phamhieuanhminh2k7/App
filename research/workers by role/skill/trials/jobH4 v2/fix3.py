import sys, os
D=os.path.dirname(__file__).replace("\\","/"); sys.path.insert(0,"tools"); sys.path.insert(0,D)
from fix2 import *
old=load(D+"/a/data.json"); cur=read(D+"/a/fix/v2.json"); f=check(load(D+"/a/fix/v2.json"))+wish(old,load(D+"/a/fix/v2.json"))
x=call(D+"/a/fix","fix","haiku",read(D+"/order.md")+"\n\n# YOUR FILE SO FAR\n"+cur+"\n# "+WISH+"\n# WHAT IS STILL WRONG\n"+"\n".join(f)+"\n\nChange only what this needs, keep every rule, answer with the whole file (JSON only).",D+"/a/fix/v3.json")
d=load(x["out"]); F=check(d)+wish(old,d); print(x["dollars"],x["seconds"],len(F),F,changed(old,d))
