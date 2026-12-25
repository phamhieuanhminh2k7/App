# Free checks of the "studio explainer" (engine/flow_tools_studio.py, engine/build_studio.py): no model, nothing heard. python tools/test_studio.py
import json, os, sys, tempfile
D = tempfile.mkdtemp(prefix="studio_"); os.environ["APP_NOTE"] = os.path.join(D, "app.json"); HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "engine"))
import flow_tools as T, flow_tools_studio as S, build_studio as B, build_from_reference as R, flow_skill as FS
sys.stdout.reconfigure(encoding="utf-8"); N = [0, 0]
def ok(name, yes, more=""): N[not yes] += 1; print(("ok   " if yes else "FAIL ") + name + (f"   {more}" if not yes else ""))
class O: pass
def job(texts, earlier=None):
    r = O(); r.folder = D; r.d = {"skill": "Test"}; r.name = "test"; r.skill = {"agents": [{"fixed": []}]}; r.R = {k: {"v": 1} for k in texts}; r.Q = {k: {"kind": "text"} for k in texts}; c = {k: {"text": v, "files": [], "data": None} for k, v in texts.items()}; r.load_content = lambda k, v: c[k]
    j = O(); j.run = r; j.used = {k: 1 for k in texts}; j.read = lambda k: c[k]; j.gives = []; j.tell = lambda *a: None; j.mode = ""; j.earlier = lambda g: {"text": earlier[g]} if earlier and g in earlier else None; return j
W = "The video has 160 pictures. (word@picture)\nLine 1, pictures 1-40: Your alarm rings@1\n".replace("Your alarm rings@1", "Your@1 alarm@9 rings@18 at@27 seven.@34") + "Line 2, pictures 60-90: Nobody@60 gets@70 up,@80 ever.@90"
P = "Received: ok\n\n## Moment 1 | page | Your alarm rings at seven.\nshows: a clock\nthings: alarm-clock\nkey: alarm\n\n## Moment 2 | studio right | Nobody gets up, ever.\nshows: he talks\nthings: none\nkey: Nobody"
A = '## Moment 1\n{"add":"thing","id":"clock","thing":"alarm-clock","at":[73,50],"h":72}\n{"do":"shake","id":"clock","on":"rings"}\n\n## Moment 2\n'; G = "Received: ok\nMoment 1 | main: clock | after you: nothing"; X = "## Moment 1\nplace: left\nsmall: Your\nBIG: alarm\nsmall: rings at seven.\n\n## Moment 2\nplace: under\nsmall: *Nobody* gets up, ever."
base = {"plan": P, "seconds": W, "shots": A, "anim_log": G, "words": X, "effects": ""}
# the plan
ok("a good plan passes", S.st_plan(job(base), {"plan": P}) == [], S.st_plan(job(base), {"plan": P}))
ok("a word left out of the plan is seen", any("the script goes on" in x or "have no moment" in x for x in S.st_plan(job(base), {"plan": P.replace("gets up, ever.", "gets up,")})))
ok("a thing that is not on the shelf is seen", any('no thing "dragon"' in x for x in S.st_plan(job(base), {"plan": P.replace("alarm-clock", "dragon")})))
ok("a new thing may be asked for", not any("no thing" in x for x in S.st_plan(job(base), {"plan": P.replace("things: alarm-clock", "things: NEW dragon (a small dragon with two wings)")})))
D_ = S.st_plan_done(job(base), {"plan": P})["plan"]; ok("code writes the pictures into the plan, and reads them back", "## Moment 2 | pictures 58-160 | studio right" in D_ and S.st_plan(job({**base, "plan": D_}), {"plan": D_}) == [], D_[:200])
ok("only a changed moment is given: the others stay", "alarm-clock" in S.merge_moments("plan")(job(base, {"plan": P}), {"plan": "## Moment 2 | studio left | Nobody gets up, ever.\nshows: x\nkey: up"})["plan"])
# the animation
ok("a good animation passes", S.st_anim(job(base), {"shots": A, "anim_log": G}) == [], S.st_anim(job(base), {"shots": A, "anim_log": G}))
bad = lambda a: S.st_anim(job(base), {"shots": a, "anim_log": G})
ok("a deed on a word nobody says is seen", any("is not spoken" in x for x in bad(A.replace('"rings"', '"boom"'))))
ok("a small thing is seen", any("largest thing" in x for x in bad(A.replace('"h":72', '"h":14'))))
ok("a thing in the middle leaves no room for the words", any("no room left" in x for x in bad(A.replace("[73,50]", "[50,50]").replace('"h":72', '"h":95').replace("alarm-clock", "army-in-rows"))))
ok("a page that is empty at first is seen", any("is empty until" in x for x in bad(A.replace('"h":72}', '"h":72,"on":"seven."}'))))
ok("a new thing of the plan that is not used is seen", any("made for this moment" in x for x in S.st_anim(job({**base, "plan": P.replace("things: alarm-clock", "things: NEW dragon (a small dragon with wings)")}), {"shots": A, "anim_log": G})))
L = S.st_anim_done(job(base), {"shots": A, "anim_log": G})["anim_log"]; ok("the change log is measured by code", "Moment 1 | main: clock" in L and "clock x5" in L.replace("clock x6", "clock x5"), L)
C = S.compile_(job({**base, "shots": '## Moment 1\n{"add":"thing","id":"a","thing":"house","at":[30,60],"h":40}\n{"add":"thing","id":"b","thing":"man","onto":"a","h":20}\n{"do":"tilt","id":"b","deg":80,"on":"rings"}\n{"do":"tilt","id":"b","deg":0,"on":"seven."}\n## Moment 2'})); a, b = (next(n for n in C["anim"] if n["name"] == q) for q in "ab"); ok("a thing stands on another", abs(b.box(16)[3] - a.box(16)[1]) <= 2, (a.box(16), b.box(16))); ok("tilt says the angle it ends at", S.V_(b["keys"]["r"], 999) == 0)
E_ = S.compile_(job({**base, "shots": "## Moment 1\n## Moment 2"})); ok("a page the Animator left empty shows what the plan names", any(n.get("thing") == "alarm-clock" for n in E_["anim"]))
# words and effects
ok("good words pass", S.st_words(job(base), {"words": X}) == [], S.st_words(job(base), {"words": X}))
q_ = S.compile_(job({**base, "words": X.replace("place: left", "place: right")})); ok("words that would lie on a thing are moved by code to a free place", q_["bad"]["words"] == [] and all(n["block"][2] < 50 for n in q_["words"] if n["m"] == 0))
K_ = S.compile_(job(base)); hb = S.body(S.view_of(K_["K"], K_["L"], 1)); ok("no word lies on the speaker's place", not any(S.cross(n["block"], b) for n in K_["words"] if n["m"] == 1 for b in hb), [n["block"] for n in K_["words"] if n["m"] == 1][:1])
ok("a word that is missing is seen", any("are missing" in x or "go wrong" in x for x in S.st_words(job(base), {"words": X.replace("at seven.", "at")})))
B_ = [n for n in S.compile_(job(base))["words"]]; ok("every word comes with the voice and lies inside the picture", len(B_) == 9 and all(n["block"][0] >= 3 and n["block"][2] <= 97 for n in B_))
ok("a punch on a page is refused, a flash before the first moment too", len(S.st_fx(job(base), {"effects": '{"do":"punch","moment":1}\n{"do":"flash","moment":1}'})) == 2)
ok("the same input gives the same film", json.dumps(S.compile_(job(base))["nodes"]) == json.dumps(S.compile_(job(base))["nodes"]))
# new things
O1 = "## Object snail | a snail\n" + "\n".join('{"p":"ball","at":[%s,0.4,0],"r":0.4}' % (i / 4) for i in range(6)); pl = {**base, "plan": P.replace("alarm-clock", "NEW snail (a snail with a shell)")}
ok("forms that can be drawn pass", S.st_objects(job(pl), {"objects": O1}) == [], S.st_objects(job(pl), {"objects": O1}))
ok("a form without its size, and a thing in the air, are seen", any("lacks r" in x for x in S.st_objects(job(pl), {"objects": O1 + '\n{"p":"ball","at":[0,0,0]}'})) and any("ground" in x for x in S.st_objects(job(pl), {"objects": O1.replace("0.4,0]", "1.4,0]")})))
ok("no new thing: no model is asked", S.no_new_things(job(base)) != "" and S.no_new_things(job(pl)) == "")
# the project
f = {"spoken": "people in the footage", "footage": "one person talking", "captions": "whole lines", "silent_text": "no", "facts": "no", "drawn": ["big words"], "kind": "talk", "subject": "x", "matters": "y", "same": ["a"], "new": ["b"], "shape": "wide", "seconds": 49, "music": True, "colours": ["#CDCDD0"], "rhythm": 1.8, "pace": 210}
Q = R.questions(f); ok("a talking video: he may say that nobody is filmed", any(B.EMPTY in q["choices"] for q in Q)); d, La = R.shape(f, R.answered(f, {"footage": B.EMPTY}), {}); sh = d.pop("shape"); FS.new("Test", d); FS.apply("Test", None, [{"op": "shape", "to": sh}]); K = {x["id"]: x for x in FS.read("Test")["agents"]}
ok("the project can be built and is split by who relies on whom", len(K) == 18 and K["word_setter"]["x"] > K["animator"]["x"] > K["planner"]["x"] and K["reviewer"]["model"] == "opus", len(K))
ok("everybody else is Haiku, but who makes a new thing", {i for i, x in K.items() if x["model"] == "sonnet"} == {"object_maker"})
ok("without that answer the old road stays", len(R.shape(f, R.answered(f), {})[0]["agents"]) < 10)
print(f"{N[0]} ok, {N[1]} failed"); sys.exit(bool(N[1]))
