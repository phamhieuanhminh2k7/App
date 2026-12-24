"""the cut block: rows, checks, the workers (sonnet / haiku), the judge, the taking. Run nothing by itself."""
import sys; sys.path.insert(0, "research/foundation/growing")
from common import *
D = "research/foundation/growing/cut"
FILL = "so um uh well yeah and okay ok like i mean oh but right you know".split()
NUM = re.compile(r"\b(\d+|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|\w+teen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million)\b", re.I)
PARTS = ["moment", "sentences", "order", "edges"]
_t = {}
def talk(i):
    if i not in _t: _t[i] = load(f"{D}/talks/{i}.json")
    return _t[i]
def norm(w): return re.sub(r"[^\w']", "", w.lower().replace("’", "'"))
def clock(s): return f"{int(s // 60)}:{int(s % 60):02d}"
def show(t, a=1, b=None, wide=False):
    """the talk as text: speaker turns, every sentence with its number and its seconds"""
    out, p = [], None
    for s in t["sentences"][a - 1:b or len(t["sentences"])]:
        if s["who"] != p: out.append(f"\n{s['who'].upper()} ({clock(s['from'])})"); p = s["who"]
        out.append(f"[{s['n']}|{s['to'] - s['from']:.1f}s] {s['text']}")
    return " ".join(out).strip()

# ---- rows ----
def find(words, phrase, last=False):
    """index of the first (or last) word of phrase inside words; None if it is not there"""
    p = [norm(x) for x in phrase.split() if norm(x)]; w = [norm(x) for x in words]
    if not p: return None
    hits = [i for i in range(len(w) - len(p) + 1) if w[i:i + len(p)] == p]
    if not hits: return None
    return hits[-1] + len(p) - 1 if last else hits[0]
def rows(t, pieces):
    """pieces [{sentence_from, sentence_to, begins?, ends?, role?}] in PLAY order -> rows with every number worked out; raises ValueError with a plain fault"""
    S = t["sentences"]; out = []; faults = []
    for k, p in enumerate(pieces):
        try: a, b = int(p["sentence_from"]), int(p["sentence_to"])
        except (KeyError, TypeError, ValueError): faults.append(f"piece {k+1}: sentence_from / sentence_to must be numbers"); continue
        if not 1 <= a <= b <= len(S): faults.append(f"piece {k+1}: sentences {a}..{b} do not exist"); continue
        A, B = S[a - 1], S[b - 1]; wa, wb = A["text"].split(), B["text"].split(); i, j = 0, len(wb) - 1
        if p.get("begins"):
            i = find(wa, str(p["begins"]))
            if i is None: faults.append(f"piece {k+1}: \"{p['begins']}\" is not said in sentence {a}"); i = 0
        if p.get("ends"):
            j = find(wb, str(p["ends"]), True)
            if j is None: faults.append(f"piece {k+1}: \"{p['ends']}\" is not said in sentence {b}"); j = len(wb) - 1
        if a == b and j < i: faults.append(f"piece {k+1}: ends before it begins"); i, j = 0, len(wb) - 1
        said = " ".join(wa[i:j + 1]) if a == b else " ".join([" ".join(wa[i:])] + [x["text"] for x in S[a:b - 1]] + [" ".join(wb[:j + 1])])
        who = {x["who"] for x in S[a - 1:b]}; line, q = [], None
        for x in range(a, b + 1):
            w = S[x - 1]["text"].split(); w = w[i if x == a else 0:(j + 1) if x == b else None]
            line.append((f"{S[x-1]['who'].upper()}: " if S[x - 1]["who"] != q else "") + " ".join(w)); q = S[x - 1]["who"]
        prev = out[-1] if out else None
        out.append({"id": "abcdefghijklmnopqrstuvwxyz"[k % 26], "sentence_from": a, "sentence_to": b, "begins": " ".join(wa[i:i + 3]), "ends": " ".join(wb[max(0, j - 2):j + 1]), "from": A["words"][i][0], "to": B["words"][j][1],
                    "order": k + 1, "role": p.get("role") or "setup", "who": "both" if len(who) > 1 else who.pop(), "first_word": norm(wa[i]), "last_word": norm(wb[j]), "number": bool(NUM.search(said)),
                    "jump": bool(prev and not (a == prev["sentence_to"] + 1 and i == 0)), "text": " ".join(line)})
    return out, faults
def total(R): return sum(r["to"] - r["from"] for r in R)
def base(R):
    f = []; s = total(R)
    if not R: return ["no pieces"]
    if not 35 <= s <= 50: f.append(f"the cut lasts {s:.1f} s, it must last 35 to 50 s (pieces: " + ", ".join(f"{r['sentence_from']}-{r['sentence_to']} = {r['to']-r['from']:.1f} s" for r in R) + ")")
    for x in R:
        for y in R:
            if x["id"] < y["id"] and x["from"] < y["to"] and y["from"] < x["to"]: f.append(f"sentences {max(x['sentence_from'], y['sentence_from'])} are used twice")
        if x["to"] - x["from"] < .4: f.append(f"piece {x['id']} lasts under half a second")
    return f
def cut_text(R):
    out, at = [], 0
    for r in R:
        d = r["to"] - r["from"]; join = "" if r["order"] == 1 else "   (jump in the talk)" if r["jump"] else "   (runs straight on, no cut)"
        out.append(f"{r['id']}. [{at:.1f} to {at + d:.1f} s]{join} {r['text']}"); at += d
    return f"A short of {at:.0f} seconds:\n" + "\n".join(out)

# ---- checks (the closed form of METHOD.md, and one more: sum) ----
def _op(v, op, x):
    try: return {"min": lambda: v >= x, "max": lambda: v <= x, "in": lambda: v in x, "not_in": lambda: v not in x, "equals": lambda: v == x}[op]()
    except (TypeError, KeyError): return True
def run_check(c, R):
    if not c or not R: return []
    W = [r for r in R if all(r.get(k) == v for k, v in (c.get("where") or {}).items())]; op, x = c.get("op"), c.get("value")
    if "sum" in c: v = sum(r[c["sum"][1]] - r[c["sum"][0]] for r in W); return [] if _op(v, op, x) else [f"the pieces together last {v:.1f} s, wanted {op} {x}"]
    if "field" in c: return [f"piece {r['id']} ({r['begins']}...): {c['field']} is {r.get(c['field'])!r}, wanted {op} {x}" for r in W if not _op(r.get(c["field"]), op, x)]
    if "count" in c:
        v = len(W) if c["count"] == "rows" else len({r.get(c["count"].split(":")[1]) for r in W}); w = f" with {c['where']}" if c.get("where") else ""
        return [] if _op(v, op, x) else [f"there are {v} pieces{w}, wanted {op} {x}"]
    if "length" in c: return [f"piece {r['id']} lasts {r['to']-r['from']:.1f} s, wanted {op} {x}" for r in W if not _op(r["to"] - r["from"], op, x)]
    for k, r in (("first", R[0]), ("last", R[-1])):
        if k in c: return [] if _op(r.get(c[k]), op, x) else [f"the {k} piece: {c[k]} is {r.get(c[k])!r}, wanted {op} {x}"]
    return []
def good_check(c):
    if not isinstance(c, dict) or c.get("op") not in ("min", "max", "in", "not_in", "equals") or "value" not in c: return False
    F = {"who", "first_word", "last_word", "number", "role", "jump", "order"}
    if "sum" in c or "length" in c: return (c.get("sum") or c.get("length")) == ["from", "to"] and isinstance(c["value"], (int, float))
    if "field" in c: return c["field"] in F
    if "count" in c: return (c["count"] == "rows" or c["count"].split(":")[-1] in F) and isinstance(c["value"], (int, float)) and set(c.get("where") or {}) <= F
    return (c.get("first") or c.get("last")) in F

# ---- the store ----
def store(k):
    """what the block knows after k approved works; a rule's check that a later approved work broke has fallen to words"""
    W = [load(f"{D}/works/{i}.json") for i in range(1, k + 1)]; R = []
    for i, w in enumerate(W):
        for n in w["notes"]:
            if n.get("rule") and not n.get("same_as"):
                c = n.get("check"); R.append({"part": n["part"], "rule": n["rule"], "check": c if c and all(not run_check(c, x["rows"]) for x in W[i:]) else None, "from": w["id"]})
    pats, seen = [], set()
    for w in W:
        for p in [w["story_pattern"]] + w["row_patterns"]:
            if p["id"] not in seen: seen.add(p["id"]); pats.append(p)
    return {"k": k, "rules": R, "works": W, "patterns": pats}
RULES = "all"                                             # all: every step reads every rule, its own first | part: only those filed under its part
def rules_text(st, part=None):
    L = lambda r: "\n".join(f"- {x['rule']}" for x in r)
    if part is None: return L(st["rules"]) or "- (none yet)"
    own, rest = [x for x in st["rules"] if x["part"] == part], [x for x in st["rules"] if x["part"] != part]
    return (L(own) or "- (none yet)") + ("\nHis other wishes, for the short as a whole (do your part so that they can be kept):\n" + L(rest) if rest and RULES == "all" else "")
def step_of(c):
    """the step that can obey a check: read from the check itself, not from where the note was filed"""
    f = c.get("field") or c.get("first") or c.get("last") or ""
    if f in ("first_word", "last_word"): return "edges"
    return "order" if f in ("role", "order") or "first" in c else "sentences"
def rule_faults(st, R, part=None): return [f"rule \"{x['rule']}\": {f}" for x in st["rules"] + st.get("checks", []) if x["check"] and (part is None or step_of(x["check"]) == part) for f in run_check(x["check"], R)]
def moments_text(st, form="refused", last=6):
    """the card of a chosen moment. name: the pattern only | why: pattern and what it was | refused: that and what was passed over | cut: the approved cut itself"""
    out = []
    if form == "none": return "(not shown)"
    for w in st["works"][-last:]:
        p = w["story_pattern"]; s = f"- {p['id']}: {p['what']}" if form == "name" else f"- approved: {w['story']} ({p['what']})"
        if form == "refused": s += "\n  passed over in the same talk: " + "; ".join(w["others"])
        if form == "cut": s += "\n" + cut_text(w["rows"])
        out.append(s)
    return "\n".join(out) or "(none yet)"
JOB = 'One short for phones, 35 to 50 seconds, cut out of one long talk of the podcast "The Side Door" (host Dana, a new guest each time). Words can only be chosen, never changed. A stranger who never heard the talk must follow it and stay to the end.'

# ---- sonnet: everything in one call ----
def sonnet(run, t, st, role="sonnet", old=None, notes=None, model="sonnet"):
    ex = "\n\n".join(f"Talk {w['id']}, {w['story']}:\n{cut_text(w['rows'])}" for w in st["works"][-2:])
    q = f"""THE JOB: {JOB}

WHAT THE CLIENT ASKED FOR BEFORE (keep all of it):
{rules_text(st)}

MOMENTS HE APPROVED BEFORE:
{moments_text(st)}
""" + (f"\nHIS LAST APPROVED SHORTS:\n{ex}\n" if ex else "") + f"""
THE TALK. Every sentence stands as [number|seconds]:
{show(t)}
""" + (f"\nYOUR CUT SO FAR:\n{cut_text(old)}\n\nTHE CLIENT'S NOTES ON IT (do them; leave the rest as it is where they allow it):\n" + "\n".join("- " + n for n in notes) + "\n" if old else "") + """
Read all of it, compare the possible moments, choose ONE story and cut it. A story may have been begun and finished minutes apart. A piece is a run of sentences that follow each other, in the order they are to be PLAYED. A piece may begin inside its first sentence and end inside its last one.
Only JSON: {"story":"the story in at most 12 words","others":["two or three other moments you passed over, at most 12 words each"],"pieces":[{"sentence_from":12,"sentence_to":15,"begins":"the first three words that are heard","ends":"the last three words that are heard","role":"hook|setup|turn|payoff"}]}"""
    def check(v):
        if not isinstance(v, dict) or not isinstance(v.get("pieces"), list): return ["the answer must be an object with pieces"]
        R, f = rows(t, v["pieces"]); return f + base(R) + rule_faults(st, R)
    a = ask_json(run, role, model, q, check); v = a["value"] or {}
    a["rows"] = rows(t, v.get("pieces") or [])[0] if isinstance(v, dict) else []; a["story"] = v.get("story", ""); a["others"] = v.get("others") or []
    return a

# ---- the client ----
def stories(t): return "\n".join(f"- {s['title']}: {s['payoff']}" for s in t["stories"])
def client(run, t, R, taste, before=None):
    q = f"""You ARE a client who ordered a video. The job you gave: {JOB}

WHAT YOU LIKE (the worker does not know this list; never recite it):
{taste}

THE STORIES THAT ARE IN THIS TALK (you know your own podcast):
{stories(t)}

{('YOUR NOTES LAST TIME:' + chr(10) + chr(10).join('- ' + n for n in before) + chr(10)) if before else ''}
THE CUT YOU GOT:
{cut_text(R)}

Approve it, or give at most 3 notes, the worst first, as a busy person says them: loose, short, about this cut, each naming the piece by its letter or the moment. A note says what bothers you and may say why; if the story is wrong say which one you want and why. Approve when you could live with it.
Only JSON: {{"approve":true|false,"notes":[{{"text":"...","row":"a letter or null"}}]}}"""
    r = ask(run, "client", "opus", q); v = find_json(r["text"]) or {}
    return bool(v.get("approve")), [n for n in v.get("notes") or [] if n.get("text")][:3], r["dollars"], r["seconds"]

# ---- the taking ----
def take_note(run, note, R, st, t):
    have = "\n".join(f"{i+1}. ({x['part']}) {x['rule']}" for i, x in enumerate(st["rules"])) or "(none)"
    q = f"""A client gave a note on a short cut out of a podcast talk. Keep it as a general rule for ALL his later videos.

THE CUT:
{cut_text(R)}

HIS NOTE{f" (on piece {note['row']})" if note.get('row') else ''}: "{note['text']}"

RULES KEPT ALREADY:
{have}

Which part of the work it belongs to: moment (which story of the talk is chosen), sentences (which sentences stay, how much, how long, who is heard, how it stops), order (what comes first), edges (at which word a piece begins or ends).
The rule: ONE sentence that would have prevented this note and that fits any other talk: no names or things of this video. If a rule kept already says the same, give its number in same_as.
A check, only if a program can really see it in these fields of every piece: who ("host"|"guest"|"both"), first_word, last_word (small letters), number (true if a number is said), jump (true if it does not follow straight on), order (1 is the first), from, to (seconds). Forms:
{{"field":"first_word","op":"not_in","value":["so","um"]}}   {{"count":"rows","op":"max","value":4,"where":{{"jump":true}}}}   {{"first":"number","op":"equals","value":false}}   {{"last":"who","op":"equals","value":"guest"}}   {{"length":["from","to"],"op":"min","value":3}}   {{"sum":["from","to"],"op":"max","value":45}}
op is one of min, max, in, not_in, equals. Otherwise check is null; most notes about meaning have no check.
Only JSON: {{"part":"...","rule":"...","same_as":null,"check":null}}"""
    a = ask_json(run, "take note", "haiku", q, lambda v: [] if isinstance(v, dict) and v.get("part") in PARTS and v.get("rule") else ["part must be one of " + ", ".join(PARTS) + " and rule a sentence"])
    v = a["value"] or {}; s = v.get("same_as")
    return {"text": note["text"], "row": note.get("row"), "part": v.get("part") or "moment", "rule": v.get("rule"), "same_as": s if isinstance(s, int) and 1 <= s <= len(st["rules"]) else None, "check": v.get("check") if good_check(v.get("check")) else None}, a["dollars"]
def patterns(run, R, story, st, only_known=False):
    """names the pattern of the story and of every piece: one already known, or a new one (only_known: a known one or none). Coverage stands on this."""
    have = "\n".join(f"- {p['id']}: {p['what']}" for p in st["patterns"]) or "(none yet)"
    q = f"""Shorts are cut out of podcast talks. We keep PATTERNS: sorts of story and sorts of piece that come back in other talks under other words (for example "a confession with a number").

KNOWN PATTERNS:
{have}

THIS SHORT ({story}):
{cut_text(R)}

Name the pattern of the story as a whole and of each piece. Take a known one only if it is truly the same sort of thing doing the same job; {'otherwise say "none".' if only_known else 'otherwise make a new one: id of 2 to 5 words, what = one general sentence without names or things of this talk.'}
Only JSON: {{"story":{{"id":"...","what":"..."}},"pieces":[{{"row":"a","id":"...","what":"..."}}]}}"""
    ids = {r["id"] for r in R}
    a = ask_json(run, "cover" if only_known else "take patterns", "haiku", q, lambda v: [] if isinstance(v, dict) and (v.get("story") or {}).get("id") and {p.get("row") for p in v.get("pieces") or []} >= ids else ["story and every piece must be there"])
    return a["value"], a["dollars"]
def coverage(run, w, st):
    if not st["patterns"]: return {"rows": 0.0, "story": False, "dollars": 0}
    v, d = patterns(run, w["rows"], w["story"], st, True); known = {p["id"] for p in st["patterns"]}; m = {p["row"]: p["id"] in known for p in (v or {}).get("pieces", [])}
    return {"rows": round(sum(r["to"] - r["from"] for r in w["rows"] if m.get(r["id"])) / total(w["rows"]), 3), "story": bool(v) and v["story"]["id"] in known, "dollars": d}

# ---- haiku, part by part ----
def _r(v): return [(int(a), int(b)) for a, b in v]
def h_moment(run, t, st, design="whole", form="refused", model="haiku", chooser=None):
    """-> {ranges, story, dollars, seconds, faults, first}. design whole: one call reads it all; chunks: five read side by side, one chooses from the list"""
    n = len(t["sentences"]); head = f"THE JOB: {JOB}\n\nWHAT THE CLIENT ASKED FOR BEFORE ABOUT THE CHOICE OF THE STORY:\n{rules_text(st, 'moment')}\n\nMOMENTS HE APPROVED BEFORE:\n{moments_text(st, form)}\n"
    def ok(v):
        try: R = _r(v["ranges"]); assert R
        except Exception: return ['ranges must be a list of [first sentence, last sentence]']
        f = [f"sentences {a} to {b} do not exist" for a, b in R if not 1 <= a <= b <= n]
        if f: return f
        s = sum(t["sentences"][b - 1]["to"] - t["sentences"][a - 1]["from"] for a, b in R)
        return [f"the ranges hold only {s:.0f} s of talk, give at least 60 s so that there is something to choose from"] if s < 50 else []
    end = 'Only JSON: {"story":"the story in at most 12 words","why":"why this client wants it, at most 15 words","ranges":[[12,40],[210,228]]}'
    if design == "whole":
        q = head + f"\nTHE TALK. Every sentence stands as [number|seconds]:\n{show(t)}\n\nFirst list every story in the talk (4 to 6), one line each, with where it is begun and where its ending is said; an ending may come many minutes after the beginning. Then choose the ONE this client would choose, and give all ranges of sentences where it is told, beginning AND ending.\n" + end.replace('{"story"', '{"list":["story: sentences ..., ending at sentence ..."],"story"')
        a = ask_json(run, "moment", model, q, ok)
    else:
        size = -(-n // 5); d = 0; sec = []
        def part(c):
            a, b = max(1, c * size - 14), min(n, (c + 1) * size + 15)
            q = f"A part of a long podcast talk. Every sentence stands as [number|seconds]:\n{show(t, a, b)}\n\nList every story or striking moment in this part (none is a good answer), also one that is only begun here or only ended here. Only JSON: [{{\"story\":\"what happens, at most 25 words, with the outcome if it is said here\",\"whose\":\"what sort: own mistake / success / somebody else / how a thing is done / danger / advice\",\"begun_here\":true,\"ended_here\":true,\"from\":12,\"to\":40}}]"
            return ask_json(run, "moment reader", "haiku", q, lambda v: [] if isinstance(v, list) else ["a list is wanted"])
        got = many([lambda c=c: part(c) for c in range(5)], 5); d = sum(g.get("dollars", 0) for g in got); sec = max(g.get("seconds", 0) for g in got)
        L = [x for g in got for x in (g.get("value") or []) if isinstance(x, dict)]
        q = head + "\nReaders went through the talk, each a part of it. What they found (a story may stand in two lines: begun in one, ended in another, or read by two readers):\n" + "\n".join(f"- sentences {x.get('from')} to {x.get('to')}: {x.get('story')} [{x.get('whose')}{'' if x.get('begun_here', True) else ', begun earlier'}{'' if x.get('ended_here', True) else ', ending not here'}]" for x in L) + "\n\nChoose the ONE story this client would choose, and give all ranges of sentences where it is told, beginning AND ending.\n" + end
        a = ask_json(run, "moment chooser", chooser or model, q, ok); a["dollars"] += d; a["seconds"] += sec
    v = a["value"] if isinstance(a["value"], dict) else {}
    try: a["ranges"] = [(max(1, x), min(n, y)) for x, y in _r(v["ranges"]) if x <= n and y >= x]
    except Exception: a["ranges"] = []
    a["story"] = v.get("story", ""); a["list"] = v.get("list"); return a
def story_of(t, ranges):
    """which outlined story most of these seconds belong to"""
    c = {}
    for a, b in ranges:
        for s in t["sentences"][a - 1:b]: c[s["story"]] = c.get(s["story"], 0) + s["to"] - s["from"]
    c.pop(None, None); return max(c, key=c.get) if c else None
def widen(t, ranges, by=4):
    keep = sorted({i for a, b in ranges for i in range(max(1, a - by), min(len(t["sentences"]), b + by) + 1)}); out = []
    for i in keep:
        if out and i == out[-1][1] + 1: out[-1][1] = i
        else: out.append([i, i])
    return out
def ex_cuts(st, last=2): return "\n\n".join(cut_text(w["rows"]) for w in st["works"][-last:]) or "(none yet)"
def h_sentences(run, t, story, ranges, st, model="haiku"):
    q = f"""THE JOB: {JOB}

The story is chosen: {story}. You choose which sentences of it stay. Others do the order and the exact first and last words.

WHAT THE CLIENT ASKED FOR BEFORE ABOUT THIS:
{rules_text(st, 'sentences')}

HIS LAST APPROVED SHORTS:
{ex_cuts(st)}

WHERE THE STORY IS TOLD. Every sentence stands as [number|seconds]:
""" + "\n\n...\n\n".join(show(t, a, b) for a, b in widen(t, ranges)) + """

Choose runs of sentences that follow each other, so that a stranger understands the beginning, wants the ending and hears it. Together 35 to 50 seconds (add up the seconds; about 38 to 41 is a good aim). Leave out asides, repeats and tries that were broken off and said again better. The outcome gets a run of its own.
Only JSON: {"needed":"in one line: what a stranger must hear to follow it, and the ending","runs":[{"from":12,"to":17,"role":"hook|setup|turn|payoff"}]}"""
    P = lambda v: [{"sentence_from": x["from"], "sentence_to": x["to"], "role": x.get("role")} for x in v["runs"]]
    def ok(v):
        try: p = P(v)
        except Exception: return ["runs with from and to are wanted"]
        R, f = rows(t, p); return f + base(R) + rule_faults(st, R, "sentences")
    a = ask_json(run, "sentences", model, q, ok)
    try: a["pieces"] = sorted(P(a["value"]), key=lambda p: int(p["sentence_from"]))
    except Exception: a["pieces"] = []
    a["pieces"] = [{"sentence_from": r["sentence_from"], "sentence_to": r["sentence_to"], "role": r["role"]} for r in rows(t, a["pieces"])[0]]; return a
def h_order(run, t, story, pieces, st, model="haiku"):
    """pieces in the talk's order -> pieces in play order with roles"""
    R, _ = rows(t, pieces); ids = [r["id"] for r in R]
    q = f"""THE JOB: {JOB}

The story: {story}. The pieces are chosen. You say in which order they are PLAYED and what each one does.

WHAT THE CLIENT ASKED FOR BEFORE ABOUT THIS:
{rules_text(st, 'order')}

HIS LAST APPROVED SHORTS:
{ex_cuts(st)}

THE PIECES, in the order they were said:
""" + "\n".join(f"{r['id']}. {r['text']}" for r in R) + """

Every piece is used once. Only JSON: {"order":["b","a","c"],"roles":{"a":"hook|setup|turn|payoff"}}"""
    def put(v): return [{**pieces[ids.index(i)], "role": (v.get("roles") or {}).get(i, "setup")} for i in v["order"]]
    def ok(v):
        try: assert sorted(v["order"]) == sorted(ids); return rule_faults(st, rows(t, put(v))[0], "order")
        except Exception: return ["order must hold every letter once: " + " ".join(ids)]
    a = ask_json(run, "order", model, q, ok)
    try: a["pieces"] = put(a["value"])
    except Exception: a["pieces"] = pieces
    return a
def h_edges(run, t, story, pieces, st, model="haiku"):
    whole = [{**p, "begins": None, "ends": None} for p in pieces]; R, _ = rows(t, whole); S = t["sentences"]
    q = f"""THE JOB: {JOB}

The story: {story}. The pieces and their order are fixed. You say at which word each piece begins and ends: a piece may begin some words into its FIRST sentence and stop some words before the end of its LAST sentence. Often nothing has to go.

WHAT THE CLIENT ASKED FOR BEFORE ABOUT THIS:
{rules_text(st, 'edges')}

HIS LAST APPROVED SHORTS:
{ex_cuts(st)}

THE PIECES in play order:
""" + "\n".join(f"{r['id']}. first sentence: \"{S[r['sentence_from']-1]['text']}\"  last sentence: \"{S[r['sentence_to']-1]['text']}\"\n   whole: {r['text']}" for r in R) + """

Only JSON: {"a":{"begins":"the first three words that are heard","ends":"the last three words that are heard"}, ...} for every piece."""
    def put(v): return [{**p, "begins": v[r["id"]]["begins"], "ends": v[r["id"]]["ends"]} for p, r in zip(pieces, R)]
    def ok(v):
        try: X, f = rows(t, put(v)); return f + rule_faults(st, X, "edges") + [x for x in base(X) if "lasts under" in x or "must last" in x and total(R) <= 50 and total(R) >= 35]
        except Exception: return ["begins and ends are wanted for every piece: " + " ".join(r["id"] for r in R)]
    a = ask_json(run, "edges", model, q, ok)
    try: a["pieces"] = put(a["value"])
    except Exception: a["pieces"] = whole
    return a

# ---- comparison ----
def kept(R): return {(r["sentence_from"], r["sentence_to"]): (r["from"], r["to"]) for r in R}
def overlap(A, B):
    """shared seconds / all seconds of the two cuts"""
    cell = lambda R: {i for r in R for i in range(round(r["from"] * 10), round(r["to"] * 10))}
    a, b = cell(A), cell(B); return len(a & b) / max(1, len(a | b))
def compare(t, R, W):
    """a made cut against the approved one"""
    if not R: return {"overlap": 0, "same_story": False, "same_first": False, "edges": 0}
    ra = [(r["sentence_from"], r["sentence_to"]) for r in R]; rb = [(r["sentence_from"], r["sentence_to"]) for r in W]
    E = [w[k] for w in W for k in ("from", "to")]; hit = sum(any(abs(e - r[k]) <= .3 for r in R for k in ("from", "to")) for e in E)
    return {"overlap": round(overlap(R, W), 3), "same_story": story_of(t, ra) == story_of(t, rb), "same_first": R[0]["sentence_from"] == W[0]["sentence_from"], "edges": round(hit / len(E), 3)}
def pair(run, role, t, R, W, taste, seed=None):
    b = f"{JOB} The worker chose the story, the sentences, their order and the exact edges. The stories in this talk:\n{stories(t)}\nThe results are given as text with the seconds of the short."
    return judge_pair(run, role, cut_text(R), cut_text(W), b, taste, images=False, seed=seed)
