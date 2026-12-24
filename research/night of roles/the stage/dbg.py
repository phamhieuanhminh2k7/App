import sys, os, json; sys.path[:0]=["research/night of roles/the stage","engine"]
import repairs as P, kinetic as K, trace_words as TW, safe
F=K.Film(os.path.abspath("research/night of roles/words A orchestrator/runs/v2/score.json"))
with safe.heavy("the stage: look"):
    raw=[(f,*TW.one_frame(F,f)) for f in range(0,F.frames,3)]
Z=P.zooms(F,raw); print({k:(round(v[0],2),round(v[1]),round(v[2])) for k,v in Z.items()})
x=F.screens[max(i for i,s in enumerate(F.screens) if s.t0<=546)]; print(x.n,x.t0,x.t1,P.zoom_at(F,Z,546))
for f,img,words,shapes,names in raw:
    if x.t0+int(.6*(x.t1-x.t0))<=f<x.t1: print(f,[w["b"] for w in words if w["a"]>.7][:3], len(shapes), [s[1] for s in shapes][:4])
