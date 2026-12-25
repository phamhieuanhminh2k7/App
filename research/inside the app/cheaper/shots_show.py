# TWO OR THREE SHOTS OF THE CHEAP ANIMATOR (video 2, runs/mc shadow animator.txt), filmed as stills beside Sonnet's stills of the same shots. Free; the game mod2 has to run.   python ".../shots_show.py" 3,9,20
import os, sys, json, glob
HERE = os.path.dirname(os.path.abspath(__file__)); P = [int(x) for x in sys.argv[1].split(",")]; sys.argv = ["places_show.py", "shots", "2"]; sys.path.insert(0, HERE)
import places_show as Q, flow_grow as G, flow_tools_mc as M
from PIL import Image, ImageDraw
run = Q.run; V = json.load(open(os.path.join(Q.APP, "cache", "cheaper", "mc animator", "projects", Q.V[1], "flow", "grow", "animator.0.json"), encoding="utf-8"))["works"]; got = G.stills_of(run, "animator.0", {"shots": V["cheap"]["shots"]}, "cheap shots", only=P, tell=lambda t: t and print(t, flush=True))["shots"]; print(got)
T = [sorted(glob.glob(os.path.join(glob.escape(os.path.join(Q.FROM, "projects", Q.V[1], "flow", "mc", "stills")), f"Shot {n:02d} *.png")), key=os.path.getmtime)[-1] for n in P]; w, h = 1080, 480; s = .75; cw, ch = int(w * s), int(h * s); im = Image.new("RGB", (2 * cw + 12, (ch + 34) * len(P)), "white"); d = ImageDraw.Draw(im)
for y, (a, b) in enumerate(zip(T, got)):
    for x, (n, f) in enumerate((("Sonnet, as in the video", a), ("cheap", b))): q = Image.open(f).convert("RGB"); im.paste(q.crop((0, 0, w, min(h, q.height))).resize((cw, ch), Image.LANCZOS), (x * (cw + 12), y * (ch + 34) + 34)); d.text((x * (cw + 12) + 6, y * (ch + 34) + 6), f"shot {P[y]}: {n}", font=M.font(20), fill="black")
im.save(os.path.join(HERE, "pictures", "shots 2, cheap animator.png"))
