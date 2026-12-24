import sys, os, json
HERE = os.path.dirname(__file__); sys.path[:0] = [HERE, "tools"]
from role_run import call
import orders as O
sys.stdout.reconfigure(encoding="utf-8")
d = json.load(open(os.path.join(HERE, "b_green.json"), encoding="utf-8"))
items = "\n".join(json.dumps({k: it[k] for k in ("id", "text", "x", "y", "size", "tx", "ty", "font", "at") if k in it}) for it in d["items"])
r = call(os.path.join(HERE, "b"), "look", "sonnet", O.LOOK.format(point=O.POINT, job=O.JOB, items=items, parts=json.dumps(d["parts"], separators=(",", ":"))), os.path.join(HERE, "b", "look.txt"), timeout=600)
print(r["ok"], r["text"], r["dollars"], r["seconds"])
