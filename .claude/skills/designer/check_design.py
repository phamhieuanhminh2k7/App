# Run from the app's folder: python .claude/skills/designer/check_design.py <design folder> [words files of the reference ...]
# 1. Does the app's own builder take flow.json? 2. plan.txt (the reference written as plan lines): known abilities, every word once, joins.
# 3. Do the reference's words sit in the files a planner or a worker reads? Parts whose file is not written yet are skipped. Nothing is run or saved.
import os, sys, json, re, copy, tempfile
os.environ.setdefault("APP_NOTE", os.path.join(tempfile.mkdtemp(), "app.json"))        # never the real app's note
sys.path.insert(0, "engine")
import flow_skill as FS
folder = sys.argv[1]
flow = os.path.join(folder, "flow.json")
d = json.load(open(flow, encoding="utf-8")) if os.path.isfile(flow) else {"resources": [], "agents": []}
faults = []
for k, f in (("resources", FS.resource), ("agents", FS.agent)):
    for x in d[k]:
        try: f(x)
        except Exception as e: faults.append(f"{x.get('id')}: {e}")
if not faults:
    v = copy.deepcopy(d)
    for r in v["resources"]: r.setdefault("asked_by", None)
    for a in v["agents"]:
        for k in ("always", "waits", "back"): a.setdefault(k, [])
        for s in a["steps"]: s.setdefault("after", None)
    try: FS.check(v); FS.no_circle(v)
    except Exception as e: faults.append(str(e))
    made = {g for a in v["agents"] for s in a["steps"] for g in s["gives"]}; known = {r["id"] for r in v["resources"]}
    faults += [f"{a['id']} reads or gives an unknown id: {x}" for a in v["agents"] for x in a["reads"] + [g for s in a["steps"] for g in s["gives"]] if x not in known]
    faults += [f"nobody makes the made resource {r['id']}" for r in v["resources"] if r["type"] == "made" and r["id"] not in made]
print("flow.json:", "not written yet" if not d["agents"] else "the app's builder would take it" if not faults else "FAULTS: " + "; ".join(faults[:8]))
plan, cat = os.path.join(folder, "plan.txt"), os.path.join(folder, "CATALOGUE.txt")
if os.path.isfile(plan) and os.path.isfile(cat):
    name = lambda t: re.sub(r"[^a-z0-9]", "", t.lower())
    states = lambda t: {name(x) for x in re.split(r",| or ", t) if x.strip()}
    C = {}
    for l in open(cat, encoding="utf-8").read().splitlines():
        m = re.match(r"(?!#)([A-Za-z][\w ]*?) - ", l)
        if not m: continue                                                      # a piece laid on top may have no states
        t, v = re.search(r"takes over:([^|]*)", l), re.search(r"leaves:([^|]*)", l)
        C[name(m[1])] = (states(t[1]) if t else {"any"}, states(v[1]) if v else {"same"}, "not drawn" in l)
    said, last, out = [], None, []
    for l in open(plan, encoding="utf-8").read().splitlines():
        m = re.match(r"(\+?) *([A-Za-z][\w ]*?) +(\d+) +(\d+)", l)
        if not m: continue                                                      # head lines and comments
        over, who, a, b = m[1], name(m[2]), int(m[3]), int(m[4])
        if who not in C: out.append(f"unknown ability in: {l[:50]}"); continue
        takes, leaves, undrawn = C[who]
        if undrawn: out.append(f"not drawn yet: {m[2]}")
        if over: continue                                                       # laid over the others: owns no word and changes no state
        said += range(a, b + 1)
        if last and not any(t.startswith("any") or t in last for t in takes) and not last & {"same"}: out.append(f"join to look at before word {a}: {m[2]} takes {sorted(takes)}, before it {sorted(last)}")
        if "same" not in leaves: last = leaves
    if len(sys.argv) > 2:
        n = len(open(sys.argv[2], encoding="utf-8").read().splitlines()) - 1
        gone, twice = sorted(set(range(1, n + 1)) - set(said)), sorted({x for x in said if said.count(x) > 1})
        if gone: out.append(f"words in no line: {gone[:20]}")
        if twice: out.append(f"words in two lines: {twice[:20]}")
    print("plan.txt:", "every line known, every word once, every state joins" if not out else "; ".join(out[:10]))
if len(sys.argv) > 2:
    words = [re.sub(r"[^a-z0-9]", "", l.split("\t")[-1].lower()) for f in sys.argv[2:] for l in open(f, encoding="utf-8").read().splitlines()[1:]]
    if not words: sys.exit("no words to compare: for a silent reference with captions write them into 'caption words.txt' (a heading line, then number, tab, start, tab, end, tab, word)")
    common = set("hundred still year years whole once later change earlier needed ".split()) | set("the a an and or of to in on is are was were be it its that this these they them their you your we our he she his her with for as at by from not no so but if then than now all one two every very just more most can will has have had do does did what who how when where which there here into over under out up down about only also first last new next each other same way make made take get go see say said".split())
    subject = {w for w in words if len(w) > 3 and w not in common}
    for name in ("CATALOGUE.txt", "SHEET.txt", "LOOK.md", "flow.json"):
        p = os.path.join(folder, name)
        if not os.path.isfile(p): print(name, ": missing"); continue
        hit = sorted(subject & set(re.findall(r"[a-z0-9]+", open(p, encoding="utf-8").read().lower())))
        print(f"{name}: {len(hit)} words of the reference in it: {' '.join(hit)}" if hit else f"{name}: none of the reference's words")
    print("Read each hit: a plain English word may stay; a word of the reference's SUBJECT may not.")
