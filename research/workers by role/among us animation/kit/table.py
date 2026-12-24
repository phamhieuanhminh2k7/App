import json,glob,os,collections,sys
sys.stdout.reconfigure(encoding="utf-8")
types=collections.defaultdict(list)
for run in sorted(os.listdir(".")):
    if not os.path.isdir(run) or not os.path.exists(run+"/ledger.jsonl"): continue
    rows=[json.loads(l) for l in open(run+"/ledger.jsonl",encoding="utf-8") if l.strip()]
    mk=[r for r in rows if not r["role"].startswith("fix:")]; fx=[r for r in rows if r["role"].startswith("fix:")]
    def s(rr): return (len(rr), sum(r["dollars"] for r in rr), (max(r["start"]+r["seconds"] for r in rr)-min(r["start"] for r in rr)) if rr else 0)
    a,b=s(mk),s(fx); ms=sum(r["dollars"] for r in mk if r["role"].startswith("manager"))/(a[1] or 1)
    res=json.load(open(run+"/result.json",encoding="utf-8")) if os.path.exists(run+"/result.json") else None
    f=(len(res["faults_draft"]),len(res["faults_after_code"]) if "faults_after_code" in res else None,len(res["faults_made"]),len(res["faults_fix_first"]),len(res["faults_fixed"])) if res else "unfinished"
    out=sum(r["out"] for r in mk); inp=max(r["in"]+r["cache_read"]+r["cache_written"] for r in rows)
    print(f"{run:8} calls {a[0]:2} ${a[1]:.4f} {a[2]:5.0f}s mgr {ms:.2f} out {out:6} | faults d/c/m/ff/f {f} | fix {b[0]} ${b[1]:.4f} {b[2]:4.0f}s | maxin {inp} failed {sum(not r['ok'] for r in rows)}")
    if res:
        for k in ("faults_draft","faults_fix_first","faults_made","faults_fixed"):
            for x in res[k]: types[(k,x["file"],x["type"])].append(run)
if "types" in sys.argv:
    for k,v in sorted(types.items()): print(k,len(v),v[:6])
# per role
if "roles" in sys.argv:
    agg=collections.defaultdict(lambda:[0,0,0,0])
    for run in os.listdir("."):
        if os.path.exists(run+"/ledger.jsonl"):
            for l in open(run+"/ledger.jsonl",encoding="utf-8"):
                r=json.loads(l)
                if r["model"]=="haiku" or r["role"].startswith("manager"):
                    a=agg[(r["role"],r["model"])]; a[0]+=1;a[1]+=r["out"];a[2]+=r["seconds"];a[3]+=r["dollars"]
    for k,a in sorted(agg.items()): print(k,"n",a[0],"out",a[1]//a[0],"s",round(a[2]/a[0]),"$",round(a[3]/a[0],4))
