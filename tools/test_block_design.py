"""Free check of engine/block_design.py: no model, stand-in answers.   python tools/test_block_design.py"""
import os, sys, json, tempfile
os.environ.setdefault("APP_NOTE", os.path.join(tempfile.mkdtemp(prefix="test-designs-"), "app.json"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "engine")); sys.stdout.reconfigure(encoding="utf-8")
import block_design as B
good = bad = 0
def ok(what, true):
    global good, bad
    if true: good += 1
    else: bad += 1; print("  FAILED", what)
RIGHT = {"things": [{"id": "jar", "size": 100}, {"id": "bee", "size": 60}], "times": [{"id": "jar", "at": 1.0}, {"id": "bee", "at": 2.0}]}
WRONG = {"things": [{"id": "jar", "size": 100}, {"id": "bee", "size": 6}], "times": RIGHT["times"]}
def check(r):
    out = []
    for t in ("things", "times"):
        if not isinstance(r.get(t), list) or len(r[t]) < 2: out.append(dict(key=t, text=f"{t} needs two rows"))
    for x in r.get("things") or []:
        if x["size"] < 20: out.append(dict(key="things", text=f"{x['id']} is {x['size']} wide, at least 20"))
    return out
def build(c):
    if "big" not in c: raise ValueError("the form lacks 'big'")
    if c["big"] not in ("jar", "bee"): raise ValueError(f"no thing is called {c['big']}")
    return {"things": [{"id": n, "size": 100 if n == c["big"] else 60} for n in ("jar", "bee")], "times": RIGHT["times"]}
JOB = dict(PROPERTIES=dict(new="chosen", shared=True, check="all", reading="short"), INPUT="a jar, a bee", GOAL="show both", RULES=["size at least 20"], FORM="things, times", EXAMPLE="{}",
    LAYERS=[dict(name="placing", keys=["things"], order="the sizes"), dict(name="timing", keys=["times"], order="the seconds")], STRONG="placing",
    PIECES=[dict(name="jar", order="only jar"), dict(name="bee", order="only bee")], join=lambda p: {k: [r for n in p for r in p[n][k]] for k in ("things", "times")},
    CHOICE_FORM="big: jar or bee", CHOICE_EXAMPLE="{}", build=build, check=check)
def one(d, i): return {k: [d[k][i]] for k in d}
def stand(answers):
    """answers: {role: [text or dict, ...]}, the last one repeats; keeps what was asked"""
    seen = []
    def call(role, model, prompt):
        n = sum(r == role for r, _, _ in seen); seen.append((role, model, prompt)); a = answers.get(role, answers.get("*")); a = a[min(n, len(a) - 1)]
        return dict(ok=True, text=a if isinstance(a, str) else json.dumps(a), dollars=.02 if model == "strong" else .001, seconds=10 if model == "strong" else 2)
    call.seen = seen; return call
# 1. every design, right at once
layer = {"placing": [{"things": RIGHT["things"]}], "timing": [{"times": RIGHT["times"]}]}; piece = {"jar": [one(RIGHT, 0)], "bee": [one(RIGHT, 1)]}
for d, a, calls in (("one", {"*": [RIGHT]}, 1), ("selfcheck", {"*": ["the bee is 60, fine {not this}\nANSWER:\n```json\n" + json.dumps(RIGHT) + "\n```"]}, 1), ("steps", {"thinker": ["plan"], "writer": [RIGHT]}, 2),
    ("layers", layer, 2), ("side", piece, 2), ("reviewer", {"maker": [RIGHT], "reviewer": ["ANSWER: OK"]}, 2), ("tries", {"*": [RIGHT], "picker": ["2"]}, 4), ("form", {"choices": [{"big": "bee"}]}, 1), ("strongfirst", layer, 2), ("strong", {"*": [RIGHT]}, 1)):
    c = stand(a); r = B.run(d, JOB, c)
    ok(f"{d} passes at once", r["ok"] and r["rung"] == "first" and r["calls"] == calls and not check(r["result"])); ok(f"{d} counts the money", abs(r["dollars"] - sum(.02 if m == "strong" else .001 for _, m, _ in c.seen)) < 1e-9)
    ok(f"{d} puts the facts before the task", all(p.index("a jar, a bee") < p.rindex("YOUR TASK") for _, _, p in c.seen))
ok("every design is five choices", all({"gets", "carried", "check", "repair", "strong"} <= set(d) for d in B.DESIGNS.values()))
# 2. what is carried, who is strong, how the clock runs
c = stand(layer); r = B.run("layers", JOB, c); ok("a layer sees the one before", "MADE BY THE WORKERS BEFORE YOU" in c.seen[1][2] and "MADE BY" not in c.seen[0][2]); ok("layers take their seconds one after the other", r["seconds"] == 4)
c = stand(layer); B.run("strongfirst", JOB, c); ok("only the deciding layer is strong", [m for _, m, _ in c.seen] == ["strong", "cheap"])
c = stand(layer); r = B.run("strongfirst", JOB, c, strong_part={"things": RIGHT["things"]}); ok("a layer from the library is not made again", r["ok"] and len(c.seen) == 1)
ok("side by side counts the slowest", B.run("side", JOB, stand(piece))["seconds"] == 2)
c = stand({"maker": [WRONG, RIGHT], "reviewer": ["the bee is small ANSWER: bee: size 6, must be 20"]}); r = B.run("reviewer", JOB, c); ok("a reviewer sends back inside the block", r["ok"] and r["rung"] == "first" and r["calls"] == 3)
c = stand({"try 1": [WRONG], "try 2": [RIGHT], "try 3": ["no"], "*": [RIGHT]}); r = B.run("tries", JOB, c); ok("the try without faults is taken, no picker needed", r["ok"] and r["calls"] == 3)
# 3. the ladder
c = stand({"maker": [WRONG, RIGHT]}); r = B.run("one", JOB, c); ok("the same worker once more", r["ok"] and r["rung"] == "retry" and "bee is 6 wide" in c.seen[1][2] and r["first_faults"])
c = stand({"placing": [{"things": WRONG["things"]}, {"things": RIGHT["things"]}], "timing": layer["timing"]}); r = B.run("layers", JOB, c); ok("only the layer at fault works again", r["rung"] == "retry" and [x[0] for x in c.seen] == ["placing", "timing", "placing"])
c = stand({"jar": piece["jar"], "bee": [one(WRONG, 1), one(RIGHT, 1)]}); r = B.run("side", JOB, c); ok("only the piece at fault works again", r["ok"] and [x[0] for x in c.seen].count("jar") == 1)
c = stand({"maker": [WRONG], "strong repair": [{"things": RIGHT["things"]}]}); r = B.run("one", JOB, c); ok("one strong call for the faulty table", r["ok"] and r["rung"] == "strong piece" and r["result"]["times"] == RIGHT["times"])
c = stand({"maker": ["nothing"], "strong whole": [RIGHT]}); r = B.run("one", JOB, c); ok("no result at all goes to the whole job, strong", r["ok"] and r["rung"] == "strong whole" and "strong repair" not in [x[0] for x in c.seen])
r = B.run("one", JOB, stand({"*": [WRONG]})); ok("given up is said, with its faults", not r["ok"] and r["rung"] == "given up" and "bee is 6" in r["faults"][0])
c = stand({"*": [WRONG]}); r = B.run("one", JOB, c, until="retry"); ok("no strong call when not allowed", not r["ok"] and all(m == "cheap" for _, m, _ in c.seen))
c = stand({"choices": [{"big": "cow"}, {"big": "jar"}]}); r = B.run("form", JOB, c); ok("a choice not on the list goes back in plain words", r["ok"] and r["rung"] == "retry" and "no thing is called cow" in c.seen[1][2])
r = B.run("form", JOB, stand({"choices": [{"big": "cow"}, {"big": "cow"}, {"big": "bee"}]})); ok("the strong model fills the same form", r["ok"] and r["rung"] == "strong piece" and r["choice"] == {"big": "bee"})
r = B.run("one", dict(JOB, check=lambda r: r["no"]), stand({"*": [RIGHT]})); ok("a check that falls over is a fault, not a crash", not r["ok"])
r = B.run(dict(B.DESIGNS["form"], repair=2), JOB, stand({"choices": [{"big": "cow"}, {"big": "cow"}, {"big": "bee"}]})); ok("a design of one's own, as data", r["ok"] and r["rung"] == "retry")
# 4. notes
made = dict(result=RIGHT, choice=None); c = stand({"note": [{"changes": [{"do": "scale", "path": "things[jar].size", "value": 1.3}]}]}); r = B.fix(JOB, made, "the jar bigger", c)
ok("code works out 'bigger'", r["ok"] and r["result"]["things"][0]["size"] == 130 and r["changed"] == ["things[jar].size"] and RIGHT["things"][0]["size"] == 100)
r = B.fix(JOB, made, "x", stand({"note": [{"changes": []}]})); ok("nothing changed is refused", not r["ok"] and r["result"] == RIGHT and "nothing was changed" in r["faults"])
r = B.fix(JOB, made, "x", stand({"note": [{"changes": [{"do": "set", "path": "things[cow].size", "value": 1}]}, {"changes": [{"do": "remove", "path": "times[cow]"}]}]})); ok("a row that is not there is refused", not r["ok"] and r["tries"] == 2 and "no row 'cow'" in r["faults"][0])
r = B.fix(JOB, made, "x", stand({"note": [{"changes": [{"do": "set", "path": "things[bee].size", "value": 5}]}]})); ok("a fix that breaks a rule is refused", not r["ok"] and r["result"] == RIGHT)
r = B.fix(JOB, dict(result=build({"big": "jar"}), choice={"big": "jar"}), "the bee", stand({"note": [{"changes": [{"do": "set", "path": "big", "value": "bee"}]}]})); ok("a note on the form is built again", r["ok"] and r["way"] == "choice" and r["result"]["things"][1]["size"] == 100)
r = B.fix(JOB, made, "x", stand({"note": [{**RIGHT, "times": [{"id": "jar", "at": 5}, {"id": "bee", "at": 2.0}]}]}), "maker"); ok("the maker's way lists what changed", r["changed"] == ["times[jar].at"])
# 5. the rule
for new in ("drawn", "chosen"):
    for shared in (True, False):
        for ch in ("all", "part", "eyes"):
            for rd in ("short", "long"): ok("the rule names a known design", B.pick(dict(new=new, shared=shared, check=ch, reading=rd)) in B.DESIGNS)
print(f"{good} passed, {bad} failed"); sys.exit(1 if bad else 0)
