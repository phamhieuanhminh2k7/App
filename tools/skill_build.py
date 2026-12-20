# Builds a skill file from its first drafts (plain files in git): skills/<name> (first draft)/workflow.json (the agents' names,
# models and places, the links) and <agent id>.md (each agent's skill text). The .skill file it writes is not in git: after this it
# is the truth, and the owner changes it with each agent in the app. So it never writes over a skill file that is there.
#   python tools/skill_build.py "among us short (first draft)"            -> skills/Among Us Short.skill
#   python tools/skill_build.py "among us short (first draft)" --to <dir>  (a test copy: another skills folder)
import os, sys, json
APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if "--to" in sys.argv: os.environ["SKILLS_HOME"] = sys.argv[sys.argv.index("--to") + 1]
sys.path.insert(0, os.path.join(APP, "engine"))
import skills

def build(folder):
    src = folder if os.path.isabs(folder) else os.path.join(APP, "skills", folder)
    w = json.load(open(os.path.join(src, "workflow.json"), encoding="utf-8")); A = []
    for a in w["agents"]:
        f = os.path.join(src, a["id"] + ".md")
        A.append({**a, "skill": open(f, encoding="utf-8").read().strip() if os.path.isfile(f) else ""})
    d = {"kind": "workflow", "version": 0, "about": w.get("about", ""), "agents": A, "links": w["links"], "branches": {}, "history": []}
    return skills.new(w["name"], d)

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    a = [x for x in sys.argv[1:] if not x.startswith("--") and (sys.argv.index(x) == 0 or sys.argv[sys.argv.index(x) - 1] != "--to")]
    if not a: print(__doc__ or open(__file__, encoding="utf-8").read().split("\nimport")[0]); sys.exit(1)
    try: n = build(a[0]); print(f"written: {skills.path(n)}")
    except skills.SkillError as e: print(f"not written: {e}"); sys.exit(1)
