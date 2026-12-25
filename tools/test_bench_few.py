# Free check of the boxes of "Talk Short (few)" (engine/bench_few_work.py): no model, no browser.
import os, sys, tempfile
D = tempfile.mkdtemp(prefix="few_"); os.environ["APP_NOTE"] = os.path.join(D, "app.json"); sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "engine")); sys.stdout.reconfigure(encoding="utf-8")
import bench_few_work as F, bench_talk_work as TW, flow_tools as T
bad = 0
def t(what, ok):
    global bad; bad += not ok; print("ok  " if ok else "WRONG", what)
row = lambda n, a, b, sp, pic, go, st, word="word": f"| {n} | {a}-{b} | s | f | {sp} | {pic} | why | {word} | {go} | {st} |"
P = "\n".join([row(1, "0.00", "2.00", "full, cut out", "Her face.", "Stands at once. Whip left out.", "none"), row(2, "2.00", "4.00", "away", "Paper page. A clay girl.", "Whip from the right in.", "new: clay girl, grey; map"), row(3, "4.00", "6.00", "small", "Night with stars, the clay girl", "Comes by a dive", "new: clay girl; new: stone slab")])
R = TW.rows(P); t("the passage is read from the way IN only", [F.comes(r["comes and goes"]) for r in R] == ["cut", "whip right", "dive"]); t("the ground of a row", [F.ground(r) for r in R] == ["footage", "paper", "night"])
L = F.new_of(P); t("a thing that is new in two rows is drawn once", len(L) == 2 and L[0].startswith("clay girl")); t("nothing new: nobody is called", F.new_of(row(1, "0.00", "2.00", "full", "x", "cut", "none")) == [])
t("the boxes are known to the app and hear faults", all(T.TOOLS.get(k) for k in ("tf_things", "tf_make", "tf_stills")) and T.TOOLS["tf_make"]["faults"]); t("every file of the stage is there", all(os.path.isfile(os.path.join(F.STAGE, f)) for f in ("lib.js", "stage.js")))
print("ALL GREEN" if not bad else f"{bad} WRONG"); sys.exit(bool(bad))
