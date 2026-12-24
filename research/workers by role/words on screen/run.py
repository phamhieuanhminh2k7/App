# one run of the order:  python "research/workers by role/words on screen/run.py" NAME [NAME ...]   (run from the app's folder)
import sys, os, json, time, copy, re, threading
HERE = os.path.dirname(os.path.abspath(__file__)); REL = os.path.relpath(HERE)
sys.path.insert(0, "tools"); sys.path.insert(0, HERE)
import role_run
from concurrent.futures import ThreadPoolExecutor
from blocks import INTRO, KNOW, WHOLE, FORMAT, ROLE, SETS
from join import join, parse, plain
from check import check

ORDER = open(os.path.join(HERE, "wave1/order.md"), encoding="utf-8").read()
TIMES = open(os.path.join(HERE, "wave1/times.json"), encoding="utf-8").read()
NOTE = "On the screen where '512' is heard, make the ground a deep green (#0E3B2E). Everything on it must stay easy to read, and the screen before it and the screen after it must not have that same ground."
GATE = threading.Semaphore(8)
# name: kind (solo|roles), model or set, manager model (None = no manager), look at the end?
RUNS = {"A_sonnet": dict(solo="sonnet"), "B_haiku": dict(solo="haiku"), "B2_haiku": dict(solo="haiku"), "A2_sonnet": dict(solo="sonnet"),
        "C1": dict(set="C"), "C2": dict(set="C"), "D1": dict(set="D"), "D2": dict(set="D"), "E1": dict(set="E"), "E2": dict(set="E"),
        "F1_haiku_manager": dict(set="E", mgr="haiku"), "F2_haiku_manager": dict(set="E", mgr="haiku"),
        "G1_no_last_look": dict(set="E", look=False), "G2_no_last_look": dict(set="E", look=False),
        "H1_no_manager": dict(set="E", mgr=None, look=False), "H2_no_manager": dict(set="E", mgr=None, look=False)}

def code_cut():
    W = json.loads(TIMES)["words"]; out, cur = [], []
    for w in W:
        cur.append(w["w"])
        if w["w"].endswith((".", "!", "?")): out.append(" ".join(cur)); cur = []
    if cur: out.append(" ".join(cur))
    return [{"n": i + 1, "words": s} for i, s in enumerate(out)]

class Run:
    def __init__(s, name):
        s.name = name; s.cfg = RUNS[name]; s.dir = f"{REL}/wave1/{name}".replace("\\", "/"); os.makedirs(s.dir, exist_ok=True)
        open(f"{s.dir}/times.json", "w", encoding="utf-8").write(TIMES)
        s.files, s.sent, s.log, s.n, s.sheet = {}, {}, [], {}, {}
    def ask(s, role, model, message, system, cache):
        s.n[role] = s.n.get(role, 0) + 1
        with GATE: r = role_run.call(s.dir, role, model, message, f"{s.dir}/{role}.{s.n[role]}.txt", system=system, cache=cache, timeout=420)
        if not r["ok"]: s.log.append(f"{role}: call failed: {r['error']}")
        return r
    def take(s, role, r):
        """reads an answer into the role's file; -> fault or None"""
        if not r["ok"]: return {"type": "does not build", "screen": 0, "text": f"{role}: no answer"}
        try:
            d = parse(r["text"]); assert isinstance(d, dict) and "screens" in d, "no 'screens' in the answer"
        except Exception as e: return {"type": "does not build", "screen": 0, "text": f"{role}: the answer is not the JSON asked for ({str(e)[:120]})"}
        s.files[role] = d; json.dump(d, open(f"{s.dir}/{role}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    def judge(s, label, extra=()):
        try:
            sc = join(s.files, s.sheet); sc.update(title="coins", times="times.json")
            json.dump(sc, open(f"{s.dir}/score.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            F = check(f"{s.dir}/score.json")
        except Exception as e: F = [{"type": "does not build", "screen": 0, "text": f"joining: {type(e).__name__}: {str(e)[:200]}"}]
        F = list(extra) + F
        json.dump(F, open(f"{s.dir}/faults_{label}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); s.log.append(f"{label}: {len(F)} faults")
        return F
    # ---- whose fault is it
    def owner(s, f):
        if "solo" in s.cfg: return "solo"
        S, t, x = s.cfg["set"], f["type"], f["text"]
        for role in ROLE:
            if x.startswith(role + ":"): return role
        layout = {"C": "layout", "D": "typo", "E": "typo"}[S]; cutter = {"C": "layout", "D": "cutter", "E": "typo"}[S]
        act = {"C": "motion", "D": "actor", "E": "motion"}[S]; ent = {"C": "motion", "D": "entrance", "E": "motion"}[S]
        colour = {"C": "stage", "D": "colour", "E": "colour"}[S]; shapes = {"C": "stage", "D": "shapes", "E": "shapes"}[S]
        if t == "does not build":
            if re.search("stands where the voice|end too early|no spoken word|a line", x): return layout
            if re.search("act|camera|mark|comes by|way in|easing", x): return act
            if re.search("shape|row", x): return shapes
            if re.search("colour", x): return colour
            return layout
        if t == "contrast": return colour
        if t == "unknown colour": return shapes if re.search("a row|a shape", x) else act if re.search("a mark|a act", x) else colour
        if t in ("shape", "shape count"): return shapes
        if t == "too few screens act": return act
        if t == "same move twice": return act
        if t in ("act not over in time",): return shapes if "shape" in x else act
        if t == "names a word that is not there": return ent if "enter from" in x else act
        if t in ("screen count", "timing"): return cutter
        if t in ("outside the frame", "words on each other"):
            try:
                q = join(s.files, s.sheet)["screens"][f["screen"] - 1]
                if any(a.get("do") in ("grow", "stretch", "move", "lift", "press", "lean", "repeat", "shrink") for a in q.get("acts", [])) or q.get("camera"): return act
            except Exception: pass
        return layout
    # ---- what a role is told
    def role_message(s, role, reads):
        know, fmt = ROLE[role]; m = [f"You are the {role.upper()} worker. You keep ONE file about ONE thing for the whole video; other workers do the rest. Do not do their work."]
        m += [KNOW[k] for k in know]; m.append(FORMAT[fmt])
        for r in reads:
            if r in s.files: m.append(f"THE FILE OF THE {r.upper()} WORKER (read it, do not change it):\n" + json.dumps(s.files[r], ensure_ascii=False, separators=(",", ":")))
        return "\n\n".join(m)
    def repair(s, F, label, model_of, system, cache, rounds=2):
        for k in range(1, rounds + 1):
            if not F: return F
            by = {}
            for f in F: by.setdefault(s.owner(f), []).append(f["text"])
            def one(it):
                role, texts = it
                msg = s.sent[role] + "\n\nYOUR PREVIOUS ANSWER:\n" + (json.dumps(s.files[role], ensure_ascii=False, separators=(",", ":")) if role in s.files else "(it could not be read)") + "\n\nCODE CHECKED THE JOINED VIDEO AND FOUND THESE FAULTS THAT ARE YOURS TO REPAIR:\n" + "\n".join("- " + t for t in texts[:20]) + "\n\nReturn your whole file, corrected. Change only what these faults need."
                return role, s.take(role, s.ask(role, model_of, msg, system, cache))
            with ThreadPoolExecutor(6) as p: broke = [b for _, b in p.map(one, list(by.items())) if b]
            F = s.judge(f"{label}_repair{k}", broke)
        return F
    # ---- making
    def make(s):
        t0 = time.time()
        if "solo" in s.cfg:
            model = s.cfg["solo"]; system = role_run.SYSTEM
            s.sent["solo"] = "\n\n".join([ORDER, INTRO] + list(KNOW.values()) + [WHOLE])
            bad = s.take("solo", s.ask("solo", model, s.sent["solo"], system, False))
            F = s.judge("first", [bad] if bad else []); s.first = list(F); s.first_time = time.time() - t0
            F = s.repair(F, "make", model, system, False); s.made = F; return time.time() - t0
        S, mgr, look = s.cfg["set"], s.cfg.get("mgr", "sonnet"), s.cfg.get("look", True)
        roles = [r for layer in SETS[S] for r in layer]
        if mgr:
            msg = ORDER + f"\n\nYou are the MANAGER. Workers (small models) each keep one file: {', '.join(roles)}. You do NOT do their work. Write the SHARED SHEET all of them read, so that their files agree: a key \"colours\" holding name-to-hex for EVERY colour anyone may use (they will use only these names; ground/text/accent sets with strong contrast), which parts of the story get which ground (2 or 3 turns, by sentence), the hero word, and which 2 to 5 sentences get which simple shape or row. Answer with one short JSON object, at most 200 words. No text around it."
            r = s.ask("manager_sheet", mgr, msg, role_run.SYSTEM, False)
            try: s.sheet = parse(r["text"]); sheet = json.dumps(s.sheet, ensure_ascii=False, separators=(",", ":"))
            except Exception: sheet = r["text"][:2000]; s.log.append("manager sheet was not JSON")
        else:
            s.sheet = {"colours": {"paper": "#F2EEE6", "ink": "#16161A", "accent": "#E5391C", "night": "#12131A", "light": "#F2EEE6", "hot": "#FF5A36", "blue": "#1E37D8", "white": "#FFFFFF", "sun": "#FFD84A"}}
            sheet = json.dumps({"colour_sets_ground_text_accent": {"paper": ["#F2EEE6", "#16161A", "#E5391C"], "night": ["#12131A", "#F2EEE6", "#FF5A36"], "blue": ["#1E37D8", "#FFFFFF", "#FFD84A"]}, "colour_names": ["paper", "ink", "accent", "night", "light", "hot", "blue", "white", "sun"]}, separators=(",", ":"))
        system = "\n\n".join([role_run.SYSTEM, ORDER, INTRO, "THE SHARED SHEET:\n" + sheet])
        if S == "E":
            cut = code_cut(); system += "\n\nTHE SCREENS, already cut (keep these numbers and words):\n" + json.dumps(cut, ensure_ascii=False, separators=(",", ":"))
        broke, first_one = [], True
        for layer in SETS[S]:
            jobs = []
            for role, reads in layer.items(): s.sent[role] = s.role_message(role, reads); jobs.append(role)
            def one(role): return s.take(role, s.ask(role, "haiku", s.sent[role], system, True))
            if first_one and len(jobs) > 1: broke.append(one(jobs.pop(0)))
            first_one = False
            with ThreadPoolExecutor(6) as p: broke += list(p.map(one, jobs))
        F = s.judge("first", [b for b in broke if b]); s.first = list(F); s.first_time = time.time() - t0
        F = s.repair(F, "make", "haiku", system, True)
        s.system = system; s.review = ""
        if look and mgr:
            sc = join(s.files, s.sheet); lines = []
            for i, q in enumerate(sc["screens"]):
                lines.append(f"{i+1} | " + " / ".join(l.get("say") or l.get("show") or f"[{l.get('row')}]" if isinstance(l, dict) else l for l in q["lines"]) + f" | ground {q.get('ground')} | enter {json.dumps(q.get('enter','clear'))} | in {[l.get('in') for l in q['lines'] if isinstance(l, dict) and l.get('in')]} | acts {[a.get('do')+':'+str(a.get('of')) for a in q.get('acts',[])]} {[m.get('do') for m in q.get('marks',[])]} | shapes {len(q.get('shapes',[]))}")
            msg = ORDER + "\n\nYou are the MANAGER. Code has already checked timing, frame, overlap, sizes, move sameness. Read the result once and judge only what code cannot: does the picture act the meaning, do the turns sit right, is anything silly.\n" + "\n".join(lines) + f"\n\nFaults code still sees: {[f['text'] for f in F][:8]}\n\nAnswer with one JSON object, at most 60 words: {{\"ok\":true}} or {{\"ok\":false,\"role\":one of {roles},\"what\":\"the one change\"}}."
            r = s.ask("manager_look", mgr, msg, role_run.SYSTEM, False)
            try:
                v = parse(r["text"]); s.review = json.dumps(v, ensure_ascii=False)
                if not v.get("ok") and v.get("role") in roles:
                    role = v["role"]; keep = copy.deepcopy(s.files.get(role))
                    msg = s.sent[role] + "\n\nYOUR PREVIOUS ANSWER:\n" + json.dumps(s.files.get(role), ensure_ascii=False, separators=(",", ":")) + "\n\nTHE MANAGER ASKS: " + str(v.get("what")) + "\nReturn your whole file, changed only that much."
                    bad = s.take(role, s.ask(role, "haiku", msg, system, True))
                    F = s.judge("after_look", [bad] if bad else []); F = s.repair(F, "after_look", "haiku", system, True, rounds=1)
            except Exception as e: s.log.append(f"review not readable: {e}")
        s.made = F; return time.time() - t0
    # ---- the fix
    def fix(s):
        t0 = time.time(); before = join(s.files, s.sheet); old = {(f["type"], f["screen"]) for f in s.made}; s.fix_roles = []
        if "solo" in s.cfg:
            msg = s.sent["solo"] + "\n\nTHE VIDEO AS IT IS (your earlier score):\n" + json.dumps(s.files.get("solo"), ensure_ascii=False, separators=(",", ":")) + f"\n\nA NOTE FROM THE USER: {NOTE}\nReturn the whole score. Change only what the note touches."
            s.sent["solo_fix"] = msg; bad = s.take("solo", s.ask("fix_solo", s.cfg["solo"], msg, role_run.SYSTEM, False)); s.fix_roles = ["solo"]
            model, system, cache = s.cfg["solo"], role_run.SYSTEM, False
        else:
            S = s.cfg["set"]; mgr = s.cfg.get("mgr", "sonnet") or "haiku"; roles = [r for layer in SETS[S] for r in layer]
            what = {r: FORMAT[ROLE[r][1]].split(":")[0].replace("Your file is ", "") for r in roles}
            r = s.ask("fix_router", mgr, f"Workers and the file each keeps: {json.dumps(what)}. A user's note on the finished video: \"{NOTE}\" Which ONE worker must change its file? Answer with JSON only: {{\"role\":\"...\"}}", role_run.SYSTEM, False)
            try: role = parse(r["text"])["role"]; assert role in roles
            except Exception: role = {"C": "stage", "D": "colour", "E": "colour"}[S]; s.log.append("router answer not usable")
            s.fix_roles = [role]; system, model, cache = s.system, "haiku", True
            msg = s.sent[role] + "\n\nYOUR PREVIOUS ANSWER:\n" + json.dumps(s.files.get(role), ensure_ascii=False, separators=(",", ":")) + "\n\nSCREENS OF THE VIDEO: " + json.dumps({i + 1: " / ".join(l.get("say", "") if isinstance(l, dict) else l for l in q["lines"]).strip() for i, q in enumerate(before["screens"])}, ensure_ascii=False) + f"\n\nA NOTE FROM THE USER: {NOTE}\nReturn your whole file. Change only what the note touches."
            bad = s.take(role, s.ask(role, "haiku", msg, system, cache))
        F = s.judge("fix", [bad] if bad else [])
        new = [f for f in F if (f["type"], f["screen"]) not in old]
        if new:
            if "solo" in s.cfg: s.sent["solo"] = s.sent["solo_fix"]
            else: s.fix_roles += sorted({s.owner(f) for f in new} - set(s.fix_roles))
            F = s.repair_new(F, old, model, system, cache)
        s.fixed = F
        after = join(s.files, s.sheet); s.applied = applied(after)
        s.changed_elsewhere = sum(1 for i, (a, b) in enumerate(zip(before["screens"], after["screens"])) if a != b and "512" not in json.dumps(a)) + abs(len(before["screens"]) - len(after["screens"]))
        return time.time() - t0
    def repair_new(s, F, old, model, system, cache):
        new = [f for f in F if (f["type"], f["screen"]) not in old]; by = {}
        for f in new: by.setdefault(s.owner(f), []).append(f["text"])
        broke = []
        for role, texts in by.items():
            msg = s.sent[role] + "\n\nYOUR PREVIOUS ANSWER:\n" + json.dumps(s.files.get(role), ensure_ascii=False, separators=(",", ":")) + f"\n\nThe video was changed after this user's note: {NOTE}\nCode then found these NEW faults that are yours:\n" + "\n".join("- " + t for t in texts[:12]) + "\nReturn your whole file, changed only as much as these need."
            b = s.take(role, s.ask("fix_" + role if role == "solo" else role, model, msg, system, cache))
            if b: broke.append(b)
        return s.judge("fix_repair", broke)

def lum(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def applied(sc):
    col = sc.get("look", {}).get("colours", {}); default = sc.get("look", {}).get("ground", "paper")
    G = [str(col.get(q.get("ground", default), q.get("ground", default))) for q in sc["screens"]]
    for i, q in enumerate(sc["screens"]):
        if "512" in json.dumps(q.get("lines")):
            try: near = max(abs(a - b) for a, b in zip(lum(G[i]), lum("#0E3B2E"))) < 30
            except Exception: near = False
            return bool(near and all(G[j].lower() != G[i].lower() for j in (i - 1, i + 1) if 0 <= j < len(G)))
    return False

def rows(d):
    p = f"{d}/ledger.jsonl"
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()] if os.path.exists(p) else []
def money(R): return {"calls": len(R), "dollars": sum(x["dollars"] for x in R), "manager": sum(x["dollars"] for x in R if x["role"].startswith(("manager", "fix_router"))),
                      "seconds_work": sum(x["seconds"] for x in R), "max_in": max([x["in"] + x["cache_read"] + x["cache_written"] for x in R] or [0]), "cache_read": sum(x["cache_read"] for x in R)}

def one(name):
    s = Run(name)
    if os.path.exists(f"{s.dir}/ledger.jsonl"): raise SystemExit(f"{name} has run already")
    making = s.make(); n = len(rows(s.dir)); json.dump(join(s.files, s.sheet), open(f"{s.dir}/score_made.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    res = {"name": name, "cfg": s.cfg, "first_faults": len(s.first), "first_seconds": round(s.first_time, 1), "made_faults": len(s.made), "made_types": count(s.made), "first_types": count(s.first), "making_seconds": round(making, 1), "making": money(rows(s.dir)[:n]), "review": getattr(s, "review", "")}
    try:
        fx = s.fix(); res.update(fix_seconds=round(fx, 1), fix=money(rows(s.dir)[n:]), fix_faults=len(s.fixed), fix_applied=s.applied, fix_roles=s.fix_roles, changed_elsewhere=s.changed_elsewhere)
    except Exception as e: res["fix_error"] = repr(e)
    res["log"] = s.log
    json.dump(res, open(f"{s.dir}/result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    m = res["making"]
    open(f"{s.dir}/RUN.md", "w", encoding="utf-8", newline="\n").write(f"# {name}\n{json.dumps(s.cfg)}\n\n- making: {m['calls']} calls, ${m['dollars']:.4f} (manager ${m['manager']:.4f}), {res['making_seconds']} s on the clock\n- faults by code: first answer {res['first_faults']}, after repairs {res['made_faults']} {res['made_types']}\n- manager's last look: {res['review'] or 'none'}\n- fix: {json.dumps({k: res.get(k) for k in ('fix_seconds','fix_faults','fix_applied','fix_roles','changed_elsewhere','fix_error')})} ${res.get('fix',{}).get('dollars',0):.4f}\n- steps: {'; '.join(s.log)}\n")
    print(name, f"first {res['first_faults']} made {res['made_faults']} ${m['dollars']:.4f} mgr ${m['manager']:.4f} {res['making_seconds']}s | fix {res.get('fix_faults')} applied {res.get('fix_applied')} ${res.get('fix',{}).get('dollars',0):.4f} {res.get('fix_seconds')}s {res.get('fix_error','')}", flush=True)
def count(F):
    c = {}
    for f in F: c[f["type"]] = c.get(f["type"], 0) + 1
    return c
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    def safe(n):
        try: one(n)
        except BaseException as e:
            import traceback; print(n, "BROKE", traceback.format_exc()[-800:], flush=True)
    with ThreadPoolExecutor(3) as p: list(p.map(safe, sys.argv[1:]))
