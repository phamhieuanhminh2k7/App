# the same plan in a tight form (one line a call, no sentences), then the same workers:  python tight.py <name> [effort]
import os, sys, json, random, re
H = os.path.dirname(os.path.abspath(__file__)); name = sys.argv[1]; effort = sys.argv[2] if len(sys.argv) > 2 else None
sys.argv = ["x", name]; sys.path.insert(0, H); import run as R
from cards import PIECES, OTHERS, STATES
cat = [(k, v[0] + (f"  [{STATES[k][0]} -> {STATES[k][1]}]" if k in STATES else "")) for k, v in PIECES.items()] + list(OTHERS.items()); random.Random(7).shuffle(cat)
ends = [(0, 7), (8, 15), (16, 22), (23, 28), (29, 34), (35, 44), (45, 55), (56, 61), (62, 69), (70, 82), (83, 94), (95, 105), (106, 118), (119, 127)]
p = f"""You direct a 47 s upright "words on screen" short, one narrator; other agents set the words. You choose what else the picture does: ONE continuous drawing, one object the whole story lives on.
SCRIPT (number:word)
""" + "\n".join(R.words(a, b) for a, b in ends) + """
AGENTS (brackets: takes over -> leaves; your calls must join up; each agent at most once; call only what shows what the words say)
""" + "\n".join(f"- {k}: {d}" for k, d in cat) + """
Colour sets: blue, red, green, black, warm.
Answer with ONLY lines like these, no sentences, no explanations:
P <colour set>
<agent> <first word> <last word>
Add " | at most 6 words" to a line only where the choice is not plain from the words. Calls in time order, the whole script covered."""
t = R.ask("orchestrator", "opus", p, "plan_tight", effort=effort, timeout=900)
calls = []; pal = "blue"
for ln in t.strip().splitlines():
    m = re.match(r"^P\s+(\w+)", ln.strip())
    if m: pal = m[1]; continue
    m = re.match(r"^(\w+)\s+(\d+)[\s-]+(\d+)\s*(?:\|\s*(.*))?$", ln.strip())
    if m and m[1] in PIECES: calls.append({"agent": m[1], "from": int(m[2]), "to": int(m[3]), "must": [m[4] or "it happens on the words of this moment that say it"], "leaves": STATES.get(m[1], ("", ""))[1]})
json.dump({"idea": "", "palette": pal, "calls": calls}, open(os.path.join(R.ANS, "plan.txt"), "w", encoding="utf-8"), indent=1)
R.plan = lambda: (lambda P: dict(P, handover_faults_first=R.handovers(P)))(json.load(open(os.path.join(R.ANS, "plan.txt"), encoding="utf-8")))
R.NAME = name; R.main()
