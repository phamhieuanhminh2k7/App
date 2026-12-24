# the skill's section 9: Haiku looks at every new piece once. call() and the question are look.py's.
import os, sys, json, base64, re
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path[:0] = [HERE, os.path.join(APP, "tools")]; sys.stdout.reconfigure(encoding="utf-8")
import specs, role_run
src = open(HERE + "/look_orig.py", encoding="utf-8").read()
ns = {"json": json, "specs": specs, "os": os, "subprocess": __import__("subprocess"), "time": __import__("time"), "role_run": role_run, "SWAP": {}}
exec(src[src.index("def question"):src.index('if __name__')], ns)
run = os.path.relpath(HERE) + "/runs/look"; res = {}
for i in specs.ALL:
    png = base64.b64encode(open(f"{run}/{i}.png", "rb").read()).decode()
    text, err = ns["call"](run, "look " + i, "haiku", png, ns["question"](i))
    m = re.search(r"\{.*\}", text, re.S)
    try: res[i] = json.loads(m.group(0))
    except Exception: res[i] = {"accept": None, "raw": text[:200] or err}
    a = res[i]; print(i, a.get("accept"), [(s.get("s"), s.get("why")) for s in a.get("states", []) if not s.get("yes")], a.get("writing_why", ""))
json.dump(res, open(run + "/result.json", "w", encoding="utf-8"), indent=1)
