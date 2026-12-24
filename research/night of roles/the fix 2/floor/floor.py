"""THE FLOOR: the same seven tools for any design that is a page with a timeline. No word of any kind of video is in here.
  python "research/night of roles/design to film/floor/floor.py" JOB cut|lead|plan|call|draw|build|check|stills|film|fix|sum
JOB is a folder: design/ (design.json, LOOK.md, CATALOGUE.txt, SHEET.txt, PIECES.md), video/ (script.txt, facts.txt), out/."""
import os, sys, re, json, base64, time, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path[:0] = [os.path.join(APP, "tools"), os.path.join(APP, "engine"), os.path.join(APP, "research/night of roles/the stage")]
import role_run

def read(p, d=None):
    if not os.path.exists(p):
        if d is not None: return d
        raise SystemExit("missing " + p)
    with open(p, encoding="utf-8-sig") as h: return h.read()
def write(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as h: h.write(s if isinstance(s, str) else json.dumps(s, indent=1, ensure_ascii=False))
def jload(p, d=None):
    if not os.path.exists(p) and d is not None: return d
    return json.loads(read(p))

class Job:
    def __init__(s, path):
        s.p = os.path.abspath(path); path = s.p; s.design = jload(f"{path}/design/design.json"); s.out = f"{path}/out"; s.run = f"{path}/out/run"; os.makedirs(s.run, exist_ok=True)
    def d(s, n, default=""): return read(f"{s.p}/design/{n}", default)
    def o(s, n): return f"{s.out}/{n}"

def model_call(job, role, model, prompt, out, **kw):
    r = role_run.call(job.run, role, model, prompt, out, **kw)
    print(f"  {role}: {'ok' if r['ok'] else 'FAILED ' + r['error']}  ${r['dollars']:.4f}  {r['seconds']} s", flush=True)
    if not r["ok"]: raise SystemExit("model call failed")
    return r["text"]
def json_of(text):
    t = text.strip(); i = min([x for x in (t.find("{"), t.find("[")) if x >= 0] or [-1])
    if i < 0: raise ValueError("no JSON")
    return json.JSONDecoder().raw_decode(t[i:])[0]

# ---------- 1. cut: a script into numbered words with seconds ----------
def cut(job, rate=2.6):
    text = read(f"{job.p}/video/script.txt"); toks = text.split(); n = len(toks)
    pause = lambda w: .45 if re.search(r"[.!?]$", w) else .18 if re.search(r"[,:;]$", w) else 0
    speak = [max(.16, len(re.sub(r"\W", "", w)) * .055 + .12) for w in toks]
    total = n / rate; scale = (total - sum(pause(w) for w in toks[:-1])) / sum(speak)
    t = .15; words = []
    for i, w in enumerate(toks):
        e = t + speak[i] * scale; words.append({"i": i, "w": w, "s": round(t, 2), "e": round(e, 2)}); t = e + pause(w)
    write(job.o("words.json"), {"words": words, "length": round(words[-1]["e"] + 1.8, 2)})
    print(f"{n} words, {words[-1]['e']:.1f} s of speech")

def numbered(words): return " ".join(f"{w['i']}:{w['w']}" + (f" |{words[k+1]['s']-w['e']:.1f}|" if k + 1 < len(words) and words[k+1]['s'] - w['e'] > .3 else "") for k, w in enumerate(words))
def timed(words):
    out, cur = [], []
    for w in words:
        cur.append(f"{w['i']}:{w['w']}")
        if re.search(r"[.!?:]$", w["w"]) or w is words[-1]: out.append(f"[{words[int(cur[0].split(':')[0])]['s']:.1f} s] " + " ".join(cur)); cur = []
    return "\n".join(out)

# ---------- the catalogue ----------
def catalogue(job):
    A, top = {}, False
    for line in job.d("CATALOGUE.txt").splitlines():
        l = line.strip()
        if l in ("SCENES", "TOPS"): top = l == "TOPS"; continue
        m = re.match(r"^([^#\-][^-]*?) - (.+)$", l)
        if not m or "|" not in l: continue
        parts = [x.strip() for x in m.group(2).split("|")]; f = dict()
        for x in parts[1:]:
            k, _, v = x.partition(":"); f[k.strip().lower()] = v.strip()
        A[m.group(1).strip()] = {"top": top or "on" in f, "takes": f.get("takes over", "any"), "leaves": f.get("leaves", "same"), "drawn": "not drawn" not in l, "line": l}
    return A

# ---------- the leader ----------
def lead(job):
    W = jload(job.o("words.json"))["words"]; D = job.design
    facts = read(f"{job.p}/video/facts.txt", "")
    p = f"""You lead ONE short video. You plan it once. Cheap workers set the details and code does every size, place and second; you never write one.
THE CATALOGUE (call only these names, never one marked `not drawn`):
{job.d('CATALOGUE.txt')}
THE PLANNING RULES OF THIS KIND:
{job.d('SHEET.txt')}
THE FORM OF YOUR PLAN. Nothing else, no sentences around it:
{chr(10).join(D['plan_head'])}
then one line a call, in the order of the first word:
Name first last | target | settings | idea in at most 6 words
(first and last are word numbers. A line that lies on top of another call and owns no words starts with `+ `. Empty parts stay empty between their bars.)
last line: missing: <what the catalogue cannot do for this script, or nothing>
Every word lies in exactly one line without `+`. What a call takes over must be what the call before it leaves. {D.get('lead_rules', '')}
THE FACTS given by the user (use only these):
{facts or '(none)'}
THE WORDS OF THIS VIDEO, numbered, |x| is a pause in seconds:
{numbered(W)}
Check your plan against every rule before you give it."""
    t = model_call(job, "leader", D.get("leader", "opus"), p, job.o("plan.txt"), think=False, timeout=600)
    print(t)

# ---------- 2. plan check ----------
def parse_plan(job):
    head, calls, facts = {}, [], []
    for raw in read(job.o("plan.txt")).splitlines():
        l = raw.strip().strip("`")
        if not l: continue
        m = re.match(r"^(\+\s*)?(.+?)\s+(\d+)\s*[-\s]\s*(\d+)\s*(\|.*)?$", l)
        if m and (m.group(5) is not None):
            f = [x.strip() for x in m.group(5).split("|")[1:]] + ["", "", ""]
            calls.append({"top": bool(m.group(1)), "name": m.group(2).strip(), "first": int(m.group(3)), "last": int(m.group(4)), "target": f[0], "settings_text": f[1], "idea": f[2]}); continue
        k, sep, v = l.partition(":")
        if sep and k.strip().lower() == "fact": facts.append([x.strip() for x in v.split("|")])
        elif sep: k = k.strip().lower(); head[k] = head[k] + " ;; " + v.strip() if k in head else v.strip()
    for n, c in enumerate(calls): c["n"] = n + 1
    return head, calls, facts
def alts(s): return [a.strip() for a in re.split(r",| or ", s) if a.strip() and "paint" not in a]
def plan_faults(job):
    W = jload(job.o("words.json"))["words"]; A = catalogue(job); head, calls, _ = parse_plan(job); bad = []; nxt = 0; state = "empty"
    for c in calls:
        a = A.get(c["name"])
        if not a: bad.append(f"line {c['n']}: '{c['name']}' is not in the catalogue"); continue
        if not a["drawn"]: bad.append(f"line {c['n']}: '{c['name']}' is not drawn")
        if not (0 <= c["first"] <= c["last"] < len(W)): bad.append(f"line {c['n']}: word numbers {c['first']} {c['last']} are outside the text"); continue
        if a["top"] or c["top"]: c["top"] = True; continue
        if c["first"] != nxt: bad.append(f"line {c['n']}: starts at word {c['first']}, but word {nxt} comes next")
        nxt = c["last"] + 1
        takes = alts(a["takes"])
        if not ("any" in takes or state == "any" or state in takes or any(x.split()[0] == state.split()[0] for x in takes if x)) and c["n"] > 1:
            bad.append(f"line {c['n']}: '{c['name']}' takes over {a['takes']}, but the line before leaves '{state}'")
        lv = a["leaves"]
        if not lv.startswith("same"): state = alts(lv)[0] if alts(lv) else lv
    if nxt != len(W): bad.append(f"words {nxt} to {len(W)-1} are in no line")
    return bad
def plan(job, repair=True):
    bad = plan_faults(job); print("plan faults:", bad or "none")
    if bad and repair:
        p = f"""You wrote this plan and code found faults in it. Mend ONLY what the faults name and give the whole plan again in the same form, nothing else.
FAULTS:\n{chr(10).join(bad)}\nTHE CATALOGUE:\n{job.d('CATALOGUE.txt')}\nTHE PLAN:\n{read(job.o('plan.txt'))}\nTHE WORDS:\n{numbered(jload(job.o('words.json'))['words'])}"""
        shutil.copy(job.o("plan.txt"), job.o("plan first try.txt"))
        model_call(job, "leader repair", job.design.get("leader", "opus"), p, job.o("plan.txt"), timeout=600)
        bad = plan_faults(job); print("plan faults after one repair:", bad or "none")
    write(job.o("plan faults.json"), bad)

# ---------- 3. call: the agents the plan names, side by side, each with only its lines ----------
def ids_of(job):
    return [f.split("|")[0].strip() for f in read(f"{job.p}/video/facts.txt", "").splitlines() if "|" in f]
def field_fault(kind, v, c, ids):
    if isinstance(kind, list): return None if v in kind else f"must be one of {kind}"
    if kind == "text": return None if isinstance(v, str) else "must be text"
    if kind == "word": return None if isinstance(v, int) and c["first"] <= v <= c["last"] else f"must be a word number from {c['first']} to {c['last']}"
    if kind == "id": return None if v in ids else f"must be one of the ids {ids}"
    if kind == "ids": return None if isinstance(v, list) and all(x in ids for x in v) else f"must be a list of ids out of {ids}"
    if kind == "words_by_name": return None if isinstance(v, dict) and all(isinstance(x, int) for x in v.values()) and (not ids or all(k in ids for k in v)) else f"must be an object with keys out of {ids} and word numbers as values"
    if kind == "by_name": return None if isinstance(v, dict) else "must be an object"
    if kind == "list": return None if isinstance(v, list) else "must be a list"
    return None
def number(v):                                                  # "12" and "12:word" are the number 12
    if isinstance(v, str) and re.match(r"^\s*\d+\s*(:.*)?$", v): return int(v.split(":")[0])
    if isinstance(v, dict): return {k: number(x) for k, x in v.items()}
    return v
def by_word(v, c, W):                                           # a worker that answers the word itself means its number
    norm = lambda x: re.sub(r"[^\w%]", "", str(x).lower())
    if isinstance(v, str):
        hit = [i for i in range(c["first"], c["last"] + 1) if norm(W[i]["w"]) == norm(v)]
        return hit[0] if hit else v
    if isinstance(v, dict): return {k: by_word(x, c, W) for k, x in v.items()}
    return v
def plain_value(kind, c, ids):
    if isinstance(kind, list): return kind[0]
    return {"text": "", "word": c["first"], "id": ids[0] if ids else "", "ids": [], "words_by_name": {}, "by_name": {}, "list": []}.get(kind, "")
def order_of(job, c, W, head):
    ws = " ".join(f"{i}:{W[i]['w']}" for i in range(c["first"], c["last"] + 1))
    return (f"call {c['n']}: {c['name']} | words {c['first']} to {c['last']} | target: {c['target'] or '-'} | leader's settings: {c['settings_text'] or '-'} | idea: {c['idea'] or '-'}\n"
            f"its words: {ws}")
def shared(job, head):
    facts = read(f"{job.p}/video/facts.txt", "")
    return "FOR THE WHOLE VIDEO:\n" + "\n".join(f"{k}: {v}" for k, v in head.items()) + (f"\nFACTS (id | ...):\n{facts}" if facts else "")
def ask_row(job, role, model, text, c, give, ids, pre, n_try=3, W=None):
    """one worker, one line of the plan; code checks the closed fields and names faults, at most two retries"""
    keys = ", ".join(f'"{k}": {("one of " + str(v)) if isinstance(v, list) else v}' for k, v in give.items())
    p = f"{text}\nAnswer with ONE JSON object with exactly these fields: {{{keys}}}\n\n{pre}"
    got, faults = {}, []
    for n in range(n_try):
        t = model_call(job, role, model, p + (f"\n\nYOUR LAST ANSWER WAS REFUSED:\n{json.dumps(got)}\nFAULTS: {'; '.join(faults)}" if faults else ""), None, effort="low")
        try: got = json_of(t); got = got[0] if isinstance(got, list) else got
        except ValueError: got = {}
        for k, kind in give.items():
            if k in got and kind in ("word", "words_by_name"): got[k] = number(got[k]); got[k] = by_word(got[k], c, W) if W else got[k]
        faults = [f"{k} {m}" for k, kind in give.items() for m in [field_fault(kind, got.get(k), c, ids) if k in got else "is missing"] if m]
        if not faults: return got, 0
        with open(os.path.join(job.run, "refused.txt"), "a", encoding="utf-8") as h: h.write(f"{role} call {c['n']}: {'; '.join(faults)} | answered {json.dumps(got, ensure_ascii=False)[:300]}\n")
    for k, kind in give.items():
        if field_fault(kind, got.get(k), c, ids) or k not in got: got[k] = plain_value(kind, c, ids)
    return got, len(faults)
def call(job):
    from concurrent.futures import ThreadPoolExecutor
    W = jload(job.o("words.json"))["words"]; head, calls, _ = parse_plan(job); ids = ids_of(job); settings, rows, mended = {}, {}, []
    for crew in job.design["crew"]:
        if crew.get("each", "line") == "line":
            job_of = lambda c: crew["jobs"].get(c["name"]) or crew["jobs"].get("*")
            todo = [c for c in calls if job_of(c)]
            def one(c):
                j = job_of(c)
                return c["n"], ask_row(job, crew["name"], crew.get("model", "haiku"), crew.get("common", "") + "\n" + j["text"], c, j["give"], ids, shared(job, head) + "\nYOUR LINE:\n" + order_of(job, c, W, head), W=W)
            with ThreadPoolExecutor(6) as pool:
                for n, (row, bad) in pool.map(one, todo):
                    settings[str(n)] = {**settings.get(str(n), {}), **row}
                    if bad: mended.append(f"call {n}: {bad} fields set plain by code")
        else:                                                           # one worker for the whole video: one row a line
            todo = [c for c in calls if c["name"] in crew.get("lines", [x["name"] for x in calls])]
            give = crew["give"]; keys = ", ".join(f'"{k}": {("one of " + str(v)) if isinstance(v, list) else v}' for k, v in give.items())
            p = f"{crew['text']}\nAnswer with a JSON list, one object for EVERY call below, each: {{\"call\": number, {keys}}}\n\n{shared(job, head)}\nTHE CALLS:\n" + "\n".join(order_of(job, c, W, head) for c in todo)
            got, faults = [], []
            for n in range(3):
                t = model_call(job, crew["name"], crew.get("model", "haiku"), p + (f"\n\nYOUR LAST ANSWER WAS REFUSED. FAULTS: {'; '.join(faults)}" if faults else ""), None, effort="low")
                try: got = json_of(t)
                except ValueError: got = []
                by = {r.get("call"): r for r in got if isinstance(r, dict)}
                faults = [f"call {c['n']}: {k} {field_fault(kind, by[c['n']].get(k), c, ids)}" for c in todo if c["n"] in by for k, kind in give.items() if field_fault(kind, by[c['n']].get(k), c, ids)]
                faults += [f"call {c['n']} has no row" for c in todo if c["n"] not in by]
                if not faults: break
            by = {r.get("call"): r for r in got if isinstance(r, dict)}
            for c in todo:
                r = by.get(c["n"], {})
                for k, kind in give.items():
                    if k not in r or field_fault(kind, r[k], c, ids): r[k] = plain_value(kind, c, ids)
                rows[str(c["n"])] = {**rows.get(str(c["n"]), {}), **r}
            if faults: mended.append(f"{crew['name']}: {len(faults)} faults mended by code")
    if job.design.get("reviewer"):
        rv = job.design["reviewer"]
        p = (f"{rv['text']}\nAnswer with only a JSON list of faults: {{\"call\": number, \"field\": name, \"right\": the correct value}}. No faults: [].\n\n{shared(job, head)}\nTHE ORDERS:\n" + "\n".join(order_of(job, c, W, head) for c in calls)
             + "\nTHE TABLE:\n" + "\n".join(f"call {n}: {json.dumps(r, ensure_ascii=False)}" for n, r in settings.items()) + "\nTHE SMALL LETTERS:\n" + "\n".join(f"call {n}: {json.dumps(r, ensure_ascii=False)}" for n, r in rows.items()))
        t = model_call(job, "reviewer", rv.get("model", "haiku"), p, job.o("review.json"), effort="low")
        try: marks = json_of(t)
        except ValueError: marks = []
        used = 0
        for m in marks if isinstance(marks, list) else []:
            n = str(m.get("call")); c = next((x for x in calls if x["n"] == m.get("call")), None); field = m.get("field")
            if not c: continue
            for crew in job.design["crew"]:
                give = (crew["jobs"].get(c["name"]) or crew["jobs"].get("*") or {}).get("give", {}) if crew.get("each", "line") == "line" else crew["give"]
                table = settings if crew.get("each", "line") == "line" else rows
                if field in give and n in table and not field_fault(give[field], m.get("right"), c, ids): table[n][field] = m.get("right"); used += 1; break
        print(f"reviewer: {len(marks)} marks, {used} laid in")
    write(job.o("tables.json"), {"settings": settings, "rows": rows, "mended": mended}); print("mended by code:", mended or "nothing")

# ---------- 4. draw: the pieces of a design, written ONCE, by one strong-enough call ----------
def draw_prompt(job, names):
    head, calls, _ = parse_plan(job); T = jload(job.o("tables.json")); W = jload(job.o("words.json"))
    ex = [{"n": c["n"], "name": c["name"], "first": c["first"], "last": c["last"], "target": c["target"], "idea": c["idea"], "settings": T["settings"].get(str(c["n"]), {}), "row": T["rows"].get(str(c["n"]), {})} for c in calls]
    return f"""You write ONE JavaScript file, the drawing PIECES of one kind of video. It is written once and then used by every video of the kind, so it takes everything from `call`, `kit.facts`, `kit.head` and `kit.assets`: no subject, name, number or word of this example video may be typed into the file.
{read(os.path.join(HERE, 'PIECE FORM.md'))}
THE LOOK OF THIS KIND:
{job.d('LOOK.md')}
THE PIECES TO WRITE (write every one of these names into PIECES, plus what PIECES.always needs): {', '.join(names)}
THEIR CATALOGUE LINES:
{chr(10).join(a['line'] for n, a in catalogue(job).items() if n in names)}
WHAT THE DESIGNER SAID ABOUT THE PIECES:
{job.d('PIECES.md')}
{job.design.get('draw_note', '')}
THE PAGE'S DATA IN THE FIRST VIDEO (an example of the form only; other videos differ in every value):
kit.length = {W['length']}
kit.words = {json.dumps(W['words'][:6])} ... ({len(W['words'])} words)
kit.head = {json.dumps(head, ensure_ascii=False)}
kit.facts = {json.dumps([l for l in read(job.p + '/video/facts.txt', '').splitlines() if l], ensure_ascii=False)}
kit.assets = {job.design.get('assets_note', '{}')}
kit.calls = {json.dumps(ex, ensure_ascii=False)}
Answer with only the JavaScript file, no fences, no remarks."""
def clean_js(t):
    t = t.strip()
    if t.startswith("```"): t = t.split("\n", 1)[1]
    if t.rstrip().endswith("```"): t = t.rstrip()[:-3]
    return t
def draw(job, repair_note=None):
    head, calls, _ = parse_plan(job); names = list(dict.fromkeys(c["name"] for c in calls))
    pj = f"{job.p}/pieces.js"
    if repair_note:
        shutil.copy(pj, job.o(f"pieces before repair {int(time.time())}.js"))
        p = draw_prompt(job, names) + f"\n\nTHE FILE YOU WROTE BEFORE:\n{read(pj)}\n\nWHAT IS WRONG WITH IT, measured on every frame or seen in stills. Mend these and keep the rest as it is. Give the whole file again.\n{repair_note}"
        role = "pieces repair"
    else: p, role = draw_prompt(job, names), "pieces"
    write(job.o("pieces prompt.txt"), p)
    t = model_call(job, role, "sonnet", p, job.o("pieces answer.js"), think=False, timeout=900)
    write(pj, clean_js(t))

# ---------- 5. build: tables + pieces + sheet of the look -> one page ----------
def build(job, fixes=(), words=None, out="page.html", drawings=None, kinds=""):
    W = words or jload(job.o("words.json")); head, calls, facts = parse_plan(job); T = jload(job.o("tables.json")); D = job.design
    for c in calls:
        c["settings"] = T["settings"].get(str(c["n"]), {}); c["row"] = T["rows"].get(str(c["n"]), {})
        c["t0"] = W["words"][c["first"]]["s"]; c["t1"] = W["words"][c["last"]]["e"]
    assets = {k: jload(os.path.join(APP, v) if not os.path.exists(f"{job.p}/{v}") else f"{job.p}/{v}") for k, v in D.get("assets", {}).items()}
    if drawings: assets["drawings"] = {**assets.get("drawings", {}), **drawings}
    fact_rows = [[x.strip() for x in l.split("|")] for l in read(f"{job.p}/video/facts.txt", "").splitlines() if "|" in l]
    data = {"frame": D["frame"], "fps": D.get("fps", 30), "look": D.get("colours", {}), "font": D.get("font", "sans-serif"), "words": W["words"], "length": W["length"],
            "facts": fact_rows, "head": head, "assets": assets, "rows": T["rows"], "calls": calls, "fixes": list(fixes)}
    html = ("<!doctype html><meta charset='utf-8'><style>html,body{margin:0;background:#000}canvas{width:100%}</style>"
            f"<canvas width='{D['frame'][0]}' height='{D['frame'][1]}'></canvas>\n<script>window.onerror=(m,s,l)=>{{window.__error=(window.__error||'')+m+' line '+l+'; '}}</script>\n"
            f"<script>{read(os.path.join(HERE, 'page.js'))}</script>\n<script>\n{read(job.p + '/pieces.js')}\n</script>\n<script>\n{kinds}\n</script>\n"
            f"<script>window.__DATA={json.dumps(data, ensure_ascii=False).replace('</', '<' + chr(92) + '/')};document.fonts.ready.then(()=>{{}});FLOOR.start(__DATA,document.querySelector('canvas'));</script>")
    write(job.o(out), html); return job.o(out)

# ---------- 6. check: every frame ----------
def shot(job, args, what, seconds=900):
    import safe, programs
    with safe.heavy("design to film: " + what):
        p = programs.run(["node", os.path.join(HERE, "shot.mjs"), job.o("page.html")] + args, seconds, what)
    if p.returncode: print(p.stderr[-2000:]); return p.stderr[-2000:]
    return ""
def check(job):
    import numpy as np, pixels, stage_checks
    tj = job.o("trace.json"); err = shot(job, ["trace", tj], "trace")
    if err: write(job.o("faults.json"), {"PAGE": [[0, 0, err]]}); return
    R = jload(tj); frames = []; prev = None; W = jload(job.o("words.json"))["words"]; own = {"PAGE": [[0, 0, f] for f in R["faults"]], "JUMP": [], "FAINT": []}
    last = {}
    rgb = lambda c: [int(c[i:i+2], 16) for i in (1, 3, 5)] if isinstance(c, str) and re.match("^#[0-9a-fA-F]{6}$", c) else [255, 255, 255]
    for f in R["frames"]:
        img = np.frombuffer(base64.b64decode(f["img"]), np.uint8).reshape(R["sh"], R["sw"], 3); m = pixels.measure(img, prev); prev = img
        words = [{"txt": w["txt"], "full": w["txt"], "s": w["id"], "i": None, "tid": w["id"], "src": "type", "b": w["b"], "a": w["a"], "col": rgb(w["color"]), "vis": 1.0,
                  "seen": int(.4 * max(0, w["b"][2] - w["b"][0]) * max(0, w["b"][3] - w["b"][1]))} for w in f["words"]]
        each = []                                                              # a line of several words counts word by word
        for w in words:
            ps = w["txt"].split(); n = sum(len(x) + 1 for x in ps) or 1; x0, y0, x1, y1 = w["b"]; at = 0
            for x in ps:
                a, b = x0 + (x1 - x0) * at / n, x0 + (x1 - x0) * (at + len(x)) / n; at += len(x) + 1
                each.append({**w, "txt": x, "full": x, "b": [round(a), y0, round(b), y1]} if len(ps) > 1 else w)
        words = each
        frames.append({"t": f["t"], "words": words, "pic": None, "names": {}, **m})
        now = {}
        for x in f["things"] + f["words"]:
            if x["a"] < .6: continue
            b = x["b"]; c = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2); now[x["id"]] = c
            if x["id"] in last and (abs(c[0] - last[x["id"]][0]) > .3 * R["w"] or abs(c[1] - last[x["id"]][1]) > .22 * R["h"]): own["JUMP"].append([f["t"], f["t"], x["id"] + " jumps"])
        last = now
    tr = {"w": R["w"], "h": R["h"], "fps": 10, "kind": "page", "words": [{"w": w["w"], "s": w["s"], "e": w["e"]} for w in W], "screens": [], "frames": frames}
    stage_checks.T["TINY"] = job.design.get("least_letter", .016) * 1920 * .95      # the sheet of the look says both
    out = stage_checks.check(tr)
    if job.design.get("captions") == "whole line": out["TIMING"] = [x for x in out["TIMING"] if "before it is heard" not in x[2]]; out["DOUBLE"] = []      # captions repeat labels in these kinds
    out = {k: v for k, v in {**out, **own}.items() if v}
    write(job.o("faults.json"), out)
    for k, v in out.items():
        print(f"{k}: {len(v)}")
        for a, b, what in v[:8]: print(f"    {a}-{b}  {str(what)[:160]}")
    if not out: print("no faults")

# ---------- 7. film: stills, or one render, through the PC's one lock ----------
def stills(job, times=None, name="stills", cols=8, w=270):
    from PIL import Image, ImageDraw, ImageFont
    L = jload(job.o("words.json"))["length"]; times = times or [round(L * (i + .5) / 8, 2) for i in range(8)]
    d = job.o("stills/" + name); shutil.rmtree(d, True)
    if shot(job, ["stills", ",".join(map(str, times)), d, str(w)], "stills", 300): return
    ims = [Image.open(f"{d}/{f}") for f in sorted(os.listdir(d))]; wi, hi = ims[0].size; rows = -(-len(ims) // cols)
    S = Image.new("RGB", (cols * (wi + 4), rows * (hi + 4)), (90, 90, 90)); g = ImageDraw.Draw(S); f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 16)
    for i, im in enumerate(ims):
        x, y = (i % cols) * (wi + 4), (i // cols) * (hi + 4); S.paste(im, (x, y)); g.text((x + 4, y + 4), f"{times[i]}", font=f, fill=(255, 220, 0), stroke_width=2, stroke_fill=(0, 0, 0))
    S.save(job.o(name + ".png")); print("sheet", job.o(name + ".png"))
def film(job, out):
    t = time.time(); err = shot(job, ["film", job.o(out)], "film " + out, 900)
    if not err: print(f"film {job.o(out)} in {time.time() - t:.0f} s (with waiting)")

# ---------- a note from the user: one cheap worker turns it into one change of a table ----------
def fix(job, note):
    head, calls, _ = parse_plan(job); T = jload(job.o("tables.json")); W = jload(job.o("words.json"))["words"]
    rows = "\n".join(f"call {c['n']}: {c['name']} | words {c['first']}-{c['last']} \"{' '.join(W[i]['w'] for i in range(c['first'], c['last']+1))}\" | seconds {W[c['first']]['s']:.0f}-{W[c['last']]['e']:.0f} | target: {c['target']} | settings: {json.dumps(T['settings'].get(str(c['n']), {}), ensure_ascii=False)} | letters: {json.dumps(T['rows'].get(str(c['n']), {}), ensure_ascii=False)}" for c in calls)
    fields = json.dumps({"crew": [{"name": k.get("name"), "fields": k.get("give") or {n: j["give"] for n, j in k.get("jobs", {}).items()}} for k in job.design["crew"]]}, ensure_ascii=False)
    p = f"""A user watched a video and wrote one note. Turn it into the smallest change of the tables. You change only values that already exist as fields; you never write sizes, places or seconds.
THE NOTE: {note}
THE CALLS OF THIS VIDEO:\n{rows}\nTHE HEAD: {json.dumps(head, ensure_ascii=False)}\nTHE FIELDS AND THEIR ALLOWED VALUES: {fields}
Answer with only JSON: {{"changes": [{{"call": number, "table": "settings" or "letters", "field": name, "value": new value}}]}} or {{"cannot": "why no field can do it"}}"""
    t = model_call(job, "fix", "haiku", p, None, effort="low")
    got = json_of(t); print("fix:", json.dumps(got, ensure_ascii=False))
    if "cannot" not in got:
        shutil.copy(job.o("tables.json"), job.o("tables before fix.json"))
        for m in got.get("changes", []):
            tab = T["settings" if m.get("table") == "settings" else "rows"]; tab.setdefault(str(m["call"]), {})[m["field"]] = m["value"]
        write(job.o("tables.json"), T)
    write(job.o("fix answer.json"), {"note": note, "answer": got})

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); job = Job(sys.argv[1]); cmd = sys.argv[2]; rest = sys.argv[3:]
    if cmd == "cut": cut(job)
    elif cmd == "lead": lead(job)
    elif cmd == "plan": plan(job, "norepair" not in rest)
    elif cmd == "call": call(job)
    elif cmd == "draw": draw(job, read(rest[0]) if rest else None)
    elif cmd == "build": build(job)
    elif cmd == "check": check(job)
    elif cmd == "stills": stills(job, [float(x) for x in rest[1].split(",")] if len(rest) > 1 else None, rest[0] if rest else "stills")
    elif cmd == "film": film(job, rest[0])
    elif cmd == "fix": fix(job, rest[0])
    elif cmd == "sum": print(role_run.summary(job.run))
