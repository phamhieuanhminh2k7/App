import sys,os,shutil
sys.stdout.reconfigure(encoding="utf-8"); sys.path.insert(0,"engine"); import watch_reference as W
H="C:/Users/Quan/raw-work/"; K="research/kinds by skill/"
R={"data":K+"data story/app run/result coal/video.mp4","anim":K+"animation 2d/app run/why do we get goosebumps.mp4","hands":H+"bench/set 02 hands making/reference/patata tortilla recipe.webm"}
for n,v in R.items():
    d=H+"outside/"+n
    if os.path.isfile(d+"/tables.json"): continue
    if os.path.isdir(H+"watchers/"+n) and not os.path.isdir(d): shutil.copytree(H+"watchers/"+n,d)
    os.makedirs(d,exist_ok=True)
    try: W.watch(v,d,at_once=6,say=lambda *a:print(n,*a,flush=True))
    except Exception as e: import traceback; traceback.print_exc()
d=H+"outside/talk"; os.path.isdir(d) or shutil.copytree(H+"watchers/raw",d)
