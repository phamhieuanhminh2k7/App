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
