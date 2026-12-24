import sys, os, json
HERE = os.path.dirname(__file__); sys.path.insert(0, HERE)
from stills import sheet
L = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8"))
made = [(["(a) one Haiku alone", "1 call, $0.0048, 39 s", "faults by code: 0 first try", "seen: tiny icons, bare foot"], L("a.json")),
        (["(b) the skill's way", "Sonnet draws, Haiku places", "4 calls + code, $0.092, 87 s", "faults by code: 0 first try", "seen: best icons, biggest text", "(after look + 1 repair on stills)"], L("b.json")),
        (["(c) one Sonnet alone", "1 call, $0.036, 19 s", "faults by code: 0 first try", "seen: clean, small text"], L("c.json"))]
sheet(made, os.path.join("research", "workers by role", "pictures", "trial job05 v9.png"))
sheet([(["(a) after the sugar fix", "$0.0032, 23 s"], L("a_fixed.json")), (["(b) after the sugar fix", "$0.024, 25 s"], L("b_fixed.json")), (["(c) after the sugar fix", "$0.046, 20 s"], L("c_fixed.json"))], os.path.join(HERE, "stills_fixed.png"))
