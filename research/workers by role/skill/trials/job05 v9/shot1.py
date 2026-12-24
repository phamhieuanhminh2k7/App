import sys, os, json
HERE = os.path.dirname(__file__); sys.path.insert(0, HERE)
from stills import sheet
L = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8"))
sheet([(["(a) one Haiku alone"], L("a.json")), (["(b) the skill (after look)"], L("b_look.json")), (["(c) one Sonnet alone"], L("c.json"))], os.path.join(HERE, "stills1.png"))
