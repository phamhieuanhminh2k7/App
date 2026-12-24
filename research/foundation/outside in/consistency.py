# the same reference given N times -> is it the same workflow each time?   python "research/foundation/outside in/consistency.py" haiku|sonnet N data anim ...
import os,sys,json,tempfile
os.environ["APP_NOTE"]=os.path.join(tempfile.mkdtemp(),"a.json"); sys.path[:0]=["engine","tools"]; sys.stdout.reconfigure(encoding="utf-8")
import build_from_reference as B, role_run
from concurrent.futures import ThreadPoolExecutor
model,N,refs=sys.argv[1],int(sys.argv[2]),sys.argv[3:]; H="research/foundation/outside in/consistency"; os.makedirs(H,exist_ok=True)
def one(r,n):
    run=f"{H}/{model} {r}"
    def ask(m,p,role):
        x=role_run.call(run,role,model,p,None,effort="low" if model=="haiku" else "medium",timeout=200); return x["text"]
    t=B.tables("C:/Users/Quan/raw-work/outside/"+r); f=B.read_form(t,ask); A=B.answered(f); return f,B.signature(B.shape(f,A)[0])
for r in refs:
    with ThreadPoolExecutor(3) as p: L=list(p.map(lambda n:one(r,n),range(N)))
    S={s:sum(x[1]==s for x in L) for s in {x[1] for x in L}}; best=max(S.values())
    led=[json.loads(l) for l in open(f"{H}/{model} {r}/ledger.jsonl",encoding="utf-8")]
    print(f"{r} {model}: same workflow {best} of {N}; closed fields: "+"; ".join(f"{k}={sorted(set(json.dumps(x[0][k]) for x in L))}" for k in (*B.FORM,"drawn")),f"| ${sum(x['dollars'] for x in led)/N:.4f} a reading")
    json.dump([x[0] for x in L],open(f"{H}/{model} {r}.json","w",encoding="utf-8"),ensure_ascii=False,indent=1); print("   agents:",[a["id"] for a in B.shape(L[0][0],B.answered(L[0][0]))[0]["agents"]])
