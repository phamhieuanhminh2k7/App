# A SUBAGENT WORKFLOW INSIDE ONE AGENT'S BLOCK, as data: cheap workers one after the other or side by side, code that checks between them, and a ladder of repairs.
# To the rest of the video it is one agent: it reads and gives the same resources, one note goes to it, Stop ends all of it. It stands in the skill at the agent's
# step, under "block" (engine/flow_skill.py keeps it; the pages do not know it). An agent without it works as it always did.
#   block: {steps [step], checks [check], whole: "sonnet" | null (the last rung), seat: "haiku" (who reads a note), gives {resource id: step id, or a list of them}}
#   step:  {id, works (its order), model haiku|sonnet|opus, reads [resource ids and earlier step ids; not said = all of both], form (the answer's exact form), example,
#           rules [text], answers json|text, checks [check], each: how it is cut for workers side by side:
#               {of: a resource or an earlier step, by: part|row|line} | {of: an earlier step, table: its table, one worker for each row (or {at_once: 5} rows)} | [{name, order}],
#           tries: 3 = so many first answers side by side, the one with the fewest faults goes on, code: a name in CODE (no model: code makes this step), rescue: "sonnet" | null}
#   check: {check: a name in CHECKS, ...what it needs}, or the name alone. A fault is a plain sentence that names the place, and it goes to who made that place.
# THE LADDER, for each piece of a step: an answer -> code checks it -> the faults are named to the same worker, once -> one call of the stronger model (rescue) for that
# piece alone -> when faults are left at the end, the whole job once by one stronger model (whole). Of all versions the one with the fewest faults is kept, never the last.
# What is left after that is told to the owner; it is never hidden and never stops the video.
# A NOTE (or a reviewer's fault, or another agent's request) goes to the SEAT: one cheap call that says which step and piece it is for and what is wished there. Only
# those work again, with their old answer; what reads them is checked by code and mended only where a check now fails.
# Every finished piece is kept with a mark of what it had read (run.d["blocks"]): Stop, a break or the app dying pays nothing twice, and a changed resource calls again only
# the steps that read it. Every call is one line in the video's flow/ledger.jsonl: step, piece, model, why, credits, seconds, tokens, faults.
import os, re, sys, json, time, threading
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import safe, credits as C
from flow import Broke, Stopped, Paused, content
CODE, CHECKS = {}, {}                                                          # what a design may name; a design itself holds no code
def code(name):
    """a step made by code: fn(ctx) -> an object or a text. ctx: {resource or step id: its text or object, "piece": {name, text}}"""
    return lambda fn: CODE.setdefault(name, fn)
def check(name):
    """fn(value, ctx, c) -> [plain sentences, or {"text", "table", "row"} when it knows the row]. value: what the step gave; at the end of the block everything the steps gave"""
    return lambda fn: CHECKS.setdefault(name, fn)
MODELS, AT_ONCE, LONG = ("haiku", "sonnet", "opus"), 8, 270_000                # LONG: letters of one question; above about 100,000 tokens Haiku costs five times as much
STEP = ("id", "works", "model", "reads", "form", "example", "rules", "answers", "checks", "each", "tries", "code", "rescue", "effort"); BLOCK = ("steps", "checks", "whole", "seat", "gives", "name")

def wrong(b, gives=None, reads=None):
    """what a design cannot be -> plain sentences. Without gives and reads only its own form is looked at"""
    if not isinstance(b, dict) or not isinstance(b.get("steps"), list) or not b["steps"]: return ["a block is {steps: [...]} with at least one step"]
    out, seen = [f"a block has no '{k}'" for k in b if k not in BLOCK], []
    for s in b["steps"]:
        if not isinstance(s, dict) or not re.fullmatch(r"[a-z][a-z0-9_]*", str(s.get("id") or "")): out.append("every step of a block has an id of small letters, numbers and _"); continue
        i = s["id"]; out += [f"{i}: a step has no '{k}'" for k in s if k not in STEP]
        if i in seen or i in (reads or []): out.append(f"{i}: this name is there twice")
        if not s.get("code") and not str(s.get("works") or "").strip(): out.append(f"{i}: it has no order")
        if s.get("model", "haiku") not in MODELS or s.get("rescue", "sonnet") not in (*MODELS, None): out.append(f"{i}: the model is one of {', '.join(MODELS)}")
        if s.get("answers", "json") not in ("json", "text"): out.append(f"{i}: it answers json or text")
        if s.get("reads") is not None and (not isinstance(s["reads"], list) or reads is not None and any(x not in (*reads, *seen) for x in s["reads"])): out.append(f"{i}: it reads something that is not there before it: {s['reads']}")
        e = s.get("each")
        if isinstance(e, dict):
            if not e.get("of") or reads is not None and e["of"] not in (*reads, *seen): out.append(f"{i}: it is cut by something that is not there before it: {e.get('of')}")
            if not e.get("table") and e.get("by") not in ("part", "row", "line"): out.append(f"{i}: it is cut by part, row, line or the rows of a table")
        elif e is not None and not (isinstance(e, list) and e and all(isinstance(x, dict) and x.get("name") for x in e)): out.append(f"{i}: its pieces need names")
        if not isinstance(s.get("tries", 1), int) or not 1 <= s.get("tries", 1) <= 5: out.append(f"{i}: 1 to 5 tries")
        seen.append(i)
    if b.get("whole", "sonnet") not in (*MODELS, None) or b.get("seat", "haiku") not in MODELS: out.append("whole and seat are models")
    g = b.get("gives")
    if g is not None and (not isinstance(g, dict) or any(x not in seen for v in g.values() for x in (v if isinstance(v, list) else [v]))): out.append("gives names a step that is not there")
    if gives and not g and len(gives) > 1: out.append("it gives more than one thing, so 'gives' must say which step gives which")
    if gives and g and set(gives) - set(g): out.append(f"no step gives {', '.join(sorted(set(gives) - set(g)))}")
    return out
def named(b):
    """the names a design uses that this app has no code for"""
    C_ = [c if isinstance(c, str) else (c or {}).get("check") for L in (b.get("checks"), *(s.get("checks") for s in b["steps"])) for c in L or []]
    return [f"the check '{c}'" for c in C_ if c not in CHECKS] + [f"the code '{s['code']}'" for s in b["steps"] if s.get("code") and s["code"] not in CODE]

# ---------- answers ----------
def read(text, how="json"):
    """-> (the object or text, a fault or "")"""
    t = re.sub(r"^\s*```\w*\s*\n|\n\s*```\s*$", "", str(text or "").strip()).strip()
    if how == "text": return t, "" if t else "the answer is empty"
    a, z = t.find("{"), t.rfind("}")
    try: v = json.loads(t[a:z + 1]) if a >= 0 else None
    except ValueError as e: return {}, f"the answer is not whole JSON ({e})"
    if v == {}: return v, "the answer is empty"
    return (v, "") if isinstance(v, dict) else ({}, "the answer is not one JSON object")
def weight(F):
    """how bad these faults are together: work that is not there at all weighs more than any number of small faults in work that is"""
    T = [f["text"] if isinstance(f, dict) else f for f in F]; return sum(1000 if t.startswith(("the answer is ", "the table \"")) else 1 for t in T)
def shown(v): return v if isinstance(v, str) else json.dumps(v, ensure_ascii=False, indent=1)
def join(parts):
    """what workers side by side gave -> one: tables after each other, texts under each other, anything else from the first that has it"""
    if len(parts) == 1: return parts[0]
    if all(isinstance(p, str) for p in parts): return "\n\n".join(p for p in parts if p.strip())
    out = {}
    for p in parts:
        for k, v in (p if isinstance(p, dict) else {}).items(): out[k] = out[k] + v if isinstance(v, list) and isinstance(out.get(k), list) else out.get(k, v)
    return out
def name_of(r): return str(next((r[k] for k in ("id", "name") if isinstance(r, dict) and r.get(k) not in (None, "")), "")).strip()

# ---------- the checks that need no code of their own: a design gives them their numbers ----------
def rows(v, c):
    L = v.get(c.get("table")) if isinstance(v, dict) else None; return [r for r in L if isinstance(r, dict)] if isinstance(L, list) else []
def num(x):
    try: return None if isinstance(x, bool) else float(x)
    except (TypeError, ValueError): return None
def at(c, r, k, text): n = name_of(r); return {"text": f"{c['table']}, row {n or k}: {text}", "table": c["table"], "row": n}
@check("table")
def c_table(v, ctx, c):
    """the table is there, with rows (min, max), each with a name of its own and the columns {need: [...]}"""
    L = v.get(c.get("table")) if isinstance(v, dict) else None
    if not isinstance(L, list): return [f"the table \"{c.get('table')}\" is missing"]
    out, seen = [], set()
    if any(not isinstance(r, dict) for r in L): out.append(f"{c['table']}: every row is an object in {{}}")
    if len(L) < c.get("min", 1) or len(L) > c.get("max", 10 ** 6): out.append(f"{c['table']} has {len(L)} rows; it needs " + (f"at least {c.get('min', 1)}" if len(L) < c.get("min", 1) else f"at most {c['max']}"))
    for k, r in enumerate(rows(v, c), 1):
        n = name_of(r); lack = [x for x in c.get("need") or [] if r.get(x) in (None, "")]
        if n and n in seen: out.append(at(c, r, k, "this name is used twice"))
        if lack: out.append(at(c, r, k, f"{', '.join(lack)} is missing"))
        seen.add(n)
    return out
@check("numbers")
def c_numbers(v, ctx, c):
    """a column is a number between min and max"""
    out = []
    for k, r in enumerate(rows(v, c), 1):
        x = num(r.get(c["column"]))
        if x is None: out.append(at(c, r, k, f"{c['column']} is no number"))
        elif not c.get("min", x) <= x <= c.get("max", x): out.append(at(c, r, k, f"{c['column']} is {x:g}; allowed is {c.get('min', '')} to {c.get('max', '')}"))
    return out
@check("one_of")
def c_one_of(v, ctx, c): return [at(c, r, k, f"{c['column']} is \"{r.get(c['column'])}\"; allowed: {', '.join(map(str, c['values']))}") for k, r in enumerate(rows(v, c), 1) if r.get(c["column"]) not in c["values"]]
@check("covers")
def c_covers(v, ctx, c):
    """every row of another table ({of: step or resource, their: table}) is answered here, by its name in this column, and nothing that is not there"""
    want = {name_of(r) for r in rows(ctx.get(c["of"]) if isinstance(ctx.get(c["of"]), dict) else read(ctx.get(c["of"]))[0], {"table": c["their"]})}; have = {str(r.get(c["column"], "")).strip(): r for r in rows(v, c)}
    return [f"{c['table']}: nothing is there for {n}" for n in sorted(want - set(have))][:12] + [at(c, have[n], 0, f"{c['column']} is \"{n}\", which is not in {c['their']}") for n in sorted(set(have) - want)][:12]
@check("times")
def c_times(v, ctx, c):
    """from and to of every row in seconds: to after from by at least `least`, not after `end`; with apart true no two at once"""
    a_, z_ = c.get("from", "from"), c.get("to", "to"); out, L = [], []
    for k, r in enumerate(rows(v, c), 1):
        a, z = num(r.get(a_)), num(r.get(z_))
        if a is None or z is None: out.append(at(c, r, k, f"{a_} and {z_} are seconds")); continue
        if a < 0 or z - a < c.get("least", 0.05) - 0.001: out.append(at(c, r, k, f"it stands {z - a:.2f} s ({a:g} to {z:g}); at least {c.get('least', 0.05)}"))
        if c.get("end") is not None and z > c["end"] + 0.05: out.append(at(c, r, k, f"it ends at {z:g}; the video ends at {c['end']}"))
        L.append((a, z, r, k))
    if c.get("apart"):
        L.sort(key=lambda x: x[:2]); out += [at(c, q[2], q[3], f"it begins at {q[0]:g}, while {name_of(p[2]) or p[3]} stands until {p[1]:g}") for p, q in zip(L, L[1:]) if q[0] < p[1] - 0.01]
    return out
@check("apart")
def c_apart(v, ctx, c):
    """boxes (x, y, w, h: the middle and the size) that stand at the same time do not cover each other and stay inside {width, height, edge}. When they stand is in the row, or in {of: a step, their: its table} under the same name"""
    out, B, m = [], [], c.get("edge", 0); W = {name_of(r): r for r in rows(ctx.get(c.get("of")), {"table": c.get("their")})}
    for k, r in enumerate(rows(v, c), 1):
        q = [num(r.get(x)) for x in ("x", "y", "w", "h")]
        if None in q: out.append(at(c, r, k, "x, y, w and h are numbers")); continue
        x, y, w, h = q; b = (x - w / 2, y - h / 2, x + w / 2, y + h / 2); w_ = W.get(name_of(r)) or r; t = (num(w_.get("from")) or 0, num(w_.get("to")) if num(w_.get("to")) is not None else 1e9)
        if c.get("width") and (b[0] < m or b[1] < m or b[2] > c["width"] - m or b[3] > c["height"] - m): out.append(at(c, r, k, f"it reaches from {b[0]:g},{b[1]:g} to {b[2]:g},{b[3]:g}; the picture is {c['width']} x {c['height']} with an edge of {m}"))
        for b2, t2, r2, k2 in B:
            if min(b[2], b2[2]) - max(b[0], b2[0]) > 1 and min(b[3], b2[3]) - max(b[1], b2[1]) > 1 and min(t[1], t2[1]) - max(t[0], t2[0]) > 0.01: out.append(at(c, r, k, f"it covers {name_of(r2) or k2}"))
        B.append((b, t, r, k))
    return out
@check("said")
def c_said(v, ctx, c):
    """the words of a column stand in what was given ({of}): nothing is made up"""
    norm = lambda t: " ".join(re.findall(r"\w+", str(t).lower())); src = f" {norm(shown(ctx.get(c['of']) or ''))} "; return [at(c, r, k, f"\"{str(r.get(c['column']))[:60]}\" is not in the words that were given") for k, r in enumerate(rows(v, c), 1) if f" {norm(r.get(c['column'], ''))} " not in src]
@check("letters")
def c_letters(v, ctx, c):
    """a text is not longer than max letters, not shorter than min; of a table: that column of each row"""
    say = lambda t: f"{len(t)} letters; allowed is {c.get('min', 0)} to {c.get('max', 'any')}"; bad = lambda t: not c.get("min", 0) <= len(t) <= c.get("max", 10 ** 9)
    return [at(c, r, k, say(str(r.get(c["column"], "")))) for k, r in enumerate(rows(v, c), 1) if bad(str(r.get(c["column"], "")))] if c.get("table") else [f"the text has {say(shown(v))}"] * bad(shown(v))

# ---------- the block at work ----------
class Piece:
    def __init__(self, s, name="", text="", order=""): self.s, self.name, self.text, self.order = s, name, text, order; self.key = s["id"] + (f"/{name}" if name else "")
class Block:
    def __init__(self, job, maker):
        import flow_work as FW
        self.FW, self.job, self.run, self.maker, self.b = FW, job, job.run, maker, job.step["block"]; self.steps = self.b["steps"]; self.of = {s["id"]: s for s in self.steps}
        self.given = {x: job.read(x) for x in job.used}; self.ctx = {x: c["text"] for x, c in self.given.items()}; self.whole_said = None
        with self.run.lock: self.kept = self.run.d.setdefault("blocks", {}).setdefault(job.key, {})      # {piece: {"in": mark of what it read, "out", "faults"}}
        self.done, self.guard = 0, threading.Lock(); self.wishes, self.round, self.tells = {}, "", []
    # ---------- one call ----------
    def ask(self, model, system, text, who, why, effort=None):
        """one stripped call -> its answer; paid at once, one line in the ledger, ended by Stop"""
        job = self.job
        if len(system) + len(text) > LONG: raise Broke(f"{who} would read {(len(system) + len(text)) // 1000},000 letters at once, which is too much for one small worker", True)
        me = (who, why, threading.get_ident()); job.room(piece=me); w = None; t0 = time.time(); ok = False
        try:
            w = self.maker.plain(job, model, system, who, why, effort); a = self.maker.talk(job, w, text); ok = True; return a
        finally:
            job.landed(me)
            if w: w.close(); self.line(who, model, why, w, time.time() - t0, ok)
    def line(self, who, model, why, w, seconds, ok):
        f = os.path.join(self.run.folder, "flow", "ledger.jsonl"); u = w.use or {}; x = {"at": round(time.time(), 2), "agent": self.job.agent["id"], "step": self.job.key, "worker": who, "model": model, "why": why, "credits": C.credits(w.worth, model), "seconds": round(seconds, 1), "in": u.get("new", 0) + u.get("read", 0), "out": u.get("out", 0), "ok": ok}
        with self.guard:
            try:
                os.makedirs(os.path.dirname(f), exist_ok=True)
                with open(f, "a", encoding="utf-8", newline="\n") as h: h.write(json.dumps(x, ensure_ascii=False) + "\n")
            except OSError as e: print("block: ledger", repr(e), flush=True)
    # ---------- what a worker is told ----------
    def system(self, s):
        t = f"You are one worker in a team that makes one part of a video. You have no tools. {str(s.get('works') or '').strip()}"
        if s.get("rules"): t += "\n\nRULES\n" + "\n".join(f"- {r}" for r in s["rules"])
        if (r := self.FW.taught(self.job.agent, self.FW.notes_here(self.run))): t += "\n\nWHAT THE OWNER TAUGHT (this comes first)\n" + r
        if s.get("form"): t += "\n\nTHE FORM OF YOUR ANSWER\n" + str(s["form"])
        if s.get("example"): t += "\n\nAN EXAMPLE, FOR ANOTHER VIDEO: take its form, never its content\n" + shown(s["example"])
        return t + ("\n\nAnswer with the one JSON object and nothing else." if s.get("answers", "json") == "json" else "\n\nAnswer with the text and nothing else.")
    def reads(self, s): return s["reads"] if s.get("reads") is not None else [*self.job.reads, *(x["id"] for x in self.steps[:self.steps.index(s)])]
    def facts(self, s, but=None):
        Q = self.run.Q; out = []
        for x in self.reads(s):
            if x == but or x not in self.ctx: continue
            out.append(self.FW.told(Q[x], self.given[x]) if x in self.given else f"{x.upper()} (made before you)\n{shown(self.ctx[x])}")
        return "\n\n".join(out)
    def body(self, p, earlier=None, faults=(), wish=""):
        s = p.s; cut = s["each"]["of"] if isinstance(s.get("each"), dict) else None; t = [self.facts(s, cut if p.name else None)]
        if p.text: t.append(f"YOUR PART: {p.name}\n{p.text}")
        if p.order: t.append(f"YOUR PART: {p.name}. {p.order}")
        if earlier not in (None, "", {}): t.append("YOUR EARLIER WORK\n" + shown(earlier))
        if wish: t.append("A WISH FOR YOUR WORK. Change only what it touches, keep everything else as it is, letter for letter\n- " + wish)
        if faults: t.append("CODE CHECKED YOUR WORK AND FOUND THIS. Correct exactly these, keep the rest as it is\n" + "\n".join(f"- {f}" for f in faults[:20]))
        return "\n\n".join(x for x in t if x) + "\n\nGive your whole answer now, in the form that was asked for."
    # ---------- pieces, checks ----------
    def pieces(self, s):
        e = s.get("each"); FW = self.FW
        if not e or (self.kept.get(s["id"]) or {}).get("whole"): return [Piece(s)]      # whole: the stronger model made all of it at once, so it is one piece from then on
        if isinstance(e, list): return [Piece(s, str(x["name"]), order=str(x.get("order") or "")) for x in e]
        v = self.ctx.get(e["of"], "")
        if e.get("table"):
            L = rows(v if isinstance(v, dict) else read(v)[0], e); n = max(1, int(e.get("at_once") or 1)); G = [L[i:i + n] for i in range(0, len(L), n)]
            return [Piece(s, "+".join(name_of(r) or str(k * n + i + 1) for i, r in enumerate(g)) if n < 3 else f"{name_of(g[0]) or k * n + 1} to {name_of(g[-1]) or k * n + len(g)}", shown({e["table"]: g})) for k, g in enumerate(G)] or [Piece(s)]
        before, L = {"part": FW.in_parts, "row": FW.in_rows, "line": FW.in_lines}[e["by"]](shown(v))
        return [Piece(s, f"{e['by']} {k}", (before + "\n\n" if before else "") + t) for k, t in enumerate(L, 1)] if len(L) > 1 else [Piece(s)]
    def look(self, checks, v, ctx):
        out = []
        for c in checks or []:
            c = {"check": c} if isinstance(c, str) else c
            try: L = CHECKS[c["check"]](v, ctx, c) or []
            except Exception as e: L = []; self.tell(f"The check \"{c['check']}\" itself broke, so it says nothing ({type(e).__name__}: {str(e)[:120]}).")
            out += [f if isinstance(f, dict) else {"text": str(f)} for f in L]
        return out
    def tell(self, t):
        with self.guard: t in self.tells or self.tells.append(t)
    def faults(self, p, v, bad):
        """what code finds in one piece's answer. A check of a whole table (how many rows) is for the joined step; a piece is looked at row by row"""
        if bad: return [bad]
        C_ = p.s.get("checks") or []; C_ = [c for c in C_ if not (p.name and isinstance(c, dict) and c.get("whole"))]; return [f["text"] for f in self.look(C_, v, {**self.ctx, "piece": {"name": p.name, "text": p.text}})]
    # ---------- the ladder ----------
    def mark(self, p): return self.FW.safe_hash(json.dumps([{k: v for k, v in p.s.items() if k != "checks"}, self.system(p.s), self.body(p)], sort_keys=True, ensure_ascii=False, default=str))
    def outer(self, s): return self.FW.safe_hash(json.dumps([self.ctx[x] for x in self.reads(s) if x in self.given], ensure_ascii=False))      # what it reads from outside the block
    def keep(self, p, v, F, **more):
        """more: whole, or done: the round of notes this piece has worked for already"""
        with self.run.lock: self.kept[p.key] = {"in": self.mark(p), "outer": self.outer(p.s), "out": v, "faults": F, **more}; self.run.save_soon(True)
    def climb(self, p, v=None, F=None, wish="", first=True):
        """one piece up its ladder -> (its best answer, the faults left in it). v, F: where it stands already"""
        s, model, how = p.s, p.s.get("model", "haiku"), p.s.get("answers", "json"); sys_ = self.system(s); best = (v, F) if F is not None else None
        def one(model, why, **k):
            v, bad = read(self.ask(model, sys_, self.body(p, **k), p.key, why, s.get("effort")), how); return v, self.faults(p, v, bad)
        def better(x): return best is None or weight(x[1]) < weight(best[1])
        if first:
            n = 1 if wish or v is not None else s.get("tries", 1); why = "note" if wish else "again" if v is not None else "first"; got = side([lambda: one(model, why, earlier=v, wish=wish)] * n, self.job); best = min(got, key=lambda x: weight(x[1]))
        if best[1]:
            x = one(model, "retry", earlier=best[0], faults=best[1], wish=wish); best = x if better(x) else best
        if best[1] and s.get("rescue", "sonnet") and s.get("rescue", "sonnet") != model:
            x = one(s.get("rescue", "sonnet"), "rescue", earlier=best[0], faults=best[1], wish=wish); best = x if better(x) else best
        return best
    def make(self, s):
        """one step, all its pieces -> joined into ctx. What was made from the same things is not made again"""
        P = self.pieces(s); T = [p.key for p in P]
        with self.run.lock: [self.kept.pop(k) for k in list(self.kept) if (k == s["id"] or k.startswith(s["id"] + "/")) and k not in T]
        def one(p):
            had = self.kept.get(p.key); wish = "; ".join(self.wishes.get(p.key) or self.wishes.get(s["id"]) or [])
            if had and had.get("done") == self.round and self.round: return had["out"]      # it has worked for this very note already, before it was broken off
            if had and had["in"] == self.mark(p) and not wish: return had["out"]
            if s.get("code"):
                try: v = CODE[s["code"]]({**self.ctx, "piece": {"name": p.name, "text": p.text}}); F = self.faults(p, v, "")
                except ValueError as e: v, F = {}, [str(e) or "code could not make it"]
            elif self.job.leave: return had["out"] if had else {}
            elif had and self.wishes and not wish and had["outer"] == self.outer(s):      # only something inside the block was changed for a note: its work stands, code looks whether it still fits
                v, F = had["out"], self.faults(p, had["out"], "")
                if F: v, F = self.climb(p, v, F, first=False)
            else: v, F = self.climb(p, had["out"] if had else None, None, wish)
            self.keep(p, v, F, **({"done": self.round} if wish else {}), **({"whole": True} if (had or {}).get("whole") else {})); self.tick(); return v
        out = side([lambda p=p: one(p) for p in P], self.job); self.ctx[s["id"]] = join(out)
    def tick(self):
        with self.guard: self.done += 1
        self.job.tell(f"{self.done} pieces done")
    def owner(self, f):
        """whose work a fault of the end is: the step that wrote that row, else that table -> its pieces"""
        t, r = f.get("table"), f.get("row"); S = [s for s in self.steps if not s.get("code") and (f.get("step") == s["id"] if f.get("step") else isinstance(self.ctx.get(s["id"]), dict) and t in self.ctx[s["id"]])]
        if not S: return []
        P = self.pieces(S[-1]); own = [p for p in P if any(name_of(x) == r for x in rows((self.kept.get(p.key) or {}).get("out"), {"table": t}))] if r else []; return own or P[-1:]
    def all(self):
        """everything the steps gave, as one"""
        out = {}
        for s in self.steps:
            v = self.ctx.get(s["id"])
            if isinstance(v, dict): out.update(v)
        return out
    def left(self):
        """every fault in the block now -> [{text, step or table, row}]"""
        out = []
        for s in self.steps:
            for p in self.pieces(s): out += [{"text": t, "step": s["id"], "piece": p.key} for t in (self.kept.get(p.key) or {}).get("faults") or []]
            v = self.ctx.get(s["id"]); C_ = [c for c in s.get("checks") or [] if isinstance(c, dict) and c.get("whole")]
            if C_ and self.pieces(s)[0].name: out += [{**f, "step": s["id"]} for f in self.look(C_, v, self.ctx)]
        return out + self.look(self.b.get("checks"), self.all(), {**self.ctx, **self.all()})
    def go(self, start=0):
        for s in self.steps[start:]: self.make(s)
    def mend(self):
        """faults that show only when all is together: to who made them, up his ladder; then code again. Once"""
        F = [f for f in self.left() if not f.get("piece")]
        if not F or self.job.leave: return
        at_ = {}
        for f in F:
            for p in self.owner(f): at_.setdefault(p.key, (p, []))[1].append(f["text"])
        if not at_: return
        self.job.tell("Corrects what code found")
        def one(p, T):
            had = self.kept[p.key]; n0 = weight(self.left_with(p, had["out"])); best = (had["out"], had["faults"], n0)
            for model, why in [(p.s.get("model", "haiku"), "retry"), (p.s.get("rescue", "sonnet"), "rescue")]:
                if not best[2] or not model or why == "rescue" and model == p.s.get("model", "haiku"): break
                v, bad = read(self.ask(model, self.system(p.s), self.body(p, earlier=best[0], faults=self.left_with(p, best[0])), p.key, why, p.s.get("effort")), p.s.get("answers", "json")); own = self.faults(p, v, bad); n = weight(self.left_with(p, v))
                if n + weight(own) < best[2] + weight(best[1]): best = (v, own, n)
            self.keep(p, best[0], best[1], **{k: had[k] for k in ("done", "whole") if k in had})
        for p, T in at_.values(): one(p, T); self.rejoin(p.s)                  # one after the other: these pieces were found to be in each other's way
        k = min(self.steps.index(p.s) for p, _ in at_.values())
        for s in self.steps[k + 1:]:                                           # code that worked from them works again; a model's work stands and is looked at
            if s.get("code"): self.make(s)
    def rejoin(self, s): self.ctx[s["id"]] = join([(self.kept.get(p.key) or {"out": {}})["out"] for p in self.pieces(s)])
    def left_with(self, p, v):
        """the faults of the whole that touch this piece, if it were v"""
        was = self.ctx[p.s["id"]]; self.ctx[p.s["id"]] = join([v if q.key == p.key else (self.kept.get(q.key) or {"out": {}})["out"] for q in self.pieces(p.s)])
        try: return [f["text"] for f in self.left() if not f.get("piece") and any(q.key == p.key for q in self.owner(f))]
        finally: self.ctx[p.s["id"]] = was
    def state(self, F): return dict(self.ctx), json.loads(json.dumps(self.kept)), F
    def back_to(self, x):
        with self.run.lock: self.ctx = x[0]; self.kept.clear(); self.kept.update(x[1]); self.run.save_soon(True)
        return x[2]
    def whole(self, F):
        """the last rung: the whole job once by one stronger model, with the faults that are left; a second time only to correct. Kept only when it has fewer faults -> the faults left"""
        model = self.b.get("whole", "sonnet"); S = [s for s in self.steps if not s.get("code")]
        if not model or not F or self.job.leave or not S or len(S) == 1 and not S[0].get("each") and S[0].get("rescue", "sonnet") == model: return F      # one step without pieces: that model has had it whole already
        self.job.tell("The stronger model does it whole"); best = self.state(F)
        sys_ = "You make one part of a video alone, in several steps. You have no tools.\n\n" + "\n\n".join(f"## STEP {s['id']}\n{self.system(s)}" for s in S) + "\n\nThis is one answer: every step in this order, each whole, each under its own line === <step> ===, and nothing else."
        facts = "\n\n".join(self.FW.told(self.run.Q[x], c) for x, c in self.given.items() if x in self.job.reads); wish = "; ".join(dict.fromkeys(w for L in self.wishes.values() for w in L))
        for why in ("whole", "whole, corrected"):
            now = "\n\n".join(f"=== {s['id']} ===\n{shown(self.ctx[s['id']])}" for s in S)
            a = self.ask(model, sys_, facts + ("\n\nA WISH FOR THIS WORK\n- " + wish if wish else "") + "\n\nTHE WORK AS IT IS NOW\n" + now + "\n\nCODE FOUND THIS IN IT. Correct it; you may do any step anew\n" + "\n".join(f"- {f['text']}" for f in F[:30]), "whole", why)
            M = list(re.finditer(r"^=== ?([a-z][a-z0-9_]*) ?===[ \t]*$", a, re.M)); got = {m[1]: a[m.end():e.start() if e else len(a)] for m, e in zip(M, M[1:] + [None])}
            for s in self.steps:
                if s.get("code"): self.make(s); continue
                p = Piece(s); v, bad = read(got.get(s["id"], ""), s.get("answers", "json"))
                with self.run.lock: [self.kept.pop(k) for k in list(self.kept) if k == s["id"] or k.startswith(s["id"] + "/")]
                self.ctx[s["id"]] = v; self.keep(p, v, self.faults(p, v, bad), whole=True, **({"done": self.round} if self.round else {}))
            F = self.left(); best = self.state(F) if weight(F) < weight(best[2]) else best
            if not F: break
        return self.back_to(best)
    # ---------- the seat: whose is a note ----------
    def seat(self, words):
        """a note, a fault sent back, a request -> self.wishes {piece or step: [what is wished there]}"""
        was = self.kept.get("?seat") or {}
        if was.get("round") == self.round: self.wishes = was["wishes"]; return      # asked and paid before it was broken off
        self.wishes = self.whose(words)
        with self.run.lock: self.kept["?seat"] = {"round": self.round, "wishes": self.wishes}; self.run.save_soon(True)
    def whose(self, words):
        S = [s for s in self.steps if not s.get("code")]; P = {p.key: p for s in S for p in self.pieces(s) if p.key in self.kept}
        if len(P) == 1: return {k: list(words) for k in P}
        what = "\n".join(f"- {s['id']}: {' '.join(str(s['works']).split())[:300]}" + (f" Its pieces: {', '.join(k for k in P if k.startswith(s['id'] + '/'))}" if s.get("each") else "") for s in S); now = "\n\n".join(f"{s['id'].upper()}\n{shown(self.ctx.get(s['id'], ''))[:12000]}" for s in S)
        sys_ = "You decide whose work a note is about. You have no tools and change nothing yourself.\nAnswer with one JSON object: {\"to\": [{\"who\": \"<a name from the list, exactly>\", \"wish\": \"what is to be changed there, in one or two sentences, with the names of the rows\"}]}\nName as few as possible: the one who decides the thing the note speaks of. A wish keeps the meaning of the note and adds nothing. When a step has pieces, name the piece."
        text = f"WHO MAKES WHAT\n{what}\n\nTHE WORK AS IT IS NOW\n{now}\n\nTHE NOTE\n" + "\n".join(f"- {w}" for w in words); why = "seat"
        for _ in (1, 2):
            v, bad = read(self.ask(self.b.get("seat", "haiku"), sys_, text, "seat", why)); L = [x for x in v.get("to") or [] if isinstance(x, dict)] if isinstance(v.get("to"), list) else []; ok = {k: [str(x.get("wish") or "")] for x in L if (k := str(x.get("who") or "").strip()) in (*P, *(s["id"] for s in S))}
            if ok and all(w[0].strip() for w in ok.values()): return {k: [f"{w[0]} (the words of the note: {' / '.join(words)[:600]})"] for k, w in ok.items()}
            text += f"\n\nYour answer could not be used ({bad or 'a name that is not in the list, or no wish'}). The names are: {', '.join([*P, *(s['id'] for s in S)])}"; why = "seat again"
        return {k: list(words) for k in P}                                     # nobody is passed over: then everybody hears it, and keeps what it does not touch
    # ---------- the whole block ----------
    def words(self):
        j = self.job; R = [x for x in self.run.r["requests"] if x["id"] in j.requests and x["state"] == "open"]; one = lambda x: (f"at {x['at']} s: " if x.get("at") is not None else "") + (f"{x['item']}: " if x.get("item") else "")
        return [one(x) + x["text"] for x in j.notes] + [one(p) + str(p["problem"]) + (f" What to do: {p['fix']}" if p.get("fix") else "") for p in j.problems] + [x["text"] + (f" It offers: {x['offer']}" if x.get("offer") else "") for x in R] + [f"{d['question']} He decided: {d['answer']}" for d in j.decided]
    def result(self):
        g = self.b.get("gives") or {self.FW.texts_of(self.job)[0]: [s["id"] for s in self.steps]}; out = {}
        for r, S in g.items():
            if r not in self.job.gives: continue
            L = [self.ctx.get(i, "") for i in (S if isinstance(S, list) else [S])]; V = [v for v in L if v not in ("", {}, None)]; v = join_steps(V); out[r] = content(shown(v), data={"block": v} if isinstance(v, dict) else None)
        return out
    def work(self):
        job, W = self.job, self.words(); self.round = self.FW.safe_hash(json.dumps([[x.get("id") or x for x in L] for L in (job.notes, job.problems, job.requests and [{"id": x} for x in job.requests] or [], job.decided)], default=str)) if W else ""
        if job.again and not (job.resume and self.kept):
            with self.run.lock: self.kept.clear()
        if W and self.kept:                                                    # first the block stands as it was, then the note moves only its own part of it
            for s in self.steps: self.make(s) if s.get("code") else self.rejoin(s)
            self.seat(W)
        for s in self.steps: self.make(s)
        F = self.left(); sign = lambda F: sorted(f["text"] for f in F)
        if F and sign(F) != (self.kept.get("?left") or {}).get("faults"): self.mend(); F = self.whole(self.left())      # what nothing could repair before is not paid for again
        with self.run.lock:                                                    # all of it fits together now: the marks say so
            for s in self.steps:
                for p in self.pieces(s):
                    if p.key in self.kept: self.kept[p.key]["in"] = self.mark(p)
            self.kept["?left"] = {"faults": sign(F)}; self.kept.pop("?seat", None)
        if F: self.tell("Code checked my work, and this is still in it after every repair:\n" + "\n".join(f"- {f['text']}" for f in F[:12]))
        out = self.result(); import flow_tools as T
        bad = T.check(job, {g: c["text"] for g, c in out.items()}) if out else []
        if bad: self.tell("Code looked at the finished work and found this:\n" + "\n".join(f"- {x}" for x in bad[:12]))
        said = f"The note went to: {', '.join(self.wishes)}." if self.wishes else ""
        return {**out, "said": said, **({"tell": "\n".join(self.tells)} if self.tells else {}), **({"reply": said or "It was changed."} if job.requests else {})}
def join_steps(V):
    if len(V) == 1: return V[0]
    if all(isinstance(v, dict) for v in V): return {k: x for v in V for k, x in v.items()}
    return "\n\n".join(shown(v) for v in V)
def side(F, job):
    """these at once (AT_ONCE at most), each belonging to the step -> what they gave, in order. The first that is stopped, paused or broken is raised when all have ended"""
    if len(F) == 1: return [F[0]()]
    out, bad, room = [None] * len(F), [], threading.Semaphore(AT_ONCE)
    def one(k):
        with room, safe.working_for(job):
            if bad: return                                                     # nothing new is begun, and paid, once one of them did not get through
            try: out[k] = F[k]()
            except BaseException as e: bad.append(e)
    TH = [threading.Thread(target=one, args=(k,), daemon=True) for k in range(len(F))]; [t.start() for t in TH]; [t.join() for t in TH]
    if bad: raise next((e for c in (Stopped, safe.LimitReached, Paused) for e in bad if isinstance(e, c)), bad[0])
    return out
def run(job, maker):
    import flow_work as FW
    b = job.step["block"]; bad = wrong(b, FW.texts_of(job), [x for x in job.used]) or ([f"this app has not got {', '.join(L)}"] if (L := named(b)) else [])
    if any(job.run.Q[g]["kind"] in FW.BY_CODE for g in job.gives): bad.append("a block gives texts and lists; a film or a change is made by the agent or the tool after it")
    if bad: raise Broke("the design inside this agent cannot work: " + "; ".join(bad[:4]), True)
    return Block(job, maker).work()
