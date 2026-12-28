# Free checks of the three places (engine/places.py, workspace.py, footage.py): the app, its memory, his workspace. No model, nothing paid, no sound; the
# films are grey pictures made here by ffmpeg. Everything lies in a folder of its own.      python tools/test_workspace.py
import os, re, sys, json, time, shutil, tempfile, threading, subprocess, urllib.request, urllib.error
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); T = tempfile.mkdtemp(prefix="test_workspace_"); W = os.path.join(T, "My videos")
os.environ.update(APP_NOTE=os.path.join(T, "state", "app.json"), FLOW_STAND_IN=os.path.join(T, "answers.json"), PHONE_BIND="127.0.0.1", HEAVY_LOCK=os.path.join(T, "heavy.lock"), LEARN_WAIT="99999"); os.environ.pop("WORKSPACE", None); os.environ.pop("FLOW_STAND_IN_WAIT", None)
os.makedirs(os.path.join(T, "state")); open(os.environ["FLOW_STAND_IN"], "w").write("{}"); sys.path[:0] = [os.path.join(APP, "engine"), HERE]; sys.argv = sys.argv[:1]
def prints(top): return {os.path.join(d, f): os.stat(os.path.join(d, f)).st_mtime_ns for d, D, F in os.walk(top) if not (D.__setitem__(slice(None), [x for x in D if x not in (".git", "node_modules", "shots", "shots-live", "shots-away", "desktop round")])) for f in F}
BEFORE = prints(APP)
import app as AP, places, workspace, footage, flow_skill as FS, flow_tools, own_code, skills, check
ok = bad = 0
def t(name, cond, more=""):
    global ok, bad
    if cond: ok += 1; print("ok  ", name, flush=True)
    else: bad += 1; print("FAIL", name, ascii(more)[:1500], flush=True)
def wait(cond, s=20):
    t0 = time.time()
    while not cond() and time.time() - t0 < s: time.sleep(0.03)
    return bool(cond())
def film(f, grey, s=1): subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x{grey}:s=64x64:r=10:d={s}", "-threads", "2", f], check=True); return f.replace("\\", "/")
def answers(d): json.dump(d, open(os.environ["FLOW_STAND_IN"], "w", encoding="utf-8"))
try:
    # ---------- 1. nothing chosen yet ----------
    AP.Info.ask = lambda self: None; srv = None
    for p in range(8890, 8930):
        try: srv = AP.Server(("127.0.0.1", p), AP.Answer); break
        except OSError: continue
    app = AP.Answer.app = AP.App(p); threading.Thread(target=srv.serve_forever, daemon=True).start()
    def ask(what, body=None):
        r = urllib.request.Request(f"http://127.0.0.1:{p}/{what}", None if body is None else json.dumps(body).encode(), {"X-Key": app.key, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(r, timeout=30) as x: b = x.read(); return x.status, json.loads(b) if b[:1] in b"{[" else b.decode()
        except urllib.error.HTTPError as e: return e.code, e.read().decode()
    c, a = ask("folder"); t("before he chooses, the app says so and proposes a folder outside itself", a["work"] == "" and not a["there"] and not AP.same(a["usual"]).startswith(AP.same(APP) + os.sep), a)
    C = [ask("folder", {"path": x})[0] for x in (APP, os.path.join(APP, "engine"), os.path.dirname(APP), places.MEMORY, places.SHARED)]; t("the app's own folder, one in it or one around it cannot be his workspace", C == [400] * 5 and app.work == "", C); near = os.path.join(T, "near"); os.makedirs(near); was, AP.APP = AP.APP, os.path.join(T, "nea"); c, a = ask("folder", {"path": near}); AP.APP = was; t("a folder whose name only begins like the app's can", c == 200, a); os.makedirs(W); c, a = ask("folder", {"path": W})
    t("chosen: the folders stand there", c == 200 and set(os.listdir(W)) >= {"Projects", "Footage", "Materials", workspace.LIST, workspace.MARK} and AP.same(places.SPACE) == AP.same(W), os.listdir(W)); t("  ... remembered outside it", json.load(open(places.NOTE))["work"] == W.replace("\\", "/"))
    # ---------- 2. a project, several videos at once, one footage ----------
    DRAW = {"resources": [{"id": "raw", "name": "Raw film", "type": "variable", "kind": "video"}, {"id": "topic", "name": "Topic", "type": "variable", "kind": "text"}, {"id": "seen", "name": "What is seen", "kind": "text"}, {"id": "card", "name": "Card", "kind": "text"}, {"id": "plan", "name": "Plan", "kind": "text"}, {"id": "end", "name": "End", "kind": "video"}],
        "agents": [{"id": "eyes", "name": "Eyes", "reads": ["raw"], "instructions": "Look.", "steps": [{"works": ["look"], "gives": ["seen"], "once": True}]}, {"id": "clerk", "name": "Clerk", "kind": "tool", "tool": "footage_describe", "reads": ["raw", "seen"], "steps": [{"works": ["write the card"], "gives": ["card"]}]},
                   {"id": "planner", "name": "Planner", "reads": ["seen", "topic"], "instructions": "Plan.", "gets": [{"give": "workspace_list"}], "steps": [{"works": ["plan"], "gives": ["plan"], "check": ["my_check"]}]}, {"id": "maker", "name": "Maker", "kind": "tool", "tool": "my_film", "reads": ["plan", "raw"], "steps": [{"works": ["make it"], "gives": ["end"]}]}]}
    FS.new("Farm Shorts", DRAW); code = places.project("Farm Shorts", places.CODE); os.makedirs(code)
    open(os.path.join(code, "film.py"), "w").write("import os, shutil\nfrom flow_tools import tool, check_hook, content, made\n@tool('my_film', 'makes the film')\ndef f(job, maker):\n    d = os.path.join(job.run.folder, 'Made', 'end'); os.makedirs(d, exist_ok=True); a = job.read('raw')['files'][0]; b = os.path.join(d, 'film.mp4'); shutil.copyfile(a, b)\n    with open(b, 'ab') as h: h.write(job.run.folder.encode())\n    return made(job, {'*': content('done', [b])})\n@check_hook('my_check')\ndef c(job, out): return []\n")
    raw = film(os.path.join(T, "My cow 12.mp4"), "606060", 2); answers({"real": ["my_film", "footage_describe"], "hooks": True, "eyes": "=== seen ===\nA cow on a hill.", "planner": "=== plan ===\nShow the cow."}); V = []
    for n in ("One", "Two", "Three"): c, a = ask("flow/video/new", {"skill": "Farm Shorts", "title": n, "open": False}); V.append(a["video"])
    t("a video lies in its project, by its name", [places.project_of(places.at(v)) for v in V] == ["Farm Shorts"] * 3 and places.at(V[0]).endswith(os.path.join("Farm Shorts", "Videos", "one")), V)
    os.environ["FLOW_STAND_IN_WAIT"] = "0.6"; app.picked.add(AP.same(raw)); most = 0
    for v in V: app.flows.add(app.flows.run(v), [raw]); m = app.flows.run(v).d["materials"][0]; ask("flow/video/give", {"video": v, "resource": "raw", "material": m["id"]}); ask("flow/video/give", {"video": v, "resource": "topic", "material": {"text": f"cows {v}"}})
    t("the same footage given three times is there once, in a folder with its name", os.listdir(places.FOOTAGE) == ["My cow 12"] and len({app.flows.run(v).d["materials"][0]["path"] for v in V}) == 1, os.listdir(places.FOOTAGE)); k = footage.card("My cow 12"); t("its card says how long it is", k["seconds"] == 2 and k["width"] == 64 and k["sound"] is False, k)
    for v in V: ask("flow/video/run", {"video": v})
    R = [app.flows.run(v) for v in V]; t0 = time.time()
    while time.time() - t0 < 20 and not all(r.r["state"] == "finished" or any(s["state"] == "failed" for s in r.S.values()) for r in R): most = max(most, sum(r.at_work() for r in R)); time.sleep(0.02)
    t("three videos of one project work at the same time and are finished", most == 3 and all(r.r["state"] == "finished" for r in R), (most, [(r.r["state"], {k: (s["state"], s["error"]) for k, s in r.S.items()}) for r in R])); os.environ.pop("FLOW_STAND_IN_WAIT")
    asked = lambda r, k: len([f for f in os.listdir(os.path.join(r.folder, "Made", "asked")) if f.startswith(k)]) if os.path.isdir(os.path.join(r.folder, "Made", "asked")) else 0
    t("the footage was looked at ONE time for all three", sum(asked(r, "eyes.0") for r in R) == 1 and all(r.load_content("seen", 1)["text"] == "A cow on a hill." for r in R) and [x["what"] for x in footage.card("My cow 12")["analysis"]] == ["Eyes"], [asked(r, "eyes.0") for r in R])
    t("  ... and the other two paid nothing for it", sorted(r.S["eyes.0"]["credits"] > 0 for r in R) == [False, False, True], [r.S["eyes.0"]["credits"] for r in R]); t("what an agent said it is stands on its card", footage.card("My cow 12")["what"] == "A cow on a hill.")
    t("the project's own code worked, and is no tool of the app", "my_film" not in flow_tools.TOOLS and flow_tools.found("TOOLS", "my_film", "Farm Shorts") and not flow_tools.found("TOOLS", "my_film", "Another")); t("the finished film lies in Finished, by its title", [os.listdir(os.path.join(r.folder, "Finished")) for r in R] == [["One.mp4"], ["Two.mp4"], ["Three.mp4"]], [os.listdir(r.folder) for r in R])
    x = R[0]; back = x.R["end"]["v"]; x.R["end"]["v"] = 0; n = len(os.listdir(os.path.join(x.folder, "Finished"))); flow_tools.hand_over(x); x.R["end"]["v"] = back; t("  ... a footage that is only passed on is no finished film", len(os.listdir(os.path.join(x.folder, "Finished"))) == n)
    FS.apply("Farm Shorts", None, [{"op": "agent.set", "id": "eyes", "set": {"instructions": "Look at the hill."}}]); r4 = ask("flow/video/new", {"skill": "Farm Shorts", "title": "Four", "open": False})[1]["video"]; r4 = app.flows.run(r4); app.flows.add(r4, [raw]); r4.give("raw", r4.d["materials"][0]["id"]); r4.give("topic", {"text": "x"}); r4.start(); wait(lambda: r4.r["state"] == "finished"); t("other instructions look at it anew, beside the old", asked(r4, "eyes.0") == 1 and len(footage.card("My cow 12")["analysis"]) == 2)
    l = workspace.write_list(); t("the list names footage, projects and videos in a line each", "- My cow 12 | 0:02 | A cow on a hill. | analysis: Eyes, Eyes" in l and "- Farm Shorts | 4 videos: Four (four)" in l and len(l) < 1500, l); q = open(os.path.join(R[0].folder, "Made", "asked", next(f for f in os.listdir(os.path.join(R[0].folder, "Made", "asked")) if f.startswith("planner.0"))), encoding="utf-8").read(); t("  ... and an agent that asks for it gets it", "## Footage" in q and "My cow 12" in q, q[-600:])
    os.makedirs(os.path.join(places.MATERIALS, "Memes")); open(os.path.join(places.MATERIALS, "Memes", "sad.txt"), "w").write("a sad cat"); import flow_tools_workspace as TW
    t("a name of the list becomes the file, and nothing outside can be named", TW.pick("- Materials/Memes/sad.txt | x")[1:] == ([os.path.join(places.MATERIALS, "Memes", "sad.txt").replace("\\", "/")], "a sad cat") and "A cow on a hill." in TW.pick("Footage/My cow 12/Analysis/Eyes")[2] and TW.pick("Materials/../../state/app.json") is None and TW.pick("Footage/../Projects") is None)
    g = os.path.join(T, "note.txt"); open(g, "w").write("words"); app.flows.add(r4, [g]); t("what is no footage goes into the video's Given", os.listdir(os.path.join(r4.folder, "Given")) == ["note.txt"])
    f2 = film(os.path.join(places.FOOTAGE, "Loose one.mp4"), "202020"); os.utime(f2, (1e9, 1e9)); t("a film he put into Footage by hand gets its folder and card", {c["name"] for c in footage.cards()} == {"My cow 12", "Loose one"} and os.path.isfile(footage.home("Loose one", "card.json")))
    # ---------- 3. another name, another place, another PC ----------
    c, a = ask("open", {"name": V[0]}); c2, a = ask("flow/skill", {"name": "Farm Shorts", "branch": "main", "ops": [{"op": "rename", "to": "Farm Shorts 2"}]}); r1 = app.flows.run(V[0]); t("a project is renamed with its folder, and the open video stays open", c == c2 == 200 and a["ok"] and os.listdir(places.PROJECTS) == ["Farm Shorts 2"] and app.name() == V[0] and r1.d["skill"] == "Farm Shorts 2", (c, c2, a, os.listdir(places.PROJECTS), app.name()))
    paths = lambda top: [x for d, _, F in os.walk(top) for f in F if f.endswith(".json") for x in re.findall(r'"([A-Za-z]:[^"]+)"', open(os.path.join(d, f), encoding="utf-8").read())]
    t("  ... and every path in it leads to a file still", (P := [x for x in paths(places.project("Farm Shorts 2")) if "My videos" in x]) and all(os.path.exists(x.replace("\\\\", "/")) for x in P), [x for x in P if not os.path.exists(x.replace("\\\\", "/"))][:4]); r1.again("maker"); t("  ... it works on there", wait(lambda: r1.r["state"] == "finished" and not r1.at_work()) and not r1.S["maker.0"]["error"], r1.S["maker.0"])
    FS.new("Farm Shorts", DRAW); FS.rename("Farm Shorts", "Barn"); t("a name that begins like another one's is left alone", FS.names() == ["Barn", "Farm Shorts 2"] and not [x for x in paths(places.project("Farm Shorts 2")) if "Barn" in x])
    app.shut(); W2 = os.path.join(T, "Elsewhere", "Mine"); shutil.copytree(W, W2); app.flows.emptied(); K = skills.KEYF; os.rename(K, K + ".old")      # another PC: another place, another key
    c, a = ask("folder", {"path": W2}); s = ask("folder")[1]["strange"]; t("a workspace from another PC: its projects are named and do not run before his yes", c == 200 and s == ["Barn", "Farm Shorts 2"] and not FS.read("Farm Shorts 2")["trusted"] and not flow_tools.found("TOOLS", "my_film", "Farm Shorts 2"), (a, s))
    t("  ... all its paths were put right", (P := [x for x in paths(W2) if "Mine" in x or "My videos" in x]) and all("My videos" not in x and os.path.exists(x.replace("\\\\", "/")) for x in P), [x for x in P if "My videos" in x or not os.path.exists(x.replace("\\\\", "/"))][:4])
    c, a = ask("folder", {"trust": True}); r = app.flows.run(V[1]); r.again("maker"); t("  ... after his yes they run there", c == 200 and a["projects"] == s and ask("folder")[1]["strange"] == [] and wait(lambda: r.r["state"] == "finished" and not r.at_work()) and not r.S["maker.0"]["error"] and AP.same(r.folder).startswith(AP.same(W2)), (a, r.S["maker.0"]))
    d = json.load(open(FS.path("Barn"), encoding="utf-8")); d["agents"][0]["instructions"] = "Bad."; json.dump(d, open(FS.path("Barn"), "w", encoding="utf-8")); app.settled(); t("a workflow changed behind the app on this PC is not offered for a yes", app.strange == [] and not FS.read("Barn")["trusted"])
    # ---------- 4. the project in a file ----------
    c, a = ask("desk/export", {"project": "Farm Shorts 2", "folder": W2}); c2, b = ask("desk/import", {"file": a["file"], "as": "From a friend"}); t("a project in a file brings its own code along", c == c2 == 200 and b["lacks"] == [] and os.listdir(places.project("From a friend", places.CODE)) == ["film.py"], (a, b)); c, a = ask("desk/trust_look", {"project": "From a friend"}); t("  ... which runs only after a yes that names it", a["code"] and "film.py" in a["say"] and not flow_tools.found("TOOLS", "my_film", "From a friend"), a)
    open(os.path.join(places.project("From a friend", places.CODE), "film.py"), "a").write("# more\n"); c, b = ask("desk/trust", {"project": "From a friend", "sign": a["sign"]}); t("  ... and holds for exactly the code that was shown", c == 400 and not FS.read("From a friend")["trusted"], b)
    # ---------- 5. the app writes nothing into itself ----------
    app.flows.end(); now = prints(APP); D = sorted(os.path.relpath(f, APP) for f in set(BEFORE) | set(now) if BEFORE.get(f) != now.get(f)); t("all this wrote nothing into the app's folder", not D, D[:20])
    H = prints(places.MEMORY); t("  ... and a check nothing into the memory of the real app", not [f for f in H if os.path.sep + "python" + os.path.sep not in f and H[f] / 1e9 > os.path.getmtime(T) + 1 and not places.os.path.exists(os.path.join(places.MEMORY, "app.lock"))], list(H)[:5])
except Exception as e: import traceback; traceback.print_exc(); t(f"the check broke off: {e!r}", False)
print(f"{ok} passed, {bad} failed"); sys.stdout.flush(); shutil.rmtree(T, ignore_errors=True); os._exit(1 if bad else 0)
