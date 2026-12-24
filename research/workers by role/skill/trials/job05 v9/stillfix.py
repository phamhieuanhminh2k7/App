import sys, os, json
HERE = os.path.dirname(__file__); sys.path.insert(0, HERE)
from common import *
import build as B
from stills import sheet
L = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8"))
d = L("b_look.json"); print("before", B.centred_check(d))
e = B.centre(d); print("after", B.centred_check(e), check(e))
if not check(e): json.dump(e, open(os.path.join(HERE, "b.json"), "w"), indent=1)
P = os.path.join(os.path.dirname(HERE), "..", "..", "pictures", "trial job05 v9.png")
rows = [(["(a) one Haiku alone", "1 call  $%.4f", "faults by code: 0"], L("a.json")), (["(b) the skill's way"], L("b.json")), (["(c) one Sonnet alone"], L("c.json"))]
