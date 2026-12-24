# The eight notes on every run.  python ".../fix.py" [notes=line,big,...] a1 a2 ...
import os, sys, json, re, shutil, time, subprocess, collections
from concurrent.futures import ThreadPoolExecutor
H = os.path.relpath(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/"); sys.path.insert(0, H); sys.path.insert(0, "tools")
from runner import *
NOTES = ["line", "big", "slow", "move", "early", "simple", "arrow", "warm"]
FIXER = "You change one video by editing its data files. You have no tools. Do exactly what the user's note asks and nothing else: every row and value the note does not touch stays exactly as it is."
PROTOCOL = """Answer with exactly ONE of these, nothing before or after:
A) the changed file(s), WHOLE, each under its heading line `//== TABLE` or `//== LOOK` with its `const ... = ...;` (only the files you changed)
B) TIMING {"from_line": n, "to_line": n, "factor": x}     only when the note is about how fast the narrator speaks (factor 1.25 = a quarter slower). Code moves every second of the picture by itself.
C) NEEDS DRAWING: what must be drawn that no part in the catalogue and no kind of row can show
D) ASK: one short question, only when you cannot know what the user wants
E) UNCHANGED"""
def lines_text(T): return "\n".join(f"{i+1}. {l['s']:.1f}-{l['e']:.1f} {l['text']}" for i, l in enumerate(T["lines"]))
def files_of(name):
    R = f"{H}/runs/{name}"; way = RUNS[name][0]
    return {h: rd(f"{R}/{h.lower()}.js") for h in heads(way)}, way, R
def catalogue(B, way):
    c = re.findall(r"^\s*//\s*PART\b.*$", B[heads(way)[2]], re.M)
    return "\n".join(x.strip() for x in c) or "(no catalogue)"
def fixed_doc(): return FORM_FIXED[FORM_FIXED.index("ROWS of the TABLE"):]
def context(name, B, way, T):
    doc = f"\n# What the rows mean (the app's player)\n{fixed_doc()}\n" if way == "c" else ""
    order = rd(f"{subj(name)}/ORDER.md"); parts = order[order.index("The parts, and their names"):]
    return (f"# What this video is (from its order)\n{parts}\n# The narrator (line. seconds text)\n{lines_text(T)}\n\n# The parts that can be drawn (catalogue)\n{catalogue(B, way)}\n{doc}\n"
            f"# File LOOK\n//== LOOK\n{B['LOOK']}\n# File TABLE\n//== TABLE\n{B['TABLE']}")
def on_screen(res, sec):
    f = min(res["boxes"], key=lambda f: abs(f["t"] - sec))
    return f"# What is on the screen at second {sec} (screen is 1080 wide, 1920 high; box = left, top, right, bottom)\n" + "\n".join(f"{k}: {b}" for k, b in f["ids"].items() if b) + f"\nwords on screen: {f['texts']}"
def times_for(note, sub, F, fac=None):
    T = json.loads(rd(f"{sub}/times.json"))
    if note == "line":
        L = rd(f"{sub}/script.txt").splitlines(); L = [x for x in L if x.strip()]; L[11] = json.loads(rd(f"{sub}/subject.json"))["new12"]
        wr(f"{F}/script.txt", "\n".join(L) + "\n"); node(f"{KITDIR}/kit/film.mjs", "times", F); return f"{F}/times.json"
    if fac:
        a, b, K = T["lines"][fac["from_line"] - 1]["s"], T["lines"][fac["to_line"] - 1]["e"], float(fac["factor"])
        warp = lambda t: t if t <= a else a + (t - a) * K if t <= b else t + (b - a) * (K - 1)
        for o in T["lines"] + T["words"]: o["s"], o["e"] = round(warp(o["s"]), 3), round(warp(o["e"]), 3)
        T["length"] = round(warp(T["length"]), 2)
    wr(f"{F}/times.json", json.dumps(T)); return f"{F}/times.json"
def parse(t):
    s = re.sub(r"^```[a-zA-Z]*[ \t]*$", "", t or "", flags=re.M).strip()
    s = re.sub(r"^\(?[A-E]\s*(?:\)|\.|:|$|(?=TIMING|NEEDS|ASK|UNCHANGED)|\s+(?=TIMING|NEEDS|ASK|UNCHANGED|\{))\s*", "", s) if not s.startswith("//") else s
    if s == "": s = "UNCHANGED"
    B = blocks(s, "a"); B = {k: v for k, v in B.items() if k in ("TABLE", "LOOK")}
    if B: return "files", B
    m = re.search(r"(?:TIMING\s*|^)(\{[^{}]*from_line.*?\})", s, re.S)
    if m:
        try: return "timing", json.loads(m.group(1))
        except ValueError: pass
    for k, v in (("NEEDS DRAWING", "drawing"), ("ASK:", "ask"), ("UNCHANGED", "unchanged")):
        if s.upper().startswith(k): return v, s[len(k):].lstrip(": ")
    if s.rstrip().endswith("?") and len(s) < 400: return "ask", s
    return "bad", s[:200]
def keep_notes(old, new):
    """the comment lines above `const TABLE` / `const LOOK_SHEET` stay, whatever the worker sent back"""
    head = old[:old.index("const ")]; body = new[new.index("const "):] if "const " in new else new
    return head + body
def jsonrows(t):
    m = re.search(r"\[.*\]", t or "", re.S)
    try: return json.loads(m.group(0)) if m else None
    except ValueError: return None
def add_rows(table, rows):
    """code puts the new rows at the end of the table's list"""
    m = re.search(r"const\s+TABLE\s*=\s*", table); v, end = json.JSONDecoder().raw_decode(table, m.end())
    (v["rows"] if isinstance(v, dict) else v).extend(rows)
    return table[:m.end()] + json.dumps(v, ensure_ascii=False) + table[end:]
def key(f): return (f["type"], f["id"])
def new_faults(F, base): old = collections.Counter(map(key, base)); return [f for f in F if f["type"] == "FORM" or (old[key(f)] == 0)]

def fix(note, name):
    B, way, R = files_of(name); sub = subj(name); S = subject(name); F = f"{H}/fixes/{note}/{name}"; shutil.rmtree(F, ignore_errors=True); os.makedirs(F + "/raw")
    T = json.loads(rd(f"{sub}/times.json")); before = json.loads(rd(f"{R}/video.check.json"))
    out = {"name": name, "note": note, "who": "", "answers": [], "retries": 0}
    n0 = sum(1 for _ in open(f"{R}/ledger.jsonl", encoding="utf-8")) if False else 0
    times = f"{sub}/times.json"; base_res = before; base_T = T
    if note == "line":
        times = times_for("line", sub, F); base_T = json.loads(rd(times))
        base_res = check(join(f"{F}/base", B, way), sub, times)
        said = f"The narrator's line 12 was changed from \"{T['lines'][11]['text']}\" to \"{S['new12']}\". The voice seconds moved; code follows them by itself. Change only what no longer fits the new sentence."
        broken = [f for f in base_res["faults"] if f["type"] == "RUN"]
        if broken: said += "\nWith the new sentence the video no longer runs: " + fault_lines(broken, 4)
    else: said = f"The user's note about the video: \"{S['notes'][note]}\""
    extra = "\n\n" + on_screen(before, S["move_at"]) if note == "move" else ""
    prompt = f"{context(name, B, way, base_T)}{extra}\n\n# The note\n{said}\n\n{PROTOCOL}"
    calls = []
    def haiku(p, tag):
        r = call(F, f"fix:{tag}", "haiku", p, f"{F}/raw/{tag}.txt", system=FIXER, effort="low", timeout=600); calls.append(r); return r["text"]
    kind, got = parse(haiku(prompt, "1")); out["answers"].append(kind)
    if kind == "ask":
        out["question"] = got[:200]
        reply = {"warm": "Just make the colours warmer. Change nothing else."}.get(note, "Do what you think I mean, and only that.")
        prompt += f"\n\n# You asked\n{got[:300]}\n# The user answered\n{reply}"
        kind, got = parse(haiku(prompt, "1b")); out["answers"].append(kind)
    new = dict(B); video = None; res = None
    if kind == "files":
        for attempt in range(3):
            cand = dict(B, **{k: keep_notes(B[k], v) for k, v in got.items()}) if kind == "files" else B
            faults, res_ = all_faults(f"{F}/try{attempt}", cand, way, sub, times if note == "line" else None)
            bad = new_faults(faults, before["faults"]) if kind == "files" else [{"type": "FORM", "id": "answer", "msg": "your answer was not one of A to E"}]
            if not bad: new = cand; break
            out["faults_named"] = out.get("faults_named", []) + [f"{f['type']}: {f['msg']}"[:200] for f in bad[:3]]
            if attempt == 2: new = cand if res_ is not None and res_.get("boxes") else B; out["gave_up"] = res_ is None or not res_.get("boxes"); break
            out["retries"] += 1
            last = "".join(f"//== {k}\n{v}" for k, v in got.items()) if kind == "files" else str(got)
            kind, got = parse(haiku(prompt + f"\n\n# Your last answer\n{last}\n# Code checked it and found\n- {fault_lines(bad, 6)}\nRepair only that. Answer as before (A: the whole changed file(s)).", f"r{attempt+1}")); out["answers"].append(kind)
        out["who"] = "haiku " + "+".join(k.lower() for k in B if new[k] != B[k]) if new != B else "haiku (nothing changed)"
    elif kind == "timing":
        out["timing"] = got; times = times_for(note, sub, F, got); base_res = check(join(f"{F}/base", B, way), sub, times); out["who"] = "haiku reads, code moves seconds"
    elif kind == "drawing":
        out["needs"] = got[:300]; drawn = heads(way)[2]
        sp = (f"A user's note about a video: {said}\nA cheap editor says it needs something new drawn: {got[:300]}\nDraw ONLY that one new thing; change nothing else.\n\n# The narrator\n{lines_text(T)}\n\n# The drawing kit\n{CARD}\n"
              f"# The video's files (the {drawn} is for reading only; do not send it back)\n//== LOOK\n{B['LOOK']}\n//== TABLE\n{B['TABLE']}\n//== {drawn}\n{B[drawn]}\n" + (f"# The app's player (read only)\n{rd(f'{H}/player.js')}\n" if way == "c" else "") +
              f"\nAnswer with exactly two blocks:\n//== NEWPART\nnew code only, appended after the {drawn} block in the same scope (one `// PART name: ...` line and the drawing function; it may add itself to your objects so your player can draw it from a table row; do not call scene() and do not declare again any name that exists)\n//== ROWS\nonly the NEW table row(s) as a JSON list; code adds them to the end of the table (do not send the table back)")
        for attempt in range(2):
            r = call(F, "fix:sonnet-part", "sonnet", sp, f"{F}/raw/sonnet{attempt}.txt", system=WORKER, timeout=900); calls.append(r)
            g = blocks(r["text"], way); cand = dict(B)
            if "NEWPART" in g: cand[drawn] = B[drawn] + "\n" + g["NEWPART"]
            rows = jsonrows(g.get("ROWS"))
            if rows: cand["TABLE"] = add_rows(B["TABLE"], rows)
            faults, res_ = all_faults(f"{F}/try-s{attempt}", cand, way, sub); bad = new_faults(faults, before["faults"])
            if not bad and cand != B: new = cand; break
            out["retries"] += 1; out["faults_named"] = [f"{f['type']}: {f['msg']}"[:200] for f in bad[:3]]
            sp += f"\n\nYour last answer:\n//== NEWPART\n{g.get('NEWPART', '')}\n//== ROWS\n{g.get('ROWS', '')}\nCode found:\n- {fault_lines(bad, 6)}\nAnswer with both blocks again."
        out["who"] = "Sonnet, one new part"
    else: out["who"] = {"unchanged": "haiku (said: nothing to change)", "ask": "haiku asked again", "bad": "haiku (no usable answer)"}[kind]
    join(F, new, way); after = check(f"{F}/video.js", sub, times if (note == "line" or out.get("timing")) else None)
    out.update(dollars=round(sum(c["dollars"] for c in calls), 5), seconds=round(sum(c["seconds"] for c in calls), 1), calls=len(calls), sonnet_dollars=round(sum(c["dollars"] for c in calls if c["role"] == "fix:sonnet-part"), 5))
    out["new_faults"] = [f"{f['type']}: {f['msg']}"[:200] for f in new_faults(after["faults"], before["faults"])][:6]
    broken = note == "line" and any(f["type"] == "RUN" for f in base_res["faults"])
    out["old_table_broke"] = broken
    measure(out, note, S, base_T, before if broken or not base_res.get("frames") else base_res, after, upto=T["lines"][11]["s"] - .6 if broken else None)
    wr(f"{F}/fix.json", json.dumps(out, indent=1)); print(json.dumps({k: out.get(k) for k in ("name", "note", "who", "dollars", "seconds", "retries", "unasked_parts", "unasked_seconds", "did", "new_faults")}), flush=True)

def measure(out, note, S, T, a, b, upto=None):
    """a = the video as it was (with the new seconds, when they moved), b = after the fix. Compared once a second."""
    L = T["lines"]; win = lambda i, j: (L[i - 1]["s"] - .6, L[j - 1]["e"] + .6)
    scope = {"line": win(12, 12), "early": win(1, 4) if S["main"] == "compressor" else win(1, 12), "simple": win(2, 2)}.get(note)
    target = {"big": {S["main"]}, "move": {S["move_part"]}}.get(note, set())
    geo = collections.Counter(); col = collections.Counter(); secs = 0; words = 0
    for fa, fb, ha, hb, sa, sb in zip(a["boxes"], b["boxes"], a["frames"], b["frames"], a["sig"], b["sig"]):
        if upto and fa["t"] > upto: break
        inside = scope and scope[0] <= fa["t"] <= scope[1]
        if ha["h"] != hb["h"] and scope and not inside: secs += 1
        if sorted(fa["texts"]) != sorted(fb["texts"]) and not inside: words += 1
        for k in set(sa) | set(sb):
            x, y = fa["ids"].get(k), fb["ids"].get(k)
            moved = (x is None) != (y is None) or (x and y and max(abs(p - q) for p, q in zip(x, y)) > 6)
            if inside or k in target: continue
            if moved: geo[k] += 1
            elif sa.get(k) != sb.get(k): col[k] += 1
    # a part counts as changed when it differs in two looks or more
    changed = {k for k, n in geo.items() if n > 1} if note == "warm" else {k for k, n in (geo + col).items() if n > 1}
    out.update(unasked_parts=sorted(changed), unasked_seconds=secs, seconds_words_differ=words, looks=len(a["boxes"]))
    n = lambda r, lo, hi: sum(f["n"] for f in r["frames"] if lo <= f["t"] <= hi) / max(1, sum(1 for f in r["frames"] if lo <= f["t"] <= hi))
    did = {}
    if note == "big":
        x, y = a["compressor"], b["compressor"]; did = {"area_x": round(y.get("area", 0) / max(1, x.get("area", 1)), 2), "main_colours": y.get("main")}
    elif note == "move":
        d = [(fb["ids"][S["move_part"]][0] + fb["ids"][S["move_part"]][2] - fa["ids"][S["move_part"]][0] - fa["ids"][S["move_part"]][2]) / 2 for fa, fb in zip(a["boxes"], b["boxes"]) if fa["ids"].get(S["move_part"]) and fb["ids"].get(S["move_part"])]
        did = {"moved_x_at_23": next((round((fb["ids"][S["move_part"]][0] - fa["ids"][S["move_part"]][0])) for fa, fb in zip(a["boxes"], b["boxes"]) if abs(fa["t"] - S["move_at"]) <= .6 and fa["ids"].get(S["move_part"]) and fb["ids"].get(S["move_part"])), None), "mean_x": round(sum(d) / len(d)) if d else None}
    elif note == "simple": did = {"shapes_line2_x": round(n(b, *win(2, 2)) / max(1, n(a, *win(2, 2))), 2)}
    elif note == "arrow": did = {"shapes_x": round(n(b, 0, 999) / max(1, n(a, 0, 999)), 3), "seconds_with_more": sum(y["n"] > x["n"] for x, y in zip(a["frames"], b["frames"]))}
    out["did"] = did

if __name__ == "__main__":
    args = sys.argv[1:]; notes = NOTES
    if args and args[0].startswith("notes="): notes = args.pop(0)[6:].split(",")
    jobs = [(n, a) for a in args for n in notes]
    def safe_fix(j):
        try: fix(*j)
        except Exception as e:
            import traceback; print("FIX FAILED", j, repr(e), traceback.format_exc()[-600:], flush=True)
    with ThreadPoolExecutor(4) as pool: list(pool.map(safe_fix, jobs))
