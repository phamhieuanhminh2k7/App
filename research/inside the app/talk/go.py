# THE USER'S HANDS on the owner's own app for "Talk Short (Opus)": it only clicks, by the app's own calls, as a page would.
#   go.py project | text | new <A|B> "<title>" "<file>" | run|stop <A|B> | state [A|B] | yes <A|B> <resource> | note <A|B> <resource> "<words>" | again <A|B> <agent> | show <A|B> <resource>
import json, os, sys
sys.path.insert(0, "engine"); sys.path.insert(0, os.path.join("research", "inside the app", "style")); sys.stdout.reconfigure(encoding="utf-8")
from go import call, run_of
import safe
N = "Talk Short (Opus)"; LIST = os.path.join("cache", "talk short", "videos.json"); T = lambda n: open(os.path.join("engine", "kinds", "talk", n + ".md"), encoding="utf-8").read()
ops = lambda L: call("flow/skill", {"name": N, "ops": L}); V = lambda k: safe.read_json(LIST, {})[k]
def project():
    r = lambda i, n, k, t, about, x, y, gate=False: {"op": "resource.add", "resource": {"id": i, "name": n, "kind": k, "type": t, "about": about, "x": x, "y": y, "gate": gate}}
    a = lambda i, n, reads, works, gives, tool, x, y, model=None: {"op": "agent.add", "agent": {"id": i, "name": n, "kind": "one" if model else "tool", "model": model, **({"effort": "high", "instructions": T(i)} if model else {"tool": tool}), "reads": reads, "steps": [{"works": works, "gives": gives, **({"tool": tool} if model else {})}], "x": x, "y": y}}
    call("flow/skill/new", {"name": N})
    print(ops([{"op": "shape", "to": "wide"}, {"op": "numbers", "set": {"warn": 1000, "stop": 1000}},
        r("talk", "The raw talk", "video", "variable", "one recording in which somebody speaks", 0, 230),
        r("heard", "The words of the talk", "text", "made", "every sentence with its seconds, where the camera changes", 1040, 230),
        r("cut", "The cut", "text", "made", "the chosen passages, 45 to 60 seconds", 2080, 0), r("plan", "The plan", "text", "made", "every moment of the short: what one feels, what one sees and why", 2080, 170, True), r("edit_record", "The Editor's record", "text", "made", "what was looked at, tried and settled", 2080, 340), r("edit_works", "Works of the Editor", "text", "made", "the separate works a team would need for it", 2080, 510),
        r("footage", "The footage of the short", "text", "made", "the speakers' own picture and sound, their faces, the speaker without his background", 3120, 170),
        r("page", "The picture", "text", "made", "the page that draws every picture of the short", 4160, 60), r("make_record", "The Maker's record", "text", "made", "what was made, looked at and changed", 4160, 230), r("make_works", "Works of the Maker", "text", "made", "the separate works a team would need for it", 4160, 400),
        r("video", "The short", "video", "made", "the finished film with the talk's own sound", 5200, 60, True), r("sheet", "Two pictures a second", "list", "made", "the whole short on sheets", 5200, 230), r("seen", "Seen by code", "text", "made", "standstills, wrong pictures, cut letters", 5200, 400),
        a("listen", "Listener", ["talk"], ["hear every word with its second"], ["heard"], "tk_listen", 520, 230),
        a("editor", "Editor", ["heard"], ["choose the passages of the short and plan it moment by moment"], ["cut", "plan", "edit_record", "edit_works"], "tk_edit", 1560, 230, "opus"),
        a("lay", "Footage", ["heard", "cut", "plan"], ["cut the talk, find the faces, cut the speaker out where the plan wants it"], ["footage"], "tk_lay", 2600, 170),
        a("maker", "Maker", ["plan", "footage"], ["make the whole picture of the short after the plan, look at it and correct it until it stands"], ["page", "make_record", "make_works"], "tk_make", 3640, 170, "opus"),
        r("fine_edge", "The fine edge", "text", "made", "the speaker without his background, made once more by the larger model", 2000, 480), a("edge", "Fine edge", ["plan", "footage"], ["cut the speaker out once more with a fine edge, while the Maker works"], ["fine_edge"], "tk_edge", 1750, 480),
        a("film", "Film and sound", ["page", "plan", "footage", "fine_edge"], ["film every picture, lay the talk's own sound under it, sheets"], ["video", "sheet", "seen"], "tk_film", 4680, 170)]))
if __name__ == "__main__":
    do, *a = sys.argv[1:]
    if do == "project": print(call("flow/tools/fresh", {})); project()
    elif do == "text": print(ops([{"op": "agent.set", "id": i, "set": {"instructions": T(i)}} for i in ("editor", "maker")])["ok"])
    elif do == "new":
        v = call("flow/video/new", {"skill": N, "branch": "main", "title": a[1], "open": False})["video"]; M = call("flow/video/add", {"video": v, "paths": [a[2]]})["materials"]["variable"]; os.makedirs(os.path.dirname(LIST), exist_ok=True); L = safe.read_json(LIST, {}) or {}; L[a[0]] = v; safe.write_json(LIST, L); print(v, call("flow/video/give", {"video": v, "resource": "talk", "material": [M[-1]["id"]]}))
    elif do in ("run", "stop"): print(call("flow/video/" + do, {"video": V(a[0])}))
    elif do == "yes": print(call("flow/video/approve", {"video": V(a[0]), "resource": a[1]}))
    elif do == "again": print(call("flow/video/again", {"video": V(a[0]), "agent": a[1]}))
    elif do == "note": print(call("flow/video/note", {"video": V(a[0]), "on": a[1], "text": a[2]}))
    elif do == "show": d = os.path.join("projects", V(a[0]).split("/", 1)[1], "flow", a[1]); n = max(int(f[1:-5]) for f in os.listdir(d) if f[1:-5].isdigit()); c = safe.read_json(os.path.join(d, f"v{n}.json")); print(f"v{n}\n" + c["text"], "\n".join(c.get("files") or []))
    elif do == "state":
        import bench as B, bench_work as W
        for k, v in (safe.read_json(LIST, {}) or {}).items():
            if a and a[0] != k: continue
            r = run_of(v); print("==", k, v, "|", r["state"], r["credits"], "credits", r["hold"], r.get("wrong", ""))
            for q, s in r["steps"].items(): print(f"  {q:10} {s['state']:8} {s['mode']:7} {s['credits']:6} cr {s['seconds']:6} s  {s['now']} {s['error'][:600]}")
            print("  waits:", [i for i, q in r["resources"].items() if q["state"] in ("approval", "give")])
            for g in ("editor", "maker"):
                d = os.path.join("cache", "talk short", os.path.basename(v), g); C = B.lines(d, "calls.jsonl")
                if C: import collections; print("  ", g, dict(collections.Counter(c["tool"] for c in C)), "| refused:", sum("refused" in c for c in C), "| record:", len(B.lines(d, "log.jsonl")), "| last:", [(c["at"], c["tool"], c["seconds"], c.get("refused", "")[:140]) for c in C[-3:]])
