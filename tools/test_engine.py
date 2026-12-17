# Can the functions alone make a whole video? Takes the example project apart into calls, makes it again from nothing in
# another folder, and checks that the result is the same project. Also: calls that must be refused change nothing.
# usage: python tools/test_engine.py <example project.json> <empty folder to work in>
import sys, os, json, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "engine"))
from edit import Edit, check

def calls_of(p):
    c = p["canvas"]; out = [{"do": "new", "title": p["title"], "note": p["note"], "width": c["width"], "height": c["height"], "fps": c["fps"], "zones": c["zones"], "outside": c["outside"], "picture_zone": "band", "folders": p["folders"], **p["sound"]}]
    media = [{"do": "bring_in", "id": n, **r} for n, r in p["resources"].items()]
    looks = [{"do": "style", "name": n, **s} for n, s in p["styles"].items()] + [{"do": "mark", "name": n, **m} for n, m in p["markers"].items()]
    things = [{"do": "add", "to": t["id"], **i} for t in sorted(p["tracks"], key=lambda t: t["kind"] != "voice") for i in t["items"]]
    return out, media, looks, things

def main(example, folder):
    sys.stdout.reconfigure(encoding="utf-8"); p = check.read(example); path = os.path.join(folder, "project.json"); ed = Edit(path); ok = True
    def must(good, name, calls):
        nonlocal ok; before = open(path, encoding="utf-8").read() if os.path.exists(path) else None; r, a = ed.run(calls); same = before == (open(path, encoding="utf-8").read() if os.path.exists(path) else None)
        fine = r == good and (good or same); ok &= fine; print(("ok   " if fine else "WRONG"), name, "->", a[:260].replace("\n", " | ") if not good or not fine else a.splitlines()[-1]); return a
    start, media, looks, things = calls_of(p); start[0]["over"] = True
    must(True, "a new project", start); print(must(True, f"{len(media)} files brought in and measured", media)[:3000])
    shots = [t for t in things if t["to"] == "picture"]; random.Random(1).shuffle(shots); rest = [t for t in things if t["to"] != "picture"]      # the shots in a mixed order: the engine sorts them
    must(True, f"{len(looks)} looks and markers, {len(things)} things", looks + rest + shots + [{"do": "end", "at": p["end"]}])
    made = check.read(path); clean = lambda q: {k: v for k, v in q.items()}
    for k in p:
        if k == "tracks": same = {t["id"]: t["items"] for t in p[k]} == {t["id"]: t["items"] for t in made[k]}
        else: same = clean(p)[k] == made[k]
        ok &= same
        if not same: print("DIFFERENT:", k)
    old, new = check.load(example)[0], check.load(path)[0]; old.check(); new.check()
    off = sorted(((abs(old.span(i)[0] - new.span(i)[0]), i) for i in old.order), reverse=True); print(f"starts of all {len(off)} items, against the hand-written file: largest difference {off[0][0]:.2f} s ({off[0][1]}), half of them within {off[len(off) // 2][0]:.3f} s")
    must(False, "a file that does not exist", [{"do": "bring_in", "id": "x", "file": "res:nothing.png", "type": "image"}])
    must(False, "a word nobody says", [{"do": "add", "to": "over_picture", "kind": "image", "resource": "pic_watch", "height": 100, "place": {"x": 1, "y": 1}, "start": "line_03.say(banana).start"}])
    must(False, "one good call and one bad", [{"do": "mark", "name": "here", "at": 3}, {"do": "add", "to": "pictur", "kind": "clip"}])
    must(False, "a name that is taken", [{"do": "add", "to": "voice", "kind": "voice", "id": "line_01", "resource": "take_01"}])
    must(False, "an effect that is not built", [{"do": "add", "to": "over_picture", "kind": "clip", "resource": "light_cold", "source": {"from": 0}, "start": 1, "length": 1, "enter": {"how": "pop", "length": 0.1}}])
    print(must(True, "looking at second 49", [{"do": "show", "when": 49}])); print("ALL GOOD" if ok else "NOT GOOD"); sys.exit(0 if ok else 1)

if __name__ == "__main__": main(*sys.argv[1:3])
