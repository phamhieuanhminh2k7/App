import sys, os, json, shutil, time
exec(open("research/night of roles/fresh trials/t4a/compare.py",encoding="utf-8").read())
sys.path.insert(0,T); import build as _b
R=T+"code/runs/"
def plan(v): return json.load(open(R+v+"/plan.json",encoding="utf-8"))
def copyrun(old,new):
    os.makedirs(R+new,exist_ok=True)
    for f in ("meta.json","plan.json","carrier.json","layout.json","track.json","score.json"): shutil.copy(R+old+"/"+f,R+new+"/"+f)
def write(new,p): json.dump(p,open(R+new+"/plan.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
def run(old,new,change,allowed,secs,png,still2):
    t=time.time(); copyrun(old,new); p=plan(new); change(p); write(new,p)
    with safe.heavy("fresh trial t4a: stills"):
        _b.build(new)
        D,out=judge(old,new,allowed); _,a=rows(old); _,b=rows(new)
        pix=look(old,new,secs); edge=crossing(a,b,D)
        stills(old,new,still2,png)
    print("changed:",D); print("outside:",out); print("pixels changed at",pix); print("newly over edge:",edge[:5],len(edge)); print(f"code {time.time()-t:.0f} s")
