# Do the changing functions do what their cards say? Works on a copy of the example project, in a folder of its own.
# usage: python tools/test_changes.py <example project.json> <empty folder to work in>
import sys, os, shutil
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "engine"))
from edit import Edit, check
from draw import Drawer
import sound

def main(example, folder):
    sys.stdout.reconfigure(encoding="utf-8"); path = os.path.join(folder, "project.json"); good = True
    def fresh():
        shutil.rmtree(os.path.join(folder, "history"), ignore_errors=True)
        for f in ("project.json", "measured.json"): shutil.copy(os.path.join(os.path.dirname(example), f), os.path.join(folder, f))
        return Edit(path)
    text = lambda: open(path, encoding="utf-8").read()
    def say(fine, name, extra=""): nonlocal good; good &= bool(fine); print("ok   " if fine else "WRONG", name, extra)
    def must(ed, works, name, calls, *want):
        before = text(); ok, a = ed.run(calls if isinstance(calls, list) else [calls]); fine = ok == works and all(w in a for w in want) and (works or text() == before) and not check_file()
        say(fine, name, "->  " + a.replace("\n", " | ")[:420 if fine else 1500]); return a
    def check_file(): p, bad = check.load(path); p and p.check(); return bad or p.problems
    span = lambda i: check.load(path)[0].span(i); total = lambda: check.load(path)[0].check()
    def pictures(times): dr = Drawer(path); dr.media.fetch(dr.needs(times)); return [np.asarray(dr.frame(t)).astype(int) for t in times]
    def same_look(name, calls, times, ed):
        a, x = pictures(times), sound.mix(Drawer(path)); ok, ans = ed.run(calls); b, y = pictures(times), sound.mix(Drawer(path)) if ok else x
        worst = max(np.abs(p - q).mean() for p, q in zip(a, b)); say(ok and worst < 0.5 and np.abs(x - y).max() < 0.01, name, f"-> pictures differ {worst:.3f} of 255 at most, sound {np.abs(x - y).max():.4f} of 1 | {ans.splitlines()[0][:200]}")

    ed = fresh(); p = ed.p; shots = next(t for t in p["tracks"] if t["kind"] == "shots")["items"]; pr = ed.project()
    print("--- move"); was = total()
    must(ed, True, "a longer pause after a line", {"do": "move", "item": "line_18", "by": 0.5}, "0.50 s later"); say(abs(total() - was - 0.5) < 0.01, "the video grew by half a second")
    must(ed, True, "undo", {"do": "undo"}); say(abs(total() - was) < 1e-6, "as long as before"); must(ed, True, "redo", {"do": "redo"}); must(ed, True, "undo again", {"do": "undo"})
    must(ed, False, "undo more than there is", {"do": "undo", "steps": 5}, "only 0")
    must(ed, False, "a shot past its neighbour", {"do": "move", "item": shots[6]["id"], "to": span(shots[9]["id"])[0] + 0.1}, "use after")
    must(ed, True, "a shot behind another", {"do": "move", "item": shots[6]["id"], "after": shots[8]["id"]}, "changed places"); must(ed, True, "undo", {"do": "undo"})
    must(ed, False, "a circle", {"do": "move", "item": "line_04", "to": "line_05.end + 0.1"}, "circle")
    must(ed, True, "a line to another place", {"do": "move", "item": "line_12", "after": "line_13"}); say(span("line_12")[0] > span("line_13")[1] - 1e-6 and span("line_14")[0] > span("line_12")[1] - 1e-6, "the lines now come as 13, 12, 14"); must(ed, True, "undo", {"do": "undo"})

    print("--- remove"); ed = fresh(); n = len(ed.project().order)
    must(ed, False, "a line that things hang on", {"do": "remove", "items": "line_17"}, "hang on it"); must(ed, False, "a name that is not there", {"do": "remove", "items": "line_99"}, "close:")
    must(ed, True, "the line and what hangs on it", {"do": "remove", "items": "line_17", "then": "with"}); a = check.load(path)[0]; say("line_17" not in a.items and "line_18" in a.items and all(len(t["items"]) for t in a.p["tracks"]), "the telling goes on", f"{n} -> {len(a.order)} items"); must(ed, True, "undo", {"do": "undo"})
    pics = [i for i in pr.order if pr.items[i]["kind"] == "sound"][:3]; must(ed, True, "three sounds in one call", {"do": "remove", "items": pics, "then": "close"}); must(ed, True, "undo", {"do": "undo"})
    must(ed, True, "the first shot", {"do": "remove", "items": shots[0]["id"], "then": "with"}); say(span(shots[1]["id"])[0] == 0, "the second shot now starts the video"); must(ed, True, "undo", {"do": "undo"})

    print("--- cut: the halves must look and sound as before"); ed = fresh(); span0 = pr.span
    moving = next(s["id"] for s in shots if s["kind"] == "clip" and len(s.get("view", [])) > 1 and span0(s["id"])[1] - span0(s["id"])[0] > 1.2 and "to" in s["source"]); a, b = span0(moving); t = round(a + (b - a) * 0.4, 2); same_look(f"a shot with a moving camera ({moving})", [{"do": "cut", "item": moving, "at": t}], [a + (b - a) * u for u in (0.1, 0.35, 0.41, 0.6, 0.95)], ed)
    for s in shots:                                                         # every shot once, in its middle: either exact, or refused with a reason
        a, b = span0(s["id"]); ed = fresh()
        if b - a < 0.4: continue
        ok, ans = ed.run([{"do": "cut", "item": s["id"], "at": round((a + b) / 2, 2)}])
        if ok: dr = Drawer(path); cuts.append((s["id"], a, b))
        else: no.append(ans.splitlines()[-1][:150])
    print(f"     {len(cuts)} shots can be cut in the middle, {len(no)} cannot: " + " / ".join(sorted(set(x.split(" s is ")[-1] for x in no)))[:900])
    for i, a, b in cuts[::9]: ed = fresh(); same_look(f"shot {i}", [{"do": "cut", "item": i, "at": round((a + b) / 2, 2)}], [a + (b - a) * u for u in (0.2, 0.49, 0.52, 0.9)], ed)
    ed = fresh(); must(ed, False, "the music is locked", {"do": "cut", "item": "music_2", "at": 120.4}, "locked")
    same_look("the music", [{"do": "cut", "item": "music_2", "at": 120.4, "owner_said": "test"}], [120.4], ed)
    w = next(w for w in ed.m["resources"]["take_01"]["words"] if w["e"] - w["s"] > 0.2); must(ed, False, "inside a word", {"do": "cut", "item": "line_01", "at": round((w["s"] + w["e"]) / 2, 2)}, "nearest gaps")
    ws = ed.m["resources"]["take_01"]["words"]; gap = next(x["e"] for x, y in zip(ws[8:], ws[9:]) if y["s"] - x["e"] > -0.001); same_look("a voice line between two words", [{"do": "cut", "item": "line_01", "at": round(gap, 2)}], [gap], ed)

    print("--- trim, set, replace, find"); ed = fresh(); clip = next(s["id"] for s in shots if s["kind"] == "clip" and "to" in s["source"])
    must(ed, True, "half the footage in the same time", {"do": "trim", "item": clip, "from": 100, "to": 100.3}, "of real speed"); must(ed, True, "a still frame", {"do": "trim", "item": clip, "hold": 100}, "still frame"); must(ed, False, "footage that does not exist", {"do": "trim", "item": clip, "from": 5000, "to": 5001})
    must(ed, False, "cutting off words that pictures hang on", {"do": "trim", "item": "line_01", "to": 1.0}, "cut away")
    snd = next(i for i in pr.order if pr.items[i]["kind"] == "sound"); must(ed, True, "a sound, louder and slower", [{"do": "set", "items": snd, "volume": 1.4}, {"do": "trim", "item": snd, "speed": 0.8}], "volume"); x = sound.one(Drawer(path), snd); a, b = span(snd); say(abs(len(x) / sound.SR - (b - a)) < 0.06 and np.abs(x).max() > 0, "it is as long as planned")
    pic = next(i for i in pr.order if pr.items[i]["kind"] == "image" and pr.items[i].get("place", {}).get("x")); must(ed, True, "a sticker, larger and higher", {"do": "set", "items": pic, "height": 300, "y": 200}, "height"); must(ed, False, "something it does not have", {"do": "set", "items": pic, "loudness": "voice"}, "It has:"); must(ed, False, "a start", {"do": "set", "items": pic, "start": 3}, "move")
    other = next(n for n, r in p["resources"].items() if r["type"] == "image" and n != pr.items[pic]["resource"] and "piece_at" not in r); must(ed, "recolor" not in pr.items[pic], "another picture", {"do": "replace", "items": pic, "with": other}); must(ed, False, "another type", {"do": "replace", "items": pic, "with": "take_01"}, "use remove and add")
    must(ed, False, "a take without the words pictures hang on", {"do": "replace", "items": "line_01", "with": "take_02"})
    must(ed, True, "an item by its words", {"do": "find", "words": "engineers"}); must(ed, True, "a moment in the recording", {"do": "find", "words": "kills", "in": "recording"}); must(ed, True, "the same, between two seconds", {"do": "find", "in": "recording", "when": [360, 366]})
    must(ed, False, "an unknown input", {"do": "move", "item": "line_04", "seconds": 3}, "It takes"); must(ed, True, "look at one", {"do": "show", "what": "line_04"}, "Hanging on it")
    print("--- the newer moves: a cut never lands inside a punch or a repeat"); ed = fresh(); a, b = span("pick_sign")
    must(ed, True, "a punch on a shot", {"do": "set", "items": "pick_sign", "effects": [{"type": "punch", "strength": 1.6, "length": 0.3, "flash": 0.6}]})
    must(ed, False, "a cut inside the punch", {"do": "cut", "item": "pick_sign", "at": round(a + 0.15, 2)}, "punch")
    must(ed, True, "a pulse on it too", {"do": "set", "items": "pick_sign", "changes": [{"at": "pick_sign.start", "over": 0.2, "every": 0.5, "set": {"opacity": 0.6}}]})
    must(ed, False, "a cut inside the pulse", {"do": "cut", "item": "pick_sign", "at": round(a + 0.6, 2)}, "repeats")
    must(ed, True, "the pulse stops early: then the cut is fine", {"do": "set", "items": "pick_sign", "changes": [{"at": "pick_sign.start", "over": 0.2, "every": 0.5, "until": "pick_sign.start + 0.5", "set": {"opacity": 0.6}}]})
    must(ed, True, "a cut after the pulse", {"do": "cut", "item": "pick_sign", "at": round(a + 0.6, 2)})
    ed = fresh()
    must(ed, True, "a new line in the middle", {"do": "add", "to": "voice", "kind": "voice", "id": "extra", "resource": "take_02", "after": "line_05", "gap": 0.2}); say(abs(span("line_06")[0] - span("extra")[1]) < 0.5, "line 6 now follows it")
    print("ALL GOOD" if good else "NOT GOOD"); sys.exit(0 if good else 1)

cuts, no = [], []
if __name__ == "__main__": main(*sys.argv[1:3])
