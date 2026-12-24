# Run from the app's folder: python .claude/skills/designer/check_design.py <design folder> [words files of the reference ...]
# 1. Does the app's own builder take flow.json? 2. plan.txt (the reference written as plan lines): known abilities, every word once, joins.
# 3. Do the reference's words sit in the files a planner or a worker reads? Parts whose file is not written yet are skipped. Nothing is run or saved.
# 4. design.json against the form in SKILL.md section 5 (missing = fails). 5. The catalogue's states: closed short names, never sentences.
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
# ---------- design.json and the states ----------
SENTENCE = {"the", "it", "its", "that", "if", "as", "what", "which", "they"}
FREE = {"any", "same", "nothing"}
def alternatives(t): return [x.strip().lower() for x in re.split(r",| or ", t) if x.strip()]
def not_a_name(x): return len(x.split()) > 4 or bool(SENTENCE & set(x.split()))

def catalogue_of(path):
    A = {}
    for l in open(path, encoding="utf-8").read().splitlines():
        m = re.match(r"(?!#)([A-Za-z][\w /'-]*?) - ", l)
        if m and "|" in l:
            f = {k.strip().lower(): v.strip() for k, _, v in (x.partition(":") for x in l.split("|")[1:])}
            A[m[1].strip()] = f
    return A

def design_faults(folder):
    p = os.path.join(folder, "design.json")
    if not os.path.isfile(p): return ["no design.json"]
    try: D = json.load(open(p, encoding="utf-8"))
    except ValueError as e: return [f"not JSON: {e}"]
    bad = []
    cat = os.path.join(folder, "CATALOGUE.txt")
    A = catalogue_of(cat) if os.path.isfile(cat) else {}
    if not A: bad.append("no CATALOGUE.txt lines with '|' to hold it against")
    fr = D.get("frame")
    if not (isinstance(fr, list) and len(fr) == 2 and all(isinstance(v, int) and v > 0 for v in fr)): bad.append("frame: [width, height]")
    if not isinstance(D.get("font"), str): bad.append("font: missing")
    col = D.get("colours")
    if not (isinstance(col, dict) and col and all(re.match(r"^#[0-9a-fA-F]{6}$", str(v)) for v in col.values())): bad.append("colours: {name: #rrggbb}"); col = {}
    if not (isinstance(D.get("least_letter"), (int, float)) and 0 < D["least_letter"] < .2): bad.append("least_letter: share of the height, e.g. 0.029")
    if D.get("captions") not in ("word by word", "whole line"): bad.append("captions: 'word by word' or 'whole line'")
    if D.get("leader") not in ("opus", "sonnet"): bad.append("leader: 'opus' or 'sonnet'")
    ph = D.get("plan_head")
    if not (isinstance(ph, list) and ph and all(isinstance(x, str) and re.match(r"^[a-z][\w ]*:", x) for x in ph)): bad.append("plan_head: list of 'key: ...' lines")
    if D.get("assets") and not D.get("assets_note"): bad.append("assets without assets_note (the form of the file)")
    st = D.get("states")
    if not (isinstance(st, list) and st and all(isinstance(x, str) for x in st)): bad.append("states: the closed list is missing"); st = None
    elif [x for x in st if not_a_name(x.lower())]: bad.append(f"states written as sentences: {[x for x in st if not_a_name(x.lower())][:3]}")
    if st is not None:
        known = {x.lower() for x in st} | FREE
        off = sorted({x for f in A.values() for k in ("takes over", "leaves") for x in alternatives(f.get(k, "")) if x not in known and not x.startswith("same")})
        if off: bad.append(f"catalogue states not in the list: {off[:5]}")
    fc = D.get("facts")
    if not (isinstance(fc, list) and (not fc or fc[0] == "id")): bad.append("facts: the columns of facts.txt, first 'id' ([] if the kind has no facts)")
    elif fc:
        for f in (os.path.join(folder, "facts.txt"), os.path.join(folder, "..", "video", "facts.txt")):
            if os.path.isfile(f):
                rows = [[x.strip() for x in l.split("|")] for l in open(f, encoding="utf-8").read().splitlines() if "|" in l]
                if any(len(r) != len(fc) for r in rows): bad.append(f"facts.txt rows have {sorted({len(r) for r in rows})} columns, the design names {len(fc)}")
                if len({r[0] for r in rows}) != len(rows): bad.append("facts.txt: an id twice")
                break
    kinds = {"text", "word", "id", "ids", "words_by_name", "list"}
    crew = D.get("crew")
    if not (isinstance(crew, list) and crew): bad.append("crew: missing"); crew = []
    for c in crew:
        n = c.get("name", "?")
        if c.get("model") not in ("haiku", "sonnet"): bad.append(f"crew {n}: model haiku or sonnet")
        if c.get("each") not in ("line", "video"): bad.append(f"crew {n}: each 'line' or 'video'")
        jobs = c.get("jobs") if c.get("each") == "line" else {"*": c}
        if not jobs: bad.append(f"crew {n}: no jobs"); continue
        for ability, j in jobs.items():
            if ability != "*" and A and ability not in A: bad.append(f"crew {n}: job '{ability}' is no catalogue name")
            give = j.get("give")
            if not (j.get("text") and isinstance(give, dict) and give): bad.append(f"crew {n}/{ability}: text and give"); continue
            off = [k for k, v in give.items() if not (isinstance(v, list) and v or isinstance(v, str) and v in kinds)]
            if off: bad.append(f"crew {n}/{ability}: unknown field type for {off}")
    rv = D.get("reviewer")
    if rv is not None and not (rv.get("model") and rv.get("text")): bad.append("reviewer: model and text")
    forms = [{"present", "when"}, {"absent", "when"}, {"colour_of", "is"}, {"count_of", "is"}, {"no_text_over"}, {"change_every"}, {"at_least", "of_frame"}]
    ck = D.get("checks")
    if not (isinstance(ck, list) and ck): bad.append("checks: the kind's own checks are missing"); ck = []
    for i, c in enumerate(ck, 1):
        keys = set(c) - {"why", "except"} if isinstance(c, dict) else None
        if keys not in forms: bad.append(f"check {i}: not one of the forms ({c if not isinstance(c, dict) else sorted(c)})"); continue
        if "when" in c and not (c["when"] == "always" or str(c["when"]).startswith("call:") and (not A or c["when"][5:] in A)): bad.append(f"check {i}: when is 'always' or 'call:<Ability>'")
        if "colour_of" in c and c["is"] not in col: bad.append(f"check {i}: colour '{c['is']}' is not in colours")
        if "change_every" in c and not isinstance(c["change_every"], (int, float)): bad.append(f"check {i}: seconds as a number")
        if "at_least" in c and not (isinstance(c["of_frame"], (int, float)) and 0 < c["of_frame"] < 1): bad.append(f"check {i}: of_frame between 0 and 1")
        off = [a for a in c.get("except", []) if A and a not in A]
        if off: bad.append(f"check {i}: except names no ability: {off}")
    return bad

cat_path = os.path.join(folder, "CATALOGUE.txt")
if os.path.isfile(cat_path):
    long = sorted({x for f in catalogue_of(cat_path).values() for k in ("takes over", "leaves") for x in alternatives(f.get(k, "")) if not_a_name(x)})
    print("states:", f"{len(long)} written as sentences: " + " / ".join(long[:4]) if long else "all short names")
found = design_faults(folder)
print("design.json:", f"FAIL ({len(found)}): " + "; ".join(found[:10]) if found else "PASS (the form; not proof the video is good)")
if len(sys.argv) > 2:
    words = [re.sub(r"[^a-z0-9]", "", l.split("\t")[-1].lower()) for f in sys.argv[2:] for l in open(f, encoding="utf-8").read().splitlines()[1:]]
    if not words: sys.exit("no words to compare: for a silent reference with captions write them into 'caption words.txt' (a heading line, then number, tab, start, tab, end, tab, word)")
    common = set("hundred still year years whole once later change earlier needed ".split()) | set("the a an and or of to in on is are was were be it its that this these they them their you your we our he she his her with for as at by from not no so but if then than now all one two every very just more most can will has have had do does did what who how when where which there here into over under out up down about only also first last new next each other same way make made take get go see say said".split())
    subject = {w for w in words if len(w) > 3 and w not in common}
    for name in ("CATALOGUE.txt", "SHEET.txt", "LOOK.md", "flow.json", "design.json"):
        p = os.path.join(folder, name)
        if not os.path.isfile(p): print(name, ": missing"); continue
        hit = sorted(subject & set(re.findall(r"[a-z0-9]+", open(p, encoding="utf-8").read().lower())))
        print(f"{name}: {len(hit)} words of the reference in it: {' '.join(hit)}" if hit else f"{name}: none of the reference's words")
    print("Read each hit: a plain English word may stay; a word of the reference's SUBJECT may not.")
