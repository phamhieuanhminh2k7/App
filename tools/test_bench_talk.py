# Free check of the short out of a talk (engine/bench_talk.py, bench_talk_work.py): no model and no listener. A drawn film of eight seconds stands for the talk, its words are written by hand, a script stands for both agents.
import json, os, shutil, sys, tempfile, types
T = tempfile.mkdtemp(prefix="talk_"); os.environ["APP_NOTE"] = os.path.join(T, "app.json"); os.environ["HEAVY_LOCK"] = os.path.join(T, "heavy.lock"); APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(APP, "engine")); sys.stdout.reconfigure(encoding="utf-8")
import subprocess, flow_tools as FT, bench as B, bench_talk as K, bench_talk_work as W
K.SHORTEST = 2; good = bad = 0
def ok(what, x):
    global good, bad; good, bad = good + bool(x), bad + (not x); print("ok   " if x else "WRONG", what)
try:
    ok("the six boxes are in the app's list of tools, and ask for trust", all(k in FT.TOOLS and FT.runs_code(k) for k in ("tk_listen", "tk_edit", "tk_lay", "tk_edge", "tk_make", "tk_film")))
    film = os.path.join(T, "raw.mp4"); quiet = os.path.join(T, "quiet.raw"); open(quiet, "wb").write(bytes(44100 * 2 * 8))   # eight seconds of nothing: no sound is ever made, not even for a check
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=360x640:r=30:d=8", "-f", "s16le", "-ar", "44100", "-ac", "1", "-i", quiet, "-shortest", "-pix_fmt", "yuv420p", film], check=True)
    words = [["One", .5, .8], ["two", .85, 1.2], ["three.", 1.25, 1.8], ["Four", 3.0, 3.4], ["five", 3.42, 3.9], ["six.", 3.95, 4.5], ["Seven.", 6.0, 6.6]]; run = types.SimpleNamespace(name="projects/a talk", Q={k: {"name": n, "kind": q, "about": "", "gate": k == "plan"} for k, n, q in (("talk", "Talk", "video"), ("heard", "Words", "text"), ("cut", "Cut", "text"), ("plan", "Plan", "text"), ("edit_record", "Record", "text"), ("edit_works", "Works", "text"), ("footage", "Footage", "text"), ("page", "Picture", "text"), ("video", "Short", "video"), ("sheet", "Sheet", "list"), ("seen", "Seen", "text"))}, d={"skill": "x"})
    have = {"talk": {"text": "", "files": [film]}}; J = lambda gives, used: types.SimpleNamespace(run=run, agent={"id": "a", "name": "A", "fixed": [], "examples": []}, used={u: 1 for u in used}, notes=[], step={"works": ["work"]}, gives=gives, read=lambda x: have[x], earlier=lambda x: have.get(x), tell=lambda *a: None, check=lambda: None, procs=[])
    d = K.root("projects/a talk", "talk"); json.dump(words, open(os.path.join(d, "words.json"), "w")); json.dump(f"{os.path.abspath(film)} {os.path.getsize(film)}", open(os.path.join(d, "from.json"), "w")); r = W.listen(J(["heard"], ["talk"]), None); have.update({k: v for k, v in r.items() if k != "said"})
    ok("the words stand as sentences with their seconds, the talk is upright", "0.50-1.80  One two three." in r["heard"]["text"] and r["heard"]["data"]["talk"]["w"] == 1080)
    said = []; txt = lambda r: r["content"][0]["text"]
    class Hands:
        use = {"new": 1, "read": 0, "out": 1}; worth = .01
        def close(self): pass
    plan = "=== plan ===\nTitle: Numbers\n| 1 | 0.00-{a} | One two three. | calm | full | him | needs it | three | cut | - |\n| 2 | {a}-{b} | Seven. | joy | full, cut out | a word behind him | big | Seven | pops | KIND 1 |\nSounds: none\nMusic: none"
    class Maker:
        def worker(self, job, tools, turns=None, **k): self.tools = tools; h = Hands(); h.heard = lambda o: None; return h
        def talk(self, job, w, t, pics=()):
            who = 'Flow ["projects/a talk", "%s"]' % ("editor" if self.tools[0] == "talk" else "maker"); call = lambda n, **a: K.do(n, a, who); said.append(t)
            if self.tools[0] == "talk":
                if len(said) == 1: ok("the raw talk is seen", len(call("talk", at=[1, 7])["content"]) == 2); return plan.format(a="1.00", b="2.00")
                if len(said) == 2: ok("a plan without a cut is refused", "no cut was tried" in t); r = call("cut", passages=[{"from": .4, "to": 1.9}, {"from": 5.9, "to": 6.7}]); ok("the cut is counted and its join is shown", "2 passages" in txt(r) and len(r["content"]) == 2); ok("an edge in running speech is told", "without a pause" in txt(call("cut", passages=[{"from": .4, "to": 1.22}, {"from": 5.9, "to": 6.7}]))); call("cut", passages=[{"from": .4, "to": 1.9}, {"from": 5.9, "to": 6.7}]); return plan.format(a="1.67", b="9.00")
                if len(said) == 3: ok("a plan that does not fit the short's length is refused", "the last row ends" in t); call("log", kind="choosing", made="x"); return plan.format(a="1.67", b="2.64")
                return "a list of works"
            if "Last, for" in t: return "works"
            if not getattr(self, "n", 0):
                self.n = 1; ok("an answer without a page does not pass", call("look", at=[1]).get("isError")); r = call("write", file="index.html", text="<!doctype html><body style='margin:0'><canvas id=c width=1080 height=1920></canvas><b style='position:absolute;left:300px;top:200px;font:90px Arial'>word</b><script src=talk.js></script><script>async function seek(t){const x=c.getContext('2d');x.drawImage(await TALK.picture(t),0,0);const p=await TALK.person(t);if(p)x.drawImage(p,0,0)}</script>")
                r = call("look", at=[1, 2]); ok("its own picture with the footage in it", not r.get("isError") and "error" not in txt(r)); ok("beside the bare footage when it wants", "above" in txt(call("look", at=[1], beside=True))); ok("the bare footage", "bare footage" in txt(call("footage", at=[1]))); call("log", kind="page", row="1", made="x"); return "done"
            call("film"); return "done"
    m = Maker(); r = W.edit(J(["cut", "plan", "edit_record", "edit_works"], ["heard"]), m); have.update({k: v for k, v in r.items() if k != "said"}); ok("cut, plan, record and works are given", len(W.rows(have["plan"]["text"])) == 2 and have["edit_works"]["text"].startswith("a list") and "choosing" in have["edit_record"]["text"])
    K.cut_out = lambda d, F, s=480, how="quick", to="cutout", job=None: (os.makedirs(os.path.join(d, to), exist_ok=True), [shutil.copyfile(os.path.join(T, "p.png"), os.path.join(d, to, f"f{f + 1:05d}.png")) for f in F], (len(list(F)), 0))[2]
    from PIL import Image
    Image.new("RGBA", (1080, 1920), (255, 0, 0, 90)).save(os.path.join(T, "p.png")); r = W.lay(J(["footage"], ["heard", "cut", "plan"]), None); have.update({k: v for k, v in r.items() if k != "said"}); h = have["footage"]["data"]["home"]; n = len(os.listdir(os.path.join(h, "footage")))
    ok("one picture of footage for every picture of the short", abs(n / 30 - have["cut"]["data"]["cut"]["seconds"]) < .04); ok("the speaker is cut out where the plan wants him so, and only there", 30 < len(os.listdir(os.path.join(h, "cutout"))) < n - 20); W.K.cut_out = K.cut_out
    r = W.edge(J(["fine_edge"], ["plan", "footage"]), None); ok("the fine edge takes the drafts' place, and the page knows it", not [x for x in os.listdir(os.path.join(h, "cutout_fine")) if x.endswith(".png")] and '"fine": [[' in open(os.path.join(h, "page", "talk.js"), encoding="utf-8").read())
    r = W.make(J(["page"], ["plan", "footage"]), Maker()); have.update({k: v for k, v in r.items() if k != "said"}); ok("the page is given", "index.html" in r["page"]["text"])
    r = W.film(J(["video", "sheet", "seen"], ["page", "plan", "footage"]), None); f = r["video"]["files"][0]; p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,nb_frames", "-of", "csv=p=0", f], capture_output=True, text=True).stdout; ok("the short is upright, whole, with sound", "1080,1920" in p and f",{n}" in p.replace("\n", "") + "" and "audio" in p); ok("a sheet of two pictures a second", len(r["sheet"]["files"]) == 1)
finally: shutil.rmtree(T, ignore_errors=True)
print(f"\n{good} ok, {bad} wrong"); sys.exit(bad > 0)
