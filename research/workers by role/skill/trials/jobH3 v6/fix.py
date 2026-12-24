import sys, json, copy, time
sys.path.insert(0,"../../../../../tools"); sys.path.insert(0,".")
import h3
h3.SIZE["van"]=((700,900),(220,320),6)          # the wish changes the rule: sheet, order and check follow
import run, prompts
WISH="The user asks for one change: make the van a big YELLOW lorry, about twice as long as before (w 700 to 900, its largest shape yellow, still with cab, windows and wheels). Change nothing else that this does not need."
def wish(d,way):
    v=d["drawings" if way=="b" else "things"]["van"]; F=[]
    if not 700<=v["w"]<=900: F.append(f"wish: van w is {v['w']}, must be 700 to 900")
    big=max((s for s in v["shapes"] if h3.sbox(s)),key=lambda s:h3.area(h3.sbox(s)))
    if big[-1]!="yellow": F.append("wish: the van's largest shape is not yellow")
    return F
def px(d,way):
    W=h3.build(copy.deepcopy(d)) if way=="b" else d
    return {i+1: round(W["things"]["van"]["w"]*1080/W["lines"][i]["camera"][2]) for i in (2,3)}
def judge(way,d):
    try: return wish(d,way)+run.judge_data(way,d)
    except Exception as ex: return [f"breaks the program: {ex!r}"]
def jd(way,d): return h3.check_world(h3.build(copy.deepcopy(d)) if way=="b" else d)
run.judge_data=jd
def fixway(way,old):
    d0,_=h3.load(old); head=prompts.SHEET if way=="b" else prompts.PLAIN
    t=time.time(); d=None; prompt=f"{head}\n\nYOUR FILE:\n{json.dumps(d0,separators=(',',':'))}\n\n{WISH}\nAnswer with the whole file."
    for n in (1,2):
        run.ask(way,"fix","haiku",prompt,f"{way}/fix{n}.json")
        new,err=h3.load(f"{way}/fix{n}.json")
        if new is None: F=[err]
        elif way=="b":
            d=copy.deepcopy(d0); d["drawings"]["van"]=(new.get("drawings") or {}).get("van",d0["drawings"]["van"]); print("code repair:",h3.code_repair(d))
            print("changed but not asked, dropped:",[k for k,v in (new.get("drawings") or {}).items() if k!="van" and v!=d0["drawings"].get(k)])
            F=judge(way,d)
        else:
            d=new; F=judge(way,d)
            ch=[k for k,v in d.get("things",{}).items() if k!="van" and v!=d0["things"].get(k)]; print("other drawings changed:",ch,"| start moved:",[k for k,v in d.get("start",{}).items() if v!=d0["start"].get(k)])
        print(way,"round",n,len(F),"faults"); print("\n".join(F[:14]))
        if d: json.dump(d,open(f"{way}/fixed.json","w",encoding="utf-8"))
        if not F: break
        prompt=f"{head}\n\n{WISH}\n\nYOUR FILE:\n{json.dumps(d if d else d0,separators=(',',':'))}\n\nA program found these faults:\n{run.lines(F)}\n\nChange only what these need. Answer with the whole file."
    print(way,"seconds",round(time.time()-t),"| van px lines 3,4 before",px(d0,way) if way=="b" else px(d0,way),"after",px(d,way) if d else None)
fixway(sys.argv[1], sys.argv[2])
