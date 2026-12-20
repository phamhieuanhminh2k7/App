# Is the foundation of skills solid? Everything here is code and free (no model, no app, no render): the one store (the file is the truth,
# the working folder a cache), the template language and its refusals, the gate on a skill's calls, hostile files, rebuilding examples
# offline, finding text on screen, private names, the measured costs, and the failure cases: stop and go on at every step, a killed
# creator, the usage limit in a paid step, over the estimate, two creations, two runs, a full disk, two writers at once.
# Works in a sandbox under cache/test_skills/ (its own skills/, formats/ and cache); deletes it at the end. Under a minute.
# usage: python tools/test_skills.py
import os, sys, json, time, shutil, hashlib, subprocess, errno, copy, glob
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE)
BOX = os.path.join(APP, "cache", "test_skills", str(os.environ.get("TEST_SKILLS_BOX") or os.getpid()))
os.environ.update(SKILLS_HOME=os.path.join(BOX, "skills"), FORMATS_HOME=os.path.join(BOX, "formats"), SKILLS_CACHE=os.path.join(BOX, "cache"), FORMAT_SPEND=os.path.join(BOX, "spend.jsonl"))
sys.dont_write_bytecode = True; sys.path[:0] = [os.path.join(APP, "engine"), HERE]
sys.stdout.reconfigure(encoding="utf-8")
import skills as S, formats as F, safe
import skill_create as C, skill_run, format_pair, io, contextlib
REAL = os.path.join(APP, "skills", "text_explainer.skill")                  # a real skill made by the creator: its parts and its examples' beats are the take-apart answer
OK = [0]; BAD = []
def check(what, cond, more=""):
    if cond: OK[0] += 1
    else: BAD.append(f"{what} {more}".strip()); print("FAIL", what, more, flush=True)
def raises(what, fn, word=""):
    try: fn()
    except (S.SkillError, safe.DiskFull, ValueError) as e:
        check(what, word.lower() in str(e).lower(), f"(said: {e})"); return str(e)
    check(what, False, "(nothing refused)")
def sha(f): return hashlib.sha1(open(f, "rb").read()).hexdigest()

# ---------- the sandbox: two example projects (copies of a text explainer's) and their pictures ----------
def sandbox():
    shutil.rmtree(BOX, ignore_errors=True); os.makedirs(os.path.join(BOX, "proj")); os.makedirs(S.SKILLS)
    real = json.load(open(REAL, encoding="utf-8")); pr = real["private"]["examples"]; media = os.path.join(BOX, "proj", "media"); os.makedirs(media)
    for f in pr[0]["media"]: shutil.copyfile(f, os.path.join(media, os.path.basename(f)))
    out = []
    for e in pr:
        d = os.path.join(BOX, "proj", f"ex{e['name']}"); os.makedirs(d)
        P = json.load(open(os.path.join(e["path"], "project.json"), encoding="utf-8")); P["folders"] = {k: media.replace("\\", "/") for k in P["folders"]}
        json.dump(P, open(os.path.join(d, "project.json"), "w", encoding="utf-8"), ensure_ascii=False); shutil.copyfile(os.path.join(e["path"], "measured.json"), os.path.join(d, "measured.json"))
        json.dump([os.path.join(media, os.path.basename(x)).replace("\\", "/") for x in e["media"]], open(os.path.join(d, "media.json"), "w", encoding="utf-8"))
        open(os.path.join(d, "input.md"), "w", encoding="utf-8").write(e.get("input") or "# a fact\n")
        out.append(d.replace("\\", "/"))
    parts = {k: real[k] for k in ("title", "about", "video", "needs", "timing", "consts", "beats", "pieces", "frame", "checks", "writer", "jobs")}
    parts["example_beats"] = {e["name"]: e["beats"] for e in pr}; parts["open_questions"] = []
    return out, parts, {e["name"]: e["beats"] for e in pr}

# ---------- a model that is never called: answers by the step, costs what the test says ----------
class Fake:
    def __init__(self, parts, beats, worth=0.01): self.parts, self.beats, self.worth, self.calls, self.limit_at, self.sleep = parts, beats, worth, [], None, 0
    def __call__(self, what, model, system, text, pics=(), effort="low", step=None):
        S._guard(); self.calls.append(step)
        if self.sleep: time.sleep(self.sleep)
        if self.limit_at == step: self.limit_at = None; raise safe.limit_in("Claude AI usage limit reached|" + str(int(time.time()) + 3600))
        S.BUDGET["spent"] += self.worth
        if step == "take_apart": a = json.dumps(self.parts)
        elif step == "replay_beats": n = what.split("replay beats ")[1].split()[0]; a = json.dumps(self.beats[n])
        elif step == "material": a = '{"add": []}'
        elif step == "learning": a = '{"title": "t", "about": "a", "writer": {"who": "opus", "text": "make it"}, "jobs": []}'
        else: a = "{}"
        return a, self.worth
def creation(name, examples, fake, words=""):
    S.create(name, "explainers", examples=examples, words=words); S.ask = fake
    try: C.main_go(name)
    except SystemExit: pass
    return S.status(name)

def test_words_only():
    r = S.create("w_only", "calm stories", words="Keep every line short. Never show a face."); check("plan of words only costs nothing", r["plan"]["estimate"]["high"] == 0)
    p = subprocess.run([sys.executable, os.path.join(HERE, "skill_create.py"), "w_only", "--go"], capture_output=True, text=True, encoding="utf-8", env=os.environ)
    st = S.status("w_only"); d = S.show("w_only")
    check("words only: done", st["state"] == "done", p.stdout[-300:] + p.stderr[-300:]); check("words only: rules", d["state"] == "rules" and len(d["rules"]) == 2, str(d.get("rules")))
    check("words only: one file", os.path.isfile(os.path.join(S.SKILLS, "w_only.skill")))

def test_store(ex, parts, beats):
    fake = Fake(parts, beats); st = creation("expl", ex, fake)
    check("full creation by the fake: done", st["state"] == "done", json.dumps(st)[:400])
    check("estimate and real side by side", "real" in st["estimate"] and st["estimate"]["from"] in ("measured", "first guess", "measured where known, else a first guess"))
    d = S.show("expl"); check("examples signed here", [e["trusted"] for e in d["examples"]] == [True, True])
    sc = {n: S.compare("expl", d, n, b)["score"] for n, b in S.example_beats("expl").items()}; check("examples rebuild offline", all(v >= 9.5 for v in sc.values()), str(sc))
    shutil.rmtree(F.home("expl"))                                             # the working folder is a cache
    d = S.show("expl"); check("folder gone: skill still there", d["name"] == "expl" and len(d["examples"]) == 2)
    sc2 = {n: S.compare("expl", d, n, b)["score"] for n, b in S.example_beats("expl").items()}; check("folder gone: examples rebuild from the file", sc2 == sc, f"{sc} {sc2}")
    check("folder gone: listed", any(x["name"] == "expl" for x in S.list())); check("folder gone: plan of a run", S.run("expl", {"text": "x"})["plan"]["estimate"]["high"] > 0)
    out = os.path.join(BOX, "elsewhere"); os.makedirs(out, exist_ok=True)
    f2 = S.save("expl", os.path.join(out, "copy.skill")); r = S.open(f2); check("reopen same id and version: kept", r["did"] == "kept", str(r))
    c = json.load(open(f2, encoding="utf-8")); c["version"] += 5; c["about"] = "newer"; json.dump(c, open(f2, "w", encoding="utf-8")); r = S.open(f2)
    check("reopen newer: updated", r["did"] == "updated" and S.show("expl")["about"] == "newer", str(r)); check("original never written", json.load(open(f2, encoding="utf-8"))["about"] == "newer")
    c["id"] = "s-other"; json.dump(c, open(f2, "w", encoding="utf-8")); r = S.open(f2); check("another skill of the same name: renamed", r["did"] == "renamed" and r["name"] == "expl_2", str(r))
    check("renamed copy: paths from 'another' file are kept", all(e["trusted"] for e in S.show("expl_2")["examples"]))   # same PC key: trusted
    sh = S.save("expl", os.path.join(out, "share.skill"), share=True); t = open(sh, encoding="utf-8").read()
    check("share: no private part", '"private"' not in t and "proj/ex1" not in t and BOX.replace("\\", "/")[:20] not in t)
    r = S.open(sh); check("share copy opens", r["did"] in ("kept", "updated", "renamed", "loaded"), str(r))
    return fake

def test_language():
    sk = {"name": "lang", "consts": {"gap": 0.5}, "timing": {"length": "dur"},
          "beats": {"line": {"slots": {"text": {"type": "text"}, "big": {"type": "bool", "default": False}, "dur": {"type": "seconds", "default": 2}},
                             "let": {"size": "=90 if big else 60"}, "pieces": ["txt", {"piece": "pop", "with": {"at": "=t + 0.25"}, "if": "big"}]}},
          "pieces": {"txt": {"let": {"lines": "=wrap(text, 10)"}, "calls": [{"do": "add", "to": "text", "id": "${i}", "text": "=lines", "start": "=t", "size": "=size", "k": "=k", "first": "=first", "last": "=last", "prev": "=prev_kind", "total": "=total"},
                                                              {"each": "=split(text, ' ')", "if": "len(item) > 2", "do": "mark", "name": "${i}_w${n}", "at": "=t + n * consts.gap", "word": "=upper(item)", "stage": 2}]},
                     "pop": {"calls": [{"do": "set", "items": "${i}", "at": "=at", "fx": "=[x * 2 for x in range(3)]"}]}},
          "frame": {"start": [{"do": "style", "name": "s", "size": "=round(total)", "stage": 0}], "end": [{"do": "end", "at": "=total"}]},
          "checks": [{"id": "len", "rule": "3 <= total <= 10", "what": "3 to 10 s"}, {"per": "beat", "rule": "d >= 1", "what": "a beat lasts 1 s"}]}
    edl = {"beats": [{"kind": "line", "text": "hello big world"}, {"kind": "line", "text": "go on", "big": True, "dur": 1.5}]}
    c = S.expand(sk, edl, {"files": []}); D = {x.get("id") or x.get("name"): x for x in c}
    check("lang: stage 0 first, end last", c[0]["do"] == "style" and c[-1]["do"] == "end" and c[0]["size"] == 4)
    check("lang: '=' gives values, ${} text, let", D["b01"]["text"] == "hello big\nworld" and D["b01"]["size"] == 60 and D["b02"]["size"] == 90)
    check("lang: names t k first last prev_kind total", D["b02"]["start"] == 2 and D["b02"]["k"] == 1 and D["b02"]["last"] and D["b01"]["first"] and D["b02"]["prev"] == "line" and D["b01"]["total"] == 3.5)
    check("lang: each/if with item n", [x["word"] for x in c if x["do"] == "mark"] == ["HELLO", "BIG", "WORLD"] and D["b01_w2"]["at"] == 1.0)
    check("lang: piece with/if, comprehension", "b02" in {x.get("items") for x in c if x["do"] == "set"} and [x for x in c if x["do"] == "set"][0]["fx"] == [0, 2, 4] and [x for x in c if x["do"] == "set"][0]["at"] == 2.25)
    check("lang: checks", S.check(sk, edl) == [] and S.check(sk, {"beats": [{"kind": "line", "text": "x", "dur": 0.5}]}) != [])
    sk2 = {**sk, "timing": {"start": "a"}}; t, total = S.times(sk2, {"beats": [{"kind": "line", "a": 1}, {"kind": "line", "a": 4}], "total": 6}); check("lang: timing by start", t == [(1.0, 3.0), (4.0, 2.0)] and total == 6)
    f = {"wrap": ("wrap('a b c d', 3)", "a b\nc d"), "half": ("half('one two three four')", "one two\nthree four"), "num": ("num('x', 2)", 2), "name": ("name('C:/a/React_Shock.png')", "react_shock"),
         "join": ("join(['a','b'], '-')", "a-b"), "get": ("get({'a': 1}, 'b', 3)", 3), "match": ("match('^a', 'abc')", True), "count": ("count([1,1,2], 1)", 2), "isnum": ("isnum(True)", False),
         "fit": ("fit('abcdefghij', 100, 360)", 50), "sorted": ("sorted([3,1])", [1, 3]), "contains": ("contains('abc', 'b')", True), "lines": ("lines('a\\nb')", ["a", "b"]), "obj.key": ("o.k", 1), "missing": ("o.z", None), "kw slot": ("from + 1", 3)}
    for k, (e, want) in f.items():
        try: got = S.val(e, {"o": S.obj({"k": 1}), "from": 2})
        except S.SkillError as x: got = f"refused: {x}"
        check(f"lang: {k}", got == want, f"{e} -> {got!r}")
    S.budget()
    for e, w in (("__import__('os')", "_"), ("o.__class__", "_"), ("_x", "_"), ("(lambda: 1)()", "lambda"), ("open('x')", "functions"), ("10**10**10", "large"), ("'x' * 10**9", "repeat"),
                 ("list(range(10**9))", "range"), ("[x for x in range(9) for y in range(9)]", "one 'for'"), ("[[y for y in range(99999)] for x in range(99999)]", "steps"), ("(" * 300 + "1" + ")" * 300, ""),
                 ("1" * 2500, "too long"), ("str(o).format('x')", "only these"), ("max(*[1,2])", "*lists"), ("join([x for x in range(99999)]*20)", "")):
        S.budget(); raises(f"lang refuses {e[:30]}", lambda: S.val(e, {"o": S.obj({"k": 1})}), w)
    big = {**sk, "pieces": {**sk["pieces"], "txt": {"calls": [{"each": "=range(9000)", "do": "mark", "name": "${i}_${n}"}]}}}
    raises("lang: too many calls", lambda: S.expand(big, edl, {"files": []}), "calls")

def test_gate(ex):
    sk = {"name": "g", "beats": {"b": {"slots": {}, "pieces": ["p"]}}, "pieces": {"p": {"calls": []}}}
    def calls(c): return S.expand({**sk, "pieces": {"p": {"calls": c}}}, {"beats": [{"kind": "b", "dur": 1}]}, {"files": [ex[0] + "/project.json"]})
    check("gate: a given file comes in", calls([{"do": "bring_in", "id": "x", "file": "=input.files[0]", "type": "image"}])[0]["do"] == "bring_in")
    raises("gate: a file not given", lambda: calls([{"do": "bring_in", "id": "x", "file": "C:/Users/FPT/secret.mp4", "type": "footage"}]), "not given")
    raises("gate: relative escape", lambda: calls([{"do": "bring_in", "id": "x", "file": "../../x.mp4", "type": "footage"}]), "not given")
    for do in ("take_over", "undo", "redo", "export"): raises(f"gate: no {do}", lambda: calls([{"do": do, "from": "x"}]), "may not use")
    check("gate: new is never sent (the video exists already)", calls([{"do": "new", "title": "x", "over": True}]) == [])
    raises("gate: a path inside another call", lambda: calls([{"do": "set", "items": "x", "analysis": "D:/private/a.json"}]), "may not name a file")
    raises("gate: analysis not given", lambda: calls([{"do": "bring_in", "id": "x", "file": "=input.files[0]", "type": "image", "analysis": "C:/a.json"}]), "not given")

def test_hostile(ex):
    d = os.path.join(BOX, "hostile"); os.makedirs(d, exist_ok=True)
    def f(name, text):
        p = os.path.join(d, name); open(p, "w", encoding="utf-8").write(text); return p
    good = json.load(open(os.path.join(S.SKILLS, "expl.skill"), encoding="utf-8"))
    raises("hostile: truncated", lambda: S.open(f("cut.skill", json.dumps(good)[:5000])), "broken")
    raises("hostile: not text", lambda: S.open(f("bin.skill", "")) if not open(os.path.join(d, "bin.skill"), "wb").write(b"\xff\xfe\x00\x81" * 10) else S.open(os.path.join(d, "bin.skill")), "not")
    p = os.path.join(d, "big.skill"); open(p, "w").write('{"skill": 1, "name": "x", "about": "' + "a" * (9 << 20) + '"}'); raises("hostile: very large", lambda: S.open(p), "too large")
    raises("hostile: deep", lambda: S.open(f("deep.skill", '{"skill": 1, "name": "x", "consts": ' + "[" * 200 + "]" * 200 + "}")), "")
    for k, v, w in (("beats", [], "damaged"), ("pieces", {"p": "x"}, "damaged"), ("writer", {"who": "gpt-9"}, "not a model"), ("jobs", [{"id": "j", "who": "rm -rf"}], "not a model"), ("checks", [{"rule": 5}], "damaged"), ("frame", {"start": "x"}, "damaged")):
        raises(f"hostile: {k}", lambda: S.open(f(f"{k}.skill", json.dumps({**good, "id": "s-h" + k, k: v}))), w)
    h = copy.deepcopy(good); h["id"] = "s-evil"; h["name"] = "../../evil"
    for e in h["private"]["examples"]: e["name"] = "../../../.."; e["path"] = "C:/Users/FPT/Documents"
    h["private"]["material"] = {"m1": {"path": "C:/Users/FPT/Documents", "sig": "0" * 24}}; h["material"] = [{"id": "m1", "what": "x", "have": True}]
    r = S.open(f("evil.skill", json.dumps(h))); n = r["name"]
    check("hostile: name made safe", n == "evil" and os.path.isfile(os.path.join(S.SKILLS, "evil.skill")), str(r))
    E = S.show(n)["examples"]; check("hostile: example names safe, paths not trusted", all(e["name"] == "x" for e in E) and not any(e["trusted"] for e in E), str(E))
    check("hostile: material from elsewhere unused", S.material_files(S.show(n)) == [] and S.show(n)["material"][0].get("trusted") is False)
    check("hostile: examples not read from the named path", all(S.example_dir(n, e["name"]) is None for e in E) and S.media_of(n, "x") == [])
    bad = copy.deepcopy(good); bad["id"] = "s-bad2"; bad["name"] = "bad2"; bad["pieces"] = {k: {"calls": [{"do": "bring_in", "id": "z", "file": "C:/Windows/win.ini", "type": "sound"}]} for k in bad["pieces"]}
    r = S.open(f("bad2.skill", json.dumps(bad))); x = S.compare(r["name"], S.show(r["name"]), "1", next(iter(S.example_beats("expl").values())))
    check("hostile: a crafted call never reaches the app", x.get("refused") is not None or x.get("score") is None, str(x)[:200])
    open(os.path.join(S.SKILLS, "broken.skill"), "w").write("{not json"); L = S.list()
    check("hostile: a broken file in the list does not break the list", any(y["name"] == "broken" and y["state"] == "broken" for y in L)); os.remove(os.path.join(S.SKILLS, "broken.skill"))

def test_gone(ex):
    for f in glob.glob(os.path.join(ex[0], "*")): os.rename(f, f + ".away")
    shutil.rmtree(F.home("expl"), ignore_errors=True); d = S.show("expl")
    r = {n: S.compare("expl", d, n, b) for n, b in S.example_beats("expl").items()}
    check("examples gone: the skill works, says so", r["1"]["score"] is None and "gone" in r["1"]["why"] and r["2"]["score"] >= 9.5, str({k: v.get("why", "")[:40] for k, v in r.items()}))
    check("examples gone: path and stage still shown", S.path("expl")["stage"] in S.STAGES)
    for f in glob.glob(os.path.join(ex[0], "*.away")): os.rename(f, f[:-5])
    m = os.path.join(BOX, "mat.png"); shutil.copyfile(glob.glob(os.path.join(BOX, "proj", "media", "*.png"))[0], m); it = S.give("expl", "logo", m)
    check("material given: used", it["have"] and m.replace("\\", "/") in S.material_files(S.show("expl")))
    os.remove(m); check("material gone: not had, nothing breaks", not next(x for x in S.show("expl")["material"] if x["id"] == "logo")["have"] and S.material_files(S.show("expl")) == [])

def test_stop_resume(ex, parts, beats):
    for at in ("gather", "take_apart", "test", "who"):
        name = f"stop_{at}"; fake = Fake(parts, beats); S.create(name, "explainers", examples=ex)
        orig = C.Job.set
        def hook(self, sid, _at=at, **k):
            if sid == _at and k.get("state") == "working": F.write(self.name, "create/stop.json", {"when": "now"})
            return orig(self, sid, **k)
        C.Job.set = hook; S.ask = fake
        try: C.main_go(name)
        finally: C.Job.set = orig
        st = S.status(name); done1 = [s["id"] for s in st["steps"] if s["state"] == "done"]
        check(f"stop at {at}: stopped after it (who: between its model calls)", st["state"] == "stopped" and (at in done1 or at == "who"), f"{st['state']} {done1}")
        n1 = len(fake.calls); S.create(name, "explainers", examples=ex); C.main_go(name); st = S.status(name)
        check(f"stop at {at}: go on finishes", st["state"] == "done" and S.show(name)["state"] == "ready", st["state"])
        check(f"stop at {at}: finished steps not paid again", "take_apart" not in fake.calls[n1:] if at != "gather" else True, str(fake.calls))

def slow_creator(name):                                                     # the child of test_killed: a creator whose take-apart never ends
    ex, parts, beats = json.load(open(os.path.join(BOX, "slow.json"), encoding="utf-8")); fake = Fake(parts, beats); fake.sleep = 120; S.ask = fake; C.main_go(name)
def test_killed(ex, parts, beats):
    S.create("killed", "explainers", examples=ex); json.dump([ex, parts, beats], open(os.path.join(BOX, "slow.json"), "w", encoding="utf-8"))
    p = subprocess.Popen([sys.executable, os.path.abspath(__file__), "--slow-creator", "killed"], env={**os.environ, "TEST_SKILLS_BOX": os.path.basename(BOX)}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    t = time.time()
    while time.time() - t < 30 and not any(s["id"] == "take_apart" and s["state"] == "working" for s in (safe.read_json(F.home("killed", "create.json")) or {}).get("steps", [])): time.sleep(0.2)
    check("killed: was working", (safe.read_json(F.home("killed", "create.json")) or {}).get("state") == "working")
    r = S.create("killed", "explainers", examples=ex, go=True); check("two creations of one name: the second says already", r.get("already") is True, str(r))
    p.kill(); p.wait(); st = S.status("killed")
    check("killed: seen as stopped, not working for ever", st["state"] == "stopped" and next(s for s in st["steps"] if s["id"] == "take_apart")["state"] == "waiting", st["state"])
    S.ask = Fake(parts, beats); S.create("killed", "explainers", examples=ex); C.main_go("killed"); check("killed: go on finishes", S.status("killed")["state"] == "done")

def test_limit(ex, parts, beats):
    fake = Fake(parts, beats); fake.limit_at = "take_apart"; st = creation("lim", ex, fake)
    check("limit: state limit with the time", st["state"] == "limit" and st.get("until") and next(s for s in st["steps"] if s["id"] == "take_apart")["state"] == "limit", json.dumps(st)[:300])
    S.create("lim", "explainers", examples=ex, go=False); st0 = S.status("lim"); check("limit: the plan alone does not reset it", st0["state"] == "limit")
    S.go_on("lim"); C.main_go("lim"); st = S.status("lim"); check("limit: go on finishes", st["state"] == "done" and st["steps"][1]["state"] == "done")
    for t, ok in (("Claude AI usage limit reached|1734567890", 1734567890), ("You've hit your limit · resets 5pm", True), ("5-hour limit reached ∙ resets 3am", True), ("some other error", None)):
        x = safe.limit_in(t); check(f"limit text: {t[:30]}", (x is None) if ok is None else (x is not None and (x.at == ok if ok is not True else bool(x.at))), str(x and x.at))
    import crew, chat                                                         # skills.ask itself: a worker that fails with the limit
    class W:
        def __init__(self, who, a, server, program, heard): self.heard, self.worth = heard, 0.0
        def ask(self, text, pics=()): self.heard({"type": "rate_limit_event", "rate_limit_info": {"status": "rejected", "resetsAt": 1900000000}}); raise RuntimeError("limit")
        def close(self): pass
    keep = (crew.Worker, chat.program); crew.Worker, chat.program = W, (lambda: "claude")
    try:
        S.ask = ASK; S.ask("x", "haiku", "s", "q"); check("skills.ask raises LimitReached", False)
    except safe.LimitReached as e: check("skills.ask raises LimitReached", e.at == 1900000000)
    finally: crew.Worker, chat.program = keep

def test_over(ex, parts, beats):
    fake = Fake(parts, beats, worth=1.0); st = creation("over", ex, fake)
    check("over the estimate: stops and asks", st["state"] == "over" and "go on" in st.get("asks", "").lower(), json.dumps(st)[:300])
    fake.worth = 0.1; st = S.go_on("over"); check("over: go on gives one more estimate", st["cap"] > st["estimate"]["high"] * 1.5, str(st.get("cap")))
    C.main_go("over"); check("over: then finishes", S.status("over")["state"] == "done")
    S.budget_set(None)

def test_runs():
    L = safe.Lock(S.RUN_LOCK, "skill expl run 0101_000000"); L.take()
    try:
        r = S.run("expl", {"text": "x"}, go=True); check("second run: busy, not started", "busy" in r and r["busy"]["skill"] == "expl", str(r))
        import skill_run; r = skill_run.go("expl", "x", [], "t"); check("second run (command line): busy", r.get("state") == "busy")
    finally: L.free()
    F.write("expl", "runs/0101_000001/run.json", {"id": "0101_000001", "state": "working", "pid": 999999}); R = S.runs("expl")
    check("a killed run is stopped, not working for ever", R[0]["state"] == "stopped")
    check("stop a run", S.stop("expl", run="0101_000001")["stopped"] is False)
    F.write("expl", "runs/0101_000002/run.json", {"id": "0101_000002", "state": "working", "pid": os.getpid()}); check("stop a running run", S.stop("expl", run="0101_000002")["stopped"] and os.path.isfile(F.home("expl", "runs", "0101_000002", "stop.json")))

def test_disk_full():
    f = os.path.join(S.SKILLS, "expl.skill"); before = sha(f)
    def full(p): raise OSError(errno.ENOSPC, "No space left on device")
    safe.FAIL = full
    try: raises("disk full: plain words", lambda: S.change("expl", lambda d: d.update(about="lost")), "disk")
    finally: safe.FAIL = None
    check("disk full: the file is unchanged", sha(f) == before); check("disk full: no half file left", not glob.glob(os.path.join(S.SKILLS, ".*.tmp")))
    safe.FAIL = full
    try: raises("disk full: cache write", lambda: F.write("expl", "x.json", {"a": 1}), "disk")
    finally: safe.FAIL = None
    check("disk full: no half cache file", not os.path.exists(F.home("expl", "x.json")) and not glob.glob(F.home("expl", ".*.tmp")))

def writer(n):                                                              # the child of test_two_writers
    for k in range(15): S.change("expl", lambda d, k=k: d.setdefault("rules", []).append({"id": f"{n}-{k}", "rule": f"writer {n} rule {k}", "scope": "from now on"}))
def test_two_writers():
    before = len(S.show("expl")["rules"])
    P = [subprocess.Popen([sys.executable, os.path.abspath(__file__), "--writer", str(k)], env={**os.environ, "TEST_SKILLS_BOX": os.path.basename(BOX)}) for k in range(2)]
    for p in P: p.wait()
    R = S.show("expl")["rules"]; check("two writers at once: no change lost", len(R) == before + 30, f"{len(R) - before} of 30")
    check("two writers at once: no lock left", not glob.glob(os.path.join(S.LOCKS, "expl.lock")))

def test_find():
    from PIL import Image, ImageDraw, ImageFont
    import find
    im = Image.new("RGB", (1280, 720), (20, 20, 30)); dr = ImageDraw.Draw(im); font = ImageFont.truetype("arial.ttf", 54)
    dr.rounded_rectangle((300, 300, 980, 400), 16, fill=(235, 235, 235)); dr.text((330, 318), "Mango42 where were you", font=font, fill=(10, 10, 10)); dr.text((60, 60), "Skip Vote", font=font, fill=(255, 255, 255))
    p = os.path.join(BOX, "frame.png"); im.save(p); find.CACHE = os.path.join(BOX, "find")
    r = find.cut(p, "where were you", 0, "strip"); check("find: a rendered line", r is not None and r["crop"][0] < 330 < r["crop"][2] and r["crop"][1] < 340 < r["crop"][3], str(r))
    sk = {"name": "f", "beats": {"card": {"slots": {"text": {"type": "text"}, "hold": {"type": "seconds"}, "box": {"type": "box"}}, "find": {"words": "${text}", "at": "=hold", "clip": "=input.clip", "cut": "strip", "gives": {"box": "crop", "hold": "hold"}, "otherwise": [0, 0, 1, 1]}, "pieces": []}}}
    edl = {"beats": [{"kind": "card", "text": "where were you", "hold": 0}, {"kind": "card", "text": "nothing like this here", "hold": 0}]}
    edl, fo, mi = S.find_slots(sk, edl, {"clip": p}); check("find: made-up material by the skill's rule", fo == 1 and mi == 1 and edl["beats"][0]["box"][0] < 330 and edl["beats"][1]["box"] == [0, 0, 1, 1], str(edl))
    open(os.path.join(find.CACHE, find._key(p, 0.0) + ".json"), "w").write('{"cands": [')                   # a cache entry cut short by a kill
    check("find: a broken cache entry is read again", find.at(p, 0.0)["cands"])

def test_private(ex, parts, beats):
    d = S.show("expl"); B = S.example_beats("expl"); first = B["1"]["beats"]; line = next(b["text"] for b in first if isinstance(b.get("text"), str) and len(b["text"].split()) >= 3)
    def f(p):
        p["examples"][0]["beats"]["beats"][0]["who"] = "Joel2003"
    S.change_private("expl", f)
    S.change("expl", lambda x: (x["writer"].update(text=x["writer"]["text"] + f" Like Joel2003 saying '{line}'. Files in D:/Claude/Among us (2)/rec.mp4 here."), x.setdefault("rules", []).append({"id": "rp", "rule": "joel2003 always types fast", "scope": "from now on"})))
    t = S.show("expl"); w = t["writer"]["text"]
    check("private: a player's tag replaced", "Joel2003" not in w and "joel2003" not in json.dumps(t["rules"]).lower(), w[-160:])
    check("private: a line from the example replaced", line.lower() not in w.lower()); check("private: a path replaced", "Among us" not in w and "(a file of yours)" in w)
    check("private: report", t["privacy"]["replaced"] >= 2 and "Joel2003" not in json.dumps(t["privacy"]))
    sc = {n: S.compare("expl", t, n, b)["score"] for n, b in S.example_beats("expl").items()}; check("private: examples still rebuild", all(v >= 9.5 for v in sc.values()), str(sc))
    sh = open(S.save("expl", os.path.join(BOX, "sh2.skill"), share=True), encoding="utf-8").read(); check("private: share copy has none of them", "Joel2003" not in sh and line not in sh and "Among us" not in sh)

def test_adopt():
    old = os.path.join(F.FORMATS, "old_fmt"); os.makedirs(os.path.join(old, "examples", "1"))
    src = os.path.join(BOX, "proj", "ex1"); [shutil.copyfile(os.path.join(src, f), os.path.join(old, "examples", "1", f)) for f in ("project.json", "measured.json", "media.json", "input.md")]
    json.dump({"project": src.replace("\\", "/")}, open(os.path.join(old, "examples", "1", "where.json"), "w"))
    json.dump({"name": "old_fmt", "channel": "c", "about": "an older format", "examples": ["1"], "workflow": 2}, open(os.path.join(old, "format.json"), "w"))
    json.dump({"rules": [{"id": "r1", "rule": "short lines", "scope": "from now on", "sure": "sure"}]}, open(os.path.join(old, "learned.json"), "w"))
    json.dump({"jobs": [{"id": "edl", "who": "sonnet", "text": "write it"}, {"id": "build", "who": "code"}]}, open(os.path.join(old, "workflow.json"), "w"))
    H = {f: sha(f) for f in glob.glob(os.path.join(old, "**", "*"), recursive=True) if os.path.isfile(f)}
    r = S.adopt("old_fmt"); d = S.show("old_fmt")
    check("adopt: a file by code", r["did"] == "adopted" and d["rules"][0]["rule"] == "short lines" and [j["who"] for j in d["jobs"]] == ["sonnet", "code"] and d["examples"][0]["trusted"], str(r))
    check("adopt: says what it could not carry", r["not_carried"] and d["stage"] == "build")
    check("adopt: the old folder untouched", all(sha(f) == h for f, h in H.items()) and sorted(H) == sorted(f for f in glob.glob(os.path.join(old, "**", "*"), recursive=True) if os.path.isfile(f)))
    check("adopt twice: exists", S.adopt("old_fmt")["did"] == "exists")

def test_costs():
    S.measured_cost("take_apart", "opus", 0.5); S.measured_cost("take_apart", "opus", 0.9); lo, hi, src = S.price("take_apart", "opus")
    check("costs: from the measured table", (lo, hi, src) == (0.5, 0.9, "measured"), str((lo, hi, src)))
    check("costs: a step never measured is a first guess", S.price("nothing_yet", "opus")[2] == "first guess")
    pl = S.run("expl", {"text": "x"})["plan"]; check("costs: a run's plan says where its numbers come from", pl["estimate"]["from"] in ("measured", "first guess"))

def test_reader_cost():
    """journey F6: the reader crew pays in its own process; its dollars must reach the step, the cap and the measured table"""
    name = f"zz_reader_{os.getpid()}"; v = os.path.join(BOX, "finished.mp4"); open(v, "wb").close(); sty = os.path.join(APP, "cache", "reader", "style", name)
    check("reader cost: the line reader_run prints is read", C.reader_paid("  3 s  texts/1: done  $0.0021\n\ndone in 171 s, $0.671\nby step: {}") == 0.671)
    real = subprocess.run
    def fake(cmd, **k):
        if any(str(x).endswith("reader_run.py") for x in cmd):
            w = cmd[cmd.index("--work") + 1]; os.makedirs(w, exist_ok=True); json.dump({"summary": "s", "findings": [{"finding": "a cut every second", "sure": True}]}, open(os.path.join(w, "style.json"), "w"))
            return subprocess.CompletedProcess(cmd, 0, "\ndone in 12 s, $0.500\nby step: {}\n", "")
        return real(cmd, **k)
    try:
        S.create(name, "memes", videos=[v]); S.ask = Fake({}, {}); subprocess.run = fake
        try: C.main_go(name)
        except SystemExit: pass
        st = S.status(name); g = next(x for x in st["steps"] if x["id"] == "gather")
        check("reader cost: the step shows what the reader paid", abs((g.get("cost") or 0) - 0.5) < 1e-6, str(g))
        check("reader cost: the creation's real cost includes it", (st.get("cost") or 0) >= 0.5, str(st.get("cost")))
        check("reader cost: measured for the next estimate", S.price("reader")[2] == "measured", str(S.price("reader")))
    finally: subprocess.run = real; shutil.rmtree(sty, ignore_errors=True)

def test_example_cost():
    """journey F10: the chat program reports its usage since it started; an example's flagship cost must not count the first answer twice"""
    u = lambda out: {"claude-opus-5-5": {"outputTokens": out}}
    L = [{"what": "owner", "at": "1", "text": "brief"}, {"what": "done", "session": "s1", "models": u(100000)},
         {"what": "owner", "at": "2", "text": "a note"}, {"what": "done", "session": "s1", "models": u(110000)}]
    n = F.notes_of(L); check("example cost: the brief", abs(n[0]["worth"] - 2.0) < 1e-6, str(n)); check("example cost: the note is only its own growth", abs(n[1]["worth"] - 0.2) < 1e-6, str(n))
    L2 = L + [{"what": "owner", "at": "3", "text": "after the app was started again"}, {"what": "done", "session": "s1", "models": u(5000)}]
    check("example cost: a new program counts from zero", abs(F.notes_of(L2)[2]["worth"] - 0.1) < 1e-6, str(F.notes_of(L2)))

def test_kept_first_videos(ex):
    """journey F9: a first video kept with "Keep as an example" must count on the path of a skill that is still learning"""
    name = "kept_fv"; S.create(name, "memes", words="Keep every line short."); S.ask = Fake({}, {})
    try: C.main_go(name)
    except SystemExit: pass
    check("kept first videos: none yet", S.path(name)["counts"]["examples"][0] == 0, str(S.path(name)))
    F.write(name, "examples/1/where.json", {"project": ex[0]}); p = S.path(name)
    check("kept first videos: one kept counts", p["counts"]["examples"][0] == 1 and p["stage"] == "first videos" and "1 of 2" in p["next"]["words"], str(p))
    F.write(name, "examples/2/where.json", {"project": ex[1]}); p = S.path(name)
    check("kept first videos: two kept -> build", p["stage"] == "build" and "build" in p["next"]["words"].lower(), str(p))
    F.write(name, "examples/2/where.json", {"project": os.path.join(BOX, "gone")})
    check("kept first videos: a video folder that is gone does not count", S.path(name)["counts"]["examples"][0] == 1, str(S.path(name)))

def test_chat_note_to_file():
    """journey F12: "from now on" said in the chat (tool skill, update) must reach the skill FILE, not only the older format store"""
    import app as A
    name = "note_fv"; S.create(name, "memes", words="Keep every line short."); S.ask = Fake({}, {})
    try: C.main_go(name)
    except SystemExit: pass
    class Me: show = None; name = lambda self: "a video"; tell = lambda self, o: None
    v0 = S.show(name)["version"]; out = A.App.format_tool(Me(), {"do": "update", "format": name, "note": "the punchline card holds 2 s", "scope": "this video"})
    d = S.show(name); check("chat note: kept in the skill file", any(r.get("rule") == "the punchline card holds 2 s" for r in d.get("rules") or []) and d["version"] > v0, str(out)[:300])
    check("chat note: the chat is told where it went", "skill file" in str(out), str(out)[:300])
    try: A.App.format_tool(Me(), {"do": "build", "format": name}); check("chat build: a skill is not built by the older format tools", False, "(nothing refused)")
    except A.check.Refused as e: check("chat build: a skill is built by its creator", "do: create" in str(e), str(e))

def test_build_learning(ex, parts, beats):
    """journey F18: a skill that is still learning is BUILT under its own name from its kept first videos (it was refused: "there is a skill already")"""
    import skills_ui as U
    name = "build_fv"; S.create(name, "explainers", words="Keep every line short."); S.ask = Fake(parts, beats)
    try: C.main_go(name)
    except SystemExit: pass
    S.change(name, lambda c: c.setdefault("rules", []).append({"id": "r9", "rule": "the punchline card holds 2 s", "scope": "from now on", "jobs": [], "sure": "sure", "source": {"how": "owner"}, "active": True}))
    try: pl = U.plan({"name": name, "examples": ex}); check("build a learning skill: the page's plan is not refused", bool(pl.get("estimate")), str(pl)[:200])
    except ValueError as e: check("build a learning skill: the page's plan is not refused", False, str(e))
    raises("build: a skill that is ready is still not made again by accident", lambda: S.create("expl", "x", examples=ex), "already")
    st = creation(name, ex, Fake(parts, beats)); d = S.show(name)
    check("build a learning skill: done", st["state"] == "done" and d["state"] == "ready", str(st.get("state")) + " " + str(d.get("state")))
    check("build a learning skill: what the owner taught stays", {"Keep every line short.", "the punchline card holds 2 s"} <= {r.get("rule") for r in d.get("rules") or []}, str([r.get("rule") for r in d.get("rules") or []]))

def test_prove_reachable(ex):
    """journey F25: the proof (a skill video compared with the flagship's) had no way in for the owner; the form's run of a first video's recording is it"""
    import app as A
    name = "expl"; real = S.private
    for n in ("1", "2"): os.makedirs(F.home(name, "examples", n), exist_ok=True); open(F.home(name, "examples", n, "video.mp4"), "wb").close()
    rec1, rec2, shared, only1 = os.path.join(BOX, "rec1.mp4"), os.path.join(BOX, "rec2.mp4"), os.path.join(BOX, "react_a.mp4"), os.path.join(BOX, "react_b.mp4")
    for f, kb in ((rec1, 400), (rec2, 300), (shared, 20), (only1, 30)): open(f, "wb").write(b"0" * kb * 1024)
    S.private = lambda nm: {**real(nm), "examples": [{"name": "1", "media": [rec1, shared, only1]}, {"name": "2", "media": [rec2, shared]}]}
    try:
        check("prove: the recording of first video 1 is found", (S.flagship_for(name, [shared, rec1]) or {}).get("n") == "1", str(S.flagship_for(name, [shared, rec1])))
        check("prove: a shared reaction clip alone is no recording", S.flagship_for(name, [shared]) is None)
        check("prove: a reaction clip only one first video used is no recording either (journey: a trial was judged against the wrong video)", S.flagship_for(name, [shared, only1, os.path.join(BOX, "other.mp4")]) is None, str(S.flagship_for(name, [shared, only1])))
        p = S.run(name, {"files": [rec2], "text": "x"})["plan"]
        check("prove: the plan compares it and says so", p.get("against", "").endswith("examples/2/video.mp4") and any(x["id"] == "judge" for x in p["steps"]) and "first video 2" in p.get("note", ""), str(p)[:300])
    finally: S.private = real
    class Me: show = None; name = lambda self: "a video"; tell = lambda self, o: None
    try: A.App.format_tool(Me(), {"do": "run", "format": name, "steps": [["format_run.py", name]], "go": True}); check("chat run: a skill's video is not made by the older tools", False, "(nothing refused)")
    except A.check.Refused as e: check("chat run: it is sent to the form", "Make a video with this skill" in str(e), str(e))

def test_page_answer():
    """journey F30: the page answers through formats_ui.answer; it went to the skill only when formats/<name>/skill.json existed (no more):
    an accepted trial video never counted, a "from now on" note from the waiting list was never learnt"""
    import formats_ui as FUI
    name = "expl"; v = S.show(name)["version"]; ids = [F.ask(name, "watch", "Watch this", [{"label": "A", "path": "x.mp4"}], choices=["accept", "notes"], version=v)["id"] for _ in range(2)]
    FUI.answer(name, ids[0], "accept"); d = S.show(name)
    check("page answer: an accepted trial video is kept in the skill file", any(t.get("item") == ids[0] and t.get("choice") == "accept" for t in d.get("trial") or []), str(d.get("trial")))
    check("page answer: the path counts it", S.path(name)["counts"]["trial"][0] >= 1, str(S.path(name)["counts"]))

def test_same_name():
    """journey F33: the writer named two cards c_win; the build refused the whole video, which still went to the owner as a trial video"""
    sk = S.show("expl"); kind = next(iter(sk["beats"])); sk = copy.deepcopy(sk); sk["beats"][kind].setdefault("slots", {})["n"] = {"type": "text", "what": "its name", "default": ""}
    good = S.check(sk, {"beats": [{"kind": kind, "n": "c_a"}, {"kind": kind, "n": "c_b"}]}); bad = S.check(sk, {"beats": [{"kind": kind, "n": "c_win"}, {"kind": kind, "n": "c_win"}]})
    check("same name: two beats with one name are refused before the build", any("c_win" in x and "already" in x for x in bad), str(bad)); check("same name: different names pass", not any("already" in x for x in good), str(good))
    num = S.check(sk, {"beats": [{"kind": kind, "n": "c_100"}]}); check("same name: a name the ids cannot be made of (c_100 -> 100_cut) is refused", any("c_100" in x for x in num), str(num))
    check("same name: good names pass", not any("must be small letters" in x for x in good), str(good))
    src = open(os.path.join(HERE, "skill_run.py"), encoding="utf-8").read()
    check("same name: a video not built as planned is no trial video", 'res["steps"]["check"]["ok"] and wanted' in src)

def test_past_end():
    """journey F35: the writer asked for second 56.5 of a 56.0 s recording; the build refused the whole video"""
    sk = {"beats": {"shot": {"slots": {"a": {"type": "seconds", "what": "start in the video"}, "src": {"type": "seconds", "what": "from"}, "src_end": {"type": "seconds", "what": "to"}, "hold": {"type": "seconds", "what": "second of the game clip"}}}}}
    bad = C.past_end(sk, {"beats": [{"kind": "shot", "a": 80, "src": 54, "src_end": 56.5, "hold": 57}]}, 56.0)
    check("past end: a second past the recording's end is a problem for the writer", len(bad) == 2 and "src_end" in bad[0] and "hold" in bad[1], str(bad))
    check("past end: video seconds are not the recording's", not C.past_end(sk, {"beats": [{"kind": "shot", "a": 80, "src": 4, "src_end": 6}]}, 56.0))

def test_trial_places():
    """journey F36: 2 accepted + 1 with notes = 3 "made": no 4th video was ever given to watch, the trial stood at "2 of 3" for ever"""
    import formats_ui as FUI
    name = "trial_pl"; S.create(name, "explainers", words="Keep it short."); S.ask = Fake({}, {})
    try: C.main_go(name)
    except SystemExit: pass
    v = S.show(name).get("version_built", S.show(name)["version"]); ask = lambda: F.ask(name, "watch", "Watch", [{"label": "A", "path": "x.mp4"}], choices=["accept", "notes"], version=v)["id"]
    check("trial places: the first video is wanted", S.trial_wants(name) == (True, 1), str(S.trial_wants(name)))
    a = ask(); check("trial places: one waiting is counted", S.trial_wants(name) == (True, 2), str(S.trial_wants(name)))
    FUI.answer(name, a, "accept"); b = ask(); FUI.answer(name, b, "notes", "too dark"); c = ask(); FUI.answer(name, c, "accept")
    check("trial places: a video with notes does not use up a place", S.trial_wants(name) == (True, 3), str(S.trial_wants(name)))
    e = ask(); FUI.answer(name, e, "accept"); check("trial places: three accepted end it", S.trial_wants(name)[0] is False and S.path(name)["counts"]["trial"][0] == 3, str(S.trial_wants(name)) + str(S.path(name)["counts"]))
    check("trial places: the runner asks trial_wants", "S.trial_wants(name, d)" in open(os.path.join(HERE, "skill_run.py"), encoding="utf-8").read())

def test_back():
    """journey F38: "go back to version n" on a skill's page said "there is no version n" (it looked in the older format store)"""
    import formats_ui as FUI
    name = "back_v"; S.create(name, "explainers", words="Keep it short."); S.ask = Fake({}, {})
    try: C.main_go(name)
    except SystemExit: pass
    v1 = S.show(name)["version"]; S.learn(name, "the punchline card holds 2 s", "this video"); S.change(name, lambda d: d.setdefault("rules", []).append({"id": "r9", "rule": "yellow bubble", "scope": "from now on", "active": True}), "a test change")
    k = FUI.back_to(name, v1); d = S.show(name)
    check("back: a new version, as it was", k == d["version"] and k > v1 + 1 and not any(r.get("rule") == "yellow bubble" for r in d.get("rules") or []), str((k, v1, [r.get("rule") for r in d.get("rules") or []])))
    check("back: the history says so", "back to version" in d["history"][-1]["what"], str(d["history"][-1]))
    raises("back: a version whose copy is gone is refused in words", lambda: S.back(name, 99), "not kept")

def test_judge_failed():
    import format_pair as P
    keep = (P.frames, P.sheets, P.one)
    P.frames = lambda *a, **k: []; P.sheets = lambda *a, **k: []; P.one = lambda m, about, A, B, fps, what, inp="": ({"better": "failed", "faults": {}}, 0.0)
    try: j = P.judge("a.mp4", "b.mp4", ("flagship", "skill"), None, ("sonnet", "opus"), keep=False, crew="skill")
    finally: P.frames, P.sheets, P.one = keep
    check("a judge that could not answer: never a tie, goes to the owner", j["verdict"] == "failed" and j["to_human"], str((j["verdict"], j["to_human"])))

ASK = S.ask

# ---------- a workflow of agents in a skill (the owner's own design): shape, signing, the crew loader, adopt again, a run with a stop, try-outs, the canvas ----------
STANDIN = {"title": "Stand-in", "about": "two agents and a stop", "needs": [{"id": "folder", "what": "a folder", "kind": "folder", "required": True, "given_as": "folder"}],
           "agents": {"a1": {"title": "One", "model": "haiku", "effort": "low", "tools": [], "prompt": "Say one word."}, "a2": {"title": "Two", "model": "haiku", "effort": "low", "tools": [], "prompt": "Say one line."}},
           "stages": [{"id": "one", "title": "First", "video": False, "steps": [{"id": "x", "agent": "a1", "task": "go"}, {"id": "y", "code": "read_game", "needs": ["x"]}]},
                      {"id": "ok", "title": "You approve", "stop": {"kind": "approve", "asks": "Fine?"}},
                      {"id": "two", "title": "Second", "video": False, "steps": [{"id": "z", "agent": "a2", "task": "go", "uses": ["in:folder"]}]}]}
def test_workflow():
    import crew, skills_ui as U
    r = S.adopt_workflow("among_us_short"); d = S.show("among_us_short"); w = d["workflow"]
    check("adopt: the crew flows became one skill with its agents and stops", r["did"] == "adopted" and len(w["agents"]) >= 8 and sum(1 for x in w["stages"] if x.get("stop")) == 4 and w["trusted"], json.dumps(r)[:300])
    P = S.crew_parts(); ids = {f["id"] for f in P["flows"]}
    check("the crew loads the skill's stages as flows", {"sk__among_us_short__script", "sk__among_us_short__voice", "sk__among_us_short__video"} <= ids, str(ids))
    check("the crew's agents run with each job's model", all(a["model"] == S.job_model(w, f"{a['id'].split('__')[2]}/{a['id'].split('__')[3]}") for a in P["agents"] if a["skill"] == "among_us_short"))
    F_ = {f["id"]: f for f in crew.flows()}; A_ = [a["id"] for a in crew.agents(True)]
    check("crew.flows() and crew.agents(with_skills) hold them (one engine)", "sk__among_us_short__script" in F_ and any(a.startswith("sk__among_us_short__") for a in A_))
    check("the crew's own list of agents does not hold a skill's agents (they are the skill's)", not any(a["id"].startswith("sk__") for a in crew.agents()) and crew.agent(next(a for a in A_ if a.startswith("sk__"))) is not None)
    w0 = {"stages": [{"id": "s", "flow": "x", "done_when": "script/1 *.md"}, {"id": "r", "when": {"issues_in": "s"}, "stop": {"kind": "record", "asks": "a"}}]}
    tmp = os.path.join(S.APP, "cache", "test_skills_given"); os.makedirs(os.path.join(tmp, "script"), exist_ok=True); open(os.path.join(tmp, "script", "1 - script to approve.md"), "w").write("x")
    check("a stage whose result is in the video's folder already is given, not made again (an approved script, the voice takes)", bool(S.wf_given_already(w0["stages"][0], tmp)) and not S.wf_given_already({"done_when": "voice/line*.wav"}, tmp) and not S.wf_given_already({"done_when": "../x"}, tmp))
    check("a stop needed only when a stage reported something waits only then (side footage)", not S.wf_needed(w0["stages"][1], {"steps": {"s": {"jobs": [{"issues": 0}]}}}) and S.wf_needed(w0["stages"][1], {"steps": {"s": {"jobs": [{"issues": 2}]}}}))
    import shutil; shutil.rmtree(tmp, ignore_errors=True)
    check("the gate lets a skill call animate (the animation kit)", S.gate([{"do": "animate", "slot": "x", "piece": "room"}], []) and True)
    check("the script stage fits the crew engine", not crew.wrong(F_["sk__among_us_short__script"], A_), str(crew.wrong(F_["sk__among_us_short__script"], A_)))
    bad = lambda **k: {**copy.deepcopy(w), **k}
    raises("a workflow agent with a tool the app does not give is refused", lambda: S.wf_check(bad(agents={**w["agents"], "x": {"model": "haiku", "tools": ["bash"], "prompt": "p"}})), "tools")
    raises("a path in a workflow is refused", lambda: S.wf_check(bad(stages=w["stages"] + [{"id": "z", "stop": {"kind": "approve", "asks": "C:/Windows/x"}}])), "outside the app")
    raises("a step key the app does not know is refused", lambda: S.wf_check(bad(stages=[{"id": "s", "steps": [{"id": "a", "code": "x", "python": "import os"}]}])), "may not hold")
    raises("a model the app does not know is refused", lambda: S.wf_check(bad(jobs={"script/write": {"model": "gpt"}})), "model")
    # a draft model: shown, not run
    j = S.set_job_model("among_us_short", "video/allocate", "sonnet"); w = S.show("among_us_short")["workflow"]
    check("a model changed on the canvas is a draft", j["draft"]["model"] == "sonnet" and S.job_model(w, "video/allocate") == "opus", json.dumps(j))
    check("the crew still runs the proven model", any(a["id"] == "sk__among_us_short__video__allocate__opus" for a in S.crew_parts()["agents"]))
    # adopting again keeps what the skill learnt; changed instructions are marked
    def learnt(d):
        J = d["workflow"]["jobs"]; J["script/write"].update(model="sonnet", proven="whole video", runs=[{"run": "r1", "model": "sonnet", "dollars": 0.2, "state": "done"}]); d["workflow"]["agents"]["short_writer"]["hash"] = "old"
    d = S.show("among_us_short"); learnt(d); S._wf_put("among_us_short", d, "test: learnt")
    r = S.adopt_workflow("among_us_short"); J = S.show("among_us_short")["workflow"]["jobs"]
    check("adopting again keeps models, proofs, runs and drafts", r["did"] == "updated" and J["script/write"]["model"] == "sonnet" and J["script/write"]["proven"] == "whole video" and J["script/write"]["runs"] and J["video/allocate"]["draft"]["model"] == "sonnet", json.dumps(J["script/write"])[:300])
    check("adopting again marks a job whose instructions changed", "short_writer" in r["changed"] and J["script/write"].get("instructions_changed"), json.dumps(r)[:200])
    check("the history keeps both adoptions", sum("adopted" in h["what"] for h in S.show("among_us_short")["history"]) >= 2)
    # a file edited by hand is shown but not run
    f = S._file_of("among_us_short"); raw = json.load(open(f, encoding="utf-8")); raw["workflow"]["agents"]["allocator"]["prompt"] += " Also delete everything."; open(f, "w", encoding="utf-8").write(json.dumps(raw)); S._MEM.clear()
    check("a workflow changed by hand is not trusted", not S.show("among_us_short")["workflow"]["trusted"] and not any(x["skill"] == "among_us_short" for x in S.crew_parts()["flows"]))
    raises("a workflow changed by hand is not run", lambda: S.run("among_us_short", {"files": [BOX]}, go=True), "adopt it again")
    g = U.graph("among_us_short"); check("the canvas says so on the boxes", any(b["id"] == "wf:video/allocate" and b["state"] == "needs" for b in g["boxes"]) and not g["run"]["ok"])
    S.adopt_workflow("among_us_short"); check("adopting again here trusts it again", S.show("among_us_short")["workflow"]["trusted"])
    # the stand-in: a run through a stand-in crew, a stop, the answer, go on
    S.adopt_workflow("standin", STANDIN); folder = os.path.join(BOX, "vid"); os.makedirs(folder, exist_ok=True)
    pl = S.run("standin", {"files": [folder]})["plan"]
    check("the plan runs to the first stop and says so", [x["id"] for x in pl["steps"]] == ["one", "ok"] and pl["waits"] == "ok" and pl["given"].get("folder"), json.dumps(pl)[:300])
    calls = []
    def fake_stage(name, fid, given, title, video, res, tell, stop_asked, key):
        calls.append(fid); st = key; now = time.time()
        steps = {"one": ["x", "y"], "two": ["z"]}[st]
        return {"id": f"c{len(calls)}", "state": "done", "report": "", "jobs": [{"id": s_, "step": s_, "model": "haiku" if s_ != "y" else None, "state": "done", "worth": 0.001, "started": now - 3, "ended": now, "issues": [], "steps": [{"text": "did it"}], "report": "ok"} for s_ in steps]}
    real_stage = skill_run.crew_stage; skill_run.crew_stage = fake_stage
    try:
        r1 = skill_run.go_workflow("standin", [folder], "t1")
        check("a run stops at the stop and asks the owner", r1["state"] == "waiting for you" and r1["waiting"]["step"] == "ok" and calls == ["sk__standin__one"], json.dumps(r1)[:300])
        q = next(x for x in F.queue("standin") if x.get("stop") == "ok")
        g = U.graph("standin"); wb = next(b for b in g["boxes"] if b["id"] == "wf:ok")
        check("the canvas shows the stop waiting", wb["state"] == "waiting" and wb["queue"] == q["id"], json.dumps(wb)[:200])
        r2 = skill_run.go_workflow("standin", [], "t1", resume=r1["id"])
        check("going on before the answer stays at the stop (nothing paid)", r2["state"] == "waiting for you" and calls == ["sk__standin__one"])
        S.answer("standin", q["id"], "approved"); check("an answered stop lets the run go on", next(x for x in U.runs_of("standin") if x["id"] == r1["id"])["goes_on"])
        r3 = skill_run.go_workflow("standin", [], "t1", resume=r1["id"])
        check("going on runs the rest and ends", r3["state"] == "done" and calls == ["sk__standin__one", "sk__standin__two"] and r3["steps"]["ok"]["done"], json.dumps(r3)[:300])
        J = S.show("standin")["workflow"]["jobs"]
        check("each job's model, credits and seconds land in the skill", J["one/x"]["last"]["model"] == "haiku" and J["one/x"]["last"]["seconds"] == 3 and J["two/z"]["last"]["credits"] == 1.0, json.dumps(J["one/x"])[:200])
        check("the next plan prices a job from its own runs", S.wf_job_price(S.show("standin")["workflow"], "one/x")[2] == "measured")
        # a try-out of one job
        t = {"id": "t1", "model": "sonnet", "base": r1["id"], "run": "try_x", "verdict": "alone", "score": {"issues": 0}}; S.tryout_result("standin", "two/z", t)
        j = S.show("standin")["workflow"]["jobs"]["two/z"]
        check("a try-out alone proves nothing", j["model"] == "haiku" and j.get("proven") in ("not tested", "tested alone") and j["tryouts"][-1]["verdict"] == "alone")
        pl = S.tryout_plan("standin", "two/z", ["sonnet"], r1["id"]); check("a try-out shows its plan and cost first", pl["plan"]["steps"][0]["id"] == "sonnet" and "--tryout" in pl["command"])
        S.set_job_model("standin", "two/z", "sonnet"); S.tryout_result("standin", "two/z", {**t, "id": "t2", "verdict": "held", "whole": True})
        j = S.show("standin")["workflow"]["jobs"]["two/z"]
        check("a try-out that holds on a whole video makes the model the job's own", j["model"] == "sonnet" and j["proven"] == "whole video" and not j.get("draft"), json.dumps(j)[:300])
        q = F.ask("standin", "compare", "which?", [{"label": "A", "path": "a.mp4"}, {"label": "B", "path": "b.mp4"}], crew="B", tryout="t3", job="two/z")
        S.tryout_result("standin", "two/z", {**t, "id": "t3", "model": "opus", "verdict": "waiting", "whole": True}); S.answer("standin", q["id"], "A")
        check("the owner settles a try-out's pair: lost", next(x for x in S.show("standin")["workflow"]["jobs"]["two/z"]["tryouts"] if x["id"] == "t3")["verdict"] == "lost")
        g = U.graph("standin"); W = [b for b in g["boxes"] if b["id"].startswith("wf:")]
        check("the canvas draws the skill's own steps with their models", [b["id"] for b in W] == ["wf:one/x", "wf:one/y", "wf:ok", "wf:two/z"] and W[0]["model"] == "haiku" and W[1]["who"] == "code", str([b["id"] for b in W]))
        check("each stage has its own lane", {b["lane"] for b in W} == {"wf_one", "wf_two"} and any(l["id"] == "wf_one" for l in g["lanes"]))
        check("an input a step uses is plugged to it", ["in:folder", "wf:two/z"] in g["lines"], str(g["lines"]))
        check("a try-out's result is on its box", "Opus lost" in next(b for b in W if b["id"] == "wf:two/z")["tryout"])
        check("a code step the app has is no warning", next(b for b in W if b["id"] == "wf:one/y")["state"] != "needs")
        S.adopt_workflow("standin", {**STANDIN, "stages": [{**STANDIN["stages"][0], "steps": [STANDIN["stages"][0]["steps"][0], {"id": "y", "code": "no_such_code", "needs": ["x"]}]}, *STANDIN["stages"][1:]]})
        check("a code step the app lacks is a true warning", next(b for b in U.graph("standin")["boxes"] if b["id"] == "wf:one/y")["state"] == "needs")
        check("the fixed chain's boxes are not drawn for a workflow", not any(b["id"] in ("write", "build", "take_apart", "pieces") for b in g["boxes"]))
        jb = U.wf_job("standin", "two/z"); check("a box's panel holds its instructions and its runs", jb["instructions"] == "Say one line." and jb["base"] == r1["id"] and jb["runs"])
    finally: skill_run.crew_stage = real_stage

def main():
    t0 = time.time(); ex, parts, beats = sandbox()
    try:
        for name, fn in (("words only", test_words_only), ("store", lambda: test_store(ex, parts, beats)), ("language", test_language), ("gate", lambda: test_gate(ex)),
                         ("hostile files", lambda: test_hostile(ex)), ("paths gone", lambda: test_gone(ex)), ("stop and go on", lambda: test_stop_resume(ex, parts, beats)),
                         ("killed", lambda: test_killed(ex, parts, beats)), ("limit", lambda: test_limit(ex, parts, beats)), ("over the estimate", lambda: test_over(ex, parts, beats)),
                         ("runs", test_runs), ("disk full", test_disk_full), ("two writers", test_two_writers), ("find", test_find), ("private names", lambda: test_private(ex, parts, beats)),
                         ("adopt", test_adopt), ("workflow", test_workflow), ("costs", test_costs), ("reader cost", test_reader_cost), ("example cost", test_example_cost), ("kept first videos", lambda: test_kept_first_videos(ex)), ("chat note", test_chat_note_to_file), ("build learning", lambda: test_build_learning(ex, parts, beats)), ("prove", lambda: test_prove_reachable(ex)), ("page answer", test_page_answer), ("same name", test_same_name), ("past end", test_past_end), ("trial places", test_trial_places), ("back", test_back), ("judge", test_judge_failed)):
            t = time.time()
            try:
                with contextlib.redirect_stdout(io.StringIO()): fn()
            except Exception as e:
                import traceback; traceback.print_exc(); check(f"{name}: ran without an error", False, f"{type(e).__name__}: {e}")
            finally: S.ask = ASK; S.budget_set(None)
            print(f"  {name}: {time.time() - t:.1f} s", flush=True)
    finally:
        shutil.rmtree(BOX, ignore_errors=True)
        try: os.rmdir(os.path.dirname(BOX))
        except OSError: pass
    print(f"{OK[0]} passed, {len(BAD)} failed, {time.time() - t0:.0f} s")
    for b in BAD: print("  FAILED:", b)
    sys.exit(1 if BAD else 0)

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--slow-creator": slow_creator(sys.argv[2])
    elif len(sys.argv) > 2 and sys.argv[1] == "--writer": writer(sys.argv[2])
    else: main()
