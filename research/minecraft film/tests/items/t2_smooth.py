"""Four ways to move an item along the same line; then measure in the pictures where it really was."""
import sys; sys.path.insert(0, "research/minecraft film/tests/items")
from lib import *
from PIL import Image
cam = front(8)
N = 60
ways = ["tp", "trans", "tpdur", "interp"]
y = lambda k: CY + 3 - 2 * k
A, B = CX - 2, CX + 2
D = 180        # game ticks we ask the game to glide (about 3 ticks go by for one picture)
c = [box(w, m, (A, y(k), .5), (.5, .5, .5), more=",teleport_duration:59" if w == "tpdur" else "")
     for k, (w, m) in enumerate(zip(ways, ["red_concrete", "lime_concrete", "yellow_concrete", "white_concrete"]))]
fr = start(c, cam, wall="black_concrete")
for i in range(N):
    x = 4 * i / (N - 1)
    cmd = ["time query gametime", tp("tp", (A + x, y(0), .5)), merge("trans", boxtr((.5, .5, .5), move=(x, 0, 0)))]
    if i == 0:
        cmd += [tp("tpdur", (B, y(2), .5)),
                merge("interp", boxtr((.5, .5, .5), move=(4, 0, 0)) + f",start_interpolation:0,interpolation_duration:{D}")]
    fr.append({"cmd": cmd, "cam": cam, "settle": 2, "file": "x"})
if "measure" not in sys.argv:
    shoot("2b four ways to move", fr, [1, 10, 20, 30, 40, 50, 60])
rows = []
for i in range(1, N + 1):
    im = Image.open(OUT + f"2b four ways to move\\f{i:05d}.png").convert("RGB")
    r = []
    for k, yy in enumerate((245, 515, 768, 1018)):
        v = [max(im.getpixel((x, yy))) for x in range(720)]
        xs = [x for x in range(720) if v[x] > max(v) - 8]          # the front face only
        r.append(sum(xs) / len(xs))
    rows.append(r)
for k, w in enumerate(ways):
    s = [rows[i + 1][k] - rows[i][k] for i in range(N - 1)]
    print(w, "from", round(rows[0][k]), "to", round(rows[-1][k]), "steps:", " ".join(f"{v:.1f}" for v in s))
