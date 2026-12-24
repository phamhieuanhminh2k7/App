"""python run.py <spec> ...     spec = name:set:make[:manager model[:always|onfault]]  or  name:set:fix
set: A (Sonnet alone) B (Haiku alone) C D E (roles). Model calls only through tools/role_run.py. Specs run side by side."""
import os, sys, json, re, subprocess, threading, shutil, copy
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "tools")
from role_run import call
HERE = "research/workers by role/data story"
rd = lambda f: open(f, encoding="utf-8").read()
def wr(f, x):
    os.makedirs(os.path.dirname(f), exist_ok=True)
    with open(f, "w", encoding="utf-8", newline="\n") as h: h.write(x if isinstance(x, str) else json.dumps(x, ensure_ascii=False, indent=1))
ORDER = rd(f"{HERE}/ORDER.md"); NOTE = rd(f"{HERE}/FIX.md").strip()
CARD = rd("research/kinds by skill/data story/kit/CARD.md")
TABLE = 'Numbers are never typed into a picture: write a REFERENCE "series.year", series nor | chn | wrl, years 2011 2015 2019 2020 2025 (e.g. "nor.2015").'
F_LINES = 'THE LINES file: {"lines":[{"text":"...","s":0.3,"e":4.5}, ...]}  (s, e = start and end second of the line)'
F_NUMBER = '''THE HUGE NUMBER picture: {"kind":"number","value":"<reference>","unit":"%","note":"<up to 6 words>","say":"<the exact words of line 1 that say this number>"}
It is on screen from the start; "say" (never "on") makes it light up when said. The words are copied exactly from the line, e.g. "say":"ninety-seven".'''
F_NUMBER_NOSAY = 'THE HUGE NUMBER picture: {"kind":"number","value":"<reference>","unit":"%","note":"<up to 6 words>"}\nDo not write "say": another worker (timing) does that. Answer form: {"lines":[1],"picture":{...}}'
F_LINE = '''THE LINE CHART picture: {"kind":"line","hero":"nor","unit":"%","top":100,"ticks":[50,100],"stops":[{"year":2011},{"year":2015,"on":"<words>","keep":true}, ...]}
"stops" = the years where the pen stops, in order; the first stop is where the pen starts and has no "on". "on" = the exact words of a line, said while this chart stands, that say that year's value (the pen arrives on them). "keep":true leaves the number there.'''
F_COLS = '''THE COLUMNS picture: {"kind":"columns","unit":"%","bars":[{"name":"Norway","value":"<reference>","on":"<words>","hero":true},{"name":"China","value":"<reference>","on":"<words>"},{"name":"World","value":"<reference>","on":"<words>"}]}
Each bar rises on the exact words of the line that say ITS number, copied letter for letter. Only Norway has "hero":true.'''
F_TITLES = '''THE TITLES file: {"beats":[{"line":1,"title":"New cars in *Norway*","paper":"night"}, ...]}  one per line of the narration, in order.
"title": at most two lines of about 22 letters (break with \\n); words between *stars* get the strong colour, which belongs to Norway only. A title says what is seen NOW; it never tells a number before the voice has said it.
"paper": night, black, slate, cream or ice.'''
RULES = '''Words in "on"/"say" are copied exactly from the narrator's line (same spelling, same hyphens, without the full stop). If the same words are said twice while the picture stands, add "nth":2.'''
ALL_PICS = 'Answer form: {"pictures":{"1":{number},"2":{line chart},"3":"same",...}}  one entry per line of the narration.'
STORY_FORM = '''Answer with ONE JSON object and nothing else:
{"lines":[{"text":"...","s":0.3,"e":4.5}, ...], "story":{"source":"Our World in Data, from IEA","hero":"nor","beats":[{"line":1,"paper":"night","title":"...","picture":{...}}, {"line":2,"paper":"cream","title":"...","picture":{...}}, {"line":3,"paper":"cream","title":"...","picture":"same"}, ...]}}
One beat per line. "picture":"same" keeps the picture of the beat before; all its stops are written where the picture first stands.'''
WORKER = "You are one worker in a team that makes a data-story video by writing small data files. You have no tools. Answer with ONE JSON object in the exact form asked, nothing before or after it."
FACTS_BLOCK = "THE ONLY NUMBERS (percent of new cars sold that are electric):\nyear nor chn wrl\n2011 1.4 0.034 0.072\n2015 22 1.1 0.68\n2019 56 5 2.7\n2020 75 5.7 4.4\n2025 97 53 25\nNo other number may be said or shown. Never claim \"fully electric\"; this is cars SOLD, not cars on the road."
def pj(text): return json.loads(text[text.find("{"):text.rfind("}") + 1])
SEM = threading.Semaphore(7)      # at most 7 model programs at once on this PC
def limited(*a, **k):
    with SEM: return call(*a, **k)
def ask(stage, role, model, prompt, system=None):
    r = limited(stage, role, model, prompt, f"{stage}/answers/{role}.txt", system=system)
    if not r["ok"]: print("FAILED", stage, role, r["error"]); return None
    try: return pj(r["text"])
    except ValueError: print("unreadable", stage, role); return None
def check(folder):
    p = subprocess.run([sys.executable, f"{HERE}/check.py", folder], capture_output=True, text=True, encoding="utf-8")
    try: return json.loads(p.stdout)
    except ValueError: return [{"k": "crash", "t": p.stderr[-300:]}]
def fix_faults(joined):
    """what the note asked for, checked by code"""
    F = []; L = rd(f"{joined}/lines.json").lower(); S = rd(f"{joined}/story.json").lower()
    def f(t): F.append({"k": "note", "t": t})
    if re.search(r"2011|twenty[ -]eleven", L + S): f("2011 is still there")
    if not re.search(r"twenty[ -]two", L): f("the narrator does not say twenty-two")
    try: st = [s for b in json.loads(rd(f"{joined}/story.json")).get("beats", []) if isinstance(b.get("picture"), dict) and b["picture"].get("kind") == "line" for s in b["picture"].get("stops", [])]
    except Exception: st = []
    if not st or st[0].get("year") != 2015: f("the line chart does not start at 2015")
    return F

# ---------- the role sets: name -> (what it owns, the form it writes, the roles it reads) ----------
SETS = {
 "C": {"narrator": ("the narrator's words, all lines", F_LINES, []),
       "charts": ("all three pictures: the huge number, the line chart, the columns, with the words they move on", "\n".join([TABLE, F_NUMBER, F_LINE, F_COLS, RULES, ALL_PICS]), ["narrator"]),
       "titles": ("the title and paper of every line", F_TITLES, ["narrator"])},
 "D": {"narrator": ("the narrator's words, all lines", F_LINES, []),
       "number": ("ONLY the huge number picture of line 1", TABLE + "\n" + F_NUMBER_NOSAY, ["narrator"]),
       "linechart": ("ONLY the line chart", "\n".join([TABLE, F_LINE, 'Do not write any "on": another worker (timing) does that. Write the stops the narrator speaks of. Answer form: {"lines":[2,3],"picture":{...}}  lines = the narration lines during which this chart stands (see the sheet).']), ["narrator"]),
       "columns": ("ONLY the columns chart", "\n".join([TABLE, F_COLS, 'Do not write any "on": another worker (timing) does that. Answer form: {"lines":[4],"picture":{...}}']), ["narrator"]),
       "timing": ("ONLY on which spoken words things move", "\n".join([RULES, 'Read the narration. For every value it says, write which words bring it onto the screen. Answer form: {"moves":[{"picture":"number","ref":"nor.2025","words":"ninety-seven"},{"picture":"line","ref":"nor.2015","words":"twenty-two"},{"picture":"columns","ref":"chn.2025","words":"..."}]}  ref = series.year. The huge number is line 1; the line chart and the columns are on the lines the sheet says; words must be from those lines.']), ["narrator"]),
       "titles": ("ONLY the title and paper of every line", F_TITLES, ["narrator"])},
 "E": {"facts": ("what each line may claim", 'Choose what each line of the narration says. Answer form: {"lines":[{"line":1,"claim":"one plain sentence","refs":["nor.2025"]}],"never_say":["..."]}. Only references of the table. ' + TABLE, []),
       "narrator": ("the narrator's words, all lines, following the facts file", F_LINES, ["facts"]),
       "charts": ("all three pictures, from the facts and the narration", "\n".join([TABLE, F_NUMBER, F_LINE, F_COLS, RULES, ALL_PICS]), ["facts", "narrator"]),
       "titles": ("the title and paper of every line, fitting the pictures", F_TITLES, ["narrator", "charts"])},
}
def waves(S):
    done, W = set(), []
    while len(done) < len(S):
        w = [r for r, v in S.items() if r not in done and all(x in done for x in v[2])]; W.append(w); done |= set(w)
    return W
def role_prompt(S, role, files, extra=""):
    own, form, reads = S[role]
    p = f"YOUR ROLE: {role}. You own {own}. Nothing else.\n\n{form}\n"
    for x in reads: p += f"\nTHE FILE OF THE {x.upper()} (read it):\n{json.dumps(files.get(x), ensure_ascii=False)}\n"
    return p + extra
def join(kind, files, folder):
    lines = (files.get("narrator") or {}).get("lines") or []
    wr(f"{folder}/lines.json", {"lines": lines}); T, P = {}, {}
    try:
        for b in (files.get("titles") or {}).get("beats", []): T[b.get("line")] = b
        if kind in "CEFG": P = {int(k): v for k, v in ((files.get("charts") or {}).get("pictures") or {}).items()}
        else:
            moves = (files.get("timing") or {}).get("moves", [])
            word = lambda pic, ref: next((m.get("words") for m in moves if m.get("picture") == pic and m.get("ref") == ref), None)
            for role, pic in (("number", "number"), ("linechart", "line"), ("columns", "columns")):
                f = files.get(role) or {}; p = copy.deepcopy(f.get("picture")); ln = [int(x) for x in f.get("lines", [])]
                if not p or not ln: continue
                if pic == "number" and word(pic, p.get("value")): p["say"] = word(pic, p.get("value"))
                for k, s in enumerate(p.get("stops", [])):
                    if k and word(pic, f"nor.{s.get('year')}"): s["on"] = word(pic, f"nor.{s.get('year')}")
                for b in p.get("bars", []):
                    if word(pic, b.get("value")): b["on"] = word(pic, b.get("value"))
                for k, n in enumerate(ln): P[n] = p if k == 0 else "same"
    except Exception as e: print("join", type(e).__name__, e)
    beats = []
    for n in range(1, len(lines) + 1):
        b = {"line": n, "paper": T.get(n, {}).get("paper", "night"), "title": T.get(n, {}).get("title", "")}
        if n in P: b["picture"] = P[n]
        beats.append(b)
    wr(f"{folder}/story.json", {"source": "Our World in Data, from IEA", "hero": "nor", "beats": beats})
def owner(kind, fault, folder):
    """which role a fault goes to (code only)"""
    t = fault["t"]; k = fault["k"]
    def pic_role(name): return "charts" if kind in "CEFG" else {"number": "number", "line": "linechart", "columns": "columns"}.get(name, "number")
    if k in ("lines", "claim") or re.match(r"line \d", t): return "narrator"
    if "title" in t: return "titles"
    # a bar or a stop that waits for a number nobody says is the narrator's fault, not the chart's (kinds F, G)
    if kind in "FG" and ('"on"' in t or k == "sync"):
        try:
            from said import spoken
            st = json.load(open(f"{folder}/story.json", encoding="utf-8")); L = json.load(open(f"{folder}/lines.json", encoding="utf-8"))["lines"]
            need = re.search(r"(?:say|value) (\d+)", t)
            if need and not any(abs(v - float(need[1])) <= .5 for l in L for _, v in spoken(l["text"])): fault["t"] = t + f" (no line says {need[1]}: write it in words in the line where this picture stands)"; return "narrator"
        except Exception: pass
    if k == "sync" or '"on"' in t or "nothing in it moves" in t or "nothing changes" in t or "moves on a word" in t: return "timing" if kind == "D" else "charts"
    if k == "order": return pic_role("number" if "huge" in t else "columns" if "column" in t or "bar" in t else "line")
    try:
        st = json.load(open(f"{folder}/story.json", encoding="utf-8")); W = json.load(open(f"{folder}/words.json", encoding="utf-8"))
        def kind_of(i):
            for b in reversed(st["beats"][:i]):
                if isinstance(b.get("picture"), dict): return b["picture"].get("kind")
        m = re.match(r"beat (\d+)", t)
        if m: return pic_role(kind_of(int(m.group(1))))
        if "paper" in t: return "titles"
        m = re.match(r"([\d.]+)", t)
        if m:
            at = float(m.group(1)); i = max([j for j, l in enumerate(W["lines"], 1) if l["s"] <= at + .2] or [1])
            if "is not on the screen" in t and re.search(r"twenty (twenty|fifteen|nineteen|eleven)", t): return "titles"
            return pic_role(kind_of(i))
    except Exception: return "narrator"
    return pic_role("number")

def make(name, kind, mgr="sonnet", look_when="always"):
    base = f"{HERE}/{name}"; stage = f"{base}/make"; os.makedirs(stage, exist_ok=True); joined = f"{base}/joined"; log = {"set": kind, "manager_model": mgr, "look": look_when}
    if kind in "AB":
        model = "sonnet" if kind == "A" else "haiku"
        prompt = f"{ORDER}\n\nHOW story.json IS WRITTEN (the card of the drawing program):\n{CARD}\n\nExtra for this order: the narrator's lines are written by you, with seconds (no voice exists).\n\n{STORY_FORM}"
        x = ask(stage, "alone", model, prompt) or {}
        wr(f"{joined}/lines.json", {"lines": x.get("lines", [])}); wr(f"{joined}/story.json", x.get("story", {}))
        F = check(joined); wr(f"{base}/faults first.json", F); log["first"] = len(F)
        # the same result, then given what code found, up to 2 more calls (kept apart)
        stage_fb = f"{base}/feedback"; G = F
        for n in (1, 2):
            if not G: break
            os.makedirs(stage_fb, exist_ok=True)
            y = ask(stage_fb, f"repair{n}", model, prompt + f"\n\nYOUR LAST ANSWER:\n{json.dumps(x, ensure_ascii=False)}\n\nCHECKS BY CODE found these faults:\n" + "\n".join("- " + q["t"] for q in G) + "\nRepair them and answer with the whole JSON again.")
            if not y: break
            x = y; wr(f"{base}/repaired/lines.json", {"lines": x.get("lines", [])}); wr(f"{base}/repaired/story.json", x.get("story", {}))
            G = check(f"{base}/repaired"); log[f"after{n}"] = len(G)
        wr(f"{base}/faults final.json", G); log["final"] = len(G)
        wr(f"{base}/last.json", x); wr(f"{base}/log.json", log); print(name, log); return
    S = SETS["C" if kind in "FG" else kind]
    roles_text = "\n".join(f"- {r}: owns {v[0]}; reads {', '.join(v[2]) or 'only the sheet'}" for r, v in S.items())
    mp = f"""You are the manager of a small team of cheap workers. You do not do their work. Write the ONE short sheet of shared facts every worker reads (under 180 words, plain text).
It fixes what two workers could decide differently: how many lines (4 or 5), each line's start and end second and word budget, which picture stands during which lines (huge number on line 1; line chart; columns chart) and what each shows (references like nor.2025), the story in one phrase per line, colours, names.
The workers get the number table and their own file form from code; do not repeat those.

THE ORDER:
{ORDER}

THE WORKERS:
{roles_text}"""
    SAY = "\n\nALWAYS: every number a picture shows is SAID by the narrator, as words, in a line where that picture stands (each column's number too). A line has no digits: write \"In twenty fifteen it was twenty-two.\"" if kind in "FG" else ""
    text = rd(f"{HERE}/FIXED_SHEET.txt") if kind == "G" else limited(stage, "manager-sheet", mgr, mp, f"{stage}/sheet.txt")["text"]
    system = WORKER + "\n\nTHE SHARED SHEET:\n" + text + SAY + "\n\n" + FACTS_BLOCK
    wr(f"{stage}/system.txt", system); files = {}
    def run_role(role, extra="", tag=""):
        x = ask(stage, role + tag, "haiku", role_prompt(S, role, files, extra), system)
        if x is not None: files[role] = x; wr(f"{base}/roles/{role}.json", x)
        return x is not None
    # the first role goes alone (it is alone in the first wave), so the others read the sheet from the cache
    for w in waves(S):
        ok = list(ThreadPoolExecutor(6).map(run_role, w))
        for role, good in zip(w, ok):
            if not good: run_role(role, "\nYour last answer was not one readable JSON object. Answer with exactly the JSON.", " again")
    join(kind, files, joined); F = check(joined); wr(f"{base}/faults first.json", F); log["first"] = len(F)
    shutil.copytree(joined, f"{base}/first", dirs_exist_ok=True)
    for n in (1, 2):
        if not F: break
        per = {}
        for q in F: per.setdefault(owner(kind, q, joined), []).append(q["t"])
        wr(f"{base}/routing {n}.json", per)
        def rep(role):
            extra = f"\nYOUR FILE AS IT IS NOW:\n{json.dumps(files.get(role), ensure_ascii=False)}\n\nCHECKS BY CODE found these faults in the joined video that come to you:\n" + "\n".join("- " + t for t in per[role]) + "\nChange your file only as far as needed and answer with the whole file again. If a fault is not yours, leave that part as it is."
            run_role(role, extra, f" repair{n}")
        first = [r_ for r_ in ("facts", "narrator") if r_ in per]
        for r_ in first: rep(r_)
        list(ThreadPoolExecutor(6).map(rep, [r_ for r_ in per if r_ not in first and r_ in S]))
        join(kind, files, joined); F = check(joined); log[f"after{n}"] = len(F)
    wr(f"{base}/faults before manager.json", F); log["before_manager"] = len(F)
    if (look_when == "always" or F) and look_when != "never":
        look = f"You are the manager. Look once at the finished result (code, not a picture). Order:\n{ORDER}\n\nNARRATION:\n{rd(joined + '/lines.json')}\n\nSTORY FILE:\n{rd(joined + '/story.json')}\n\nFAULTS CODE STILL FINDS:\n" + ("\n".join("- " + q["t"] for q in F) or "none") + f"\n\nRoles: {', '.join(S)}. Answer with one JSON only: {{\"ok\":true}} or {{\"ok\":false,\"role\":\"<one role>\",\"change\":\"one or two sentences\"}}. Say no only for something a viewer would notice as wrong."
        v = ask(stage, "manager-look", mgr, look) or {"ok": True}
    else: v = {"ok": True, "skipped": True}
    log["manager"] = v
    if not v.get("ok") and v.get("role") in S:
        shutil.copytree(joined, f"{base}/before manager", dirs_exist_ok=True)
        run_role(v["role"], f"\nYOUR FILE AS IT IS NOW:\n{json.dumps(files.get(v['role']), ensure_ascii=False)}\n\nThe manager asks for this change: {v.get('change')}\nAnswer with the whole file again.", " manager")
        join(kind, files, joined); F = check(joined)
    wr(f"{base}/faults final.json", F); log["final"] = len(F); wr(f"{base}/log.json", log); print(name, log["first"], "->", log["before_manager"], "->", log["final"], "manager", v.get("ok"), v.get("role", ""))
def old_new(a, b): return f"THE NARRATION BEFORE:\n{json.dumps(a, ensure_ascii=False)}\nTHE NARRATION NOW:\n{json.dumps(b, ensure_ascii=False)}"
def fix(name, kind):
    base = f"{HERE}/{name}"; stage = f"{base}/fix"; os.makedirs(stage, exist_ok=True); out = f"{base}/fixed"
    if kind in "AB":
        model = "sonnet" if kind == "A" else "haiku"; x = json.loads(rd(f"{base}/last.json"))
        y = ask(stage, "fix", model, f"{ORDER}\n\nHOW story.json IS WRITTEN:\n{CARD}\n\nTHE VIDEO AS IT IS:\n{json.dumps(x, ensure_ascii=False)}\n\nTHE USER'S NOTE: {NOTE}\nWhere the note and the order differ, the note wins. Change only what the note needs.\n\n{STORY_FORM}") or x
        wr(f"{out}/lines.json", {"lines": y.get("lines", [])}); wr(f"{out}/story.json", y.get("story", {}))
        F = check(out) + fix_faults(out); wr(f"{base}/faults fixed.json", F); log = {"fixed": len(F), "note_left": [q["t"] for q in F if q["k"] == "note"]}
        wr(f"{base}/fixlog.json", log); print(name, "fix", log); return
    mgr = json.loads(rd(f"{base}/log.json")).get("manager_model", "sonnet")
    S = SETS["C" if kind in "FG" else kind]; files = {r: json.loads(rd(f"{base}/roles/{r}.json")) for r in S if os.path.exists(f"{base}/roles/{r}.json")}
    system = rd(f"{base}/make/system.txt"); old = copy.deepcopy(files); oldlines = files["narrator"]["lines"]
    m = {"role": "narrator"} if kind == "G" else ask(stage, "manager-route", mgr, f"A user's note about a finished video: \"{NOTE}\"\nThe workers and what they own:\n" + "\n".join(f"- {r}: {v[0]}" for r, v in S.items()) + '\nName the ONE worker whose file the note changes first. Answer with JSON only: {"role":"..."}') or {}
    first = m.get("role") if m.get("role") in S else "narrator"
    def look(role, why, tag=""):
        x = ask(stage, role + tag, "haiku", role_prompt(S, role, files, f"\nYOUR FILE AS IT IS NOW:\n{json.dumps(old.get(role), ensure_ascii=False)}\n\nTHE USER'S NOTE: {NOTE}\nThe sheet is older than the note: where they differ, the note wins. {why}\nChange only what this touches and answer with the whole file."), system)
        if x is not None: files[role] = x
    look(first, "The note is yours first.")
    said = lambda: " ".join(l["text"] for l in (files.get("narrator") or {}).get("lines", [])).lower()
    def depends(role):
        """code says who else must look: a file that names the dropped year, or words no longer said"""
        t = json.dumps(old.get(role), ensure_ascii=False).lower()
        return bool(re.search(r"2011|eleven", t)) or any(w.lower() not in said() for w in re.findall(r'"(?:on|say|words)": "([^"]+)"', t))
    if first != "narrator" and depends("narrator"): look("narrator", "")
    others = [r for r in S if r not in (first, "narrator") and depends(r)]
    log = {"first": first, "code_said_look_again": others}
    why = old_new(oldlines, (files.get("narrator") or {}).get("lines", []))
    if "facts" in others: look("facts", why)
    list(ThreadPoolExecutor(6).map(lambda r_: look(r_, why), [x for x in others if x != "facts"]))
    join(kind, files, out); F = check(out) + fix_faults(out); log["after_look"] = len(F)
    if F:
        per = {}
        for q in F:
            if q["k"] == "note": r_ = "narrator" if "narrator does not" in q["t"] or "2011 is still" in q["t"] else ("charts" if kind in "CEFG" else "linechart")
            else: r_ = owner(kind, q, out)
            per.setdefault(r_, []).append(q["t"])
        def rep(role):
            x = ask(stage, role + " repair", "haiku", role_prompt(S, role, files, f"\nYOUR FILE AS IT IS NOW:\n{json.dumps(files.get(role), ensure_ascii=False)}\n\nTHE USER'S NOTE (it wins over the sheet): {NOTE}\nCHECKS BY CODE still find:\n" + "\n".join("- " + t for t in per[role]) + "\nAnswer with your whole file again."), system)
            if x is not None: files[role] = x
        if "narrator" in per: rep("narrator")
        list(ThreadPoolExecutor(6).map(rep, [r_ for r_ in per if r_ != "narrator" and r_ in S]))
        join(kind, files, out); F = check(out) + fix_faults(out)
    for r_, v in files.items(): wr(f"{base}/roles fixed/{r_}.json", v)
    log["changed_files"] = [r for r in S if files.get(r) != old.get(r)]
    wr(f"{base}/faults fixed.json", F); log["fixed"] = len(F); log["note_left"] = [q["t"] for q in F if q["k"] == "note"]; wr(f"{base}/fixlog.json", log); print(name, "fix", log)
def one(spec):
    name, kind, what, *o = spec.split(":")
    try:
        if what == "make": make(name, kind, *o)
        else: fix(name, kind)
    except Exception:
        import traceback; print(name, "BROKE", traceback.format_exc()[-900:])
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
    list(ThreadPoolExecutor(12).map(one, sys.argv[1:]))
