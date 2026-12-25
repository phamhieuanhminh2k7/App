# THE USER'S HANDS on the owner's own app for "Level Test (Opus alone)": it only clicks, by the app's own calls, as a page would.
#   go.py project | text (the agent's text again) | new "<title>" | run | stop | state | note "<words>" [resource] | again <agent> | total
import json, os, sys, urllib.parse
sys.path.insert(0, os.path.join("engine")); sys.path.insert(0, os.path.join("research", "inside the app", "style")); sys.stdout.reconfigure(encoding="utf-8")
from go import call, run_of
import bench as B, bench_work as W
N = "Level Test (Opus alone)"; LAST = os.path.join("cache", "level test", "video.txt"); T = lambda: open(os.path.join("engine", "kinds", "bench", "maker.md"), encoding="utf-8").read()
ops = lambda L: call("flow/skill", {"name": N, "ops": L}); last = lambda: open(LAST, encoding="utf-8").read().strip()
def project():
    r = lambda i, n, k, t, about, x, y: {"op": "resource.add", "resource": {"id": i, "name": n, "kind": k, "type": t, "about": about, "x": x, "y": y}}
    call("flow/skill/new", {"name": N})
    print(ops([{"op": "shape", "to": "wide"}, {"op": "numbers", "set": {"warn": 1000, "stop": 1000}},
        r("reference", "Reference film", "text", "variable", "the film whose level is wanted", 0, 60), r("sound", "Its sound", "text", "variable", "lies under the new picture as it is", 0, 230), r("words", "Its words", "text", "variable", "every word with its second", 0, 400),
        r("page", "The picture", "text", "made", "the page that draws every picture of the film", 1040, 60), r("work_log", "Work log", "text", "made", "every decision, what it was based on, what was checked and changed", 1040, 230), r("kinds", "Kinds of work", "text", "made", "the maker's own list of what it did, how often, with how many tokens", 1040, 400),
        r("video", "The film", "video", "made", "green place, black place, and the original above the remake", 2080, 60), r("sheet", "Side by side", "list", "made", "one pair for every second", 2080, 230), r("seen", "Seen by code", "text", "made", "standstills, wrong pictures, cut letters", 2080, 400),
        {"op": "agent.add", "agent": {"id": "maker", "name": "Maker of the picture", "kind": "one", "model": "opus", "effort": "high", "reads": ["reference", "sound", "words"], "steps": [{"works": ["watch the reference, make the whole picture, look at it beside the reference and correct it until it stands beside it"], "gives": ["page", "work_log", "kinds"], "tool": "bench"}], "instructions": T(), "x": 520, "y": 230}},
        {"op": "agent.add", "agent": {"id": "film", "name": "Film and sound", "kind": "tool", "model": None, "tool": "bench_film", "reads": ["page", "sound"], "steps": [{"works": ["film every picture, lay the reference's own sound under it, lay both beside each other"], "gives": ["video", "sheet", "seen"]}], "x": 1560, "y": 230}}]))
if __name__ == "__main__":
    do, *a = sys.argv[1:]
    if do == "project": print(call("flow/tools/fresh", {})); project()
    elif do == "text": print(ops([{"op": "agent.set", "id": "maker", "set": {"instructions": T()}}])["ok"])
    elif do == "new":
        v = call("flow/video/new", {"skill": N, "branch": "main", "title": a[0], "open": False})["video"]; os.makedirs(os.path.dirname(LAST), exist_ok=True); open(LAST, "w", encoding="utf-8").write(v)
        for k, t in (("reference", "film: ../premium-intro.mp4\nwatched: cache/watch/file premium-intro"), ("sound", "The reference's own track, untouched."), ("words", "178 words with their seconds, as the app heard them (your tool words).")): call("flow/video/give", {"video": v, "resource": k, "material": {"text": t}})
        print(v)
    elif do in ("run", "stop"): print(call("flow/video/" + do, {"video": last()}))
    elif do == "again": print(call("flow/video/again", {"video": last(), "agent": a[0]}))
    elif do == "note": print(call("flow/video/note", {"video": last(), "on": a[1] if len(a) > 1 else "page", "text": a[0]}))
    elif do == "state":
        r = run_of(last()); print(r["state"], r["credits"], "credits", r["hold"], r.get("wrong", ""))
        for k, s in r["steps"].items(): print(f"  {k:10} {s['state']:8} {s['mode']:7} {s['credits']:6} cr {s['seconds']:6} s  {s['now']} {s['error'][:500]}")
        for x in r["says"][-5:]: print("  ", x["who"] + ":", x["text"][:700].replace("\n", " / "))
        d = B.home(last()); print(W.told(d)); print("last log:", (B.lines(d, "log.jsonl") or [""])[-1]); C = B.lines(d, "calls.jsonl"); print(f"calls {len(C)}, last:", [(x["at"], x["tool"], x["seconds"], x.get("refused", "")[:160]) for x in C[-6:]])
