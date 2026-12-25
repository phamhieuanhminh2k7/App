# With a third word (new) video 3 gets the shadow and videos 1 and 2 only fill the store.
# CAN THE AGENTS OF LEAD 1's "Minecraft Short" HAVE A SHADOW? On a copy of his first two videos: video 1 fills the store, video 2 gets shadows. No game, no film, nothing heard. PAID.
#   python "research/inside the app/cheaper/mc_shadow.py" <agents, by comma> <second Sonnets: 0 or 1>
import os, sys, json, shutil, threading, types
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", "..")); os.chdir(APP); sys.stdout.reconfigure(encoding="utf-8")
WHO, YARDS = sys.argv[1].split(","), int(sys.argv[2]); FROM = os.path.join(APP, "cache", "inside the app", "user"); T = os.path.join(APP, "cache", "cheaper", "mc " + WHO[0]); shutil.rmtree(T, ignore_errors=True)
NEW = len(sys.argv) > 3; V = ["what_your_inventory_really_weighs", "the_fastest_thing_is_a_rowing_boat"] + ["buckets_are_the_strongest_item"] * NEW; shutil.copytree(os.path.join(FROM, "skills"), os.path.join(T, "skills"))
for v in V: shutil.copytree(os.path.join(FROM, "projects", v), os.path.join(T, "projects", v), ignore=shutil.ignore_patterns("cache", "history", "mc", "asked", "*.mp4", "*.png"))
os.environ.pop("FLOW_STAND_IN", None); os.environ.update(SKILLS_HOME=os.path.join(T, "skills"), PROJECTS_HOME=os.path.join(T, "projects"), LOGS_HOME=os.path.join(T, "logs"), APP_NOTE=os.path.join(T, "state", "app.json"), CLAUDE_CODE_DISABLE_AUTO_MEMORY="1"); os.makedirs(os.path.join(T, "state")); sys.path[:0] = [os.path.join(APP, "engine"), os.path.join(APP, "tools")]
import flow_app, flow_work as FW, flow_grow as G
SK = "Minecraft Short"; app_ = types.SimpleNamespace(show=None, change=threading.RLock(), address="http://127.0.0.1:9", key="none", tell=lambda o: None, settings=None, phone=None); F = flow_app.Flows(app_); F.moves = lambda d, o: None
G.switch(SK, {"do": "on", "set": {"agents": WHO, "yards": YARDS, "shadows": ["nobody"] if NEW else None}})
for v in V:
    if NEW and v == V[-1]: G.switch(SK, {"do": "set", "set": {"shadows": WHO}})
    r = F.run("projects/" + v)
    for k, s in r.S.items():                                                   # the copy stands where he left it: what has work counts as done
        if s["state"] == "check" and s.get("ran"): s["state"] = "done"
    print(v, G.grow(r, FW.Maker(F)), flush=True)
for a in G.view(SK)["agents"]:
    x = a["videos"][-1]; f = os.path.join(T, "projects", V[-1], "flow", "grow", a["step"] + ".json"); d = json.load(open(f, encoding="utf-8")) if os.path.isfile(f) else {}
    print(json.dumps({"agent": a["agent"], "rules": a["rules"], "price of the first version": [q["credits"] for q in a["videos"]], "shadow": d.get("shadow"), "learning": x["learning"], "near": x["near"], "yardstick": x["yardstick"], "consistent": x["consistent"], "code still finds": (d.get("code still finds") or [])[:6], "judge": d.get("judged"), "broke": x.get("broke")}, ensure_ascii=False, indent=1), flush=True)
