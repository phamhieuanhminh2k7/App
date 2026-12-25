"""How cheap workers are STRUCTURED inside one agent's block: a design as data, the rule that picks one, and the run of it.

A design is five choices:
  gets     what one worker gets: "all" (the whole job), "layer" (one table after the other), "piece" (its own rows, side by side),
           "try" (the whole job, several times), "think" (one thinks in words, the next writes), "choices" (only decides; code writes every number)
  carried  what goes from worker to worker: "nothing", "result" (what is made so far), "words" (a plan in words)
  check    who checks before the ladder: "code", "self" (the maker works through the rules first), "reviewer" (a second worker reads it)
  repair   how many times the same worker gets its faults back before a stronger model is asked (1)
  strong   where the stronger model sits: "last" (only on the ladder), "first" (it makes the job's STRONG layer), "all" (no cheap worker)
Every design ends in the same LADDER: code names the fault -> the same worker once more -> one strong call for the faulty tables only
-> the whole job by the strong model -> given up. No model name, no app and no page is known here: `call(role, model, prompt)` is handed in
and gives {"ok", "text", "dollars", "seconds"}; `model` is "cheap" or "strong".
A job is a module or a dict with: INPUT GOAL RULES FORM EXAMPLE LAYERS STRONG PIECES join CHOICE_FORM CHOICE_EXAMPLE build check PROPERTIES
(research/foundation/designs/JOB_SPEC.md says what each is).   Check, free: python tools/test_block_design.py"""
import json, re
from concurrent.futures import ThreadPoolExecutor

def _d(title, gets="all", carried="nothing", check="code", strong="last", count=1): return dict(title=title, gets=gets, carried=carried, check=check, repair=1, strong=strong, count=count)
DESIGNS = {
    "one":         _d("one call"),
    "selfcheck":   _d("one call that works through the rules first", check="self"),
    "steps":       _d("one thinks in words, the next writes", gets="think", carried="words"),
    "layers":      _d("layer after layer on one carried thing", gets="layer", carried="result"),
    "side":        _d("side by side, code joins", gets="piece"),
    "reviewer":    _d("a maker with a reviewer inside", check="reviewer"),
    "tries":       _d("three tries and a pick", gets="try", count=3),
    "form":        _d("a form: the worker decides, code writes every number", gets="choices"),
    "strongfirst": _d("the strong model makes the deciding layer, cheap workers the rest", gets="layer", carried="result", strong="first"),
    "strong":      _d("the strong model alone", strong="all"),
}
RUNGS = ("first", "retry", "strong piece", "strong whole", "given up")

class Job:
    """the same access to a module or a dict"""
    def __init__(self, given): self._g = given
    def __getattr__(self, name):
        g = self.__dict__["_g"]
        if isinstance(g, dict):
            if name in g: return g[name]
            raise AttributeError(name)
        return getattr(g, name)

def read(text):
    """the JSON object in an answer; ValueError in plain words"""
    t = str(text or ""); t = t.rsplit("ANSWER:", 1)[-1]; t = re.sub(r"```\w*", "", t); a, b = t.find("{"), t.rfind("}")
    if a < 0 or b < a: raise ValueError("the answer holds no JSON object")
    try: d = json.loads(t[a:b + 1], strict=False)
    except ValueError as e: raise ValueError(f"the answer is not valid JSON: {e}")
    if not isinstance(d, dict): raise ValueError("the answer is not one JSON object")
    return d

def copy(x): return json.loads(json.dumps(x))
def faults_of(job, result):
    try: return list(job.check(copy(result)))
    except Exception as e: return [{"key": "", "text": f"the result could not be read by the check ({type(e).__name__}: {e})"}]
def say(faults): return "\n".join(f"- {('[' + f['key'] + '] ') if f.get('key') else ''}{f['text']}" for f in faults[:12])
def j(x): return json.dumps(x, ensure_ascii=False, separators=(",", ":"))

def order(job, task, form=None, example=None, more=""):
    """facts first, the task last (a tempting task before the facts makes a cheap worker drift)"""
    rules = "\n".join(f"{i + 1}. {r}" for i, r in enumerate(job.RULES))
    return (f"THE FACTS\n{job.INPUT}\n\nTHE JOB\n{job.GOAL}\n\nTHE RULES (code checks them)\n{rules}\n\nTHE FORM OF THE RESULT\n{form or job.FORM}\n\n"
            f"A FILLED EXAMPLE FOR ANOTHER SUBJECT (take its form, not its content)\n{example or job.EXAMPLE}\n\n{more}YOUR TASK\n{task}")
WHOLE = "Make the whole result. Answer with the one JSON object only."

class Run:
    def __init__(self, design, job, call, until="given up", strong_part=None):
        self.name = design if isinstance(design, str) else design.get("title", "own"); self.d = DESIGNS[design] if isinstance(design, str) else design
        self.job, self._call, self.until, self.strong_part = Job(job), call, until, strong_part
        self.ledger, self.seconds, self.units, self.result, self.choice = [], 0, [], None, None

    def ask(self, asks, rung):
        """one stage: calls that run side by side; the clock counts the slowest"""
        one = lambda a: self._call(a["role"], a["model"], a["prompt"])
        if len(asks) == 1: got = [one(asks[0])]
        else:
            with ThreadPoolExecutor(len(asks)) as p: got = list(p.map(one, asks))
        for a, r in zip(asks, got): self.ledger.append(dict(role=a["role"], model=a["model"], rung=rung, dollars=r.get("dollars", 0) or 0, seconds=r.get("seconds", 0) or 0, ok=bool(r.get("ok"))))
        self.seconds += max([r.get("seconds", 0) or 0 for r in got] or [0]); return [r.get("text") or "" for r in got]

    def unit(self, name, prompt, model="cheap", keys=None): return dict(name=name, prompt=prompt, model=model, keys=keys, text="", value=None, fault="")
    def take(self, u, text):
        u["text"] = text
        try:
            v = read(text)
            if u["keys"]:
                miss = [k for k in u["keys"] if k not in v]; v = {k: v[k] for k in u["keys"] if k in v}
                if miss: raise ValueError(f"the answer lacks {', '.join(miss)}")
            u["value"], u["fault"] = v, ""
        except ValueError as e: u["fault"] = str(e)

    def layer_unit(self, l, model="cheap"):
        made = {k: v for u in self.units if u["value"] for k, v in u["value"].items()}
        more = f"MADE BY THE WORKERS BEFORE YOU (keep to it, it stays as it is)\n{j(made)}\n\n" if made else ""
        task = f"You are the worker for the layer \"{l['name']}\": {l['order']}\nOthers make the rest. Answer with one JSON object that holds only: {', '.join(l['keys'])}."
        return self.unit(l["name"], order(self.job, task, more=more), model, l["keys"])

    def put(self):
        """the workers' parts -> self.result, and the faults"""
        got, J = self.d["gets"], self.job; broken = [dict(key=(u["keys"] or [""])[0], piece=u["name"], text=u["fault"]) for u in self.units if u["value"] is None or u["fault"]]
        if broken: self.result = None; return broken
        try:
            if got == "choices": self.choice = self.units[0]["value"]; self.result = J.build(copy(self.choice))
            elif got == "piece": self.result = J.join({u["name"]: copy(u["value"]) for u in self.units})
            elif got == "layer": self.result = {k: v for u in self.units for k, v in u["value"].items()}
            else: self.result = self.units[0]["value"]
        except ValueError as e: self.result = None; return [dict(key="", text=str(e))]
        except Exception as e: self.result = None; return [dict(key="", text=f"the answer has the wrong form ({type(e).__name__}: {e})")]
        return faults_of(J, self.result)

    def start(self):
        d, J = self.d, self.job; got = d["gets"]
        if d["strong"] == "all": self.units = [self.unit("whole", order(J, WHOLE), "strong")]; self.fill(self.units); return
        if got == "layer":
            layers = list(J.LAYERS)
            if d["strong"] == "first": layers.sort(key=lambda l: l["name"] != J.STRONG)
            for l in layers:
                first = d["strong"] == "first" and l["name"] == J.STRONG; u = self.layer_unit(l, "strong" if first else "cheap")
                if first and self.strong_part: self.take(u, j(self.strong_part))
                else: self.fill([u])
                self.units.append(u)
            return
        if got == "piece":
            self.units = [self.unit(p["name"], order(J, f"Several workers make this side by side and do not see each other; code joins the parts. Your part is \"{p['name']}\": {p['order']}\nAnswer with one JSON object in the full form that holds only your part.")) for p in J.PIECES]; self.fill(self.units); return
        if got == "choices":
            self.units = [self.unit("choices", order(J, "Decide only. Code works out every number and place from your choices. Answer with the one JSON object of the form only.", J.CHOICE_FORM, J.CHOICE_EXAMPLE))]; self.fill(self.units); return
        if got == "think":
            plan = self.ask([dict(role="thinker", model="cheap", prompt=order(J, "Another worker makes the result after you. Write the work sheet for that worker, at most 300 words: first one line a row, what is shown and what for, then the sizes, places and seconds to use, so that every rule is kept."))], "first")[0]
            self.units = [self.unit("writer", order(J, WHOLE, more=f"THE PLAN OF THE WORKER BEFORE YOU\n{plan}\n\n"))]; self.fill(self.units); return
        if got == "try":
            us = [self.unit(f"try {i + 1}", order(J, WHOLE)) for i in range(d.get("count", 3))]; self.fill(us); scored = []
            for u in us: self.units = [u]; scored.append((len(self.put()) if not u["fault"] else 99, u))
            least = min(s for s, _ in scored); best = [u for s, u in scored if s == least]; self.units = [best[0]]
            if len(best) > 1 and least < 99:
                shown = "\n\n".join(f"RESULT {i + 1}\n{j(u['value'])}" for i, u in enumerate(best))
                t = self.ask([dict(role="picker", model="cheap", prompt=f"THE FACTS\n{J.INPUT}\n\nTHE JOB\n{J.GOAL}\n\n{shown}\n\nYOUR TASK\nWhich result does the job best for the viewer? Answer with its number only.")], "first")[0]
                m = re.search(r"\d+", t); n = int(m.group()) - 1 if m else 0; self.units = [best[n] if 0 <= n < len(best) else best[0]]
            return
        task = WHOLE
        if d["check"] == "self": task = "Make the whole result. Deliver two things: first a check list with one short line a rule (the rule's number and the numbers in your result that keep it), then a line ANSWER: and after it the one JSON object only. If a line of the list shows a broken rule, the JSON must already hold the repaired numbers."
        self.units = [self.unit("maker", order(J, task))]; self.fill(self.units)
        if d["check"] == "reviewer" and not self.units[0]["fault"]:
            u = self.units[0]; rules = "\n".join(f"{i + 1}. {r}" for i, r in enumerate(J.RULES))
            t = self.ask([dict(role="reviewer", model="cheap", prompt=f"THE FACTS\n{J.INPUT}\n\nTHE JOB\n{J.GOAL}\n\nTHE RULES\n{rules}\n\nTHE FORM\n{J.FORM}\n\nTHE RESULT OF ANOTHER WORKER\n{j(u['value'])}\n\nYOUR TASK\nCheck the result against every rule and against the job. Work the numbers out. Then write a line ANSWER: and after it either the word OK, or one line per fault: where it is, what is wrong, what it must be. Only true faults.")], "first")[0]
            said = t.rsplit("ANSWER:", 1)[-1].strip()
            if not re.match(r"\W*ok\b", said, re.I): self.again(u, said, "first")

    def fill(self, units, rung="first"):
        for u, t in zip(units, self.ask([dict(role=u["name"], model=u["model"], prompt=u["prompt"]) for u in units], rung)): self.take(u, t)

    def again(self, u, faults, rung):
        p = u["prompt"] + f"\n\nYOUR ANSWER BEFORE\n{u['text'].rsplit('ANSWER:', 1)[-1].strip()}\n\nWHAT IS WRONG WITH IT\n{faults}\n\nRepair exactly this, keep everything else as it was, and break no other rule. Answer again in full with the one JSON object only."
        old = dict(u); self.take(u, self.ask([dict(role=u["name"], model=u["model"], prompt=p)], rung)[0])
        if u["fault"] and not old["fault"]: u.update(old)

    def owners(self, faults):
        """which worker made the fault: by the piece code names, by the table, by a row's name in the fault; else all of them"""
        if len(self.units) == 1: return [(self.units[0], faults)]
        out = {}
        for f in faults:
            mine = [u for u in self.units if f.get("piece") == u["name"]] or [u for u in self.units if u["keys"] and f.get("key") in u["keys"]]
            if not mine and self.d["gets"] == "piece":
                names = lambda u: [str(r.get("id", r.get("name"))) for t in (u["value"] or {}).values() if isinstance(t, list) for r in t if isinstance(r, dict) and (r.get("id") or r.get("name"))]
                mine = [u for u in self.units if any(re.search(r"(?<!\w)" + re.escape(n) + r"(?!\w)", f["text"]) for n in names(u))]
            for u in mine or self.units: out.setdefault(u["name"], (u, []))[1].append(f)
        return list(out.values())

    def go(self):
        J = self.job; self.start(); faults = self.put(); self.first_faults = [f["text"] for f in faults]; rung = "first"; n = 0
        while faults and n < self.d["repair"] and self.until != "first":
            n += 1; rung = "retry"; before = self.seconds; slow = 0
            for u, fs in self.owners(faults):                                  # they do not see each other: the clock counts the slowest
                self.seconds = before; self.again(u, say(fs), "retry"); slow = max(slow, self.seconds - before)
            self.seconds = before + slow; faults = self.put()
        if faults and self.until in ("strong piece", "strong whole", "given up") and self.d["strong"] != "all":
            rung = "strong piece"
            if self.d["gets"] == "choices":
                u = self.units[0]; u["model"] = "strong"; self.again(u, say(faults), rung); faults = self.put()
            elif self.result is not None:
                keys = [k for k in dict.fromkeys(f.get("key") for f in faults) if k in self.result] or list(self.result)
                p = order(J, f"Another worker made this result:\n{j(self.result)}\n\nCode found:\n{say(faults)}\n\nRepair it. Change only what the faults need. Answer with one JSON object that holds only the tables you changed, each table in full (likely: {', '.join(keys)}).")
                t = self.ask([dict(role="strong repair", model="strong", prompt=p)], rung)[0]
                try: self.result = {**self.result, **{k: v for k, v in read(t).items() if k in self.result}}; faults = faults_of(J, self.result)
                except ValueError: pass
        if faults and self.until in ("strong whole", "given up") and self.d["strong"] != "all":
            rung = "strong whole"; u = self.unit("strong whole", order(J, WHOLE), "strong"); self.fill([u], rung); kept = self.d; self.d = DESIGNS["strong"]; self.units = [u]; self.choice = None; faults = self.put()
            if faults: self.again(u, say(faults), rung); faults = self.put()
            self.d = kept
        if faults and self.until == "given up": rung = "given up"
        return dict(design=self.name, ok=not faults, rung=rung, result=self.result, choice=self.choice, faults=[f["text"] for f in faults], first_faults=self.first_faults,
                    dollars=round(sum(x["dollars"] for x in self.ledger), 6), seconds=round(self.seconds, 1), calls=len(self.ledger), ledger=self.ledger)

def run(design, job, call, until="given up", strong_part=None):
    """-> {ok, rung, result, choice, faults, first_faults, dollars, seconds, calls, ledger}. `until`: the last rung allowed.
    `strong_part`: the STRONG layer made once before (a library), so that it is not paid again."""
    return Run(design, job, call, until, strong_part).go()

# ---- a note on a finished result ----------------------------------------------------------------------------------------------
def cells(x, at=""):
    """{path: value}; rows go by their name: things[jar].size"""
    out = {}
    if isinstance(x, dict):
        for k, v in x.items(): out.update(cells(v, f"{at}.{k}" if at else str(k)))
    elif isinstance(x, list):
        named = all(isinstance(r, dict) and (r.get("id") is not None or r.get("name") is not None) for r in x) and x
        for i, r in enumerate(x): out.update(cells(r, f"{at}[{(r.get('id') if r.get('id') is not None else r.get('name')) if named else i}]"))
    else: out[at] = x
    return out
def changed(before, after):
    a, b = cells(before), cells(after); return sorted(k for k in {*a, *b} if a.get(k, "\0") != b.get(k, "\0"))

def _place(d, path):
    """-> (holder, key) of a path like things[jar].size ; LookupError if it is not there"""
    parts = re.findall(r"\[([^\]]*)\]|([^.\[\]]+)", path); here = d; hold = None
    for n, (row, key) in enumerate(parts):
        if row or not key:
            if not isinstance(here, list): raise LookupError(path)
            i = next((i for i, r in enumerate(here) if isinstance(r, dict) and row in (str(r.get("id")), str(r.get("name")))), None)
            if i is None: i = int(row) if row.isdigit() and int(row) < len(here) else None
            if i is None: raise LookupError(f"there is no row '{row}' ({path})")
            hold = (here, i); here = here[i]
        else:
            if not isinstance(here, dict): raise LookupError(path)
            hold = (here, key)
            if key not in here:
                if n == len(parts) - 1: return hold
                raise LookupError(f"there is no '{key}' ({path})")
            here = here[key]
    if hold is None: raise LookupError(path)
    return hold
def apply(d, changes):
    """the changes of a note, worked out by code: set, scale (times), shift (plus), remove, add (a row to a table)"""
    d = copy(d)
    for c in changes:
        op, path, v = str(c.get("do", "set")), str(c.get("path", "")), c.get("value"); h, k = _place(d, path)
        if op == "add":
            if not isinstance(h[k], list) or not isinstance(v, dict): raise ValueError(f"add needs a table and a whole row ({path})")
            h[k].append(v)
        elif op == "remove": del h[k]
        elif op in ("scale", "shift"):
            if isinstance(h[k], bool) or not isinstance(h[k], (int, float)): raise ValueError(f"{path} is no number")
            n = h[k] * float(v) if op == "scale" else h[k] + float(v); h[k] = round(n) if isinstance(h[k], int) and abs(n) >= 10 else round(n, 3)
        elif op == "set": h[k] = v
        else: raise ValueError(f"unknown change '{op}'")
    return d

def fix(job, made, note, call, way=None):
    """a note carried out. way: "cells" (a cheap worker names the cells, code writes them), "choice" (the same on the small form, code builds
    again), "maker" (the whole result is written again by a cheap worker). -> {ok, result, choice, changed, faults, dollars, seconds, way}"""
    J = Job(job); way = way or ("choice" if made.get("choice") else "cells"); led = []; base = made["choice"] if way == "choice" else made["result"]
    rules = "\n".join(f"{i + 1}. {r}" for i, r in enumerate(J.RULES)); form = J.CHOICE_FORM if way == "choice" else J.FORM
    head = f"THE FACTS\n{J.INPUT}\n\nTHE RULES (code checks them)\n{rules}\n\nTHE FORM\n{form}\n\nTHE FINISHED RESULT\n{j(base)}\n\nTHE USER'S NOTE\n\"{note}\"\n\nYOUR TASK\n"
    if way == "maker": task = "Carry out the note. Change only what the note asks for and what must follow from it. Give the WHOLE result back as one JSON object only."
    else: task = ("Carry out the note with as few changes as possible: only what the note asks for, and what must follow so that no rule breaks. Answer with JSON only: {\"changes\":[{\"do\":\"set\",\"path\":\"table[row name].column\",\"value\":...}]}. "
                  "do is one of: set (a new value), scale (a number times value: bigger 1.3, much 1.6, a little 1.15), shift (a number plus value), remove (path of a row), add (path of a table, value a whole new row).")
    said = ""; result = choice = None; faults = []
    for n in (1, 2):
        r = call("note", "cheap", head + task + said); led.append(r)
        try:
            d = read(r.get("text")); new = d if way == "maker" else apply(base, d.get("changes") or [])
            if new == base: raise ValueError("nothing was changed")
            if way == "choice": choice = new; result = J.build(copy(new))
            else: result = new
            faults = [f["text"] for f in faults_of(J, result)]
        except (ValueError, LookupError, TypeError, AttributeError) as e: result = None; faults = [str(e)]
        if not faults: break
        said = f"\n\nYOUR ANSWER BEFORE\n{r.get('text')}\n\nWHAT IS WRONG WITH IT\n" + "\n".join("- " + f for f in faults[:12]) + "\n\nIt was not taken. Answer again in full, from the finished result above."
    ok = not faults
    return dict(ok=ok, way=way, result=result if ok else made["result"], choice=choice if ok else made.get("choice"), changed=changed(made["result"], result) if ok else [], faults=faults, tries=n,
                dollars=round(sum(x.get("dollars", 0) or 0 for x in led), 6), seconds=round(sum(x.get("seconds", 0) or 0 for x in led), 1))

def pick(properties):
    """THE RULE -> the name of a design. A FIRST GUESS, not a result: the big run stopped after 1 or 2 runs a cell, no stills were judged
    and the fresh jobs were never run (research/foundation/designs/REPORT.md)"""
    if properties["new"] == "drawn": return "strongfirst"
    return "form"

# ================================================ HOW THE WORKERS TALK ================================================
# A way is how what one worker decided reaches the next. way(name, job) makes the block (engine/flow_block.py) for ANY job of engine/block_jobs.py out of it; pick_way(about) chooses.
WAYS = {
    "one":         "no team: the strong model does the whole job alone",
    "one_cheap":   "no team: one cheap worker does the whole job alone",
    "chain":       "a chain: each reads only the hand-over note of the one before, in plain words",
    "chain_form":  "a chain: the same, but each hands on filled rows instead of words",
    "chain_plan":  "a chain: notes in plain words, and everybody also reads the plan himself",
    "sheet":       "one shared sheet: code begins it, each writes his own cells, the checker may write over anybody's, the last one makes the result from it",
    "manager":     "a strong manager: each worker hears only the order the manager wrote for him; the manager collects and sends corrections back once",
    "review":      "everybody reads the plan and what was made before him; a strong reviewer sends named faults back to who made them, two looks",
    "side":        "a contract: names agreed on beforehand, each owns his own table, all at work at once, code joins",
    "round":       "the contract, all at once, then once more all at once: now each sees the others' tables and fits his own to them",
    "line":        "the contract, one after the other: each sees the tables made before him, code joins",
    "line_lead":   "the same, the first table made by the strong model",
    "line_tries":  "the same as line, the first table made three times at once by cheap workers; code keeps the one with the fewest faults",
    "line_check":  "the same, with a cheap reviewer who sends faults back",
    "side_review": "the contract, all at once, and a strong reviewer who sends faults back once",
    "line_review": "the contract, one after the other, and a strong reviewer who sends faults back once",
}
def way(name, job, strong="sonnet", cheap="haiku", safe=True, log=False):
    """the block of small workers that does this job, talking in this way. safe: a table that stays wrong after one repair goes to the strong model (about 35 credits a table). Never the whole job: over a few small faults that cost 336 to 458 credits in two real runs, about as much as the strong model alone; log: a worker writes the change log too"""
    if name not in WAYS: raise ValueError(f"there is no way '{name}'; there are: {', '.join(WAYS)}")
    F, X, R, main = job["free"], job["fixed"], job["resources"], job["main"]; rung = {"rescue": strong if safe else None}
    def step(r, reads, model=None, **k):
        s = {"id": r["id"], "works": r["works"] + (f"\n\n{r['card']}" if r.get("card") else ""), "model": model or cheap, "reads": reads, "form": r.get("form", ""), "example": r.get("example"), "rules": [*r.get("rules", []), "Check your answer against every rule before you give it."], "answers": r.get("answers"), "checks": r.get("checks", []), "patch": True, **rung, **k}
        return {a: b for a, b in s.items() if b not in (None, "", []) or a in ("rescue", "reads")}
    def ask_faults(id_, r, model, reads, who, rounds):
        return step({"id": id_, "works": r["works"] + "\n\nWHO MADE WHAT\n" + "\n".join(f"- {w['id']}: {w['works'].split(chr(10))[0]}" for w in who), "form": "{\"faults\": [{\"to\": \"" + "\" | \"".join(w["id"] for w in who) + "\", \"item\": \"shot_20\", \"fault\": \"what is wrong, with the numbers\", \"fix\": \"what it has to be\"}]}\nNo fault: {\"faults\": []}",
                     "rules": ["Only faults that a viewer would notice or that contradict the plan. Taste is none.", "At most 12, the worst first."], "checks": [{"check": "one_of", "table": "faults", "column": "to", "values": [w["id"] for w in who]}]}, reads, model, sends=True, rounds=rounds, patch=None)
    free = [*F["decide"], F["make"]]; every = {**F["make"], "card": "\n\n".join(dict.fromkeys(r["card"] for r in free if r.get("card"))), "rules": list(dict.fromkeys(x for r in free for x in r.get("rules", []) if not x.startswith("One row")))}; S, checks, rest = [], [], list(job["finish"])
    logger = [step(F["log"], [F["make"]["id"]], follow=True)] if log and F.get("log") else []
    if name in ("one", "one_cheap"):
        S = [step({**every, "works": "You do this job alone. " + " ".join(r["works"].split("\n")[0] for r in F["decide"]) + "\nAnd you do not only decide it, you make it: " + F["make"]["works"]}, R, strong if name == "one" else cheap)]
    elif name.startswith("chain"):
        before = []
        for k, r in enumerate(F["decide"]):
            after = free[k + 1]; reads = [*(R if not k else r["needs"] if name == "chain_plan" else []), *([x["id"] for x in F["decide"][:k]] if name == "chain_form" else before[-1:])]
            if name == "chain_form": S.append(step(r, reads, follow=bool(k)))
            else: S.append(step({**r, "form": "a hand-over note in plain words, one paragraph for each shot, begun with its name (shot_01 ...)", "example": None, "checks": [], "answers": "text", "works": r["works"] + f"\n\nTHE HAND-OVER. The next worker is \"{after['id']}\": {after['works'].split(chr(10))[0]}\n" + ("He also reads the plan himself; your note says what you decided." if name == "chain_plan" else "He sees nothing but your note, and those after him see only his. So it holds everything they need: what you decided, and everything of what you were given that they need too, with its numbers.")}, reads, follow=bool(k)))
            before.append(r["id"])
        S.append(step(F["make"], [*(F["make"]["needs"] if name == "chain_plan" else []), *([x["id"] for x in F["decide"]] if name == "chain_form" else before[-1:])], follow=True))
        if F.get("check"): S.append(step({**F["check"], "form": F["make"].get("form"), "answers": F["make"].get("answers", "json"), "checks": F["make"].get("checks", []), "card": F["make"].get("card", ""), "works": F["check"]["works"] + " Give only what you correct, whole; when nothing is wrong, say OK."}, [*F["check"]["needs"], F["make"]["id"]], into=F["make"]["id"]))
        S += logger
    elif name == "sheet":
        S = [{"id": "sheet", "code": job["base"]["code"]}]; own = lambda r, c: step({**r, "form": (r.get("form") or "").replace(f'"{r["id"]}"', '"sheet"'), "example": {"sheet": next(iter(r["example"].values()))} if r.get("example") else None, "checks": [], "works": r["works"] + f"\n\nTHE SHARED SHEET. All workers read and write one sheet, one row for each shot; it begins with what was planned. You write your own cells ({', '.join(c)}). Give only the rows with their id and your cells."}, [*(x for x in r["needs"] if x != main), "sheet"], into="sheet")
        S += [own(r, r["cells"]) for r in F["decide"]]
        if F.get("check"): S.append(own({**F["check"], "form": "{\"sheet\": [{\"id\": \"shot_20\", \"" + "\" | \"".join(c for r in F["decide"] for c in r["cells"]) + "\": \"the corrected cell, whole\"}]}\nNothing is wrong: {\"sheet\": []}"}, [c for r in F["decide"] for c in r["cells"]]))
        S += [step(F["make"], ["sheet", *(x for x in F["make"]["needs"] if x != main)], follow=True), *logger]
    elif name == "manager":
        orders = step({"id": "manage", "works": "You are the manager of a team of small, cheap workers. They see nothing of what you see: each hears only the order you write for him (the later ones also see what the earlier ones made). You decide nothing in their place that they can decide, but everything they need to know stands in your order: every size, count, side, name and picture number, shot by shot.\n\nTHE JOB\n" + F["make"]["works"].split("\n")[0] + "\n\nYOUR WORKERS\n" + "\n".join(f"- {r['id']}: {r['works'].split(chr(10))[0]}" for r in free), "form": "{\"orders\": [" + ", ".join(f'{{\"to\": \"{r["id"]}\", \"order\": \"...\"}}' for r in free) + "]}", "checks": [{"check": "table", "table": "orders", "min": len(free), "need": ["to", "order"]}, {"check": "one_of", "table": "orders", "column": "to", "values": [r["id"] for r in free]}]}, R, strong, patch=None)
        h = {"hears": {"of": "manage", "table": "orders", "column": "to"}}; S = [orders, *(step(r, ["manage"], beside=True if k else None, **h) for k, r in enumerate(F["decide"])), step(F["make"], ["manage", *(r["id"] for r in F["decide"])], follow=True, **h)]
        S.append(ask_faults("collect", {"works": "You are the manager. Your workers are finished; you collect their work and hold it against the plan. You change nothing yourself: what is wrong goes back once to the worker who made it."}, strong, [main, *(r["id"] for r in free)], free, 1)); S += logger
    elif name == "review":
        for k, r in enumerate(free): S.append(step(r, [*r["needs"], *r["after"]], follow=bool(k)))
        seen = [x for x in rest if x["id"] == "seen"]; S += seen; rest = [x for x in rest if x not in seen]; S.append(ask_faults("review", job["review"], strong, [*R, *(r["id"] for r in free), *(x["id"] for x in seen)], free, 2)); S += logger
    else:                                                                      # the contract
        D = X["decide"]; line = name.startswith("line"); checks = X["checks"]; first = [r if r.get("code") else step(r, [*r["needs"], *r["after"]], strong if r.get("strong") else None, **r.get("extra", {})) for r in X.get("before", [])]; S = first + [step(r, [*r["needs"], *(r["after"] if line else [])], strong if name == "line_lead" and not k else None, **({"follow": True} if line and k else {}), **({"beside": True} if not line and k else {}), **({"tries": 3} if name == "line_tries" and not k else {})) for k, r in enumerate(D)]
        if name == "round": S += [step({**r, "id": r["id"] + "_fit", "works": r["works"] + "\n\nTHE SECOND ROUND. You made your table without having seen the others'. Now you see all of them. Change your own table where it does not fit theirs: a name that is not there, a place that is taken, a moment that does not agree, something that is not seen. Give only the rows you change, whole; when all fits, give an empty table.", "checks": [], "example": None}, [*r["needs"], *(q["id"] for q in D)], into=r["id"], beside=True if k else None) for k, r in enumerate(D)]
        S += X["join"]
        if name in ("line_check", "side_review", "line_review"): seen = [x for x in rest if x["id"] == "seen"]; S += seen; rest = [x for x in rest if x not in seen]; S.append(ask_faults("review", job["review"], cheap if name == "line_check" else strong, [main, *(r["id"] for r in D), *(x["id"] for x in seen)], D, 1))
    return {"name": name, "steps": S + rest, "checks": checks, "whole": None, "seat": strong if name == "manager" else cheap, "gives": job["gives"]}

# THE CHOICE, measured on 25 December 2026 (research/inside the app/talking/REPORT.md): two agents, 16 ways, 197 runs in the app. A row holds when all it names is so; the first one that
# holds is taken. "guess": no run stands behind it. A new agent needs only its own "about" (engine/block_jobs.py); a new finding is a new row here, no code.
#   shares   "space and time" = what one decides depends on what another decided (camera and things) | "nothing" = the parts could be made without each other (cut, height, colour of words)
#   makes    "chosen" = from known things and words | "drawn" = something new has to look right
#   checked  "code" | "code and eyes" | "eyes"
#   phase    "building" = the result is still wrong or new: the dearer way is allowed | "steady" = it is right already, now it has to be cheap
#   kit      False = no code joins the tables yet: a contract cannot be used
CHOICE = [
    {"if": {"kit": False, "phase": "building"}, "way": "one", "because": "without a join by code the strong model alone kept most: 26.8 of 27 facts, 425 credits"},
    {"if": {"kit": False}, "way": "one_cheap", "because": "without a join, one cheap worker alone kept as much as a chain of notes (23 of 27) for 20 credits instead of 51, and the user's notes arrived 6 of 6"},
    {"if": {"pieces": "many"}, "way": "line_lead", "because": "video 3, 25 shots full of built things: first table by Sonnet 1 shot wrong and 9 weak (329 to 373 credits without the building), all Haiku 8 wrong and 6 weak (41 to 52)"},
    {"if": {"makes": "drawn"}, "way": "line_lead", "because": "the strong model makes the first table, the others follow it", "guess": True},
    {"if": {"phase": "building", "checked": "eyes"}, "way": "line_review", "because": "only the strong reviewer named faults nobody had written a check for; each of them can become a check", "guess": True},
    {"if": {"phase": "building"}, "way": "line_lead", "because": "only the first, deciding table is dear: shots 27 of 27 facts in 3 of 3 runs (190 credits), subtitles 0 faults in 5 of 5 (34 credits)"},
    {"if": {"shares": "nothing"}, "way": "side", "because": "subtitles: 1.0 faults for 7 credits in 40 seconds; seeing each other's work did not help"},
    {"if": {}, "way": "line", "because": "shots: 26.3 of 27 facts for 29 credits, no strong model; a cheap reviewer behind it cost 11 more and brought nothing that could be measured"},
]
def choose(about, phase="steady", kit=True):
    """-> the row of CHOICE that fits a job: {way, because, guess?}"""
    know = {**(about or {}), "phase": phase, "kit": kit}; return next(r for r in CHOICE if all(know.get(k) == v for k, v in r["if"].items()))
def pick_way(about, phase="steady", kit=True): return choose(about, phase, kit)["way"]
def block_for(job, phase="steady", **k):
    """the one line an agent needs: "block": block_design.block_for(block_jobs.JOBS["shots"], "building")"""
    return way(pick_way(job["about"], phase, kit=bool(job.get("fixed"))), job, **{"safe": phase == "building", **k})      # steady: what is still wrong after one repair is told, not paid for
