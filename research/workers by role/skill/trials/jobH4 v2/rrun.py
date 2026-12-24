import sys, math, re, os
D=os.path.dirname(__file__); sys.path.insert(0,D)
from checks import load
src=open(D+"/shared/render.py",encoding="utf-8").read().strip()
src=re.sub(r"^```\w*\s*|\s*```$","",src)
g={}; exec(compile(src,"render.py","exec"),g)
for p in sys.argv[1:]:
    d=load(p); bad=[]; out=0; over=0
    for n in range(601):
        t=n/10
        try:
            S=g["draw"](d,t)
            for s in S:
                if any(isinstance(v,float) and v!=v for v in s.values()): bad.append((t,"NaN"))
        except Exception as e: bad.append((t,repr(e))); break
    print(p,"renderer:",len(bad),"errors",bad[:2],"shapes at 30s:",len(g["draw"](d,30)) if not bad else "-")
