# The resource database (resources/, its form: resources/README.md) for the agents of a workflow. An agent asks in plain words and gets the few best CARDS, never a path;
# a second step puts what it chose into the video, with its rights. Loaded by the last lines of engine/flow_tools.py. First used on 24 December 2026 (research/directions/resources).
#   res_find   (tool) reads a text with lines "Needs: a tired person sitting; a small arrow, drawn by hand" (under "## Shot 7" headings, or a plain list) -> the same text, under each part the cards that fit,
#              and "NOT IN THE DATABASE: ..." for what nothing fits: that list is what to add next (kept in cache/resources lacking.jsonl, a test copy keeps its own)
#   res_fetch  (tool) reads the agent's answer (lines "Uses: id, id", or the ids in square brackets) -> the files lie in the video, and the list of what is used with its rights
#   res_uses   (check) an answer names only items that are there and lie in the agent's sections
# WHAT an agent may use stands in its own fixed resource: a line "Sections: characters, poses"; "Kits: 2d" when only things of that kit can be drawn where it works (files fit everywhere); "Cards: 3" = so many for one need.
# From a shell, for an agent outside the app:   python engine/flow_tools_resources.py find "a tired person sitting" [sections]   |   fetch <id> <folder>   |   needs <skill>   |   check
import os, re, sys, json, math, time, shutil, threading
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE)
if HERE not in sys.path: sys.path.insert(0, HERE)
import safe, places, resources as R
from flow import Broke, content
HOME = os.environ.get("SHELF_HOME") or os.path.join(APP, "resources"); LACKING = os.path.join(places.STATE, "resources lacking.jsonl")
RIGHTS = ("made here", "public domain", "CC0", "OFL 1.1")                     # what may lie on our shelf. Anything else: only in one video, on the user's own shelf or fetched for it
SHELVES = {"ours": "the database: we answer for the rights, checked when the item came in", "theirs": "the user's own things: the user answers for them", "fetched": "fetched for one video, licence written down; not in the database before it was checked"}

# ---------- the cards ----------
_KEPT, _TURN = {}, threading.Lock()
def _json(f):
    m = os.path.getmtime(f); k = _KEPT.get(f)
    if not k or k[0] != m:
        with open(f, encoding="utf-8") as h: k = _KEPT[f] = (m, json.load(h))
    return k[1]
def sections(): return _json(os.path.join(HOME, "sections.json"))
def kits(): return _json(os.path.join(HOME, "kits.json"))
def cards(only=None, drawn=None):
    """{id: card} of these sections (all) that these kits draw (any; a file fits everywhere)"""
    out = {}
    with _TURN:
        for s in sections():
            f = os.path.join(HOME, "cards", s + ".json")
            if (not only or s in only) and os.path.isfile(f): out.update({c["id"]: c for c in _json(f) if not drawn or c["use"]["kind"] == "file" or c["use"]["kit"] in drawn})
    return out
def card(i): return cards().get(i)
def path_of(rel):
    """a file of the database; a card can never name one outside it"""
    p = os.path.join(HOME, rel)
    if not safe.inside(p, HOME): raise ValueError(f"{rel} lies outside the database")
    return p

# ---------- finding: words, no model ----------
STOP = set("a an the of to in on at for by with from as and or but that this it its is are be some any one two which who what very really small little big large thing things something someone somebody like looks look looking picture draw drawn drawing drawings show shows shown showing kind sort hand made simple nice need needs video shot scene use used please his her their our my your out up down into over under near next behind front left right points while where when so then there here just only not no".split())
ALIKE = [s.split() for s in """person people man woman human boy girl guy somebody character figure adult viewer|tired exhausted sleepy weary drowsy|happy glad smiling joy joyful cheerful|sad unhappy crying gloomy|scared afraid frightened fear terrified|angry furious mad rage|shocked surprised startled astonished amazed|worried nervous anxious concerned|proud confident|cold freezing shiver shivering frozen frosty|think thinking thoughtful wonder wondering ponder
sit sits sitting seated seat|stand standing stands|walk walking walks stroll|run running|sleep sleeping asleep sleeps|jump jumping leap|fall falling falls|wave waving greets greet hello|point pointing|carry carrying carries holding hold|push pushing|laugh laughing laughs|cheer cheering celebrate celebrates celebrating victory|explain explains explaining tell telling|arrow pointer|circle ring round|cross wrong no x|tick check yes right correct checkmark|label name tag caption
house home building cottage|car automobile vehicle|phone smartphone mobile|cup mug tea coffee|book reading|lamp light|bulb idea lightbulb|clock alarm time watch hour|battery charge power|magnifier magnifying lens|heart cardiac|brain mind|lungs lung breathing breath|fridge refrigerator|plant potted|thermometer temperature|bottle|globe earth planet world|pot pan cooking|bed bedroom|tree|sun sunny sunshine|rain raindrop drop water liquid|snow snowflake snowfall winter|fire flame burning|stone rock|gear gears cog wheel machine|bear|dog puppy|cat kitten|fox|bird|fish|germ virus bacteria microbe
meadow field grass landscape outside outdoors nature|city town street urban|kitchen|room indoors inside livingroom|underwater sea ocean|space stars|night dark evening|day daytime noon|board blackboard chalkboard school|paper sheet|map geography|country nation land border|route path way journey trip|ship boat sea|plane flight aircraft airplane|compare comparison versus difference|number figure count counting amount percentage percent|percent percentage share proportion part fraction|bar bars column columns chart graph|line trend curve|year years|old earlier before was past|crowd hundred people|dot dots|riddle question guess|grow grows growing rise rises|race ranking rank order
strike struck crossed|list steps points|bubble speech|cut open section inside|enlarged zoom close closeup|pipe tube vessel|flow stream flowing|cell cells|ice icy|steam smoke vapour|electric electricity current lightning|price cost money|torn ripped paper|tape|sticker|transition change between|fade dissolve melt|marker felt pen handdrawn|sound noise effect|music song tune|font letters typeface lettering|handwriting handwritten|bold heavy thick impact""".replace("\n", "|").split("|")]
def stem(w):
    w = w.lower()
    for e, least in (("ings", 4), ("ing", 4), ("ies", 3), ("ed", 4), ("es", 4), ("s", 3)):
        if w.endswith(e) and len(w) - len(e) >= least: w = w[:-len(e)]; break
    if len(w) > 3 and w[-1] == w[-2] and w[-1] not in "aeiouls": w = w[:-1]
    return w[:-1] if len(w) > 3 and w[-1] == "e" else w
STOPS = {stem(w) for w in STOP}; TWIN = {}
for _g in ALIKE:
    for _w in _g: TWIN.setdefault(stem(_w), set()).update(stem(x) for x in _g)
def words(t): return [s for s in (stem(w) for w in re.findall(r"[a-zA-Z]+", str(t or "").replace("-", " "))) if len(s) > 1 and s not in STOPS]
def _bag(c):
    """what a card says, by weight: its name counts most (what comes after "with", "in", "on" ... is not the thing itself), then its search words, then how it looks and when it fits"""
    out = {}; head, _, rest = re.sub(r"[ ,:]+(with|in|on|of|under|above|that|who|where|when|and|,|:)\b", "\0", c["what"], count=1).partition("\0")
    for w, t in ((1.0, head), (.9, c["id"]), (.75, rest), (.8, " ".join(c.get("words") or [])), (.45, " ".join(c.get("mood") or [])), (.3, f"{c.get('looks', '')} {c.get('fits', '')}")):
        for x in words(t): out[x] = max(out.get(x, 0), w)
    return out
NEAR = .27                                                                    # from here on a card that does not really fit is still shown, as the nearest
LATER = re.compile(r"[,(:]|\b(?:with|and|in|on|at|for|to|such|like|that|which|who|while|then|beside|between|during|from|over|under|as|made)\b", re.I)
def find(want, only=None, n=3, least=.42, drawn=None):
    """-> [(how well 0..1, card)], the best first; [] when nothing really fits. The share of the wish's words a card answers. The thing itself stands at the beginning of a wish ("a kitchen, in the early afternoon"):
    what comes later counts a third. Rare words weigh more, a word's twin (dog, puppy) counts a little less"""
    C = cards(only, drawn); P = [words(x) for x in LATER.split(str(want or ""))]; k = next((i for i, x in enumerate(P) if x), 0); head = dict.fromkeys(P[k] if P else []); W = list(dict.fromkeys([*head, *(w for x in P for w in x)]))
    if not W or not C: return []
    does = {stem(w) for w in re.findall(r"\b[a-z]{3,}(?:ing|ly)\b", want.lower())}; noun = next((w for w in reversed(list(head)) if w not in does), None)      # what it does and how weighs less than what it is
    B = {i: _bag(c) for i, c in C.items()}; N = len(B); seen = {}
    for b in B.values():
        for w in b: seen[w] = seen.get(w, 0) + 1
    rare = {w: math.log(1 + N / max([seen.get(x, 0) for x in {w} | TWIN.get(w, set())] + [.5])) * (1 if w in head else .33) * (.4 if w in does else 1.5 if w == noun else 1) for w in W}; whole = sum(rare.values()); out = []
    for i, b in B.items():
        got = {w: max([b.get(w, 0)] + [.85 * b.get(x, 0) for x in TWIN.get(w, ())]) for w in W}; s = sum(rare[w] * got[w] for w in W) / whole; name = set(words(C[i]["what"]))
        if s: out.append((s - .012 * max(0, len(name - set(W)) - 1), i))      # between two that answer alike, the plainer one
    out.sort(key=lambda x: (-x[0], x[1])); return [(round(s, 3), C[i]) for s, i in out[:n] if s >= least]
def lacks(want, best, job=None):
    """what the database could not give is written down: the list of what to add next"""
    try:
        os.makedirs(os.path.dirname(LACKING), exist_ok=True)
        with _TURN, open(LACKING, "a", encoding="utf-8") as h: h.write(json.dumps({"at": time.strftime("%Y-%m-%d %H:%M"), "want": want[:200], "nearest": best, "skill": job.run.d.get("skill") if job else None, "agent": job.agent["name"] if job else None}, ensure_ascii=False) + "\n")
    except OSError: pass
def told(c):
    """a card as an agent reads it"""
    u = c["use"]; z = c.get("size") or {}; how = {"call": "CALL", "row": "ROW", "file": "FILE"}[u["kind"]]
    L = [f"[{c['id']}] {c['what']}" + (f". LOOKS: {c['looks']}" if c.get("looks") else ""), f"  {how}: " + (u["call"] if u["kind"] != "file" else f"by its name \"{c['id']}\"; it is laid into the video when you name it")]
    more = [f"{k}: {v}" for k, v in (("FITS", c.get("fits")), ("NOT FOR", c.get("not_for")), ("PLACE", z.get("place")), ("CHANGE IT", c.get("restyle"))) if v]
    return "\n".join(L + (["  " + ". ".join(x.rstrip(".") for x in more)] if more else []))

# ---------- an agent's own shelf ----------
def shelf_of(agent):
    """(sections it may use, kits that can be drawn there, cards for one need) out of its fixed resources; None = all"""
    t = "\n".join(f.get("text") or "" for f in agent.get("fixed") or []); m = re.search(r"^\s*Sections:\s*(.+)$", t, re.M | re.I); k = re.search(r"^\s*Cards:\s*(\d+)", t, re.M | re.I); S = [s.strip().lower() for s in re.split(r"[,;]", m[1])] if m else []; S = [s for s in S if s]
    bad = [s for s in S if s not in sections()]
    if bad: raise Broke(f"the database has no section {', '.join(bad)}; it has: {', '.join(sections())}", True)
    d = re.search(r"^\s*Kits:\s*(.+)$", t, re.M | re.I); D = [x for x in (y.strip().lower() for y in re.split(r"[,;]", d[1])) if x] if d else []; bad = [x for x in D if x not in kits()]
    if bad: raise Broke(f"the database has no kit {', '.join(bad)}; it has: {', '.join(kits())}", True)
    return S or None, D or None, int(k[1]) if k else 3
NEEDS = re.compile(r"^\s*(?:[-*]\s*)?Needs?:\s*(.+)$", re.M | re.I)
def wishes(part):
    W = [w.strip(" .") for m in NEEDS.finditer(part) for w in re.split(r";|\band (?=(?:an?|the)\b)", m[1])]; return [w for w in dict.fromkeys(W) if w and w.lower() not in ("none", "nothing", "-")]
def number_of(part): m = re.match(r"## \D*?(\d+)\b", part); return int(m[1]) if m else None
def answered(text, only=None, n=3, job=None, plan="", drawn=None):
    """the text with the cards under each part -> (text, items named, wishes nothing fits). plan: a text with the same numbered parts ("## Shot 7"): then its part stands before the cards, and who works on that part needs nothing else"""
    P = re.split(r"\n(?=## )", text.strip()); out, all_, none = [], [], []; loose = not NEEDS.search(text); M = {number_of(p): p.strip() for p in re.split(r"\n(?=## )", plan.strip()) if number_of(p) is not None}
    if M:
        W = {}
        for p in P: W.setdefault(number_of(p), []).extend(wishes(p))
        P = [p + "\n\nNeeds: " + "; ".join(W.get(k) or ["none"]) for k, p in M.items()]
    for p in P:
        W = wishes(p) if not loose else [re.sub(r"^\s*(?:[-*]|\d+[.)])\s*", "", l).strip() for l in p.splitlines() if l.strip() and not l.startswith("#")]; L, seen = [], set()
        for w in W:
            F = find(w, only, n, drawn=drawn)
            if not F:
                near = find(w, only, 1, 0, drawn); near = near[0] if near else None; none.append(w); lacks(w, near[1]["id"] if near else None, job); close = near and near[0] >= NEAR
                L.append(f"NEED: {w}\n  NOT IN THE DATABASE: build it yourself from simple forms, or do without" + (". The nearest, if it helps:\n" + told(near[1]) if close else "")); all_ += [near[1]["id"]] if close else []; continue
            L.append(f"NEED: {w}\n" + "\n".join(told(c) if c["id"] not in seen else f"[{c['id']}] (its card stands above)" for _, c in F)); seen |= {c["id"] for _, c in F}; all_ += [c["id"] for _, c in F]
        out.append(p.rstrip() + ("\n\nCARDS FOR IT, the best first\n" + "\n".join(L) if L else ""))
    return "\n\n".join(out), list(dict.fromkeys(all_)), none

# ---------- into the video ----------
def named(text):
    """the items an answer uses: lines "Uses: a, b", and ids in square brackets that are items"""
    C = cards(); L = [x.strip(" .[]`\"'") for m in re.finditer(r"^\W*Uses?:\s*(.+)$", text, re.M | re.I) for x in re.split(r"[,;]", m[1])]; return list(dict.fromkeys([x for x in L if x and x.lower() not in ("none", "nothing")] + [x for x in re.findall(r"\[([a-z0-9][a-z0-9-]+)\]", text) if x in C]))
def packs(ids):
    """what has to lie on the disk for these items: each kit once, each file once -> {name: {"files": [(from, to)], "bytes"}}"""
    C = cards(); K = kits(); out = {}
    for i in ids:
        c = C[i]
        if c["use"]["kind"] == "file":
            f = path_of(c["use"]["file"]); more = [path_of(x) for x in c["use"].get("with") or []]; out[i] = {"files": [(x, os.path.basename(x)) for x in [f, *more]]}
        elif c["use"]["kit"] not in out: k = K[c["use"]["kit"]]; d = os.path.join(APP, k["folder"]); out[c["use"]["kit"]] = {"files": [(os.path.join(d, x), x) for x in k["files"]]}
    for p in out.values(): p["bytes"] = sum(os.path.getsize(a) for a, _ in p["files"] if os.path.isfile(a)); p["gone"] = [b for a, b in p["files"] if not os.path.isfile(a)]
    return out
def rights_line(c): r = c["rights"]; return f"[{c['id']}] {c['what']}: {r['kind']}" + (f", by {r['by']}" if r.get("by") else "") + (f", {r['page']}" if r.get("page") else "") + (f" ({r['words']})" if r.get("words") else "")
def fetch(ids, folder, skill=None, video=None):
    """lays the files of these items into <folder>/shelf and writes what is used, with its rights, into shelf.json -> {id: {"file" or "call", ...}}. Kits are code of the app: they are named, not copied. Within the skill's storage limit"""
    C = cards(); bad = [i for i in ids if i not in C]
    if bad: raise KeyError(", ".join(bad))
    d = os.path.join(folder, "shelf"); note = os.path.join(d, "shelf.json"); have = safe.read_json(note, {}) or {}; new = {k: p for k, p in packs(ids).items() if k in C and any(not os.path.isfile(os.path.join(d, k, b)) for _, b in p["files"])}; mb = sum(p["bytes"] for p in new.values()) / 1e6
    gone = [f"{k}: {', '.join(p['gone'])}" for k, p in new.items() if p["gone"]]
    if gone: raise FileNotFoundError("; ".join(gone))
    hold = R.allow(skill, f"{len(new)} files from the app's own database", mb, 0.0, "given", video) if new else None      # over the limit: R.Over, nothing is copied, and he is asked
    try:
        for k, p in new.items():
            os.makedirs(os.path.join(d, k), exist_ok=True)
            for a, b in p["files"]: shutil.copyfile(a, os.path.join(d, k, b + ".part")); os.replace(os.path.join(d, k, b + ".part"), os.path.join(d, k, b))
    except BaseException: R.end_hold(skill, hold); raise
    if new: R.book(skill, f"{', '.join(new)} (the app's own database)", "resources/", mb, video=video, scope="video", hold=hold)
    for i in ids:
        c = C[i]; have[i] = {"what": c["what"], "section": c["section"], "shelf": "ours", "rights": c["rights"], **({"file": os.path.join(d, i, os.path.basename(c["use"]["file"])).replace("\\", "/")} if c["use"]["kind"] == "file" else {"kit": c["use"]["kit"], "call": c["use"]["call"]})}
    safe.write_json(note, have); return {i: have[i] for i in ids}
def needs(skill):
    """what a video of this kind needs before it can begin -> {"mb", "have", "missing", "says"}: the line the app can show before the first video"""
    f = os.path.join(HOME, "needs", R.slug(skill) + ".json")
    if not os.path.isfile(f): return None
    d = _json(f); C = cards(); ids = [i for i in d["items"] if i in C]; P = packs(ids); P.update({k: {"files": [(os.path.join(APP, kits()[k]["folder"], x), x) for x in kits()[k]["files"]]} for k in d.get("kits", []) if k not in P})
    for p in P.values(): p["bytes"] = sum(os.path.getsize(a) for a, _ in p["files"] if os.path.isfile(a)); p["gone"] = [b for a, b in p["files"] if not os.path.isfile(a)]
    have, missing = [k for k, p in P.items() if not p["gone"]], [k for k, p in P.items() if p["gone"]] + [i for i in d["items"] if i not in C] + [x["what"] for x in d.get("not there yet", [])]; mb = sum(p["bytes"] for p in P.values()) / 1e6; asks = d.get("asks the user for") or []
    return {"skill": d["skill"], "sections": d["sections"], "mb": round(mb, 2), "have": have, "missing": missing, "asks": asks, "says": f"This kind of video needs {mb:.1f} MB from the database. Here: {', '.join(have) or 'nothing'}. Missing: {', '.join(missing) or 'nothing'}." + (f" It will ask you for: {', '.join(asks)}." if asks else "")}

# ---------- looking after the database ----------
HEARD = ("sounds", "music")                                                   # nothing to see: no still, nobody looked; the card says what was measured
def faults():
    """what is wrong with the database, by code: a card without a field, without clear rights, without its picture or file"""
    bad, seen = [], {}; S = sections(); K = kits()
    for s in S:
        f = os.path.join(HOME, "cards", s + ".json")
        for c in _json(f) if os.path.isfile(f) else []:
            i = c.get("id", "?"); bad += [f"{i}: no {k}" for k in ("what", "use", "rights", "section", "words", "fits", "restyle") if not c.get(k)]; r = c.get("rights") or {}; u = c.get("use") or {}
            if not re.fullmatch(r"[a-z0-9][a-z0-9-]+", i): bad.append(f"{i}: an id is small letters, digits and -")
            if i in seen: bad.append(f"{i}: twice, in {seen[i]} and {s}")
            seen[i] = s
            if c.get("section") != s: bad.append(f"{i}: lies in {s}, says {c.get('section')}")
            if r.get("kind") not in RIGHTS: bad.append(f"{i}: rights \"{r.get('kind')}\" may not lie here; only {', '.join(RIGHTS)}")
            elif r["kind"] != "made here" and not all(r.get(k) for k in ("by", "page", "words", "checked")): bad.append(f"{i}: rights need by, page, words and checked")
            elif r["kind"] == "made here" and not all(r.get(k) for k in ("by", "when")): bad.append(f"{i}: made here by whom, and when")
            if u.get("kind") == "file":
                if not u.get("file") or not os.path.isfile(path_of(u["file"])): bad.append(f"{i}: its file is not there")
                if r.get("kind") == "OFL 1.1" and not any("OFL" in x for x in u.get("with") or []): bad.append(f"{i}: this licence has to travel with the file")
            elif u.get("kit") not in K or not u.get("call"): bad.append(f"{i}: which kit, and how is it called?")
            if c["section"] not in HEARD and not (c.get("picture") and os.path.isfile(path_of(c["picture"]))): bad.append(f"{i}: no picture")
            if c["section"] not in HEARD and not c.get("looks"): bad.append(f"{i}: nobody looked at it")
    return bad

# ---------- the tools ----------
def _tools():
    from flow_tools import tool, CHECKS
    @tool("res_find", "Looks up in the app's own resource database what a plan asks for in plain words (lines \"Needs: ...\") and puts the few best cards under each part; no model, nothing from the internet")
    def res_find(job, maker):
        only, drawn, n = shelf_of(job.agent); T = [job.read(x)["text"] for x in job.used]; W = next((t for t in T if NEEDS.search(t)), T[0] if T else ""); plan = next((t for t in T if t is not W and re.search(r"^## \D*?\d+", t, re.M)), "")
        t, ids, none = answered(W, only, n, job, plan, drawn)
        return {g: content(t, [], {"cards": ids, "lacking": none}) for g in job.gives} | {"said": f"{len(ids)} cards laid out" + (f"; not in the database: {'; '.join(none[:6])}" if none else "")}
    @tool("res_fetch", "Puts the resources an agent chose into the video and writes down where each comes from and what its rights are")
    def res_fetch(job, maker):
        ids = list(dict.fromkeys(i for x in job.used for i in named(job.read(x)["text"]))); C = cards(); bad = [i for i in ids if i not in C]; ids = [i for i in ids if i in C]
        try: got = fetch(ids, job.run.folder, job.run.d.get("skill"), job.run.folder)
        except R.Over as e: raise Broke(e.why, True)
        rows = [rights_line(C[i]) for i in ids]; text = "WHAT THIS VIDEO USES FROM THE DATABASE, AND ITS RIGHTS\n" + ("\n".join(rows) or "nothing") + (f"\nNamed, but not in the database: {', '.join(bad)}" if bad else "")
        return {g: content(text, [x["file"] for x in got.values() if x.get("file")], {"items": got}) for g in job.gives} | {"said": f"{len(ids)} resources"}
    def res_uses(job, out):
        only, drawn, _ = shelf_of(job.agent); C = cards(); bad = []
        for i in dict.fromkeys(i for t in out.values() for i in named(t)):
            if i not in C: near = find(i.replace("-", " "), only, 2, .2, drawn); bad.append(f"there is no \"{i}\" in the database" + (f"; there is {', '.join(c['id'] for _, c in near)}" if near else "") + ": name only items whose card you were given")
            elif only and C[i]["section"] not in only: bad.append(f"\"{i}\" lies in the section {C[i]['section']}, which is not yours ({', '.join(only)})")
            elif drawn and C[i]["use"]["kind"] != "file" and C[i]["use"]["kit"] not in drawn: bad.append(f"\"{i}\" cannot be drawn here: it belongs to the kit {C[i]['use']['kit']}")
        return bad
    CHECKS["res_uses"] = res_uses
if __name__ != "__main__": _tools()
else:
    sys.stdout.reconfigure(encoding="utf-8"); a = sys.argv[1:] or [""]
    if a[0] == "find": F = find(a[1], [s.strip() for s in a[2].split(",")] if len(a) > 2 else None); print("\n".join(f"{s:.2f} {told(c)}" for s, c in F) or "NOT IN THE DATABASE")
    elif a[0] == "fetch": print(json.dumps(fetch([a[1]], a[2]), ensure_ascii=False, indent=1))
    elif a[0] == "needs": print((needs(a[1]) or {"says": "no list for this skill"})["says"])
    elif a[0] == "check": F = faults(); print("\n".join(F) or f"{len(cards())} items, no fault"); sys.exit(bool(F))
    else: print("find \"plain words\" [sections] | fetch <id> <folder> | needs <skill> | check")
