import sys, os, json
D=os.path.dirname(__file__).replace("\\","/"); sys.path.insert(0,"tools"); sys.path.insert(0,D)
from role_run import call
from checks import load, check, extra
read=lambda f:open(f,encoding="utf-8").read()
order=read(D+"/order.md")+read(D+"/order_look.md")
def run(way,src,outname,faults,note=""):
    p=(order+"\n\n# YOUR FILE SO FAR\n"+read(src)+"\n# WHAT IS WRONG\n"+"\n".join(faults)+note+
       "\n\nChange only what these need, keep every other rule, answer with the whole file (JSON only).")
    x=call(D+"/"+way,"repair","haiku",p,D+"/"+way+"/"+outname); print(x["ok"],x["error"],x["dollars"],x["seconds"])
    if x["ok"]:
        try:
            d=load(D+"/"+way+"/"+outname); F=check(d)+extra(d); print(len(F),"faults"); print("\n".join(F))
        except Exception as e: print("parse",e)
if __name__=="__main__":
    look=json.loads(read(D+"/b/look.json").strip().strip("`").replace("json\n",""))
    d=load(D+"/a/data.json"); print("before (rules 13-15):",extra(d))
    run("b",D+"/a/data.json","data_v2.json",[x["change"] for x in look]+extra(d))
