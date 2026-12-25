# the stage on footage that is there already, without any model: python stage_test.py <film.js text file or ''> <seconds...>
import sys, os, json, types; sys.path.insert(0,"engine"); sys.stdout.reconfigure(encoding="utf-8")
import bench as B, bench_talk as K, bench_talk_work as TW, bench_few_work as F, safe
d=os.path.join("cache","talk short","few test","maker"); S=safe.read_json(d+"/bench.json"); S["words"]=os.path.abspath(d+"/words.json"); safe.write_json(d+"/bench.json",S); K.talk_js(d)
plan=open("research/inside the app/talk/capture/daniel_speaks/plan.md",encoding="utf-8").read()
TW.store_of=lambda run: os.path.abspath("skills/Talk Short (few) (its things)/store")
job=types.SimpleNamespace(run=None,used={},read=lambda x:{})
if os.path.isfile(d+"/page/film.js"): os.remove(d+"/page/film.js")
F.lay_stage(job,d,plan)
if sys.argv[1]: open(d+"/page/film.js","a",encoding="utf-8").write("\n"+open(sys.argv[1],encoding="utf-8").read())
import time; t=time.time(); P,said,_,_=B.mine(d,[round(float(x)*30) for x in sys.argv[2:]]); print(round(time.time()-t,1),"s"); print("\n".join(said))
L=[(P[round(float(x)*30)],x) for x in sys.argv[2:]]; B.board([L[k:k+8] for k in range(0,len(L),8)],8,240).save(os.path.join(os.environ["OUT"],"stage.jpg"),quality=88)
