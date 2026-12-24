# THE DRAWN CHECK: the comparison by data is blind to what the renderer does. Before and after are DRAWN at up to three seconds
# of the change: nothing to be seen -> refused; something newly runs off the sides -> refused. No model.   python drawn.py METHOD ROUND [held]
import os, sys, json
HERE = os.path.dirname(os.path.relpath(os.path.abspath(__file__))) or "."
sys.path[:0] = [HERE, "tools", "engine"]
sys.dont_write_bytecode = True
if len(sys.argv) > 3: os.environ["SET"] = "held"
import model as M, path as P, safe, numpy as np
import run as R
from PIL import Image
method, rnd = sys.argv[1], sys.argv[2]
def edges(a):
    g = a[5, 5].astype(int); side = np.concatenate([a[:, :4], a[:, -4:]], 1).astype(int); return float((np.abs(side - g).sum(2) > 90).mean())
def look(B, V, secs):
    p = f"{HERE}/stills/_d_{method}_{rnd}{R.SET}.png"; M.still(B, V, secs, p); im = np.array(Image.open(p).convert("RGB")); os.remove(p)
    w = 270; return [im[:, i * (w + 6): i * (w + 6) + w] for i in range(len(secs))]
rows = R.judged(method, rnd); out = []
for x in rows:
    n = next(q for q in R.NOTES if q["id"] == x["id"])
    if n["wf"] == "E": continue
    B = R.before_of(n); V = json.load(open(f"{HERE}/runs/{method}_{rnd}{R.SET}/{x['id']}_{x['k']}.json", encoding="utf-8"))["V"]
    ch = P.diff(M.trace(B, B["V"]), M.trace(B, V))
    if not ch: continue
    fr = sorted({f for f, k, q in ch}); secs = sorted({fr[int(len(fr) * u)] / 10 + .05 for u in (.2, .55, .9)})
    motion_only = {q for f, k, q in ch} <= {"speed", "act", "enter"}
    try:
        with safe.heavy("the fix: drawn check"): a, b = look(B, B["V"], secs), look(B, V, secs)
    except Exception as e: out.append(dict(x, drawn=f"cannot be drawn: {type(e).__name__}")); continue
    changed = max(float((np.abs(p.astype(int) - q.astype(int)).sum(2) > 40).mean()) for p, q in zip(a, b))
    off = any(edges(q) > edges(p) + .01 for p, q in zip(a, b))
    flag = "nothing to be seen" if changed < .0015 and not motion_only else "runs off the sides" if off else ""
    out.append(dict(x, drawn=flag, changed=round(changed, 4), motion_only=motion_only))
json.dump(out, open(f"{HERE}/runs/{method}_{rnd}{R.SET}.drawn.json", "w"), indent=0)
c = lambda v: sum(x["verdict"] == v for x in rows)
flagged_right = [x for x in out if x["drawn"] and x["verdict"] == "right"]; flagged_wrong = [x for x in out if x["drawn"] and x["verdict"] == "wrong"]
print(f"{method} {rnd} {R.SET}: by data right {c('right')} refused {c('refused')} wrong-passed {c('wrong')} of {len(rows)} | drawn {len(out)} results: {sum(x['motion_only'] for x in out if 'motion_only' in x)} only movement (stills blind) | "
      f"'right' but wrong on screen: {len(flagged_right)} | 'wrong' that the drawn check would also stop: {len(flagged_wrong)}")
for x in flagged_right: print("  ", x["id"], x["k"], x["drawn"])
