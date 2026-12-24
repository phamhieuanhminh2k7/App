# Free check of face.py (no model call, nothing paid, nothing downloaded). The real face model runs on empty pictures only.
import os
import common as c
import face
np = c.np
ok = bad = 0
def is_(what, good):
    global ok, bad
    ok += bool(good); bad += not good
    if not good: print("FAILED:", what)

t = face.tiles(1920, 1080)
is_("every square lies inside the picture", all(x >= 0 and y >= 0 and x + a <= 1920 and y + b <= 1080 for x, y, a, b in t))
is_("the squares reach both sides", max(x + a for x, y, a, b in t[1:]) == 1920 and min(x for x, *_ in t) == 0)
is_("small squares lie inside", all(x >= 0 and y >= 0 and x + a <= 1920 and y + b <= 1080 for x, y, a, b in face.small_tiles(1920, 1080)))
is_("one face found twice is one", len(face.merge([((10, 10, 100, 100), 0.9), ((14, 12, 98, 98), 0.7), ((500, 10, 90, 90), 0.8)])) == 2)
a, b = (10, 10, 100, 100, 1), (600, 10, 90, 90, 1)
is_("a face seen once in three pictures is left out", face.steady([[a, b], [a], [a]]) == [[10, 10, 100, 100]])
is_("two faces stay two", len(face.steady([[a, b], [a, b], [a]])) == 2)
is_("free room: the face at the right leaves the left", face.free_side([(1300, 300, 300, 300)], 1920, 1080).startswith("left 1195"))
is_("free room: nobody", face.free_side([], 1920, 1080) == "all")
m = np.zeros((1080, 1920), np.float32); m[500:800, 400:600] = 1; m[520:800, 1300:1500] = 1
is_("heads from the cut-out: two people, their tops", face.heads_of(m) == [(400, 500, 200, 90), (1300, 520, 200, 84)])
wide = np.zeros((1080, 1920), np.float32); wide[0:600, 300:1800] = 1
is_("a shape wider than a person is no head", face.heads_of(wide) == [])
rows = [{"t": 0.0, "cut": False, "faces": [[900, 200, 300, 300]]}, {"t": 0.5, "cut": True, "faces": [], "heads": [(400, 500, 200, 90)]}, {"t": 1.0, "cut": False, "faces": []}]
txt = face.table(rows, 1920, 1080, 25).splitlines()
is_("a row per half second", len(txt) == 6)
is_("the view number goes up at a cut", txt[3].startswith("0.0 | 1 |") and txt[4].startswith("0.5 | 2 |"))
is_("a guessed head is marked", "400 500 200 90 ?" in txt[4] and "| none |" in txt[5])
with c.turn("check of face.py"):
    F = face.Finder()
    is_("no face in a black picture", F.find(np.zeros((540, 960, 3), np.uint8)) == [])
    is_("no face in noise", F.find(np.random.default_rng(1).integers(0, 255, (540, 960, 3), np.uint8)) == [])
    F.close()
    if os.path.isfile(face.YUNET): is_("YuNet: no face in a black picture or in noise", face.Yunet().find(np.zeros((540, 960, 3), np.uint8)) == [] == face.Yunet().find(np.random.default_rng(1).integers(0, 255, (540, 960, 3), np.uint8)))
    else: print("skipped: YuNet's model is not on this PC")
print(f"test_face: {ok} passed, {bad} failed")
raise SystemExit(bool(bad))
