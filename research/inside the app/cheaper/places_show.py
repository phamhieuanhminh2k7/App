# SONNET'S PLACES BESIDE THE CHEAP ONES, built for real in a game of our own (mod2) and pictured from the same three cameras. On copies of lead 1's videos; his folders are only read.
#   python "research/inside the app/cheaper/places_show.py" make <video number> [table|look]     the cheap way makes the places, knowing only the videos before (PAID, about 10 to 25 credits)
#   python "research/inside the app/cheaper/places_show.py" film <video number>                  builds and pictures them -> pictures/places <n>.png (free)
#   python "research/inside the app/cheaper/places_show.py" effects <video number>               the Effects agent's work the cheap way (PAID)
import os, sys, json, shutil, threading, types, time
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", "..")); os.chdir(APP); sys.stdout.reconfigure(encoding="utf-8"); DO, N = sys.argv[1], int(sys.argv[2]); WAY = sys.argv[3] if len(sys.argv) > 3 else "table"
FROM = os.path.join(APP, "cache", "inside the app", "user"); T = os.path.join(APP, "cache", "cheaper", "places"); V = ["what_your_inventory_really_weighs", "the_fastest_thing_is_a_rowing_boat", "buckets_are_the_strongest_item", "this_guy_digs_faster_than_a_tunnel_machi"]
if not os.path.isdir(T):
    shutil.copytree(os.path.join(FROM, "skills"), os.path.join(T, "skills")); [shutil.copytree(os.path.join(FROM, "projects", v), os.path.join(T, "projects", v), ignore=shutil.ignore_patterns("cache", "history", "mc", "asked", "*.mp4")) for v in V]
os.environ.pop("FLOW_STAND_IN", None); os.environ.update(MC_GAME="mod2", SKILLS_HOME=os.path.join(T, "skills"), PROJECTS_HOME=os.path.join(T, "projects"), LOGS_HOME=os.path.join(T, "logs"), APP_NOTE=os.path.join(T, "state", f"{DO} {N}.json"), CLAUDE_CODE_DISABLE_AUTO_MEMORY="1"); os.makedirs(os.path.join(T, "state"), exist_ok=True); sys.path[:0] = [os.path.join(APP, "engine"), os.path.join(APP, "tools")]
import flow_app, flow_work as FW, flow_grow as G, flow_skill as FS, flow_tools as TT, flow_tools_mc as M
M.RAW = os.path.join(M.HOME, "out", f"places show {DO} {N}")                    # the raw pictures of lead 1's game are never touched
app_ = types.SimpleNamespace(show=None, change=threading.RLock(), address="http://127.0.0.1:9", key="none", tell=lambda o: None, settings=None, phone=None); F = flow_app.Flows(app_); F.moves = lambda d, o: None
R = [F.run("projects/" + v) for v in V[:N]]; run = R[-1]; m = FW.Maker(F); LOG = os.path.join(HERE, "runs", "places.jsonl")
def last(r, g): return r.load_content(g, r.R[g]["v"])["text"]
def cheap(k, way):
    a, n = run.split(k); G_ = a["steps"][n]["gives"]; W = [{"video": r.name, "title": r.title(), "out": {g: last(r, g) for g in G_}, "log": "", "feel": {}} for r in R[:-1]][-3:]; d = FS.read(run.d["skill"]); old = G.mine(d, k)
    b = {"rules": [], "works": W, "runs": []}
    for r in R[:-1]:                                                          # the store as it would stand after the videos before: their works, and the notes on them as rules
        j = G.quiet(G.base(r, k, threading.Event()), True); j.key = f"{k}~keeper"; f = {g: last(r, g) for g in G_}; L = G.notes_on(r, k); c = {**b, "seen": []}; G.taught(b, G.learn_rules(j, m, b, L, f), L, r, f, 10)
    j = G.quiet(G.base(run, k, threading.Event()), True); j.book = b; j.set = {"above": way}; t0 = time.time(); real = G.told
    G.told = lambda job, t=real: (lambda S: t(job))(0) if (d.get("grow") or {}).get("on") else on_(t, job)
    x = G.cheap(j, m, b, {**G.SET, "above": way}, True); out = TT.finishing(j, dict(x["out"])); y = {"video": N, "agent": k, "way": way, "credits": round(sum(G.C.credits(v, z) for z, v in j.paid_by.items()), 1), "seconds": round(time.time() - t0), "his checks find": TT.check(j, out), "manager named": x["caught"], "rules": [q["text"] for q in b["rules"]], "out": out}
    with open(LOG, "a", encoding="utf-8", newline="\n") as h: h.write(json.dumps(y, ensure_ascii=False) + "\n")
    print(json.dumps({z: v for z, v in y.items() if z != "out"}, ensure_ascii=False, indent=1), flush=True); return out
def on_(t, job):
    read = G.skill; G.skill = lambda r: {**read(r), "grow": {"on": True}}
    try: return t(job)
    finally: G.skill = read
if DO == "make": cheap("set_builder.0", WAY)
if DO == "effects": cheap("fx_maker.0", WAY)
if DO == "film":
    from PIL import Image, ImageDraw
    D = [json.loads(l) for l in open(LOG, encoding="utf-8")] if os.path.isfile(LOG) else []; D = [x for x in D if x["video"] == N and x["agent"] == "set_builder.0"]
    if N == 3: D += [{"way": x["way"], "credits": x["credits"], "out": x["out"]} for x in map(json.loads, open(os.path.join(HERE, "runs", "mc video 3.jsonl"), encoding="utf-8")) if x["agent"] == "set_builder.0" and x["way"] in ("table", "look")]
    if len(sys.argv) > 3: D = [x for x in D if x["way"] in WAY.split(",")]
    W = [("Sonnet, 1st version", None)] + [(f"cheap ({x['way']}), {x['credits']:g} cr", x["out"]) for x in D]; rows = {}; import glob
    for i, (name, out) in enumerate(W):
        t0 = time.time(); theirs = sorted(glob.glob(os.path.join(glob.escape(os.path.join(FROM, "projects", V[N - 1], "flow", "mc", "places")), "place *.png")), key=os.path.getmtime)      # Sonnet's were built and pictured by the same tool, from the same cameras, when the video was made
        got = theirs if out is None else G.stills_of(run, "set_builder.0", {"places": out["places"]}, "show " + name.split("(")[1].split(")")[0], tell=lambda t: t and print(name, t, flush=True))["places"]; print(name, round(time.time() - t0), "s", flush=True); had = set()
        for p in got:
            if (q := os.path.basename(p).split()[1]) not in had: had.add(q); rows.setdefault(q, []).append((name, p))
    w, h = 1320, 440 * 1280 // 720; s = 0.42; cw, ch = int(w * s), int(h * s); im = Image.new("RGB", (cw * len(W) + 12 * (len(W) - 1), (ch + 34) * len(rows)), "white"); d = ImageDraw.Draw(im)
    for y, (place, L) in enumerate(rows.items()):
        for x, (name, p) in enumerate(L): q = Image.open(p).convert("RGB"); im.paste(q.crop((0, 0, min(w, q.width), min(h, q.height))).resize((cw, ch), Image.LANCZOS), (x * (cw + 12), y * (ch + 34) + 34)); d.text((x * (cw + 12) + 6, y * (ch + 34) + 6), f"{place}: {name}", font=M.font(20), fill="black")
    os.makedirs(os.path.join(HERE, "pictures"), exist_ok=True); im.save(os.path.join(HERE, "pictures", f"places {N}.png")); print(im.size)
