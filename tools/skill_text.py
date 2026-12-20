# Puts the text of one agent's first draft (skills/<name> (first draft)/<agent id>.md) into the skill file, through the running app
# (the same call the page's "Skill" window makes), on main or on a branch. The app must be open.
#   python tools/skill_text.py "Among Us Short" script_writer [branch]
import os, sys, json, urllib.request
APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
name, agent = sys.argv[1], sys.argv[2]; branch = sys.argv[3] if len(sys.argv) > 3 else None
note = json.load(open(os.environ.get("APP_NOTE") or os.path.join(APP, "cache", "app.json"), encoding="utf-8"))
text = open(os.path.join(APP, "skills", name.lower() + " (first draft)", agent + ".md"), encoding="utf-8").read().strip()
body = json.dumps({"name": name, "branch": branch, "agent": agent, "skill": text}).encode()
with urllib.request.urlopen(urllib.request.Request(note["address"] + "/skill/agent", body, {"X-Key": note["key"], "Content-Type": "application/json"}), timeout=20) as r:
    a = json.load(r)
print("ok" if a.get("ok") else a, agent, len((a.get("agent") or {}).get("skill") or ""), "letters")
