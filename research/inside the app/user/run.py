# THE USER'S HANDS on a test copy of the app (research/inside the app/BRIEF.md, lead 1). Everything a model does here goes through the app's engine; this script only
# clicks: it starts the copy, builds the project from the reference, starts videos, says yes, writes notes, and tells what happens.
#   python "research/inside the app/user/run.py" serve            the copy of the app, until it is ended (in the background)
#   ... build                 the reference -> what the app says, its questions, the answers, the project
#   ... new "<title>" "<topic>"        a video, given its topic, started    ... follow [<video>]       tells every change until it is finished or waits for the owner
#   ... yes <resource>    ... note <resource or agent> "<words>" [reach]    ... go_on <agent>    ... again <agent>    ... call <path> ['<json>']    ... look <resource> [v]
#   ... row <video>       minutes and credits per agent, notes and rounds -> a table for VIDEOS.md
# U_HOME: the folder of the copy (a variant has its own), U_PORT its port
import json, os, re, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", "..")); T = os.path.abspath(os.environ.get("U_HOME") or os.path.join(APP, "cache", "inside the app", "user")); PORT = int(os.environ.get("U_PORT") or 8781); N = os.environ.get("U_SKILL") or "Minecraft Short"
note = os.path.join(T, "app.json"); LAST = os.path.join(T, "video.txt"); REF = os.path.join(APP, "cache", "inside the app", "reference"); sys.stdout.reconfigure(encoding="utf-8")
def call(path, body=None, wait=120):
    path = "/" + path.lstrip("/")
    k = json.load(open(note, encoding="utf-8")); q = urllib.request.Request(k["address"] + path, None if body is None else json.dumps(body).encode(), {"X-Key": k["key"], "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(q, timeout=wait) as a: return json.loads(a.read() or b"null")
    except urllib.error.HTTPError as e: raise SystemExit(f"{path}: {e.code} {e.read().decode('utf-8', 'replace')[:900]}")
last = lambda: "projects/" + os.environ["U_VIDEO"] if os.environ.get("U_VIDEO") else open(LAST, encoding="utf-8").read().strip()      # U_VIDEO: another video than the newest
run_of = lambda v: call("/flow/video?name=" + urllib.parse.quote(v))["run"]
def folder(v): return os.path.join(T, "projects", v.split("/", 1)[1])
def serve():
    os.makedirs(T, exist_ok=True); s = os.path.join(T, "settings.json"); real = os.path.join(APP, "cache", "settings.json")
    if not os.path.isfile(s) and os.path.isfile(real): json.dump({k: v for k, v in json.load(open(real, encoding="utf-8")).items() if k in ("voice_key_file", "theme")}, open(s, "w", encoding="utf-8"))      # where the key's file is, never what is in it
    os.makedirs(os.path.join(T, "work"), exist_ok=True); json.dump({"work": os.path.join(T, "work").replace("\\", "/")}, open(note, "w", encoding="utf-8")); os.environ.pop("FLOW_STAND_IN", None); env = {**os.environ, "APP_NOTE": note, "LEARN_WAIT": "999999", "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "PYTHONIOENCODING": "utf-8"}; sys.exit(subprocess.call([sys.executable, os.path.join(APP, "engine", "app.py"), "--no-open", "--port", str(PORT)], env=env, cwd=APP))
def follow(v, minutes=9):
    """-> as soon as he is wanted, something broke, or it is finished"""
    heard = os.path.join(T, "heard.txt"); H = set(open(heard).read().split()) if os.path.isfile(heard) else set(); t0, was = time.time(), ""
    while time.time() - t0 < minutes * 60:
        r = run_of(v); now = ", ".join(f"{k}{' ' + s['mode'] if s['mode'] else ''} ({s['now']})" for k, s in r["steps"].items() if s["state"] == "working")
        if now.split("(")[0] != was.split("(")[0]: print(time.strftime("%H:%M:%S"), r["credits"], "credits |", now, flush=True); was = now
        for x in r["says"]:
            if x["id"] not in H: H.add(x["id"]); open(heard, "a").write(x["id"] + "\n"); print("   ", x["who"] + ":", x["text"].replace("\n", " / ")[:900], flush=True)
        wait = [i for i, q in r["resources"].items() if q["state"] in ("approval", "give")]; bad = [f"{k}: {s['error']}" for k, s in r["steps"].items() if s["state"] == "failed"]; open_ = [q["text"] for q in r["questions"] if q["state"] == "open"]
        if r["state"] == "finished": print("FINISHED", r["credits"], "credits"); return
        if not now and (wait or bad or open_ or r["hold"] or r.get("wrong")): print("WAITS FOR YOU:", wait, bad, open_, r["hold"], r.get("wrong", "")); return
        time.sleep(2)
    print("still at work:", was)
if __name__ == "__main__":  # noqa
    do, *a = sys.argv[1:]
    if do == "serve": serve()
    elif do == "call": print(json.dumps(call(a[0], json.loads(a[1]) if len(a) > 1 else None), ensure_ascii=False, indent=1)[:20000])
    elif do == "read": r = call("/flow/skill/build", {"do": "read", "reference": REF}, 900); print(r["say_back"], "\n", json.dumps(r["questions"], ensure_ascii=False, indent=1), "\n", json.dumps(r["form"], ensure_ascii=False))
    elif do == "build": r = call("/flow/skill/build", {"do": "make", "name": N, "reference": REF, "answers": json.loads(a[0]) if a else {}}, 900); print(r["name"], r["agents"], r["answers"], r["unowned"])
    elif do == "new": v = call("/flow/video/new", {"skill": N, "branch": "main", "title": a[0]})["video"]; open(LAST, "w", encoding="utf-8").write(v); call("/flow/video/give", {"video": v, "resource": "wish", "material": {"text": a[1]}}); call("/flow/video/run", {"video": v}); print(v)
    elif do == "follow": follow(a[0] if a and a[0] else last(), float(a[1]) if len(a) > 1 else 9)
    elif do == "yes": call("/flow/video/approve", {"video": last(), "resource": a[0]}); print("yes to", a[0])
    elif do == "note": print(call("/flow/video/note", {"video": last(), "on": a[0], "text": a[1], **({"reach": a[2]} if len(a) > 2 else {})}))
    elif do in ("go_on", "again"): print(call("/flow/video/" + do, {"video": last(), "agent": a[0]}))
    elif do == "look":
        v = last(); d = os.path.join(folder(v), "flow", a[0]); n = int(a[1]) if len(a) > 1 else max(int(f[1:-5]) for f in os.listdir(d)); c = json.load(open(os.path.join(d, f"v{n}.json"), encoding="utf-8")); print(f"v{n}", c["text"], "\n", "\n".join(c["files"]))
    elif do == "table":                                                        # the reference of which only a written shot table is left (YouTube shows this PC no video)
        sys.path.insert(0, os.path.join(APP, "engine")); import watch_reference as W
        md = open(os.path.join(APP, "research", "half slab test", "BREAKDOWN.md"), encoding="utf-8").read(); cut = lambda a, b: md[md.index(a):md.index(b)]; other = open(os.path.join(APP, "research", "breakdown", "minecraft shorts", "BREAKDOWN.md"), encoding="utf-8").read()
        notes = cut("**What all seven share**", "## 3. The sibling") + "\n" + cut("## 5. What matters", "## 6.") + "\nA second video of the same channel (52 s, a million figures dig down), looked at more coarsely:\n" + "\n".join(l for l in other.splitlines() if re.match(r"\| (\d+-\d+|Jumps|Camera|Subtitles|Counters|Hearts) ", l))
        d = W.by_table(cut("## 3. The sibling", "## 4."), REF, 44.6, title="me0PKXwhVyA", music=True, notes=notes); print(len(d["rows"]), "shots")
    elif do == "number":                                                       # one of the numbers that stay the same in every video, changed by the owner
        s = call("/flow/skill?name=" + urllib.parse.quote(N)); sys.path.insert(0, os.path.join(APP, "engine")); os.environ["APP_NOTE"] = note; import flow_skill as FS
        c = next(x for x in FS.read(N)["agents"] if x["id"] == "cutter"); n = {**json.loads(c["fixed"][0]["text"]), a[0]: json.loads(a[1])}; r = call("/flow/skill", {"name": N, "ops": [{"op": "agent.set", "id": "cutter", "set": {"fixed": [{"name": "The numbers of this kind", "text": json.dumps(n)}]}}]}); print(r["ok"], r.get("why", ""), n)
    elif do == "state":
        r = run_of(a[0] if a else last()); print(r["state"], r["credits"])
        for k, s in r["steps"].items(): print(f"  {k:16} {s['state']:8} {s['mode']:7} {s['credits']:6} cr {s['seconds']:5} s  {s['now']} {s['error'][:300]}")
        for x in r["says"][-6:]: print("  ", x["who"] + ":", x["text"][:700].replace("\n", " / "))
    elif do == "row":                                                          # one video as a table, from its own file: nothing is typed by hand
        v = a[0] if a else last(); d = json.load(open(os.path.join(folder(v), "flow.json"), encoding="utf-8")); sk = json.load(open(os.path.join(T, "skills", N + ".flow"), encoding="utf-8")); A = {x["id"]: x for x in sk["agents"]}; r = d["run"]; m = os.path.join(folder(v), "flow", "mc", "measures.json"); m = json.load(open(m, encoding="utf-8")) if os.path.isfile(m) else {}
        asked = os.listdir(os.path.join(folder(v), "flow", "asked")); S = r["steps"]; print("| Agent | Model | Asked | Credits | Minutes | Versions it gave |\n|---|---|---|---|---|---|")
        for i, x in A.items():
            K = [k for k in S if k.rsplit(".", 1)[0] == i]
            if K: print(f"| {x['name']} | {x['model'] or 'code'} | {sum(f.rsplit('.', 2)[0] == i or f.startswith(i + '.') for f in asked)} | {sum(S[k]['credits'] for k in K):.0f} | {sum(S[k]['seconds'] for k in K) / 60:.1f} | " + ", ".join(f"{g} v{r['resources'][g]['v']}" for s in x["steps"] for g in s["gives"] if g in r["resources"]) + " |")
        print(f"| **All** | | {len(asked)} | **{sum(s['credits'] for s in S.values()):.0f}** | {sum(s['seconds'] for s in S.values()) / 60:.1f} of work | |\n")
        print("Notes of the user:", len(r["notes"])); [print(f"- on {x['on']}: {x['text']}") for x in r["notes"]]
        print("Asked back by an agent:", len(r["requests"])); [print(f"- {A[x['step'].rsplit('.', 1)[0]]['name']} to {A[x['to'].rsplit('.', 1)[0]]['name'] if x['to'] in S else 'the user'}, about {x['on']}: {x['state']}: {x['text'][:160]}".replace("\n", " ")) for x in r["requests"]]
        print("Sent back by a reviewer:", len(r["went_back"])); [print(f"- {A[x['by']]['name']} to {A[x['to']]['name']}: {len(x['problems'])} faults: " + " / ".join(p[:110] for p in x["problems"][:3])) for x in r["went_back"]]
        t0 = r.get("began"); print("Began", time.strftime("%H:%M", time.localtime(t0)) if t0 else "?", "| measured:", {k: q for k, q in m.items() if k != "colours"})
    elif do == "texts":                                                        # the agents' orders and cards as they are now in engine/kinds, into the project; what the reference taught stays
        sys.path.insert(0, os.path.join(APP, "engine")); os.environ["APP_NOTE"] = note; import flow_skill as FS, build_split as BS
        names = {"speaker": "voice", "fx_maker": "effects", "music_chooser": "music", "checker": "stills_checker", "watchers": "watcher"}; cards = {"The card for places": "card_places", "The card for shots": "card_shots", "Measures of the game and the rule of sizes": "sizes"}; ops = []
        for x in FS.read(N)["agents"]:
            if x["kind"] == "tool": continue
            i = x["instructions"].find("\n\n## HOW VIDEOS OF THIS KIND"); new = BS.order(names.get(x["id"], x["id"])) + (x["instructions"][i:] if i >= 0 else ""); fx = [{**f, "text": BS.order(cards[f["name"]])} if f["name"] in cards else f for f in x["fixed"]]
            if new != x["instructions"] or fx != x["fixed"]: ops.append({"op": "agent.set", "id": x["id"], "set": {"instructions": new, "fixed": fx}})
        print(call("/flow/skill", {"name": N, "ops": ops})["ok"] if ops else "nothing new", [o["id"] for o in ops])
    elif do == "end": import signal; os.kill(json.load(open(note, encoding="utf-8"))["pid"], signal.SIGTERM)
    elif do == "row_fixed":                                                    # the owner's note: one row for every subtitle of every video
        sys.path.insert(0, os.path.join(APP, "engine")); os.environ["APP_NOTE"] = note; import flow_skill as FS; ops = []
        for x in FS.read(N)["agents"]:
            if x["id"] in ("subtitles", "animator", "fx_maker"): ops.append({"op": "agent.set", "id": x["id"], "set": {"fixed": [f for f in x["fixed"] if f["name"] != "THE ROW"] + [{"name": "THE ROW", "text": f"{a[0]} (% of the picture from the top): there stands every subtitle, in every shot of every video"}]}})
            if x["id"] == "cutter": ops.append({"op": "agent.set", "id": "cutter", "set": {"fixed": [{"name": "The numbers of this kind", "text": json.dumps({**json.loads(x["fixed"][0]["text"]), "sub_fixed": int(a[0]), "sub_y": int(a[0])})}]}})
        r = call("/flow/skill", {"name": N, "ops": ops}); print(r["ok"], r.get("why", ""))
    elif do == "cheaper":                                                      # the cost changes that were measured, laid into the project that exists (a new one gets them from engine/build_split.py)
        sys.path.insert(0, os.path.join(APP, "engine")); os.environ["APP_NOTE"] = note; import flow_skill as FS, build_split as BS; d = FS.read(N); A = {x["id"]: x for x in d["agents"]}; P = {p["id"]: p for _, p in BS.PARTS({})}; ops = []; name, kind, about = BS.RES["overview"]
        if not any(r["id"] == "overview" for r in d["resources"]): ops.append({"op": "resource.add", "resource": {"id": "overview", "name": name, "type": "made", "kind": kind, "about": about, "x": 2600, "y": 900}})
        for i in ("still", "fx_maker", "reviewer"): ops.append({"op": "agent.set", "id": i, "set": {"steps": P[i]["steps"], "reads": list(dict.fromkeys(x for s in P[i]["steps"] for x in s["reads"] if x not in {g for q in P[i]["steps"] for g in q["gives"]})), **({"sees": P[i]["sees"]} if P[i].get("sees") else {})}})
        for i in ("subtitles", "music_chooser", "speaker"): ops.append({"op": "agent.set", "id": i, "set": {"model": "haiku"}})
        ops.append({"op": "agent.set", "id": "animator", "set": {"mender": "haiku"}}); r = call("/flow/skill", {"name": N, "ops": ops}); print(r["ok"], r.get("why", ""))
