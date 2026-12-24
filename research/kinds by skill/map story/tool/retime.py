# A film made on estimated word seconds -> the same film on the real voice: every bare second moves with the words round it; what hangs on words moves by itself.
# usage: python "research/kinds by skill/map story/tool/retime.py" <film.json> <old words.json> <new words.json> <new film.json> <new words path to write into the film>
import sys, json, bisect
f, old, new, out, name = sys.argv[1:6]; J = lambda p: json.load(open(p, encoding="utf-8")); F, A, B = J(f), J(old), J(new); a, b = [w["start"] for w in A["words"]] + [A["length"]], [w["start"] for w in B["words"]] + [B["length"]]
if len(a) != len(b): sys.exit("the two word lists are not the same script")
moved = 0
def t(x):
    global moved
    if isinstance(x, bool) or not isinstance(x, (int, float)): return x
    moved += 1
    if x <= a[0]: return x
    i = min(bisect.bisect_right(a, x) - 1, len(a) - 2); return round(b[i] + (x - a[i]) / max(.01, a[i + 1] - a[i]) * (b[i + 1] - b[i]), 2)
def walk(o):
    for k in ("at", "until", "goes", "lands", "sinks"):
        if k in o: o[k] = t(o[k])
    if isinstance(o.get("by"), dict): o["by"] = {k: t(v) for k, v in o["by"].items()}
    if isinstance(o.get("becomes"), dict): walk(o["becomes"])
    if isinstance(o.get("scale"), list) and len(o["scale"]) > 2: o["scale"][2] = t(o["scale"][2])
    for r in o.get("rows") or []: walk(r)
for o in F["camera"] + F["things"]: walk(o)
C = F["camera"]                          # a move that the quicker voice would cut into gets shorter
import re
W = [re.sub(r"[^\w]", "", w["word"].lower()) for w in B["words"]]
F["words"] = name; F.pop("length", None); json.dump(F, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=0); print(f"{moved} bare seconds moved")
