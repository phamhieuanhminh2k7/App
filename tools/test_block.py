# Free checks of a subagent workflow inside one agent's block (engine/flow_block.py): who is called when, what is checked, mended, kept, paid and told. No model, nothing paid, no sound:
# the workers are played here. Everything lies in a folder of its own.      python tools/test_block.py [make | ladder | note | broken | skill ...]
import os, re, sys, json, time, types, shutil, tempfile, threading
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); T = tempfile.mkdtemp(prefix="test_block_"); ENG = os.path.join(APP, "engine")
os.environ.update(SKILLS_HOME=os.path.join(T, "skills"), FLOW_STAND_IN=os.path.join(T, "answers.json"), APP_NOTE=os.path.join(T, "state", "app.json"), HEAVY_LOCK=os.path.join(T, "heavy.lock"), PYTHONIOENCODING="utf-8", CLAUDE_CODE_DISABLE_AUTO_MEMORY="1"); os.environ.pop("FLOW_STAND_IN_WAIT", None)
open(os.environ["FLOW_STAND_IN"], "w").write("{}"); sys.path[:0] = [ENG, HERE]
import safe, flow_skill as FS, flow, flow_work, flow_app, flow_block as B, crew
ok = bad = 0; n_ = [0]; J = lambda **k: json.dumps(k)
def t(name, cond, more=""):
    global ok, bad
    if cond: ok += 1; print("ok  ", name, flush=True)
    else: bad += 1; print("FAIL", name, ascii(more)[:1100], flush=True)
def wait(cond, s=10):
    t0 = time.time()
    while not cond() and time.time() - t0 < s: time.sleep(0.02)
    return bool(cond())
app_ = types.SimpleNamespace(show=None, change=threading.RLock(), address="", key="", tell=lambda o: None, settings=None)
class Worker:
    """a small worker, played: play(call) -> its answer. One answer costs 1 credit on Haiku and 20 on a stronger model"""
    def __init__(self, x, play): self.x, self.play, self.worth, self.use, self.shut = x, play, 0.0, {"new": 100, "read": 0, "out": 10}, threading.Event()
    def ask(self, text, pics=()):
        self.x.text = text; a = self.play(self.x); self.worth = 0.001 if self.x.model == "haiku" else 0.02
        if a is None: self.shut.wait(20); raise RuntimeError("it stopped")
        return a
    def close(self): self.shut.set()
IDEA = {"id": "idea", "name": "Idea", "type": "variable", "kind": "text"}; Q_ = lambda i, kind="text", **k: {"id": i, "name": i.capitalize(), "kind": kind, **k}
def opened(d, play, calls, more=None):
    m = flow_work.Maker(flow_app.Flows(app_))
    def plain(job, model, prompt, who, why, effort=None): job.check(); x = types.SimpleNamespace(who=who, why=why, model=model, system=prompt, text=""); calls.append(x); w = Worker(x, play); w.by = model; return w
    m.plain = plain
    if more: more(m)
    return flow.FlowRun(d, m)
def video(block, play, more=(), res=(), out=("plan",), go=True, gate=False, change=None):
    """a video whose one agent holds this block"""
    n_[0] += 1; calls = []; s = FS.new(f"Block {n_[0]}", {"resources": [IDEA, *[Q_(o, gate=gate) for o in out], *res], "agents": [{"id": "maker", "name": "Maker", "model": "sonnet", "breaks": "stop", "reads": ["idea", *[r["id"] for r in res if r.get("type") == "variable"]], "steps": [{"works": ["make it"], "gives": list(out), "block": block}]}, *more]})
    d = os.path.join(T, "state", "projects", f"v{n_[0]}"); os.makedirs(d); json.dump({"title": f"v{n_[0]}"}, open(os.path.join(d, "project.json"), "w")); json.dump({"skill": s, "branch": "main", "materials": []}, open(os.path.join(d, "flow.json"), "w")); r = opened(d, play, calls, change); r.give("idea", {"text": "cats"})
    [r.give(x["id"], {"text": "one"}) for x in res if x.get("type") == "variable"]
    if go: r.start()
    return r, calls
end = lambda r, s=10: wait(lambda: r.r["state"] in ("finished",) or any(x["state"] == "failed" for x in r.S.values()) or any(x["state"] == "approval" for x in r.R.values()), s)
said = lambda r: " / ".join(x["text"] for x in r.r["says"]); who = lambda C, a=0: [f"{x.who}:{x.why}" + ("" if x.model == "haiku" else f"@{x.model}") for x in C[a:]]; made = lambda r, g="plan": json.loads(r.load_content(g, r.R[g]["v"])["text"]); ledger = lambda r: [json.loads(l) for l in open(os.path.join(r.folder, "flow", "ledger.jsonl"), encoding="utf-8")]; cr = lambda r: r.S["maker.0"]["credits"]
# two steps: when each word shows, and where; the second is cut row by row
WHEN = {"id": "when", "works": "Decide when each word shows.", "form": "{\"times\": [{\"id\", \"from\", \"to\"}]}", "rules": ["no two at once"], "checks": [{"check": "table", "table": "times", "min": 3, "need": ["from", "to"]}, {"check": "times", "table": "times", "apart": True, "end": 9}]}
WHERE = {"id": "where", "works": "Place the word.", "reads": ["when"], "form": "{\"places\": [{\"id\", \"x\", \"y\", \"w\", \"h\"}]}", "each": {"of": "when", "table": "times"}, "checks": [{"check": "numbers", "table": "places", "column": "x", "min": 0, "max": 540}]}
END = [{"check": "covers", "table": "places", "column": "id", "of": "when", "their": "times"}, {"check": "apart", "table": "places", "width": 540, "height": 960}]
TIMES = J(times=[{"id": "a", "from": 0, "to": 2}, {"id": "b", "from": 2, "to": 4}, {"id": "c", "from": 4, "to": 6}]); PLACE = lambda i, x=None, y=None: J(places=[{"id": i, "x": x if x is not None else 270, "y": y if y is not None else 200 + 200 * "abc".index(i), "w": 100, "h": 50}])
TWO = lambda **k: {"steps": [json.loads(json.dumps(WHEN)), json.loads(json.dumps(WHERE))], "checks": list(END), **k}
def right(x): return TIMES if x.who == "when" else PLACE(x.who.split("/")[1]) if "/" in x.who else TIMES

def make():
    r, C = video(TWO(), right); end(r); t("two steps, the second one worker for each row: four small calls, one thing given", r.r["state"] == "finished" and sorted(who(C)) == ["when:first", "where/a:first", "where/b:first", "where/c:first"] and [p["id"] for p in made(r)["places"]] == ["a", "b", "c"] and len(made(r)["times"]) == 3, (who(C), said(r)))
    L = ledger(r); t("every call is a line of the ledger, in credits, and the step's credits are their sum", len(L) == 4 and abs(sum(x["credits"] for x in L) - cr(r)) < 0.01 and cr(r) == 4 and {"worker", "model", "why", "seconds", "in", "out"} <= set(L[0]), (L, cr(r)))
    a = next(x for x in C if x.who == "where/b"); t("a worker is told its order, rules, form, only what it reads, and only its own row", "Place the word." in a.system and "THE FORM" in a.system and "cats" not in a.text and '"b"' in a.text and '"a"' not in a.text and "no two at once" in C[0].system, a.text)
    r, C = video({"steps": [{**WHEN, "tries": 3}]}, lambda x, k=[0]: (k.__setitem__(0, k[0] + 1), J(times=[{"id": "a"}]) if k[0] != 2 else TIMES)[1]); end(r); t("three tries side by side: the one without faults goes on, no repair", who(C) == ["when:first"] * 3 and len(made(r)["times"]) == 3, who(C))
    B.code("t_double")(lambda ctx: {"double": [{"id": x["id"], "at": x["from"] * 2} for x in ctx["when"]["times"]]}); r, C = video({"steps": [WHEN, {"id": "twice", "code": "t_double"}]}, right); end(r); t("a step made by code: no call, its numbers are in the result", len(C) == 1 and made(r)["double"][2]["at"] == 8, said(r))
    r, C = video({"steps": [{"id": "words", "works": "Write.", "answers": "text", "checks": [{"check": "letters", "max": 20}]}, WHEN], "gives": {"plan": "words", "times": "when"}}, lambda x: "short words" if x.who == "words" else TIMES, out=("plan", "times")); end(r); t("one step's text and another's table are two things of the video", r.load_content("plan", 1)["text"] == "short words" and len(made(r, "times")["times"]) == 3, said(r))

def ladder():
    BAD = J(times=[{"id": "a", "from": 0, "to": 3}, {"id": "b", "from": 2, "to": 4}, {"id": "c", "from": 4, "to": 6}])
    r, C = video({"steps": [WHEN]}, lambda x: BAD if x.why == "first" else TIMES); end(r); t("a fault: named to the same worker once, with its old answer", who(C) == ["when:first", "when:retry"] and "it begins at 2, while a stands until 3" in C[1].text and "YOUR EARLIER WORK" in C[1].text and made(r)["times"][0]["to"] == 2, (who(C), C[-1].text))
    r, C = video(TWO(), lambda x: PLACE("b", 900) if x.who == "where/b" and x.model == "haiku" else right(x)); end(r); t("still wrong: the stronger model, for that piece alone", sorted(who(C)) == sorted(["when:first", "where/a:first", "where/b:first", "where/c:first", "where/b:retry", "where/b:rescue@sonnet"]) and cr(r) == 5 + 20 and made(r)["places"][1]["x"] == 270, (who(C), cr(r)))
    WHOLE = f"=== when ===\n{TIMES}\n=== where ===\n" + J(places=[json.loads(PLACE(i))["places"][0] for i in "abc"])
    r, C = video(TWO(), lambda x: WHOLE if x.who == "whole" else PLACE("b", 900) if x.who == "where/b" else right(x)); end(r); t("still wrong after that: the whole job once on the stronger model", who(C)[-1] == "whole:whole@sonnet" and "x is 900; allowed is 0 to 540" in C[-1].text and [p["x"] for p in made(r)["places"]] == [270] * 3 and "still in it" not in said(r), (who(C), said(r)))
    r, C = video(TWO(), lambda x: "=== when ===\n{}\n=== where ===\n{}" if x.who == "whole" else PLACE("b", 900) if x.who == "where/b" else right(x)); end(r); t("  ... and when that is worse, the better one stays, he is told what is left, and the video goes on", r.r["state"] == "finished" and who(C)[-2:] == ["whole:whole@sonnet", "whole:whole, corrected@sonnet"] and len(made(r)["places"]) == 3 and "still in it after every repair" in said(r) and "x is 900" in said(r), (who(C), said(r)))
    n = len(C); r.note("plan", "nicer"); end(r); t("  ... what nothing could repair is not paid for again at his next note", not [x for x in C[n:] if x.who == "whole"], who(C, n))
    WORSE = J(times=[{"id": "a", "from": 5, "to": 1}, {"id": "b"}]); r, C = video({"steps": [WHEN], "whole": None}, lambda x: BAD if x.why == "first" else WORSE); end(r); t("a repair that makes more faults is thrown away", who(C) == ["when:first", "when:retry", "when:rescue@sonnet"] and len(made(r)["times"]) == 3, (who(C), made(r)))
    r, C = video({"steps": [WHEN]}, lambda x: "Sure! Here it is" if x.why == "first" else "```json\n" + TIMES + "\n```"); end(r); t("an answer that is no JSON is a fault like any other; a fence around it is none", who(C) == ["when:first", "when:retry"] and "not one JSON object" in C[1].text, who(C))
    S = TWO(); S["checks"][1] = {**END[1], "of": "when", "their": "times"}; r, C = video(S, lambda x: PLACE("b", y=200) if x.who == "where/b" and x.why == "first" else right(x), change=None); end(r); t("two things share a place but not a time (the times stand in another step): no fault", len(C) == 4, who(C))
    S = TWO(); S["steps"][1]["each"] = [{"name": "left", "order": "place a and b"}, {"name": "right", "order": "place c"}]; both = lambda y: J(places=[json.loads(PLACE("a"))["places"][0], json.loads(PLACE("b", y=y))["places"][0]]); r, C = video(S, lambda x: both(600) if x.who == "where/left" else TIMES if x.who == "when" else PLACE("c") if x.why == "first" else PLACE("c", y=800)); end(r)
    t("a fault that shows only when all is together goes to who made that row, and to nobody else", who(C)[-1] == "where/right:retry" and "row c: it covers b" in C[-1].text and len(C) == 4 and made(r)["places"][2]["y"] == 800, (who(C), C[-1].text[-700:], said(r)))
    @B.check("t_broken")
    def broken_(v, ctx, c): return 1 / 0
    r, C = video({"steps": [{**WHEN, "checks": ["t_broken"]}]}, right); end(r); t("a check that breaks stops nothing, and he is told", r.r["state"] == "finished" and 'The check "t_broken" itself broke' in said(r), said(r))

def note():
    seat = lambda **k: json.dumps({"to": [k]}); play = lambda x: seat(who="where/b", wish="move b lower") if x.who == "seat" else PLACE("b", y=700) if x.why == "note" and x.who == "where/b" else right(x)
    r, C = video(TWO(), play); end(r); was, n = made(r), len(C); r.note("plan", "the second word sits too high"); wait(lambda: r.R["plan"]["state"] == "approval"); now = made(r)
    t("his note: one cheap call finds whose it is, that piece alone works again", who(C, n) == ["seat:seat", "where/b:note"] and "too high" in C[n].text and "move b lower" in C[n + 1].text and '"y": 400' in C[n + 1].text, who(C, n)); t("  ... only its row is different, and it waits for his yes", now["places"][1]["y"] == 700 and now["times"] == was["times"] and [now["places"][k] == was["places"][k] for k in (0, 2)] == [True, True] and r.R["plan"]["state"] == "approval", now); t("  ... he reads where it went", "The note went to: where/b" in said(r) or "The note went to: where/b" in (r.S["maker.0"].get("said") or ""), said(r))
    LATE = TIMES.replace('"to": 6', '"to": 7'); r, C = video(TWO(), lambda x: seat(who="when", wish="c stays longer") if x.who == "seat" else LATE if x.why == "note" else right(x)); end(r); n = len(C); r.note("plan", "the last word longer"); wait(lambda: r.R["plan"]["state"] == "approval"); t("a note on the first step: what reads it still fits, so nobody else is called", who(C, n) == ["seat:seat", "when:note"] and made(r)["times"][2]["to"] == 7, who(C, n))
    r.approve("plan"); end(r); n = len(C); r.R["idea"]["state"] = "ready"; FOUR = J(times=json.loads(TIMES)["times"] + [{"id": "d", "from": 6, "to": 8}]); r, C = video(TWO(), lambda x: seat(who="when", wish="one word more") if x.who == "seat" else FOUR if x.why == "note" else J(places=[{"id": "d", "x": 270, "y": 800, "w": 100, "h": 50}]) if x.who == "where/d" else right(x)); end(r); n = len(C); r.note("plan", "add a word"); wait(lambda: r.R["plan"]["state"] == "approval"); t("  ... a new row there: one new worker for it, the others stand", who(C, n) == ["seat:seat", "when:note", "where/d:first"] and len(made(r)["places"]) == 4, (who(C, n), said(r)))
    r, C = video(TWO(), lambda x: "somebody" if x.who == "seat" else right(x)); end(r); n = len(C); r.note("plan", "hm"); wait(lambda: r.R["plan"]["state"] == "approval"); t("the seat cannot say whose it is, twice: everybody hears the note, nobody is passed over", who(C, n)[:2] == ["seat:seat", "seat:seat again"] and len(C) == n + 6, who(C, n))
    r, C = video({"steps": [WHEN]}, right); end(r); n = len(C); r.note("plan", "faster"); wait(lambda: r.R["plan"]["state"] == "approval"); t("a block of one worker needs no seat", who(C, n) == ["when:note"], who(C, n))
    X = {**IDEA, "id": "extra", "name": "Extra"}; S = TWO(); S["steps"][0]["reads"] = ["idea"]; S["steps"].append({"id": "mood", "works": "Name the mood.", "reads": ["extra"], "answers": "json"}); r, C = video(S, lambda x: J(mood="calm") if x.who == "mood" else right(x), res=[X]); end(r); n = len(C); r.give("extra", {"text": "another one"}); wait(lambda: r.r["state"] == "finished" and len(C) > n); t("a changed resource calls only the step that reads it", who(C, n) == ["mood:again"], who(C, n))
    J2 = {"id": "judge", "name": "Judge", "reads": ["plan"], "finds": "send_back", "back": ["maker"], "steps": [{"works": ["look"], "gives": ["review"]}], "model": "sonnet"}; k = [0]
    class Judge:
        worth, use = 0.0, {}
        def ask(self, *a): k[0] += 1; return json.dumps({"issues": [{"agent": "maker", "problem": "b is too high", "fix": "lower"}] if k[0] == 1 else [], "feedback": "x"})
        def close(self): pass
    r, C = video(TWO(), play, more=[J2], res=[Q_("review", "list")], change=lambda m: setattr(m, "worker", lambda *a, **q: Judge())); wait(lambda: r.r["state"] == "finished"); t("a reviewer's fault takes the same way, and nobody waits for a yes", who(C, 4) == ["seat:seat", "where/b:note"] and k[0] == 2 and made(r)["places"][1]["y"] == 700, (who(C, 4), k, said(r)))

def broken():
    hang = [True]; play = lambda x: None if x.who == "where/b" and hang[0] else right(x); r, C = video(TWO(), play); wait(lambda: len(C) == 4 and len([k for k in r.d["blocks"]["maker.0"] if k.startswith("where")]) == 2); t0 = time.time(); r.stop(); t("Stop in the middle ends the call that is at work", wait(lambda: not r.ending, 3) and time.time() - t0 < 3 and r.S["maker.0"]["state"] == "todo" and r.status() == "stopped", r.S["maker.0"])
    hang[0] = False; r.start(); end(r); t("  ... Run again: only the piece that was not done is paid", who(C, 4) == ["where/b:first"] and r.r["state"] == "finished", who(C, 4))
    hang[0] = True; r, C = video(TWO(), play); wait(lambda: len(C) == 4 and len([k for k in r.d["blocks"]["maker.0"] if k.startswith("where")]) == 2); r.save(); shutil.copytree(r.folder, r.folder + " after"); r.stop(); hang[0] = False; C2 = []; r2 = opened(r.folder + " after", play, C2); r2.start(); end(r2); t("  ... the app died: the same", who(C2) == ["where/b:first"] and r2.r["state"] == "finished", who(C2))
    def dies(x):
        if x.who == "where/b": raise RuntimeError("no answer")
        return right(x)
    r, C = video(TWO(), dies); end(r); t("a worker that breaks: the step stops with the reason, what is done is kept", r.S["maker.0"]["state"] == "failed" and "no answer" in r.S["maker.0"]["error"] and "when" in r.d["blocks"]["maker.0"], r.S["maker.0"])
    # the ceiling: 12 rows, one worker each; it may take 4 credits
    MANY = J(times=[{"id": f"r{k}", "from": k, "to": k + 1} for k in range(24)]); S = {"steps": [{**WHEN, "checks": []}, {**WHERE, "checks": []}]}; r, C = video(S, lambda x: (time.sleep(0.05), MANY if x.who == "when" else J(places=[{"id": x.who.split("/")[1]}]))[1], go=False); r.usual = {"maker.0": {"credits": 1, "seconds": 1}}, {"credits": 1, "seconds": 1, "unknown": 0}; r.start(); wait(lambda: r.S["maker.0"]["state"] == "waits"); n = len(C)
    t("the ceiling stops between two workers", r.r["hold"] and 5 <= n < 25, (n, r.r["hold"])); g = 0
    while r.r["state"] != "finished" and g < 12: g += 1; r.r["hold"] and r.go_on(); wait(lambda: r.r["state"] == "finished" or r.S["maker.0"]["state"] == "waits", 5)
    t("  ... Go on: to the end, and no worker is paid twice", r.r["state"] == "finished" and len(C) == 25 == len(set(who(C))) and len(made(r)["places"]) == 24, (len(C), g, said(r)[-300:]))

def skill():
    W = lambda b, **k: "; ".join(B.wrong(b, **k)); t("a design is refused in plain words", "at least one step" in W({}) and "no order" in W({"steps": [{"id": "a"}]}) and "there twice" in W({"steps": [WHEN, WHEN]}) and "not there before it" in W({"steps": [{**WHEN, "reads": ["later"]}]}, reads=["idea"]) and "has no 'python'" in W({"steps": [{**WHEN, "python": "x"}]}) and "must say which" in W({"steps": [WHEN]}, gives=["a", "b"]) and not W(TWO()), W({"steps": [{"id": "a"}]}))
    try: FS.new("Broken design", {"resources": [IDEA, Q_("plan")], "agents": [{"id": "m", "name": "M", "reads": ["idea"], "steps": [{"works": ["x"], "gives": ["plan"], "block": {"steps": [{"id": "a"}]}}]}]}); no = ""
    except FS.SkillError as e: no = str(e)
    t("  ... already when it is put into a skill", "the design inside a step" in no, no)
    r, C = video({"steps": [{**WHEN, "checks": ["no_such_check"]}]}, right); end(r); t("a check this app has not got: it says so before anything is paid", not C and "has not got the check 'no_such_check'" in r.S["maker.0"]["error"], r.S["maker.0"]["error"])
    r, C = video(TWO(), right, go=False); s = r.d["skill"]; a = next(a for a in FS.view(s)["agents"] if a["id"] == "maker"); FS.apply(s, None, [{"op": "agent.set", "id": "maker", "set": {"name": "Placer", "steps": a["steps"]}}], "x"); d = FS.on(FS.read(s), None); t("the builder's pages, which know nothing of it, do not lose it", d["agents"][0]["steps"][0].get("block") == TWO() and d["agents"][0]["name"] == "Placer", d["agents"][0]["steps"])
    f = os.path.join(T, "answers.json"); json.dump({"maker.0/when": [J(times=[]), TIMES], **{f"maker.0/where/{i}": PLACE(i) for i in "abc"}}, open(f, "w")); r, C = video(TWO(), right, change=lambda m: (setattr(m, "plain", types.MethodType(flow_work.Maker.plain, m)), setattr(m, "spec", flow_work.stand_in()))); end(r); t("the free stand-in answers for each worker by its name", r.r["state"] == "finished" and [x["why"] for x in ledger(r)][:2] == ["first", "retry"] and len(made(r)["places"]) == 3, (r.S["maker.0"], ledger(r))); open(f, "w").write("{}")
    got = {}; real = crew.subprocess.Popen; crew.subprocess.Popen = lambda cmd, **k: (got.update(cmd=cmd, env=k["env"]), (_ for _ in ()).throw(OSError("caught")))[1]
    def start(**a):
        try: crew.Worker("x", {"id": "a", "title": "A", "model": "haiku", "effort": "low", "tools": [], "prompt": "P", **a}, ("", ""), "claude", lambda o: None)
        except OSError: pass
        return got["cmd"], got["env"]
    try: c1, e1 = start(lean=True, turns=1); c2, e2 = start(); c3, _ = start(lean=True, prompt="long " * 6000)
    finally: crew.subprocess.Popen = real
    after = lambda c, k: c[c.index(k) + 1]; t("the stripped call: its own words only, no thinking, nothing kept; any other call is as it was", after(c1, "--system-prompt") == "P" and e1["MAX_THINKING_TOKENS"] == "0" and e1["DISABLE_PROMPT_CACHING"] == "1" and after(c1, "--max-turns") == "1" and "You work alone" in after(c2, "--system-prompt") and "DISABLE_PROMPT_CACHING" not in e2, (c1, c2)); t("  ... long words go by a file", open(after(c3, "--system-prompt-file"), encoding="utf-8").read().startswith("long long"))

ALL = {"make": make, "ladder": ladder, "note": note, "broken": broken, "skill": skill}
try:
    for k, f in ALL.items():
        if len(sys.argv) < 2 or k in sys.argv[1:]:
            try: f()
            except Exception: import traceback; t(f"{k}: the check itself went through", False, traceback.format_exc()[-1100:])
finally: time.sleep(0.3); shutil.rmtree(T, ignore_errors=True)
print(f"{ok} passed, {bad} failed"); sys.exit(1 if bad else 0)
