# Free checks of the animation kit (engine/animkit.py) and the engine functions it added. No model, nothing paid; a few seconds.
#   python tools/test_animkit.py
import os, sys, json, shutil, tempfile, itertools
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path[:0] = [os.path.join(APP, "engine"), HERE]
import animkit as A
from edit import Edit
from draw import Drawer

fails = []
def ok(cond, what):
    print(("ok   " if cond else "FAIL ") + what)
    if not cond: fails.append(what)

def main():
    sys.stdout.reconfigure(encoding="utf-8")
    # places and routes
    names = list(A.PLACES["rooms"]) + list(A.PLACES["halls"])
    bad = [f"{a} > {b}" for a, b in itertools.permutations(names, 2) if not A.route(a, b)]
    ok(not bad, f"a walkable way between every two of the {len(names)} places")
    ok(A.place("elec")[1] == "Electrical" and A.place("the hall to Shields")[1] == "hall Storage-Shields" and A.place("O2")[1] == "O2", "places by their nicknames")
    try: A.place("Kitchen"); ok(False, "an unknown place is refused")
    except A.Refused as e: ok("Rooms:" in str(e), "an unknown place is refused with the list")
    ok(A.color("Grey") == "gray" and len(A.COLORS) == 18, "the game's 18 colours")
    W, H = A.MAP_W, A.MAP_H; pts = list(A.PLACES["nodes"].values()) + [s for g in ("rooms", "halls") for r in A.PLACES[g].values() for s in r["spots"]] + [v["at"] for v in A.PLACES["vents"].values()]
    ok(all(0 < x < W and 0 < y < H for x, y in pts), "every point lies on the map")
    # every piece in a fresh video: valid, fills its time, something moves, the colours asked for
    if not A.files(): print("skip the pieces: the kit's pictures are not in the skill's resources (python tools/animkit_resources.py)"); print("ALL GOOD" if not fails else f"{len(fails)} FAILED"); sys.exit(1 if fails else 0)
    d = tempfile.mkdtemp(prefix="animkit_test_")
    try:
        sys.argv = ["x"]; import animkit_reel as R
        pj, _ = R.build(d); dr = Drawer(pj); p = dr.p
        shots = [i for i in p["tracks"][0]["items"]]
        ok(len(shots) == len(R.REEL) and not any(s["id"].startswith("todo_") for s in shots), "every blank slot was filled by its piece")
        for s in shots:
            a, b = dr.span(s["id"]); parts = s.get("parts", [])
            moving = any(c.get("changes") or c.get("enter") or c.get("resource") in ("kit_walk", "kit_egg") for c in parts) or len((s.get("background") or {}).get("view", [])) > 1 or s.get("kind") == "clip"
            fills = all(dr.span(c["id"])[1] <= b + 0.01 for c in parts) and (not parts or max(dr.span(c["id"])[1] for c in parts) >= b - 0.05 or s["kind"] == "clip")
            ok(moving and fills, f"{s['id']}: something moves, nothing outlasts the shot, the shot is filled to its end")
        walk = shots[1]; cols = {c.get("recolor") for c in walk["parts"] if c["kind"] == "image"}
        ok(cols == {"rose", "lime"}, "the walk shows exactly the colours asked for")
        f0, f1 = dr.frame(dr.span(walk["id"])[0] + 0.5), dr.frame(dr.span(walk["id"])[0] + 1.5)
        import numpy as np
        ok(np.abs(np.asarray(f0, float) - np.asarray(f1, float)).mean() > 3, "the walk's picture changes (the camera follows)")
        ok(dr.media.animation_frame("kit_walk", 1.3) == int(1.3 / dr.proj.m["kit_walk"]["length"] * 12) % 12, "a looping animation starts again")
        e = Edit(pj); good, said = e.run([{"do": "animate", "piece": "walk", "id": "x1", "start": 1.0, "who": "rose", "from": "Kitchen", "to": "O2"}])
        ok(not good and "Kitchen" in said, "a wrong place is refused, nothing changed")
        good, said = e.run([{"do": "animate", "piece": "kill", "id": "x2", "start": 1.0, "killer": "yellow"}])
        ok(not good and "victim" in said, "a missing slot is named")
        good, said = e.run([{"do": "animate", "piece": "room", "id": "p03", "place": "O2", "crew": ["red"]}])
        ok(good and "p03: room" in said, "a piece sent again for the same slot takes the old one's place (the correction after a look)")
    finally: shutil.rmtree(d, ignore_errors=True)
    print("ALL GOOD" if not fails else f"{len(fails)} FAILED"); sys.exit(1 if fails else 0)

if __name__ == "__main__": main()
