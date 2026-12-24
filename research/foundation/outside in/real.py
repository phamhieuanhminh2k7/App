# REAL runs in a test copy: reference -> workflow -> first silent video; then notes nobody owns. Paid. One process: the app's server and this driver.
#   python "research/foundation/outside in/real.py" build data talk | run data talk | second data ... | notes data | resume ...
import os,sys,json,time,shutil,threading,subprocess
sys.stdout.reconfigure(encoding="utf-8"); APP=os.getcwd(); HERE="research/foundation/outside in"; T="C:/Users/Quan/raw-work/outside/copy"
os.environ.pop("FLOW_STAND_IN",None); os.makedirs(T+"/state",exist_ok=True); os.makedirs(T+"/work",exist_ok=True)
os.environ.update(SKILLS_HOME=T+"/skills",PROJECTS_HOME=T+"/projects",LOGS_HOME=T+"/logs",APP_NOTE=T+"/state/app.json",LEARN_WAIT="999999",VOICE_STANDIN="limit",CLAUDE_CODE_DISABLE_AUTO_MEMORY="1")
for k in ("skills","projects","logs"): os.makedirs(f"{T}/{k}",exist_ok=True)
json.dump({"work":T+"/work"},open(T+"/state/app.json","w"))
sys.path.insert(0,"engine"); import flow_tools, build_from_reference as B, build_add_agent as N, flow_skill as FS
DO,ARGS=sys.argv[1],sys.argv[2:]; sys.argv=sys.argv[:1]; import app as AP
AP.Info.ask=lambda self:None
for p in range(8960,8980):
    try: srv=AP.Server(("127.0.0.1",p),AP.Answer); break
    except OSError: pass
app=AP.Answer.app=AP.App(p); threading.Thread(target=srv.serve_forever,daemon=True).start()
OUT=HERE+"/real"; os.makedirs(OUT,exist_ok=True)
def say(*a):
    t=time.strftime("%H:%M:%S ")+" ".join(map(str,a)); print(t,flush=True); open(OUT+"/log.txt","a",encoding="utf-8").write(t+"\n")
BENCH="C:/Users/Quan/raw-work/bench/"
import glob
IN={"data":[{"wish":"Why electric cars got cheap: the price of battery packs fell by about 90 percent in little more than ten years.","facts":"2010: about 1,200 dollars a kWh\n2015: about 400 dollars a kWh\n2020: about 150 dollars a kWh\n2023: about 139 dollars a kWh\n(test data given by hand for this trial, rounded; not checked)"},
            {"wish":"How much sleep animals get: a giraffe sleeps 2 hours a day, a bat almost 20.","facts":"giraffe: about 2 hours a day\nhorse: about 3 hours\nhuman: about 8 hours\ncat: about 13 hours\nbrown bat: about 20 hours\n(test data given by hand for this trial, rounded; not checked)"},
            {"wish":"Where a day's water goes at home: the shower, the toilet, the kitchen.","facts":"a home uses about 120 litres a person a day\nshower and bath: about 43 litres\ntoilet: about 32 litres\nlaundry: about 14 litres\ndishes: about 7 litres\n(test data given by hand for this trial, rounded; not checked)"}],
    "talk":[{"footage":[BENCH+"set 01 person talking/footage/daniel talking to camera.webm"]}]}
NAME={"data":"Data Story","talk":"Talking Day"}
def finish(r,minutes=40):
    t0=time.time(); was=""
    while time.time()-t0<minutes*60:
        for g,x in list(r.R.items()):
            if x["state"]=="approval" and not r.at_work(): say("  approved (STAND-IN):",g); r.approve(g)
        v=r.view(); now=" | ".join(f"{k} {s['state']} {s['credits']} {s['now']}"+(" ERR "+s["error"] if s["error"] else "") for k,s in v["steps"].items() if s["state"]=="working" or s["error"])
        if now!=was: say(f"  [{v['state']}, {v['credits']} credits]",now[:400]); was=now
        if v["state"]=="finished" and not r.at_work(): return True
        if any(s["state"]=="failed" for s in v["steps"].values()): return False
        if v["state"] not in("running","finished") or v["hold"]: say("  stands:",v["state"],v["hold"],v["says"][-1:]); 
        if v["hold"]: r.go_on()
        time.sleep(1)
def keep(r,tag):
    d=f"{OUT}/{tag}"; os.makedirs(d,exist_ok=True); v=r.view()
    json.dump({"video":r.name,"branch":r.d["branch"],"state":v["state"],"credits":v["credits"],"steps":{k:{x:s.get(x) for x in("state","credits","seconds","said","error")} for k,s in v["steps"].items()},"says":[[x["who"],x["text"]] for x in v["says"]]},open(d+"/run.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
    for g,x in r.R.items():
        if x["v"]: open(f"{d}/{g}.txt","w",encoding="utf-8").write(r.load_content(g,x["v"])["text"])
    if r.R["film"]["v"]:
        f=r.load_content("film",r.R["film"]["v"])["files"][0]; L=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)
        shutil.copy(f,f"C:/Users/Quan/raw-work/outside/{tag}.mp4"); wide=r.view and FS.read(r.d["skill"]).get("shape")=="wide"; subprocess.run(["ffmpeg","-y","-v","error","-threads","6","-i",f,"-vf",f"fps={12/L:.5f}:start_time={-L/24:.3f},scale={400 if wide else 230}:-2,tile={'4x3' if wide else '6x2'}:padding=4","-frames:v","1",f"C:/Users/Quan/raw-work/outside/{tag}.jpg"]); say("  film",f"{L:.1f} s ->",tag)
def video(ref,n,branch="main"):
    i=app.flows.new_video({"skill":NAME[ref],"branch":branch,"title":f"{NAME[ref]} {n+1}"},show=False)["video"]; r=app.flows.run(i)
    for k,v in IN[ref][n].items():
        if isinstance(v,list): app.flows.add(r,v); r.give(k,[m["id"] for m in r.d["materials"]])
        else: r.give(k,{"text":v})
    return r
def find(title): i=next(v["name"] for v in app.flows.videos() if v["title"]==title); return app.flows.run(i)
def build(ref):
    t=time.time(); f=f"C:/Users/Quan/raw-work/outside/{ref}"; led=f"{OUT}/build {ref}"; B1=B.build(NAME[ref],f,B.asker(led)); open(f"{OUT}/{ref} say back.md","w",encoding="utf-8").write(B1["say_back"]+"\n\n"+"\n".join(f"{q['text']} {' / '.join(q['choices'])} (guess: {q['guess']})" for q in B1["questions"]))
    L=[json.loads(l) for l in open(led+"/ledger.jsonl",encoding="utf-8")]; say("built",ref,f"in {time.time()-t:.0f} s, ${sum(x['dollars'] for x in L):.3f}",B1["agents"]); json.dump(FS.on(FS.read(NAME[ref])),open(f"{OUT}/{ref} flow.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
def run(ref,n=0):
    t=time.time(); r=video(ref,n); r.start(); ok=finish(r); say(ref,n+1,"finished" if ok else "DID NOT FINISH",f"{time.time()-t:.0f} s,",r.view()["credits"],"credits"); keep(r,f"{ref} {n+1}"); return r
ask=B.asker(OUT+"/notes")
def note(r,text,at=None):
    c=r.view()["credits"]; t=time.time(); a=N.take_note(r,text,ask,at); say("NOTE",repr(text),"->",[(x["how"],x.get("agent"),x.get("branch"),x["layer"],x["change"],x["say"]) for x in a]); ok=finish(r); say("   ",ok,f"{r.view()['credits']-c} credits, {time.time()-t:.0f} s"); return a
try:
    if DO=="build": [build(x) for x in ARGS]
    elif DO=="run":
        L=[threading.Thread(target=run,args=(x,)) for x in ARGS]; [(l.start(),time.sleep(2)) for l in L]; [l.join() for l in L]
    elif DO=="second": run(ARGS[0],int(ARGS[1]))
    elif DO=="py": exec(open(ARGS[0],encoding="utf-8").read())
finally:
    app.flows.end() if hasattr(app.flows,"end") else None; os._exit(0)
