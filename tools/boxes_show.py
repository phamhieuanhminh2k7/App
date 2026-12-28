# Draws the paper workflows of research/breakdown/<kind>/boxes.json in the app's builder page, WITHOUT touching the owner's skills:
# it builds each as a skill in its own folder (cache/breakdown/skills) and starts a copy of the app on its own port that sees only them.
# Nothing is run by an agent: the boxes are only drawn.
#   python tools/boxes_show.py            -> builds the skills, says what each file lacks
#   python tools/boxes_show.py --serve 8795   -> the same, then the app on that port (its address and key: cache/breakdown/app.json)
import os, sys, json, glob, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); HOME = os.path.join(APP, "cache", "breakdown")
os.makedirs(os.path.join(HOME, "skills"), exist_ok=True)
os.environ.update(WORKSPACE=os.path.join(HOME, "workspace"), APP_NOTE=os.path.join(HOME, "app.json"))
sys.path.insert(0, os.path.join(APP, "engine")); sys.stdout.reconfigure(encoding="utf-8")
import flow_skill as FS
for f in glob.glob(os.path.join(HOME, "skills", "*.flow")): os.remove(f)     # only this folder's own copies, made here before
good = 0
for f in sorted(glob.glob(os.path.join(APP, "research", "breakdown", "*", "boxes.json"))):
    kind = os.path.basename(os.path.dirname(f))
    try:
        d = json.load(open(f, encoding="utf-8")); name = FS.new(kind.capitalize(), {"resources": d["resources"], "agents": d["agents"]})
        print(f"drawn: {kind}  ({len(d['agents'])} agents, {len(d['resources'])} resources)"); good += 1
    except (FS.SkillError, KeyError, ValueError, TypeError) as e: print(f"NOT drawn: {kind}: {e}")
print(good, "workflows")
if "--serve" in sys.argv:
    port = sys.argv[sys.argv.index("--serve") + 1]
    sys.exit(subprocess.call([sys.executable, "-u", os.path.join(APP, "engine", "app.py"), "--no-open", "--port", port], cwd=APP, env={**os.environ, "PYTHONIOENCODING": "utf-8"}))
