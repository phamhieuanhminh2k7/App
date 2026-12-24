# The same small Haiku task, the app's way before 24 December and the stripped way (engine/crew.py Worker with lean): real calls, a few cents at most.
#   python "research/night of roles/engine functions/measure.py"      -> prints a table and writes measure.json beside itself
import os, sys, json, time, tempfile, threading
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
os.environ["APP_NOTE"] = os.path.join(tempfile.mkdtemp(prefix="measure_"), "state", "app.json"); sys.path.insert(0, os.path.join(APP, "engine")); sys.stdout.reconfigure(encoding="utf-8")
import crew, flow_work, chat

runs = os.path.join(APP, "research", "night of roles", "in the app")
flow = json.load(open(os.path.join(runs, "flow c.json"), encoding="utf-8")); colour = next(a for a in flow["agents"] if a["id"] == "colour")
system = flow_work.system({"instructions": colour["instructions"], "rules": [], "checks": [], "name": "Colour"}, "Words Night c")
ORDER = ('PHRASES (number, words, the director\'s line):\n1. "The night before"  -- director: Deep night set: dark ground, light words, one warm accent.\n'
         '7. "In eighteen eighty-five"  -- director: Turn to an old-paper set: light warm ground, dark ink.\nAnswer with exactly this, whole, under its marker line:\n=== t_colour ===   (Table of colour)')
# a text a whole crew shares: the script of the video, as long as a small sheet (about 1,500 tokens)
units = open(os.path.join(runs, "runs", "c", "units.txt"), encoding="utf-8").read(); SHEET = "THE SCRIPT AND THE PLAN OF THE VIDEO\n" + units + "\n" + open(os.path.join(runs, "runs", "c", "plan.txt"), encoding="utf-8").read()[:3500]

def ask(prompt, text, lean, cache):
    d = {"model": "haiku", "effort": "low" if lean else "high", "tools": [], "turns": 8, "prompt": prompt, "lean": lean, "cache": cache}
    w = crew.Worker("Flow measure", d, ("", ""), chat.program(), lambda o: None); t0 = time.time()
    try: answer = w.ask(text)
    finally: w.close()
    return {"dollars": w.worth, "credits": round(w.worth * 1000, 3), "read_fresh_or_written": w.use["new"], "read_from_cache": w.use["read"], "written_by_it": w.use["out"], "seconds": round(time.time() - t0, 1), "answer": answer[:200]}

def side_by_side(jobs):
    out = [None] * len(jobs)
    def one(k): out[k] = ask(*jobs[k])
    T = [threading.Thread(target=one, args=(k,)) for k in range(len(jobs))]; [t.start() for t in T]; [t.join() for t in T]; return out
def total(L): return {k: round(sum(x[k] for x in L), 6) for k in ("dollars", "credits", "read_fresh_or_written", "read_from_cache", "written_by_it")}

R = {}
R["one answer, before"] = ask(system, ORDER, False, False)
R["one answer, stripped"] = ask(system, ORDER, True, False)
N = 6; asked = [f'PART {k} OF {N}\nPhrase {k} of the script is yours. Answer with one JSON object {{"{k}": "<a colour set: night, paper or blue>"}}' for k in range(1, N + 1)]
L = side_by_side([(system, SHEET + "\n\n" + a, False, False) for a in asked]); R[f"crew of {N}, before (the shared text in every message)"] = total(L)
common = system + "\n\n## What every one of this crew gets\n" + SHEET
L = [ask(common, asked[0], True, True)] + side_by_side([(common, a, True, True) for a in asked[1:]]); R[f"crew of {N}, stripped (shared text in the system part, one goes first)"] = total(L); R["its members, one by one"] = [{k: x[k] for k in ("credits", "read_fresh_or_written", "read_from_cache", "written_by_it")} for x in L]
long = system + "\n\n" + SHEET * (21000 // len(SHEET) + 1)
R["a system part over 20,000 letters, by a file"] = ask(long, ORDER, True, False)
for k, v in R.items(): print(k, "->", v)
print("shared text:", len(SHEET), "letters")
json.dump(R, open(os.path.join(HERE, "measure.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
