# development notes (mine; not part of the test). python dev.py
from common import *
import path as P, sys, json, os
run = f"{HERE}/runs/dev"; os.makedirs(run, exist_ok=True)
DEV = [("data", "make the big 50 at the start much bigger", 1.0), ("data", "the little people are too busy, calm them down", 9.0), ("map", "the red country should be yellow", 8.0),
       ("map", "bring the Lesotho label in from the left", 11.0), ("paper", "slower when it folds here", 6.0), ("paper", "change the word nothing to zilch", 1.8),
       ("bees", "draw a different spoon, i hate this one", 2.0), ("bees", "bigger honey jar please, way bigger", 12.0), ("bees", "put a flower somewhere when she talks about flowers", 20.0), ("data", "that 68 should be less bouncy", 9.0)]
for i, (n, note, at) in enumerate(DEV):
    if sys.argv[1:] and str(i) not in sys.argv[1:]: continue
    v = Video(n); v.page("page.html"); rows = P.rows_of(v)
    try: r = P.run_note(v, rows, note, at, run, f"d{i}")
    except Exception as e:
        import traceback; traceback.print_exc(); continue
    print(i, n, note, "->", "REFUSED" if r["refused"] else "applied", "|", r["says"], f"| model {r['sec_model']:.1f} check {r['sec_check']:.1f} wait {r.get('wait',0):.1f}")
    if not r["refused"]:
        from PIL import Image
        ims = [see.image(x) for x in r["stills"][1] + r["stills"][2]]; S = Image.new("RGB", (sum(i_.width + 6 for i_ in ims), ims[0].height), (255, 0, 255)); x = 0
        for im in ims: S.paste(im, (x, 0)); x += im.width + 6
        S.save(f"{run}/d{i}.png"); print("   form", json.dumps(r["form"].get("changes"))[:250])
