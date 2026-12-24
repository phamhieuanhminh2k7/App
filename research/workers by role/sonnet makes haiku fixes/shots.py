# stills and sheets.  python ".../shots.py" made | fixes [note ...]   (one hidden browser, through the lock for heavy work)
import sys, os, json, glob
sys.path.insert(0, "engine"); import safe, programs
H = os.path.relpath(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/"); sys.path.insert(0, H); sys.path.insert(0, "tools"); sys.path.insert(0, f"{H}/../pictures/work")
from runner import RUNS, subj
import sheet as S
from PIL import Image
NOTES = ["line", "big", "slow", "move", "early", "simple", "arrow", "warm"]
def shoot(jobs, what):
    f = f"{H}/{what}.jobs.json"; json.dump(jobs, open(f, "w"))
    with safe.heavy("stills: sonnet makes haiku fixes", say=lambda s: s and print(s, flush=True)):
        p = programs.run(["node", f"{H}/stills.mjs", f], 1500, "the stills", merged=True)
    print(p.stdout[-3000:])
def made():
    names = [n for n in RUNS if os.path.exists(f"{H}/runs/{n}/video.js")]
    shoot([{"video": f"{H}/runs/{n}/video.js", "times": f"{subj(n)}/times.json", "out": f"{H}/stills/made/{n}", "at": json.load(open(f"{subj(n)}/seconds.json"))} for n in names], "made")
def moments(note, T, sub):
    L = T["lines"]; m = lambda i: (L[i - 1]["s"] + L[i - 1]["e"]) / 2
    espresso = "espresso" in sub
    return {"line": [m(11), m(12), L[11]["e"] - .3], "big": [10.5, 24.4, 52.7], "slow": [m(6), m(8), m(11)], "move": [23, 33.1, 44],
            "early": [m(8), m(10), m(11)] if espresso else [m(2), m(3), m(4)], "simple": [L[1]["s"] + .6, m(2), L[1]["e"] - .3], "arrow": [10.5, 23, 44], "warm": [6.3, 24.4, 44]}[note]
def fixes(notes):
    jobs = []
    for note in notes:
        for n in RUNS:
            F = f"{H}/fixes/{note}/{n}"
            if not os.path.exists(f"{F}/video.js"): continue
            T0 = json.load(open(f"{subj(n)}/times.json")); t1 = f"{F}/times.json" if os.path.exists(f"{F}/times.json") else f"{subj(n)}/times.json"; T1 = json.load(open(t1))
            jobs.append({"video": f"{H}/runs/{n}/video.js", "times": f"{subj(n)}/times.json", "out": f"{H}/stills/fix/{note}/{n}-before", "at": [round(x, 2) for x in moments(note, T0, subj(n))]})
            jobs.append({"video": f"{F}/video.js", "times": t1, "out": f"{H}/stills/fix/{note}/{n}-after", "at": [round(x, 2) for x in moments(note, T1, subj(n))]})
    shoot(jobs, "fixes")
    for note in notes:
        rows = []
        for n in RUNS:
            F = f"{H}/fixes/{note}/{n}"
            if not os.path.exists(f"{F}/fix.json"): continue
            j = json.load(open(f"{F}/fix.json", encoding="utf-8"))
            rows.append((n, f"{j['who']}\n${j['dollars']:.4f}, {j['seconds']} s", [f"{H}/stills/fix/{note}/{n}-before/{i}.png" for i in range(3)] + [f"{H}/stills/fix/{note}/{n}-after/{i}.png" for i in range(3)]))
        if rows: S.make(f"Fix: {note}", ["before 1", "before 2", "before 3", "after 1", "after 2", "after 3"], rows, f"{H}/stills/fix {note}.png", tw=230)
def look_sheet():
    rows = []
    def row(label, info, d): rows.append((label, info, [f"{d}/{i}.png" for i in range(10)]))
    for d, label in (("W1b", "Wave 2: one Sonnet alone (best)"), ("W2b", "Wave 2: Sonnet kit, 2 Haiku fill")):
        r = json.load(open(f"{H}/../explainer wave 2/{d}/run.json")); row(label, f"\n${r['dollars'] / 62.3 * 60:.2f} a video minute\n{r['minutes']:.1f} min", f"{H}/../explainer wave 2/stills/{d}")
    names = {"a": "(a) Sonnet, ordered into the form", "b": "(b) free video turned into the form after", "c": "(c) the app's fixed template"}
    for n, (way, sub) in RUNS.items():
        if not os.path.exists(f"{H}/runs/{n}/run.json"): continue
        r = json.load(open(f"{H}/runs/{n}/run.json")); d = r["dollars"]
        if way == "b": d += json.load(open(f"{H}/../explainer wave 2/{'W1a' if n == 'b1' else 'W1b'}/run.json"))["dollars"]
        row(f"{n} {names[way]}" + (" - SECOND SUBJECT, coffee" if sub == "espresso" else ""), f"\n${d / r['seconds_of_video'] * 60:.2f} a video minute\nfaults left: {len(r['left'])}", f"{H}/stills/made/{n}")
    S.make("Sonnet makes, Haiku fixes (column = second; no voice)", ["2 s", "6 s", "10 s", "19 s", "24 s", "33 s", "40 s", "44 s", "53 s", "60 s"], rows, f"{H}/../pictures/sonnet makes haiku fixes.png", tw=230)
if __name__ == "__main__":
    if sys.argv[1] == "made": made(); look_sheet()
    else: fixes(sys.argv[2:] or NOTES)
