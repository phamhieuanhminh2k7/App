import sys, json
sys.path.insert(0, "tools"); sys.path.insert(0, "research/workers by role/skill/trials/job07 v1")
from role_run import call
from join import load
D = "research/workers by role/skill/trials/job07 v1"; tag = sys.argv[1]
pos, mv, co = (load(f"{D}/out/{n}.json") for n in ("position","moves","callouts"))
L = {("white",k):v for k,v in zip("king queen rook bishop knight pawn".split(), "KQRBNP")}
at = {p["square"]: L[("white",p["kind"])] if p["side"]=="white" else L[("white",p["kind"])].lower() for p in pos["pieces"]}
board = "\n".join(str(r)+" "+" ".join(at.get(f+str(r),".") for f in "abcdefgh") for r in range(8,0,-1)) + "\n  a b c d e f g h"
p = ("THE ORDER: 20 seconds: replay the fool's mate on a drawn board: 1. f3 e5 2. g4 Qh4 mate. Pieces slide, the mating line lights up at the end.\n"
     "The joined result, summarised by code (capitals are white). Board at second 0, as drawn:\n" + board +
     "\nSlides (piece slides between the squares): " + json.dumps(mv["moves"]) +
     "\nWords and light: " + json.dumps(co) +
     "\nThe title is above the board, captions below it; code lights every square from light.from to light.to in red.\n"
     'Look once. Say no only for what a viewer would notice as wrong. Answer only {"ok":true} or {"ok":false,"role":"position|moves|callouts","change":"..."}')
r = call(role="look-"+tag, model="sonnet", prompt=p, out=f"{D}/run/look.{tag}.json", run=D+"/run")
print(r["ok"], r["text"], r["seconds"], r["dollars"])
