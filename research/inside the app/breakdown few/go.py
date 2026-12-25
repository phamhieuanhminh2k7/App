# THE USER'S HANDS on the owner's own app for "Talk Short (few)": it only clicks, by the app's own calls, as a page would (made after ../talk/go.py).
#   go.py project | text | model <agent> <model> [effort] | new <key> "<title>" "<file>" | run|stop <key> | state [key] | yes <key> <resource> | note <key> <resource> "<words>" | again <key> <agent> | show <key> <resource>
import collections, json, os, sys
sys.path.insert(0, "engine"); sys.path.insert(0, os.path.join("research", "inside the app", "style")); sys.stdout.reconfigure(encoding="utf-8")
from go import call, run_of
import safe
N = "Talk Short (few)"; LIST = os.path.join("cache", "talk short", "videos few.json"); T = lambda n: open(os.path.join("engine", "kinds", "talkfew", n + ".md"), encoding="utf-8").read()
ops = lambda L: call("flow/skill", {"name": N, "ops": L}); V = lambda k: safe.read_json(LIST, {})[k]; AGENTS = ("editor", "drawer", "maker", "eye")
def project():
    r = lambda i, n, k, t, about, x, y, gate=False: {"op": "resource.add", "resource": {"id": i, "name": n, "kind": k, "type": t, "about": about, "x": x, "y": y, "gate": gate}}
    a = lambda i, n, reads, works, gives, tool, x, y, model=None, **more: {"op": "agent.add", "agent": {"id": i, "name": n, "kind": "one" if model else "tool", "model": model, **({"effort": "medium", "instructions": T(i)} if model else {"tool": tool}), "reads": reads, "steps": [{"works": works, "gives": gives, **({"tool": tool} if model and tool else {})}], "x": x, "y": y, **more}}
    if not os.path.isfile(os.path.join("skills", N + ".flow")): call("flow/skill/new", {"name": N})
    print(ops([{"op": "shape", "to": "wide"}, {"op": "numbers", "set": {"warn": 1000, "stop": 1000}},
        r("talk", "The raw talk", "video", "variable", "one recording in which somebody speaks", 0, 230),
        r("heard", "The words of the talk", "text", "made", "every sentence with its seconds, where the camera changes", 1040, 230),
        r("cut", "The cut", "text", "made", "the chosen passages, 45 to 60 seconds", 2080, 0), r("plan", "The plan", "text", "made", "every moment of the short: what one feels, what one sees and why", 2080, 200, True),
        r("footage", "The footage of the short", "text", "made", "the speakers' own picture and sound, their faces, the speaker without his background", 3120, 200),
        r("page", "The picture", "text", "made", "the page that draws every picture of the short", 4160, 60),
        r("stills", "Stills of every row", "list", "made", "five stills a row on sheets", 5200, 60), r("found", "Seen by code", "text", "made", "letters on faces, things out of the picture", 5200, 230),
        r("faults", "Faults", "text", "made", "what a stranger's eye saw", 6240, 60),
        r("fine_edge", "The fine edge", "text", "made", "the speaker without his background, made once more by the larger model", 4160, 480),
        r("video", "The short", "video", "made", "the finished film with the talk's own sound", 7280, 60, True), r("sheet", "Two pictures a second", "list", "made", "the whole short on sheets", 7280, 230), r("seen", "Seen by code in the film", "text", "made", "standstills, wrong pictures, cut letters", 7280, 400),
        a("listen", "Listener", ["talk"], ["hear every word with its second"], ["heard"], "tk_listen", 520, 230),
        a("editor", "Editor", ["heard"], ["choose the passages of the short and plan it moment by moment"], ["cut", "plan"], "tk_edit", 1560, 230, "sonnet"),
        a("lay", "Footage", ["heard", "cut", "plan"], ["cut the talk, find the faces, cut the speaker out where the plan wants it"], ["footage"], "tk_lay", 2600, 200),
        r("new_things", "New things", "text", "made", "what was drawn for this short alone, in the end laid into the store", 3120, -140), a("drawer", "Drawer", ["plan"], ["draw the things the plan calls new"], ["new_things"], "tf_things", 2600, -140, "sonnet"),
        a("maker", "Maker", ["plan", "footage", "new_things"], ["make the picture of every row on the stage, look at it and correct it"], ["page"], "tf_make", 3640, 200, "sonnet"),
        a("edge", "Fine edge", ["plan", "footage"], ["cut the speaker out once more with a fine edge, while the Maker works"], ["fine_edge"], "tk_edge", 3640, 480),
        a("photo", "Stills", ["page", "plan"], ["five stills of every row on sheets"], ["stills", "found"], "tf_stills", 4680, 60),
        a("eye", "Eye", ["plan", "stills", "found"], ["name what is wrong in the stills"], ["faults"], None, 5720, 60, "sonnet", finds="send_back", back=["maker"], sees=["stills"]),
        a("film", "Film and sound", ["page", "plan", "footage", "fine_edge", "faults"], ["film every picture, lay the talk's own sound under it, sheets"], ["video", "sheet", "seen"], "tk_film", 6760, 200)]))
if __name__ == "__main__":
    do, *a = sys.argv[1:]
    if do == "project": print(call("flow/tools/fresh", {})); project()
    elif do == "fresh": print(call("flow/tools/fresh", {}))
    elif do == "text": print(ops([{"op": "agent.set", "id": i, "set": {"instructions": T(i)}} for i in AGENTS])["ok"])
    elif do == "model": print(ops([{"op": "agent.set", "id": a[0], "set": {"model": a[1], **({"effort": a[2]} if a[2:] else {})}}])["ok"])
    elif do == "mender": print(ops([{"op": "agent.set", "id": a[0], "set": {"mender": a[1] if a[1] != "none" else None}}])["ok"])
    elif do == "new":
        v = call("flow/video/new", {"skill": N, "branch": "main", "title": a[1], "open": False})["video"]; M = call("flow/video/add", {"video": v, "paths": [a[2]]})["materials"]["variable"]; L = safe.read_json(LIST, {}) or {}; L[a[0]] = v; safe.write_json(LIST, L); print(v, call("flow/video/give", {"video": v, "resource": "talk", "material": [M[-1]["id"]]}))
    elif do in ("run", "stop"): print(call("flow/video/" + do, {"video": V(a[0])}))
    elif do == "yes": print(call("flow/video/approve", {"video": V(a[0]), "resource": a[1]}))
    elif do == "again": print(call("flow/video/again", {"video": V(a[0]), "agent": a[1]}))
    elif do == "note": print(call("flow/video/note", {"video": V(a[0]), "on": a[1], "text": a[2]}))
    elif do == "show": d = os.path.join("projects", V(a[0]).split("/", 1)[1], "flow", a[1]); n = max(int(f[1:-5]) for f in os.listdir(d) if f[1:-5].isdigit()); c = safe.read_json(os.path.join(d, f"v{n}.json")); print(f"v{n}\n" + c["text"], "\n".join(c.get("files") or []))
    elif do == "state":
        import bench as B
        for k, v in (safe.read_json(LIST, {}) or {}).items():
            if a and a[0] != k: continue
            r = run_of(v); print("==", k, v, "|", r["state"], r["credits"], "credits", r["hold"], r.get("wrong", ""), "| waits:", [i for i, q in r["resources"].items() if q["state"] in ("approval", "give")])
            for q, s in r["steps"].items():
                if s["state"] != "idle": print(f"  {q:10} {s['state']:8} {s['mode']:7} {s['credits']:6} cr {s['seconds']:6} s  {str(s['now'])[:90]} {s['error'][:500]}")
            for g in ("editor", "maker"):
                d = os.path.join("cache", "talk short", os.path.basename(v), g); C = B.lines(d, "calls.jsonl")
                if C: print("  ", g, dict(collections.Counter(c["tool"] for c in C)), "| refused:", sum("refused" in c for c in C), "| last:", [(c["at"], c["tool"], c.get("refused", "")[:200]) for c in C[-2:]])
