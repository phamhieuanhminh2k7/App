import json,os
NAMES={"A":"one Sonnet alone","B":"one Haiku alone","L":"one Haiku alone + code check speaks back","C":"his two roles: MAP (where allowed), MOVEMENT, plus STORY and SHOW","D":"six roles by screen thing, reading in order","E":"six roles, all read only the sheet","F":"by kind of knowledge: SPACE, TIME, MOTION, APPEARANCE","G":"roles write meaning (rooms, times, who goes where), code does the geometry","H":"C with a Haiku manager","N":"C with no manager look at the end unless code finds a fault","CL":"C with effort low"}
rows=[]
for run in sorted(os.listdir(".")):
    if not os.path.isdir(run) or not os.path.exists(run+"/ledger.jsonl"): continue
    led=[json.loads(l) for l in open(run+"/ledger.jsonl",encoding="utf-8") if l.strip()]
    res=json.load(open(run+"/result.json",encoding="utf-8")) if os.path.exists(run+"/result.json") else None
    base=run.replace("o2-","").rstrip("0123456789")
    out=[f"# Run {run}: {NAMES[base]}", "Order: "+("the harder one (kit/ORDER2.md)" if run.startswith("o2-") else "the first one (kit/ORDER.md)")]
    for name,rr in (("Making",[r for r in led if not r["role"].startswith("fix:")]),("Fix",[r for r in led if r["role"].startswith("fix:")])):
        if rr: out.append(f"{name}: {len(rr)} calls, ${sum(r['dollars'] for r in rr):.4f}, {max(r['start']+r['seconds'] for r in rr)-min(r['start'] for r in rr):.0f} s on the clock (shared with other runs). Calls: "+", ".join(f"{r['role']} ({r['model']}, {r['seconds']:.0f}s, {r['out']} out)" for r in rr))
    if res:
        for k,t in (("faults_draft","first draft"),("faults_made","made"),("faults_fix_first","right after the map was moved"),("faults_fixed","after the fix")):
            out.append(f"Faults {t}: {len(res[k])}"+"".join(f"\n- {x['file']}: {x['msg']}" for x in res[k][:8]))
        if res.get("verdict"): out.append("Manager's last look: "+res["verdict"].replace("\n"," "))
        out.append("Looked again in the fix: "+", ".join(res["fix_looked_again"]))
    else: out.append("NOT FINISHED (stopped by the time limit during the fix): no fault numbers.")
    open(run+"/RUN.md","w",encoding="utf-8",newline="\n").write("\n".join(out)+"\n")
