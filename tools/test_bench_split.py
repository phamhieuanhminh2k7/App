# Free check of the short out of a talk by five agents (engine/bench_split_work.py): the plan's form, the store, the tables, the words' seconds, the measured places. No model, no browser.
import os, sys, tempfile, shutil, types
T = tempfile.mkdtemp(prefix="split_"); os.environ["APP_NOTE"] = os.path.join(T, "app.json"); os.environ["HEAVY_LOCK"] = os.path.join(T, "heavy.lock"); APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(APP, "engine")); sys.stdout.reconfigure(encoding="utf-8")
import flow_tools as FT, bench_talk as K, bench_split_work as X
good = bad = 0
def ok(what, x):
    global good, bad; good, bad = good + bool(x), bad + (not x); print("ok   " if x else "WRONG", what)
try:
    ok("the boxes are in the app's list, ask for trust, and three of them hear a reviewer", all(k in FT.TOOLS and FT.runs_code(k) for k in ("ts_edit", "ts_lay", "ts_things", "ts_scenes", "ts_words", "ts_stills")) and [k for k, v in FT.TOOLS.items() if v.get("faults") and k.startswith("ts_")] == ["ts_things", "ts_scenes", "ts_words"])
    N = [["We", 0, .3], ["never", .4, .8], ["dreamed", .9, 1.5], ["it.", 1.6, 2], ["Eight", 2.2, 2.6], ["of", 2.7, 2.8], ["us.", 2.9, 3.4]]; cut = {"seconds": 3.5, "words": N}; K.SHORTEST = 2; store = {"chair": "a chair", "round table": "a table"}
    row = lambda *c: "| " + " | ".join(c) + " |"; P = "\n".join(["Title: x", row("1", "0.00-2.10", "We never dreamed it.", "wonder", "full 1.20 left push cut out", "her, the word behind her", "chair x8 (one blue)", "dreamed", "never", "flash", "why"), row("2", "2.10-3.50", "Eight of us.", "many", "small right", "a page", "chairs x3, new: old brass bell - a hand bell, 0.2 m high, worn brass", "none", "us (slanted)", "whip left", "why"), "Sounds: none"])
    R = X.rows(P); ok("a row is read", len(R) == 2 and R[0]["said"] == {"how": "full", "zoom": 1.2, "side": "left", "push": True, "cut": True} and R[0]["big"] == "dreamed" and R[1]["big"] == "" and R[1]["comes"] == "whip left" and R[1]["stressed"] == "us")
    ok("things out of the store and new ones", R[0]["old"] == ["chair"] and R[1]["old"] == ["chairs"] and R[1]["new"][0][0] == "old brass bell"); ok("a good plan has no fault", X.bad_plan(P, cut, store) == [])
    B_ = X.bad_plan(P.replace("chair x8", "sofa x8").replace("| dreamed |", "| hoped |").replace("whip left", "slowly").replace("small right", "tiny"), cut, store); ok("an unknown thing, a word not spoken, a wrong passage and a wrong view are named", sum(any(k in b for b in B_) for k in ("sofa", "hoped", "comes in", "speaker is one of")) == 4)
    ok("he is cut out wherever he stands on a page", "small right, cut out |" in X.coded(P) and X.rows(X.coded(P))[1]["things"] == R[1]["things"])
    st = os.path.join(T, "things"); os.makedirs(st); X.TW.store_of = lambda run: T
    with open(os.path.join(st, "cup.js"), "w") as h: h.write("THING('cup',{about:'a cup',size:[.1,.1,.1],make(){return []}})")
    ok("the store is read out of the things themselves", list(X.known(None)) == ["cup"] and "a cup" in X.known(None)["cup"])
    S = X.by_row(X.json_of('```json\n[{"row": 1, "things": [{"thing": "Chairs", "acts": [["drops in", 0.5], ["drops in", 9]]}],},]\n```')); X.forms = lambda: {"verbs": ["drops in"], "keys": ["things"]}; b = X.scene_bad(S, R, store); ok("a table is read, its name put right, a second outside the row named", S["1"]["things"][0]["thing"] == "chair" and len(b) == 1 and "9 s lies outside" in b[0])
    A = {"1": [{"lines": ["We *never*", "it."], "place": [10, 80], "align": "left", "size": 7}], "2": [{"lines": ["Eight of"], "place": [50, 10], "size": 7}, {"lines": ["us."], "place": [50, 10], "size": 7}]}; q, b = X.timed(R, N, A)
    ok("every word gets its second, the big word is left out, a block goes when the next comes", not b and q["1"][0]["lines"] == [[["We", 0, 0], ["never", .4, 1]], [["it.", 1.6, 0]]] and q["2"][0]["until"] == 2.9)
    ok("a missing word and a wrong one are named", "missing: us." in X.timed(R, N, {**A, "2": A["2"][:1]})[1][0] and "not the next spoken" in X.timed(R, N, {**A, "2": [{"lines": ["Nine of us."], "place": [1, 1]}]})[1][0])
    t = X.times(R[0]); q = lambda k, *b_, **o: {"kind": k, "name": k, "x0": b_[0], "y0": b_[1], "x1": b_[2], "y1": b_[3], **o}; M = {x: [q("face", 40, 20, 60, 60), q("big", 35, 25, 90, 50, front=True), q("word", 42, 30, 55, 36), q("word", 95, 90, 104, 96)] for x in t}
    ok("a word on a face, one outside, a big word over a face", len(X.word_faults(R[:1], M)) >= 2 and "over a face" in X.scene_faults(R[:1], M)[0]); ok("the change log tells places", "big 'big' x35-90 y25-50" in X.change_log(R[:1], M, ("big",)))
    import numpy as np; O = np.zeros((20, 20), bool); O[4:, 6:14] = True; f = X.fields(O); ok("free fields beside a speaker", len(f) == 3 and all(not O[a[1] // 5:a[3] // 5, a[0] // 5:a[2] // 5].any() for a in f))
    J = types.SimpleNamespace(problems=[{"at": 2.5, "problem": "too small"}], notes=[]); ok("a fault finds its row by its second or its words", X.of_rows(J, R) == {2} and X.of_rows(types.SimpleNamespace(problems=[{"at": None, "problem": "row 1: dark"}], notes=[]), R) == {1})
finally: shutil.rmtree(T, ignore_errors=True)
print(f"{good} ok, {bad} wrong"); sys.exit(bool(bad))
