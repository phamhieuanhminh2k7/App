# THE USER'S HANDS on the owner's own app for "Talk Short", the five agents of Sonnet: it only clicks, by the app's own calls, as a page would.
#   go.py project | text | store | new <A|B> "<title>" | run|stop <A|B> | state [A|B] | yes <A|B> <resource> | note <A|B> <resource> "<words>" | again <A|B> <agent> | show <A|B> <resource> | total [A|B] | model <agent> <sonnet|haiku> | fresh
import glob, json, os, shutil, sys, time
sys.path.insert(0, "engine"); sys.path.insert(0, os.path.join("research", "inside the app", "style")); sys.stdout.reconfigure(encoding="utf-8")
from go import call, run_of
import safe
N = os.environ.get("SPLIT_PROJECT") or "Talk Short"; LIST = os.path.join("cache", "talk short", "split videos.json" if N == "Talk Short" else f"split videos {N}.json"); T = lambda n: open(os.path.join("engine", "kinds", "talk", "split", n + ".md"), encoding="utf-8").read(); G = os.path.join("cache", "talk short", "given"); FILES = {"A": "meir and koch interview.mp4", "B": "daniel talking to camera.webm"}; BEFORE = {"A": "two_astronauts", "B": "daniel_speaks"}
ops = lambda L: call("flow/skill", {"name": N, "ops": L}); V = lambda k: safe.read_json(LIST, {})[k]; HAS = ("editor", "things", "scenes", "words", "eye")
def store():
    s = os.path.join("skills", N + " (its things)", "store"); old = os.path.join("skills", "Talk Short (Opus) (its things)", "store")
    if not os.path.isdir(s): shutil.copytree(old, s)
    shutil.copytree(os.path.join("engine", "kinds", "talk", "things"), os.path.join(s, "things"), dirs_exist_ok=True); print(len(os.listdir(os.path.join(s, "things"))), "things in the store")
def project():
    r = lambda i, n, k, t, about, x, y, gate=False: {"op": "resource.add", "resource": {"id": i, "name": n, "kind": k, "type": t, "about": about, "x": x, "y": y, "gate": gate}}
    a = lambda i, n, reads, works, gives, tool, x, y, model=None, **more: {"op": "agent.add", "agent": {"id": i, "name": n, "kind": "one" if model else "tool", "model": model, **({"effort": "medium", "instructions": T(i)} if model else {"tool": tool}), "reads": reads, "steps": [{"works": works, "gives": gives, **({"tool": tool} if model and tool else {})}], "x": x, "y": y, **more}}
    if not os.path.isfile(os.path.join("skills", N + ".flow")): call("flow/skill/new", {"name": N})
    print(ops([{"op": "shape", "to": "wide"}, {"op": "numbers", "set": {"warn": 1000, "stop": 1000}},
        r("talk", "The raw talk", "video", "variable", "one recording in which somebody speaks", 0, 230), r("heard", "The words of the talk", "text", "made", "every sentence with its seconds, where the camera changes", 1040, 230),
        r("cut", "The cut", "text", "made", "the chosen passages, 45 to 60 seconds", 2080, 100), r("plan", "The plan", "text", "made", "every moment of the short, in a form everybody reads", 2080, 330, True),
        r("footage", "The footage of the short", "text", "made", "the speakers' own picture and sound, and for every row what is free in it", 3120, 100), r("new_things", "New things", "text", "made", "what was drawn for this short and is in the store from now on", 3120, 470),
        r("scene_table", "The scenes", "text", "made", "every drawn row: things, camera, big word", 4160, 60), r("scene_log", "Change log of the scenes", "text", "made", "what is where from when to when, measured by code", 4160, 290),
        r("word_table", "The running words", "text", "made", "the lines, their places and sizes", 5200, 60), r("word_log", "Change log of the words", "text", "made", "where every line stands, measured by code", 5200, 290),
        r("stills", "The stills", "list", "made", "three stills of every row, and what code found", 6240, 170), r("review", "What the Eye found", "text", "made", "the faults and whose they are", 7280, 170),
        r("fine_edge", "The fine edge", "text", "made", "the speaker without his background, made once more by the larger model", 4160, 640),
        r("video", "The short", "video", "made", "the finished film with the talk's own sound", 8320, 60, True), r("sheet", "Two pictures a second", "list", "made", "the whole short on sheets", 8320, 290), r("seen", "Seen by code", "text", "made", "standstills, wrong pictures", 8320, 520),
        a("listen", "Listener", ["talk"], ["hear every word with its second"], ["heard"], "tk_listen", 520, 230),
        a("editor", "Editor", ["heard"], ["choose the passages of the short and plan it moment by moment"], ["cut", "plan"], "ts_edit", 1560, 230, "sonnet"),
        a("lay", "Footage", ["heard", "cut", "plan"], ["cut the talk, cut the speaker out, measure what is free"], ["footage"], "ts_lay", 2600, 100),
        a("things", "Thing maker", ["plan"], ["draw the things that nobody has drawn yet"], ["new_things"], "ts_things", 2600, 470, "sonnet"),
        a("scenes", "Scene maker", ["plan", "footage", "new_things"], ["put the things and the big word of every row in their places and let them act on the word"], ["scene_table", "scene_log"], "ts_scenes", 3640, 170, "sonnet"),
        a("words", "Words", ["plan", "footage", "scene_table", "scene_log"], ["set the running words where nothing else stands"], ["word_table", "word_log"], "ts_words", 4680, 170, "sonnet"),
        a("still", "Stills", ["plan", "footage", "scene_table", "word_table"], ["three stills of every row"], ["stills"], "ts_stills", 5720, 170),
        a("eye", "Eye", ["plan", "stills", "scene_log", "word_log"], ["look at the stills as a stranger and send back what is wrong to whose it is"], ["review"], None, 6760, 170, "sonnet", finds="send_back", back=["things", "scenes", "words"], sees=["stills"]),
        a("edge", "Fine edge", ["plan", "footage"], ["cut the speaker out once more with a fine edge"], ["fine_edge"], "tk_edge", 3640, 640),
        a("film", "Film and sound", ["scene_table", "word_table", "review", "plan", "footage", "fine_edge"], ["film every picture, lay the talk's own sound under it, sheets"], ["video", "sheet", "seen"], "tk_film", 7800, 170)]))
def total(k, v):
    """credits, tokens and minutes of every agent, out of the run and of what each talk used"""
    r = run_of(v); d = os.path.join("cache", "talk short", os.path.basename(v)); rows = []
    for q, s in r["steps"].items():
        i = q.split(".")[0]; last = {}
        for f in glob.glob(os.path.join(d, i, "**", "messages.jsonl"), recursive=True):
            for l in open(f, encoding="utf-8"): m = json.loads(l); last[(f, m["talk"], m.get("model"))] = m
        t = [sum(m[x] for m in last.values()) for x in ("new", "read", "out")]; rows.append(f"{i} {s['credits']:.0f} cr {s['seconds'] / 60:.1f} min" + (f" ({t[0]:,}+{t[1]:,} in, {t[2]:,} out)" if last else ""))
    return f"{time.strftime('%H:%M')} | {k} {r['state']}, {r['credits']} credits, {sum(s['seconds'] for s in r['steps'].values()) / 60:.0f} min of work | " + "; ".join(rows)
if __name__ == "__main__":
    do, *a = sys.argv[1:]
    if do == "project": store(); print(call("flow/tools/fresh", {})); project()
    elif do == "store": store()
    elif do == "fresh": print(call("flow/tools/fresh", {}))
    elif do == "text": print(ops([{"op": "agent.set", "id": i, "set": {"instructions": T(i)}} for i in HAS])["ok"])
    elif do == "model": print(ops([{"op": "agent.set", "id": a[0], "set": {"model": a[1]}}])["ok"])
    elif do == "new":
        v = call("flow/video/new", {"skill": N, "branch": "main", "title": a[1], "open": False})["video"]; M = call("flow/video/add", {"video": v, "paths": [os.path.join(G, FILES[a[0][0]])]})["materials"]["variable"]; L = safe.read_json(LIST, {}) or {}; L[a[0]] = v; safe.write_json(LIST, L); print(v, call("flow/video/give", {"video": v, "resource": "talk", "material": [M[-1]["id"]]}))
        s, t = (os.path.join("cache", "talk short", x, "talk") for x in (BEFORE[a[0][0]], os.path.basename(v)))          # the same recording was heard by the same code already: its words are taken over (listening took 6 minutes and no credits)
        if os.path.isfile(os.path.join(s, "words.json")) and not os.path.isdir(t): shutil.copytree(s, t); print("its words are taken over from", BEFORE[a[0][0]])
    elif do in ("run", "stop"): print(call("flow/video/" + do, {"video": V(a[0])}))
    elif do == "yes": print(call("flow/video/approve", {"video": V(a[0]), "resource": a[1]}))
    elif do == "again": print(call("flow/video/again", {"video": V(a[0]), "agent": a[1]}))
    elif do == "go_on": print(call("flow/video/go_on", {"video": V(a[0]), "agent": a[1]}))
    elif do == "note": print(call("flow/video/note", {"video": V(a[0]), "on": a[1], "text": a[2]}))
    elif do == "show": d = os.path.join("projects", V(a[0]).split("/", 1)[1], "flow", a[1]); n = max(int(f[1:-5]) for f in os.listdir(d) if f[1:-5].isdigit()); c = safe.read_json(os.path.join(d, f"v{n}.json")); print(f"v{n}\n" + c["text"], "\n".join(c.get("files") or []))
    elif do == "total":
        for k, v in (safe.read_json(LIST, {}) or {}).items():
            if not a or a[0] == k: print(total(k, v))
    elif do == "state":
        for k, v in (safe.read_json(LIST, {}) or {}).items():
            if a and a[0] != k: continue
            r = run_of(v); print("==", k, v, "|", r["state"], r["credits"], "credits", r["hold"], r.get("wrong", ""))
            for q, s in r["steps"].items(): print(f"  {q:10} {s['state']:8} {s['mode']:7} {s['credits']:6} cr {s['seconds']:6} s  {s['now']} {s['error'][:600]}")
            print("  waits:", [i for i, q in r["resources"].items() if q["state"] in ("approval", "give")])
