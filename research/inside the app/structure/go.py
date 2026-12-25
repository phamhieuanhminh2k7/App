# THE USER'S HANDS on the owner's own app for "Talk Short (form 3)": it only clicks, by the app's own calls.
#   go.py project | text | new <key> "<title>" | run|stop <key> | state [key] | yes <key> <resource> | note <key> <resource> "<words>" | again <key> <agent> | show <key> <resource> | total [key] | drive <minutes> <key> [<key> ...]       key: A, B, C, D (A2 = a second video of talk A)
import glob, json, os, shutil, sys, time
sys.path[:0] = ["engine", os.path.join("research", "inside the app", "style"), os.path.join("engine", "kinds", "talk", "form3")]; sys.stdout.reconfigure(encoding="utf-8")
from go import call, run_of
import safe, blocks as BL, bench_form3_work as Y
N = "Talk Short (form 3)"; KIND = os.path.join("engine", "kinds", "talk", "form3"); STORE = os.path.join("skills", N + " (its things)", "store"); LIST = os.path.join("cache", "talk short", "form 3 videos.json"); G = os.path.join("cache", "talk short", "given"); PROGRESS = os.path.join("research", "inside the app", "structure", "PROGRESS.md")
FILES = {"A": "meir and koch interview.mp4", "B": "daniel talking to camera.webm", "C": "black holes 9.30 to 17.12 without the narrator.mp4", "D": "xiaolu guo 11.30 to 18.00.mp4"}; BEFORE = {"A": "two_astronauts", "B": "daniel_speaks", "C": "black_holes_are_not_a_funnel", "D": "xiaolu_guo"}
ops = lambda L: call("flow/skill", {"name": N, "ops": L}); V = lambda k: (safe.read_json(LIST, {}) or {})[k]; SC, WO, TH = ([k for k in Y.AGENTS if Y.fam(k) == f] for f in ("scene", "words", "things")); r_ = lambda k: k + "_r"
def store():
    """what is handed down: form 2's store (Opus's things, code, style, lessons), the skills of every agent and worker, the arrangements"""
    if not os.path.isdir(STORE): shutil.copytree(os.path.join("skills", "Talk Short (its things)", "store"), STORE)
    for a in ("editor", "scenes", "words", "things", "eye"): shutil.copytree(os.path.join(KIND, a), os.path.join(STORE, "skills", a), dirs_exist_ok=True)
    shutil.copyfile(os.path.join(KIND, "arrangements.json"), os.path.join(STORE, "arrangements.json"))
def teams(): import bench_split_work as X; return BL.all_(STORE, X.text_of(os.path.join(X.STAGE, "thing.js"))[:9000] + "\n\nTWO EXAMPLES\n" + "\n".join(X.text_of(os.path.join(X.KIND, "things", x + ".js"))[:2500] for x in ("cup", "round table")))
def project():
    store(); T = teams(); R, A = [], []
    r = lambda i, n, k, t, about, x, y, gate=False: R.append({"op": "resource.add", "resource": {"id": i, "name": n, "kind": k, "type": t, "about": about, "x": x, "y": y, "gate": gate}})
    def a(i, n, reads, works, gives, x, y, tool=None, model=None, block=None, **more): A.append({"op": "agent.add", "agent": {"id": i, "name": n, "kind": "one" if model else "tool", "model": model, **({"effort": "medium", "instructions": more.pop("instructions", "")} if model else {"tool": tool}), "reads": reads, "steps": [{"works": works, "gives": gives, **({"tool": tool} if model and tool else {}), **({"block": block} if block else {})}], "x": x, "y": y, **more}})
    r("talk", "The raw talk", "video", "variable", "one recording in which somebody speaks", 0, 600); r("heard", "The words of the talk", "text", "made", "every sentence with its seconds", 1040, 600); r("cut", "The cut", "text", "made", "the chosen passages", 2080, 400); r("plan", "The plan", "text", "made", "every moment, and which agents work at it", 2080, 700, True); r("footage", "The footage of the short", "text", "made", "the speakers' own picture and sound, and what is free in it", 3120, 400)
    a("listen", "Listener", ["talk"], ["hear every word with its second"], ["heard"], 520, 600, "tk_listen"); a("editor", "Editor", ["heard"], ["choose the passages, plan the short, assign every moment to the agents that fit"], ["cut", "plan"], 1560, 600, "f3_lead", "opus", instructions=BL.skill("editor", "editor", STORE)); a("lay", "Footage", ["heard", "cut", "plan"], ["cut the talk, cut the speaker out, measure what is free"], ["footage"], 2600, 400, "ts_lay")
    for j, k in enumerate(TH): r(r_(k), "New things: " + k.split("_")[1], "text", "made", "what was drawn for this short and is in the store from now on", 3120, 700 + 230 * j); a(k, Y.AGENTS[k], ["plan"], ["draw the things of this kind that nobody has drawn yet"], [r_(k)], 2600, 700 + 230 * j, None, "sonnet", T[k])
    for j, k in enumerate(SC): r(r_(k), Y.AGENTS[k] + ": what stands where", "text", "made", "its moments, and their change log measured by code", 4160, 60 + 230 * j); a(k, Y.AGENTS[k], ["plan", "footage", *map(r_, TH)], ["things, movement, camera, light, big word and labels of its moments"], [r_(k)], 3640, 60 + 230 * j, None, "sonnet", T[k])
    for j, k in enumerate(WO): r(r_(k), Y.AGENTS[k] + ": where they stand", "text", "made", "its lines, places and sizes, measured by code", 5200, 200 + 230 * j); a(k, Y.AGENTS[k], ["plan", "footage", *map(r_, SC)], ["the running words of its moments"], [r_(k)], 4680, 200 + 230 * j, None, "sonnet", T[k])
    made = [*map(r_, SC), *map(r_, WO)]
    r("stills", "The stills", "list", "made", "three stills of every moment, and what code found", 6240, 430); r("review", "What the Eye found", "text", "made", "the faults and whose they are", 7280, 430); r("fine_edge", "The fine edge", "text", "made", "the speaker cut out once more by the larger model", 4160, 1300); r("video", "The short", "video", "made", "the finished film with the talk's own sound", 8320, 300, True); r("sheet", "Two pictures a second", "list", "made", "the whole short on sheets", 8320, 530); r("seen", "Seen by code", "text", "made", "standstills, wrong pictures", 8320, 760)
    a("still", "Stills", ["plan", "footage", *made], ["three stills of every moment"], ["stills"], 5720, 430, "ts_stills"); a("eye", "Eye", ["plan", "stills"], ["look at the stills as a stranger and send back what is wrong to whose it is"], ["review"], 6760, 430, None, "sonnet", T["eye"], finds="send_back", back=[*TH, *SC, *WO], sees=["stills"]); a("edge", "Fine edge", ["plan", "footage"], ["cut the speaker out once more with a fine edge"], ["fine_edge"], 3640, 1300, "tk_edge"); a("film", "Film and sound", [*made, "review", "plan", "footage", "fine_edge"], ["film every picture, lay the talk's own sound under it, sheets"], ["video", "sheet", "seen"], 7800, 430, "tk_film")
    if not os.path.isfile(os.path.join("skills", N + ".flow")): call("flow/skill/new", {"name": N})
    print(ops([{"op": "shape", "to": "wide"}, {"op": "numbers", "set": {"warn": 1000, "stop": 1000}}, *R, *A])["ok"])
def text():
    store(); T = teams(); f = safe.read_json(os.path.join("skills", N + ".flow")); L = []
    for a in f["agents"]:
        if a["id"] in T: L.append({"op": "agent.set", "id": a["id"], "set": {"steps": [{**a["steps"][0], "block": T[a["id"]]}]}})
        if a["id"] == "editor": L.append({"op": "agent.set", "id": "editor", "set": {"instructions": BL.skill("editor", "editor", STORE)}})
    print(ops(L)["ok"])
def note(t):
    with open(PROGRESS, "a", encoding="utf-8", newline="\n") as h: h.write(f"{time.strftime('%H:%M')} | {t}\n")
def total(k):
    v = V(k); r = run_of(v); A = safe.read_json(os.path.join("projects", v.split("/", 1)[1], "flow", "assigned.json"), {}); return f"{k} {r['state']}, {r['credits']} credits | " + "; ".join(f"{q.split('.')[0]} {s['credits']:.0f}" + (f" ({', '.join(A[q.split('.')[0]]['workers'])})" if (A.get(q.split('.')[0]) or {}).get("workers") else "") for q, s in r["steps"].items() if s["credits"])
def drive(minutes, *K):
    """the user at the screen: says yes to the plan and to the film's first look, writes down each film the moment it stands"""
    t0, last, was, seen = time.time(), time.time(), {}, set()
    while time.time() - t0 < minutes * 60:
        busy = False
        for k in K:
            v = V(k); r = run_of(v); now = ", ".join(q.split(".")[0] + (f" [{s['now'][:40]}]" if s.get("now") else "") for q, s in r["steps"].items() if s["state"] == "working"); busy |= bool(now)
            if now != was.get(k): print(time.strftime("%H:%M:%S"), k, r["state"], r["credits"], "cr |", now[:260], flush=True); was[k] = now
            for q, s in r["steps"].items():
                if s["state"] == "failed" and (k, q, s["error"]) not in seen: seen.add((k, q, s["error"])); print("  BROKE", k, q, s["error"][:700], flush=True)
            if r["resources"]["plan"]["state"] == "approval": print("  yes to the plan of", k, call("flow/video/approve", {"video": v, "resource": "plan"}).get("ok"), flush=True); busy = True
            for i, q in r["resources"].items():                                # what a note changed waits for the user's yes; what the user says to the film itself is said by hand
                if q["state"] == "approval" and i not in ("plan", "video"): call("flow/video/approve", {"video": v, "resource": i}); print("  yes to", k, i, flush=True); busy = True
            F = sorted(glob.glob(os.path.join("cache", "talk short", os.path.basename(v), "maker", "films", "film v*.mp4")), key=os.path.getmtime)
            if F and r["resources"]["video"]["state"] in ("approval", "ready") and (k, F[-1], r["resources"]["video"]["v"]) not in seen: seen.add((k, F[-1], r["resources"]["video"]["v"])); note(f"FILM OF {k} (step 3) STANDS | {F[-1].replace(os.sep, '/')} | {r['credits']} credits so far"); print("  FILM", k, F[-1], r["credits"], flush=True)
        if time.time() - last > 900: last = time.time(); note("RUNNING TOTAL | " + " || ".join(total(k) for k in K) + " |")
        if not busy: return print("nobody works:", *[total(k) for k in K], sep="\n")
        time.sleep(3)
    print("still at work")
if __name__ == "__main__":
    do, *a = sys.argv[1:]
    if do == "project": print(call("flow/tools/fresh", {})); project()
    elif do == "fresh": print(call("flow/tools/fresh", {}))
    elif do == "stack": print(ops([{"op": "agent.set", "id": k, "set": {"work": {"scene": "Scene", "words": "Words", "things": "Thing maker"}[Y.fam(k)]}} for k in Y.AGENTS])["ok"])      # agents of one work on top of each other: only after the app was started anew
    elif do == "text": print(call("flow/tools/fresh", {})); text()
    elif do == "new":
        v = call("flow/video/new", {"skill": N, "branch": "main", "title": a[1], "open": False})["video"]; M = call("flow/video/add", {"video": v, "paths": [os.path.join(G, FILES[a[0][0]])]})["materials"]["variable"]; L = safe.read_json(LIST, {}) or {}; L[a[0]] = v; safe.write_json(LIST, L); print(v, call("flow/video/give", {"video": v, "resource": "talk", "material": [M[-1]["id"]]}))
        s, t = (os.path.join("cache", "talk short", x, "talk") for x in (BEFORE[a[0][0]], os.path.basename(v)))          # the same recording was heard by the same code already
        if os.path.isfile(os.path.join(s, "words.json")) and not os.path.isdir(t): shutil.copytree(s, t); print("its words are taken over from", BEFORE[a[0][0]])
    elif do in ("run", "stop"): print(call("flow/video/" + do, {"video": V(a[0])}))
    elif do == "yes": print(call("flow/video/approve", {"video": V(a[0]), "resource": a[1]}))
    elif do in ("again", "go_on"): print(call("flow/video/" + do, {"video": V(a[0]), "agent": a[1]}))
    elif do == "note": print(call("flow/video/note", {"video": V(a[0]), "on": a[1], "text": a[2]}))
    elif do == "show": d = os.path.join("projects", V(a[0]).split("/", 1)[1], "flow", a[1]); n = max(int(f[1:-5]) for f in os.listdir(d) if f[1:-5].isdigit()); c = safe.read_json(os.path.join(d, f"v{n}.json")); print(f"v{n}\n" + c["text"], "\n".join(c.get("files") or [])); [print(k, json.dumps(v, ensure_ascii=False)) for k, v in ((c.get("data") or {}).get("scenes") or {}).items()]
    elif do == "total": [print(total(k)) for k in a or safe.read_json(LIST, {})]
    elif do == "drive": drive(float(a[0]), *a[1:])
    elif do == "state":
        for k in a or safe.read_json(LIST, {}):
            r = run_of(V(k)); print("==", k, V(k), r["state"], r["credits"], r["hold"], r.get("wrong", "")); [print(f"  {q:18} {s['state']:8} {s['credits']:5} cr {s['seconds']:5} s {s.get('said', '')[:200]} {s['error'][:500]}") for q, s in r["steps"].items()]; print("  waits:", [i for i, q in r["resources"].items() if q["state"] in ("approval", "give")])
