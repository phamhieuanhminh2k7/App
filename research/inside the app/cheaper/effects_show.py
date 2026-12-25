# SONNET'S EFFECTS ABOVE THE CHEAP ONES, laid on the same filmed pictures of lead 1 (only read) by the app's own hand (flow_tools_short.painted). Free.   python "research/inside the app/cheaper/effects_show.py" <video number> <pictures by comma>
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); N, P = int(sys.argv[1]), [int(x) for x in sys.argv[2].split(",")]; sys.argv = ["places_show.py", "none", str(N)]; sys.path.insert(0, HERE)
import numpy as np, places_show as Q, flow_tools_short as S, flow_tools_mc as M
from PIL import Image, ImageDraw
run = Q.run; fr = next(d for d in [os.path.join(M.HOME, "out", "app run", x) for x in os.listdir(os.path.join(M.HOME, "out", "app run"))] if d.endswith(os.path.basename(run.folder))); L = S.read_log(Q.last(run, "anim_log")); K = S.look(run)
cheap = [json.loads(l) for l in open(Q.LOG, encoding="utf-8")]; cheap = [x for x in cheap if x["video"] == N and x["agent"] == "fx_maker.0"][-1]
W = [("Sonnet", run.load_content("effects", 1)["text"]), (f"cheap, {cheap['credits']:g} credits", cheap["out"]["effects"])]; w, h = 300, 533; im = Image.new("RGB", (len(P) * (w + 8), 2 * (h + 30)), "white"); d = ImageDraw.Draw(im)
for y, (name, t) in enumerate(W):
    X = [x for x in S.rows_json(t)[0] if x.get("do") in S.FX and all(x.get(f) not in (None, "") for f in S.FX[x["do"]])]; print(name, len(X), {k: sum(x["do"] == k for x in X) for k in {x["do"] for x in X}})
    for x, f in enumerate(P): a = S.painted(np.asarray(Image.open(os.path.join(fr, f"f{f:05d}.png")).convert("RGB")), f, X, [], [q for q in L if q["a"] <= f <= q["b"]], K); im.paste(Image.fromarray(a).resize((w, h), Image.LANCZOS), (x * (w + 8), y * (h + 30) + 28)); d.text((x * (w + 8) + 4, y * (h + 30) + 4), f"{name}: picture {f}", font=M.font(16), fill="black")
os.makedirs(os.path.join(HERE, "pictures"), exist_ok=True); im.save(os.path.join(HERE, "pictures", f"effects {N}.png"))
