# Skills: what the app has learnt about making one kind of video, as ONE file (skills/<Name>.skill, JSON) the owner chooses.
# The contract (file shape, functions, command lines, create.json) is skills/README.md. The working store is formats/<name>/.
# A skill holds no Python: its pieces are templates of the app's edit calls with slots, expanded here by a small expression
# language (see README "Templates"); finding things on screen is engine/find.py; the calls go through the crew runner as a plan.
import os, sys, re, json, ast, time, glob, uuid, shutil, hashlib, subprocess, copy
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path[:0] = [HERE, os.path.join(APP, "tools")]
import formats, builtins
_list, _open = builtins.list, builtins.open
SKILLS = os.path.join(APP, "skills"); TOOLS = os.path.join(APP, "tools"); TEST = os.path.join(APP, "cache", "skills")
GAPS = os.path.join(TEST, "gaps.md"); KEEP_HISTORY = 30; MODELS = ("haiku", "sonnet", "opus", "fable")
class SkillError(Exception): pass
def now(): return time.strftime("%Y-%m-%d %H:%M")
def _slug(x): return re.sub(r"[^a-z0-9_]+", "_", str(x).lower()).strip("_") or "skill"

# ---------- the store ----------
def _has(name): return os.path.isfile(formats.home(name, "skill.json"))
def show(name):
    """the whole skill as in its file"""
    d = formats.read(name, "skill.json")
    if d is None: raise SkillError(f"there is no skill '{name}'")
    if d.get("skill"): d.update({k: v for k, v in zip(("stage", "next", "counts"), path_parts(name, d))})
    return d
def path_parts(name, d):
    try: p = path(name, d); return p["stage"], p["next"], p["counts"]
    except Exception: return d.get("stage"), d.get("next"), d.get("counts")
def _file_of(name): return (formats.read(name, "file.json") or {}).get("file")
def _put(name, d, why=None, cost=0.0, save_file=True):
    """writes the working copy; a change with a why is a new version (bounded history); the file is re-saved"""
    if why:
        d["version"] = int(d.get("version") or 0) + 1
        d["history"] = (d.get("history") or []) + [{"version": d["version"], "when": now(), "what": why, "cost": round(cost, 4)}]
        d["history"] = d["history"][-KEEP_HISTORY:]
        formats.write(name, f"versions/skill_v{d['version']}.json", d)
    d["saved"] = now(); d = _derived(name, d); formats.write(name, "skill.json", d)
    if not os.path.isfile(formats.home(name, "format.json")): formats.create(name, d.get("channel", ""), d.get("about", ""))
    if save_file: save(name)
    return d
def save(name, path=None):
    """writes the .skill file (default: the file it came from, else skills/<name>.skill) -> the path"""
    d = show(name); path = path or _file_of(name) or os.path.join(SKILLS, f"{name}.skill")
    path = os.path.abspath(path).replace("\\", "/"); os.makedirs(os.path.dirname(path), exist_ok=True)
    with _open(path + ".new", "w", encoding="utf-8") as f: json.dump(d, f, ensure_ascii=False, indent=1)
    os.replace(path + ".new", path); formats.write(name, "file.json", {"file": path, "id": d.get("id")}); return path
def open(path):  # noqa: A001 (the contract's name)
    """loads a .skill file into the working store -> {name, file, did}"""
    path = os.path.abspath(path).replace("\\", "/")
    with _open(path, encoding="utf-8") as f: d = json.load(f)
    if not isinstance(d, dict) or "skill" not in d or not d.get("name"): raise SkillError(f"this is not a skill file: {path}")
    d.setdefault("id", "s-" + uuid.uuid4().hex[:8]); base = _slug(d["name"])
    same = next((n for n in formats.names() if _has(n) and show(n).get("id") == d["id"]), None)
    if same:
        d["name"] = same; formats.write(same, "skill.json", d); formats.write(same, "file.json", {"file": path, "id": d["id"]}); return {"name": same, "file": path, "did": "updated"}
    name, k = base, 1
    while os.path.isdir(formats.home(name)): k += 1; name = f"{base}_{k}"
    d["name"] = name; _put(name, d, save_file=False); formats.write(name, "file.json", {"file": path, "id": d["id"]})
    return {"name": name, "file": path, "did": "loaded" if name == base else "renamed", **({"was": base} if name != base else {})}
def list():  # noqa: A001
    out = []
    for n in formats.names():
        if not _has(n): continue
        d = show(n); m = d.get("measured") or {}; st = status(n) or {}
        state = d.get("state", "ready") if st.get("state") not in ("working", "waiting") else "creating"
        out.append({"name": n, "title": d.get("title", n), "file": _file_of(n), "state": state, "version": d.get("version"),
                    "price": {"flagship": (m.get("flagship") or {}).get("price"), "now": (m.get("now") or {}).get("price")},
                    "waiting": len(formats.queue(n, waiting=True)), "saved": d.get("saved"), "note": d.get("note", ""),
                    **{k: v for k, v in path(n, d).items()}, "missing": sum(1 for m in d.get("material") or [] if not m.get("have"))})
    return out
def brief(name):
    """under 120 words for the chat's context"""
    d = show(name); w = [f"Skill {d.get('title', name)} (file {os.path.basename(_file_of(name) or name + '.skill')}, {d.get('state', 'ready')}): {d.get('about', '')}"]
    if d.get("needs"): w.append("Needs: " + "; ".join(x["what"] for x in d["needs"] if x.get("required", True))[:160] + ".")
    if d.get("state") == "learning": w.append("Still learning: follow its style and rules yourself, then let the app build it.")
    elif d.get("jobs"): w.append("Made by: " + ", ".join(f"{j['id']} {j.get('who')}" for j in d["jobs"]) + ".")
    R = [r["rule"] for r in d.get("rules", []) if r.get("active", True) and r.get("scope") == "from now on" and r.get("sure") == "sure"]
    R += [f["finding"] for f in (d.get("style") or {}).get("findings", []) if f.get("sure") == "sure"]
    t = " ".join(w)
    for r in R:
        if len((t + " Rule: " + r).split()) > 118: break
        t += " Rule: " + r
    return t

# ---------- which skill a video uses ----------
def use(video_folder, path_or_none):
    b = os.path.join(video_folder, "belongs.json")
    if path_or_none is None:
        if os.path.isfile(b): os.remove(b)
        return None
    if os.path.isfile(path_or_none): name = open(path_or_none)["name"]
    elif _has(path_or_none): name = path_or_none
    else: raise SkillError(f"no skill file or skill named {path_or_none}")
    f = _file_of(name) or save(name)
    with _open(b, "w", encoding="utf-8") as h: json.dump({"format": name, "skill": f}, h, ensure_ascii=False)
    return {"name": name, "file": f}
def of(video_folder):
    b = os.path.join(video_folder, "belongs.json")
    if not os.path.isfile(b): return None
    try:
        with _open(b, encoding="utf-8") as h: d = json.load(h)
    except (OSError, ValueError): return None
    n = d.get("format") or d.get("skill_name")
    return {"name": n, "file": d.get("skill") or (_file_of(n) if n else None)} if n else None
def queue(name): return formats.queue(name)
def answer(name, id, choice, note="", scope=None):
    """as formats.answer; a note with "from now on" is also learnt by the skill (skills.learn); an accepted "watch" counts for the trial"""
    r = formats.answer(name, id, choice, note, scope)
    it = r["item"]
    if it.get("kind") == "compare" and it.get("crew") and _has(name):        # the owner settles a pair: the skill's model jobs are proven (or not) on a whole video
        d = show(name); holds = choice in (it["crew"], "same")
        for j in d.get("jobs") or []:
            if j.get("who") not in ("code", "find"): j["confirmed"] = {"judge": "owner", "holds": holds, "when": now(), "ref": it.get("ref")}
        _put(name, d, f"the owner judged a pair: the skill's video {'holds' if holds else 'lost'}")
    if note and (scope or (it.get("answer") or {}).get("scope")) == "from now on" and _has(name): r["learnt"] = learn(name, note, "from now on")
    elif _has(name): _put(name, show(name))                                 # the stage and the next step change: the file is re-saved
    return r

# ---------- where a skill stands on its path (learn, first videos, build, trial, automated) and the ONE next step ----------
STAGES = ("learn", "first videos", "build", "trial", "automated")
TRIAL = 3
def trial_of(name, d):
    """the "watch" items of the current version: (passed, made)"""
    W = [q for q in formats.queue(name) if q.get("kind") == "watch" and q.get("version") == d.get("version_built", d.get("version"))]
    return sum(1 for q in W if (q.get("answer") or {}).get("choice") == "accept"), len(W)
def path(name, d=None):
    """-> {stage, counts, next: {words, function}}"""
    d = d or show(name); ex = len(d.get("examples") or []); st = d.get("state", "ready"); passed, made = trial_of(name, d)
    proven = any(j.get("proven") == "whole video" for j in d.get("jobs") or [] if j.get("who") not in ("code", "find"))
    counts = {"examples": [ex, 2], "trial": [passed, TRIAL], "style": bool((d.get("style") or {}).get("findings")), "videos_made": len((d.get("measured") or {}).get("runs") or [])}
    if st in ("rules", "learning") and not counts["style"] and ex == 0:
        return {"stage": "learn", "counts": counts, "next": {"words": "Give two or more finished videos of this kind to learn the style, or make the first video in the chat.", "function": "skills.create(name, about, videos=[...])"}}
    if st in ("rules", "learning") or ex < 1:
        return {"stage": "first videos", "counts": counts, "next": {"words": f"Make a video of this kind in the chat with this skill (a fresh chat each), then give it here ({ex} of 2 made).", "function": "skills.create(name, about, examples=[video folders], go=False)"}}
    pairs = [q for q in formats.queue(name, waiting=True) if q.get("kind") == "compare"]
    if st == "ready" and not proven and pairs:
        return {"stage": "build", "counts": counts, "next": {"words": f"Look at the pair waiting for you (the judges did not agree): which video is better? {len(pairs)} waiting.", "function": "skills.answer(name, id, 'A'|'B'|'same', note)"}}
    if st in ("creating", "failed") or not proven:
        return {"stage": "build", "counts": counts, "next": {"words": "Build it, then prove it: one whole video made by the skill is compared with the flagship's in blind pairs." if st != "ready" else "Prove it: make one video by the skill from an example's input and compare it in pairs with the flagship's.",
                "function": "skills.create(name, ...go=True)" if st != "ready" else "skills.run(name, input, go=True)  (python tools/skill_run.py <name> ... --against <the flagship's video>)"}}
    if passed < TRIAL:
        return {"stage": "trial", "counts": counts, "next": {"words": f"Watch the videos it makes: {passed} of {TRIAL} passed" + (f", {made - passed} waiting or with notes" if made > passed else "") + ". Make the next one.", "function": "skills.run(name, input, go=True); skills.answer(name, id, 'accept'|'notes', note)"}}
    return {"stage": "automated", "counts": counts, "next": {"words": "Make videos. The agents judge; only what they cannot settle waits for you.", "function": "skills.run(name, input, go=True)"}}
KINDS_IN = {"video": "recording", "audio": "file", "picture": "file", "text": "text", "folder": "folder"}
def inputs(d):
    """what a new video needs from the owner, typed for a form: recording | file | files | seconds | text | folder"""
    out = []
    for n in d.get("needs") or []:
        if n.get("material"): continue
        t = "files" if n.get("many") else KINDS_IN.get(n.get("kind"), "file")
        out.append({"id": n["id"], "type": t, "kind": n.get("kind"), "what": n.get("what", ""), "required": n.get("required", True), **({"pattern": n["pattern"]} if n.get("pattern") else {})})
    if not any(x["type"] == "text" for x in out): out.append({"id": "text", "type": "text", "what": "what happens in it, or the idea or script", "required": True})
    if any(x["type"] == "recording" for x in out): out.append({"id": "stretch", "type": "seconds", "what": "which stretch of the recording (from, to); empty = all of it", "required": False})
    return out
def give(name, id, path):
    """the owner gives one thing of the material list -> the item"""
    d = show(name); M = d.setdefault("material", [])
    it = next((m for m in M if m.get("id") == id), None)
    if not it: it = {"id": id, "what": id, "why": ""}; M.append(it)
    it.update(path=os.path.abspath(path).replace("\\", "/"), have=os.path.exists(path), given=now()); _put(name, d, f"material given: {id}"); return it
MATERIAL_KINDS = [  # what a style may name that a new video cannot make by itself: (key, words that name it in the style, what, why, instead, words of a file name that is already there)
    ("meme", r"\bmemes?\b|reaction pictures?", "Meme and reaction pictures that answer each line", "the style answers every chat card with a meme or reaction picture", "your own reaction clips, when you give them", r"meme|reaction_pic"),
    ("voice", r"voiced|voices?\b|read aloud|reads? (each|the) (chat|card)", "Voices that read each chat card aloud", "the style has every chat card read by a voice", "no voice: a hit on each card instead (a voice from a paid service only with your yes)", r"voice|vo_"),
    ("watermark", r"watermark", "The channel's own watermark (a small picture in the corner)", "the style carries a small watermark all through the video", "none: it would be another channel's brand", r"watermark|logo"),
    ("sounds", r"sound effects?|loud hit|\bhits?\b on|booms?\b|thuds?\b", "Sound hits (a boom or thud on each new card)", "the style puts a loud hit on almost every new card", "the hits the examples already used", r"hit_|boom|thud")]
MATERIAL_ASK = ("A skill makes one kind of video. Write for the owner and call him \"you\" (never \"the owner\"). Below: its style and what a video of it asks the owner for each time. Name up to 2 MORE things (only files the owner would have to bring: not what the app draws itself, such as caption bubbles, arrows, shapes or text) the style needs that the owner must provide once for all videos "
                "(pictures, sounds, voices, a logo, a font, a music library) and that are not in the lists below. Plain words, no jargon. JSON only: {\"add\": [{\"what\": \"...\", \"why\": \"...\", \"instead\": \"what is used when it is missing\"}]} or {\"add\": []}.")
def fill_material(name, d=None, ask_model=True):
    """what the style needs that the examples do not have: by code from the style's words and the old material_missing, then ONE small model call for what code cannot see;
    things the owner gave (path) stay; -> d (not saved)"""
    d = d if d is not None else show(name); sty = d.get("style") or {}
    text = " ".join([sty.get("summary", ""), d.get("about", "")] + [f.get("finding", "") + " " + f.get("why", "") for f in sty.get("findings", [])] + [str(q) for q in d.get("open_questions") or []]).lower()
    media = []
    for x in d.get("examples") or []:
        try: media += [os.path.basename(m).lower() for m in media_of(name, x.get("name"))]
        except Exception: pass
    old = {m.get("key") or m.get("id"): m for m in d.get("material") or [] if m.get("path") or m.get("have")}
    out = []
    for key, rx, what, why, instead, there in MATERIAL_KINDS:
        if not re.search(rx, text): continue
        m = old.get(key) or {"id": key, "key": key, "what": what, "why": why, "have": False, "used_instead": instead, "path": None}
        if not m.get("have") and any(re.search(there, f) for f in media): m.update(have=True, there_in="the examples")
        out.append(m)
    for k, mm in enumerate(d.get("material_missing") or []):                          # the older shape of the same idea
        w_ = str(mm.get("what", "")).lower()
        if not any(re.search(r, w_) for _, r, *_ in MATERIAL_KINDS) and not re.search(r"style (rules|list|description)", w_):
            out.append({"id": f"m{k + 1}", "key": f"m{k + 1}", "what": mm.get("what", ""), "why": mm.get("why") or "the style uses it", "have": False, "used_instead": mm.get("used_instead", ""), "path": None})
    if ask_model and text.strip():
        have = "; ".join(m["what"] for m in out) or "(none)"; asks = "; ".join(x.get("what", "") for x in d.get("needs") or []) or "(none)"
        a, w = ask(f"skill {name}: material", "haiku", "You answer with JSON only.", f"{MATERIAL_ASK}\n\nSTYLE\n{text[:2500]}\n\nASKED OF THE OWNER FOR EACH VIDEO\n{asks[:900]}\n\nALREADY IN THE LIST\n{have}", effort="low")
        d["material_cost"] = round(w, 4); d["material_by_model"] = not a.startswith("(failed")
        try:
            for x in (json_in(a).get("add") or [])[:3]:
                wt = str(x.get("what") or "").strip()
                if wt and not any(wt.lower()[:20] == m["what"].lower()[:20] for m in out): out.append({"id": f"m{len(out) + 1}", "key": f"m{len(out) + 1}", "what": wt, "why": str(x.get("why") or "the style uses it"), "have": False, "used_instead": str(x.get("instead") or ""), "path": None})
        except ValueError: pass
    d["material"] = out; return d
def refresh_material(name, ask_model=True):
    """brings the material list of a skill up to date (one small model call, cents) and re-saves the file"""
    d = fill_material(name, show(name), ask_model); return _put(name, d, "the list of material it needs was worked out from its style", d.get("material_cost", 0.0)).get("material")
def material_files(d):
    out = []
    for m in d.get("material") or []:
        p = m.get("path")
        if p and os.path.isdir(p): out += sorted(os.path.join(p, f).replace("\\", "/") for f in os.listdir(p))
        elif p and os.path.isfile(p): out.append(p)
    return out
def _derived(name, d):
    """the fields a page reads that follow from the rest: inputs, material, proven per job, stage and next"""
    if "material" not in d:
        d["material"] = [{"id": f"m{k + 1}", "what": m.get("what", ""), "why": m.get("why") or "the style uses it", "have": False, "used_instead": m.get("used_instead", ""), "path": None} for k, m in enumerate(d.get("material_missing") or [])]
    d["inputs"] = inputs(d)
    for j in d.get("jobs") or []:
        if j.get("who") in ("code", "find"): j.setdefault("proven", "tested alone" if d.get("examples") else "not tested")
        elif (j.get("confirmed") or {}).get("holds") and (j.get("confirmed") or {}).get("judge") not in (None, "the yardstick itself"): j["proven"] = "whole video"
        else: j["proven"] = "tested alone" if j.get("score") is not None or j.get("price") is not None else j.get("proven") or "not tested"
    p = path(name, d); d["stage"], d["next"], d["counts"] = p["stage"], p["next"], p["counts"]; return d

# ---------- the expression language of the templates (no Python in a skill) ----------
class Obj(dict):
    def __missing__(self, k): return None
def obj(x):
    if isinstance(x, dict) and not isinstance(x, Obj): return Obj({k: obj(v) for k, v in x.items()})
    if isinstance(x, (_list, tuple)): return [obj(v) for v in x]
    return x
def _wrap(text, n=32):
    out, line = [], ""
    for w in str(text or "").split():
        if line and len(line) + 1 + len(w) > n: out.append(line); line = w
        else: line = (line + " " + w).strip()
    return "\n".join(out + [line])
def _half(text, at=12):
    t = str(text or "")
    if len(t) <= at: return t
    cut = [k for k, c in enumerate(t) if c in " -"]
    if not cut: return t
    k = min(cut, key=lambda k: abs(k - len(t) / 2)); return (t[:k + 1].rstrip() + "\n" + t[k + 1:].lstrip()) if t[k] == "-" else t[:k] + "\n" + t[k + 1:]
def _fit(text, base, width=900, per=0.72): return int(min(base, width / (per * max(1, max(len(l) for l in str(text or " ").split("\n"))))))
def _num(x, d=0.0):
    try: return float(x)
    except (TypeError, ValueError): return d
def _name(p): return re.sub(r"[^a-z0-9_]+", "_", os.path.splitext(os.path.basename(str(p or "")))[0].lower()).strip("_")
FUNCS = {"round": round, "min": min, "max": max, "abs": abs, "int": int, "float": float, "str": str, "len": len, "sum": sum, "sorted": sorted, "range": range,
         "list": lambda x=(): _list(x), "any": any, "all": all, "bool": bool, "wrap": _wrap, "half": _half, "fit": _fit, "num": _num, "name": _name,
         "upper": lambda s: str(s or "").upper(), "lower": lambda s: str(s or "").lower(), "strip": lambda s: str(s or "").strip(), "replace": lambda s, a, b: str(s or "").replace(a, b),
         "split": lambda s, sep=None: str(s or "").split(sep), "join": lambda L, sep=" ": sep.join(str(x) for x in (L or [])), "words": lambda s: str(s or "").split(),
         "startswith": lambda s, x: str(s or "").startswith(x), "endswith": lambda s, x: str(s or "").endswith(x), "contains": lambda s, x: x in (s or ""),
         "count": lambda L, x: sum(1 for y in (L or []) if y == x), "get": lambda d, k, e=None: (d or {}).get(k, e) if isinstance(d, dict) else e,
         "match": lambda pat, s: bool(re.search(pat, str(s or ""))), "lines": lambda s: str(s or "").split("\n"), "isnum": lambda x: isinstance(x, (int, float)) and not isinstance(x, bool)}
OK_NODES = (ast.Expression, ast.Constant, ast.Name, ast.Load, ast.Store, ast.Attribute, ast.Subscript, ast.Slice, ast.List, ast.Tuple, ast.Dict, ast.BinOp, ast.UnaryOp, ast.BoolOp,
            ast.Compare, ast.IfExp, ast.Call, ast.keyword, ast.ListComp, ast.comprehension, ast.operator, ast.unaryop, ast.boolop, ast.cmpop, ast.expr_context)
class _Attr(ast.NodeTransformer):
    def visit_Call(self, n):                                                 # a function always wins over a slot of the same name ("num", "lines")
        self.generic_visit(n)
        if isinstance(n.func, ast.Name) and n.func.id in FUNCS: n.func = ast.copy_location(ast.Name("_fn_" + n.func.id, ast.Load()), n.func)
        return n
    def visit_Attribute(self, n):
        self.generic_visit(n); return ast.copy_location(ast.Call(func=ast.Name("_get_", ast.Load()), args=[n.value, ast.Constant(n.attr)], keywords=[]), n)
_CODE = {}
KW = ("from", "as", "with", "class", "pass", "return", "global", "del", "def", "yield", "import", "raise", "try", "while", "break", "continue", "except", "finally", "assert", "nonlocal", "lambda")
_KW = re.compile(r"(?<![\w])(" + "|".join(KW) + r")(?!\w)")
def _kw(e):
    """a slot named like a word of Python ("from") is read as a name"""
    out, q = [], None
    for part in re.split(r"(\"[^\"]*\"|'[^']*')", e):
        out.append(part if part[:1] in ("'", '"') else _KW.sub(lambda m: m[1] + "_", part))
    return "".join(out)
def _compile(e):
    if e in _CODE: return _CODE[e]
    try: tree = ast.parse(_kw(e.strip()), mode="eval")
    except SyntaxError as x: raise SkillError(f"cannot read the expression '{e}': {x.msg}")
    for n in ast.walk(tree):
        if not isinstance(n, OK_NODES): raise SkillError(f"'{e}': {type(n).__name__} is not allowed in a skill's expression")
        if isinstance(n, ast.Name) and n.id.startswith("_"): raise SkillError(f"'{e}': names may not start with _")
        if isinstance(n, ast.Attribute) and n.attr.startswith("_"): raise SkillError(f"'{e}': names may not start with _")
        if isinstance(n, ast.Call) and not (isinstance(n.func, ast.Name) and n.func.id in FUNCS): raise SkillError(f"'{e}': only these functions: {', '.join(FUNCS)}")
    tree = ast.fix_missing_locations(_Attr().visit(tree)); _CODE[e] = compile(tree, "<skill>", "eval"); return _CODE[e]
def _get_(o, k):
    if not isinstance(o, dict): return None
    return o.get(k) if k in o or not (k.endswith("_") and k[:-1] in KW) else o.get(k[:-1])
class _NS(dict):
    def __missing__(self, k):
        if k == "_get_": return _get_
        if k.startswith("_fn_"): return FUNCS[k[4:]]
        if k in FUNCS: return FUNCS[k]
        if k.endswith("_") and k[:-1] in KW: return self.get(k[:-1])
        return None
def val(e, ns):
    """the value of one expression in a namespace"""
    try: return eval(_compile(str(e)), {"__builtins__": {}, "_get_": _get_, **FUNCS}, _NS(ns))
    except SkillError: raise
    except Exception as x: raise SkillError(f"'{e}' failed: {type(x).__name__}: {x}")
def _show(v):
    if isinstance(v, float): v = round(v, 3); return str(int(v)) if v == int(v) else str(v)
    return "" if v is None else str(v)
def fill(x, ns):
    """a template value with the namespace filled in"""
    if isinstance(x, str):
        if x.startswith("="): return obj(val(x[1:], ns))
        if "${" in x: return re.sub(r"\$\{([^{}]+)\}", lambda m: _show(val(m[1], ns)), x)
        return x
    if isinstance(x, _list):
        out = []
        for y in x:
            if isinstance(y, dict) and ("each" in y or "if" in y):
                if "each" in y:
                    L = val(str(y["each"]).lstrip("="), ns) or []
                    for n, it in enumerate(L):
                        ns2 = {**ns, "item": obj(it), "n": n, "items": L}
                        if "if" in y and not val(str(y["if"]).lstrip("="), ns2): continue
                        out.append(fill({k: v for k, v in y.items() if k not in ("each", "if")}, ns2))
                elif val(str(y["if"]).lstrip("="), ns): out.append(fill({k: v for k, v in y.items() if k != "if"}, ns))
            else: out.append(fill(y, ns))
        return out
    if isinstance(x, dict): return {k: fill(v, ns) for k, v in x.items() if k not in ("stage", "let")}
    return x
def _tidy(x):
    if isinstance(x, float): return round(x, 3)
    if isinstance(x, _list): return [_tidy(y) for y in x]
    if isinstance(x, dict): return {k: _tidy(v) for k, v in x.items()}
    return x
def _let(lets, ns):
    for k, e in (lets or {}).items(): ns[k] = obj(fill(e, ns)) if not isinstance(e, str) or e.startswith("=") or "${" in e else obj(val(e, ns))
    return ns
def times(skill, edl):
    """each beat's start t and length d"""
    B = edl.get("beats") or []; T = skill.get("timing") or {"length": "dur"}; out = []
    if T.get("start"):
        S = [_num(b.get(T["start"])) for b in B]; total = _num(edl.get("total"), 0) or (S[-1] + _num(B[-1].get(T.get("length", "dur")), 2) if B else 0)
        out = [(S[k], (S[k + 1] if k + 1 < len(S) else total) - S[k]) for k in range(len(B))]
    else:
        t = 0.0
        for b in B:
            kd = ((skill.get("beats") or {}).get(b.get("kind")) or {}).get("slots", {}).get(T.get("length", "dur"), {})
            d = _num(b.get(T.get("length", "dur")), _num(kd.get("default"), 1.0)); out.append((t, d)); t += d
        total = t
    return out, round(total, 3)
def expand(skill, edl, inp=None, have=()):
    """the edit list's beats -> every edit call of the video (code; nothing paid)"""
    edl = obj(edl); B = edl.get("beats") or []; TD, total = times(skill, edl); K = skill.get("beats") or {}; P = skill.get("pieces") or {}
    base = {"edl": edl, "input": obj(inp or {}), "have": sorted(have), "total": total, "beats": len(B), "skill": obj({k: skill.get(k) for k in ("name", "consts")}),
            "consts": obj(skill.get("consts") or {}), "kinds": [b.get("kind") for b in B]}
    calls = []
    def emit(tmpl, ns, stage_default, where):
        for c in tmpl or []:
            if not isinstance(c, dict): raise SkillError(f"{where}: a call must be an object")
            st = c.get("stage", stage_default)
            try: got = fill([c], ns)
            except SkillError as e: raise SkillError(f"{where}: {e}")
            calls.extend((_num(st, stage_default), len(calls), _tidy(g)) for g in got)
    F = skill.get("frame") or {}
    emit(F.get("start"), _let(F.get("let"), {**base, "t": 0.0, "d": total}), 0, "frame.start")
    for k, b in enumerate(B):
        kd = K.get(b.get("kind"))
        if not kd: raise SkillError(f"beat {k + 1}: there is no beat kind '{b.get('kind')}' in this skill")
        t, d = TD[k]; ns = {**base, **{s: obj(v.get("default")) for s, v in (kd.get("slots") or {}).items()}, **{x: y for x, y in b.items() if y is not None},
                            "beat": b, "t": round(t, 3), "d": round(d, 3), "i": f"b{k + 1:02d}", "k": k, "first": k == 0, "last": k == len(B) - 1,
                            "prev": B[k - 1] if k else None, "next": B[k + 1] if k + 1 < len(B) else None, "prev_kind": B[k - 1].get("kind") if k else None,
                            "next_kind": B[k + 1].get("kind") if k + 1 < len(B) else None}
        if kd.get("find") and kd["find"].get("otherwise") is not None:      # nothing found (or not looked for): the rule's nearest guess, never a stop
            for slot, what in gives(kd):
                if what == "crop" and ns.get(slot) is None: ns[slot] = obj(kd["find"]["otherwise"])
        _let(kd.get("let"), ns)
        for p in kd.get("pieces") or []:
            pn, w = (p, {}) if isinstance(p, str) else (p.get("piece"), p.get("with") or {})
            if pn not in P: raise SkillError(f"beat kind '{b.get('kind')}': there is no piece '{pn}'")
            if isinstance(p, dict) and "if" in p and not val(str(p["if"]).lstrip("="), ns): continue
            ns2 = dict(ns); ns2.update({x: obj(fill(y, ns)) for x, y in w.items()}); _let(P[pn].get("let"), ns2)
            emit(P[pn].get("calls"), ns2, 1, f"beat {k + 1} ({b.get('kind')}), piece {pn}")
    emit(F.get("end"), _let(F.get("let"), {**base, "t": total, "d": 0.0}), 3, "frame.end")
    return [c for _, _, c in sorted(calls, key=lambda x: (x[0], x[1])) if c.get("do") != "new"]    # the video exists already (the runner makes it in the skill's shape)

# ---------- checks by code ----------
def check(skill, edl):
    """problems of an edit list (plain words), before anything is built"""
    out = []; K = skill.get("beats") or {}; B = (edl or {}).get("beats")
    if not isinstance(B, _list) or not B: return ["the edit list has no beats"]
    for k, b in enumerate(B):
        kd = K.get(b.get("kind"))
        if not kd: out.append(f"beat {k + 1}: unknown kind '{b.get('kind')}' (kinds: {', '.join(K)})"); continue
        for s, sd in (kd.get("slots") or {}).items():
            v = b.get(s)
            if v is None and sd.get("required") and "default" not in sd and not (kd.get("find") and s in [x for x, _ in gives(kd)]): out.append(f"beat {k + 1} ({b['kind']}): '{s}' is missing")
            elif v is not None and sd.get("type") in ("seconds", "number") and not isinstance(v, (int, float)): out.append(f"beat {k + 1} ({b['kind']}): '{s}' must be a number")
            elif v is not None and sd.get("type") == "span" and not (isinstance(v, _list) and len(v) == 2 and all(isinstance(x, (int, float)) for x in v) and v[1] > v[0]): out.append(f"beat {k + 1} ({b['kind']}): '{s}' must be [from, to]")
            elif v is not None and sd.get("choices") and v not in sd["choices"]: out.append(f"beat {k + 1} ({b['kind']}): '{s}' must be one of {sd['choices']}")
    try: TD, total = times(skill, edl)
    except Exception as e: return out + [f"the beat times cannot be read: {e}"]
    ns = {"total": total, "beats": len(B), "kinds": [b.get("kind") for b in B], "edl": obj(edl)}
    for c in skill.get("checks") or []:
        try:
            if c.get("per") == "beat":
                for k, b in enumerate(B):
                    if c.get("kinds") and b.get("kind") not in c["kinds"]: continue
                    dflt = {s_: obj(v.get("default")) for s_, v in ((K.get(b.get("kind")) or {}).get("slots") or {}).items()}
                    if not val(c["rule"], {**ns, **dflt, **{x: y for x, y in b.items() if y is not None}, "beat": obj(b), "d": TD[k][1], "t": TD[k][0], "k": k, "last": k == len(B) - 1}): out.append(f"beat {k + 1} ({b.get('kind')}): {c.get('what', c['rule'])}")
            elif not val(c["rule"], ns): out.append(c.get("what", c["rule"]) + f" (the video is {total:.1f} s, {len(B)} beats)")
        except SkillError as e: gap(skill.get("name", "?"), f"the check {c.get('id')} could not be read: {e}")
    return out

def guesses(skill):
    """beat kinds whose pieces cut or place by a slot the writer would have to guess (a named crop, a box) with no find rule"""
    out = []
    for k, kd in (skill.get("beats") or {}).items():
        if kd.get("find"): continue
        sl = set((kd.get("slots") or {}).keys()); boxy = [s for s, v in (kd.get("slots") or {}).items() if v.get("type") == "box"]
        def walk(x):
            if isinstance(x, dict):
                for key, v in x.items():
                    if key in ("crop", "region", "regions") and isinstance(v, (str, dict)):
                        refs = set(re.findall(r"[A-Za-z_]\w*", json.dumps(v))) & sl
                        if refs: out.append(f"beat kind '{k}': its cut-out comes from the slot {', '.join(sorted(refs))} that the writer must guess; give the kind a find rule (code finds the words on screen) and cut the found box")
                    walk(v)
            elif isinstance(x, _list):
                for v in x: walk(v)
        for p in kd.get("pieces") or []:
            pn = p if isinstance(p, str) else p.get("piece"); walk(((skill.get("pieces") or {}).get(pn) or {}).get("calls"))
        if boxy: out.append(f"beat kind '{k}': the box slot(s) {', '.join(boxy)} would be guessed by the writer; give the kind a find rule")
    return sorted(set(out))

# ---------- finding things on screen (engine/find.py), as the skill's data says ----------
FOUND = {"crop": "crop", "region": "crop", "box": "crop", "hold": "hold", "text": "text", "seen": "text"}
def gives(kd):
    """[(slot of the beat, what find returns: crop|hold|text)]; read either way round ({"crop": "crop"}, {"spot": "region"} or {"region": "spot"})"""
    fr = kd.get("find") or {}; sl = set((kd.get("slots") or {}).keys()); out = []
    for a, b in (fr.get("gives") or {"region": "crop"}).items():
        if a in sl and b in FOUND: out.append((a, FOUND[b]))
        elif b in sl and a in FOUND: out.append((b, FOUND[a]))
        elif a in FOUND and b in FOUND: out.append((a, FOUND[b]))
        else: out.append((a, FOUND.get(b, "crop")))
    return out
def find_slots(skill, edl, inp, note=None):
    """for every beat whose kind has a find rule: code finds its words on screen and fills the slots it gives -> (edl, found, missed)"""
    import find as F
    K = skill.get("beats") or {}; found = missed = 0; TD, total = times(skill, edl)
    for k, b in enumerate(edl.get("beats") or []):
        fr = (K.get(b.get("kind")) or {}).get("find")
        if not fr: continue
        ns = {**{s: obj(v.get("default")) for s, v in (K[b["kind"]].get("slots") or {}).items()}, **b, "input": obj(inp), "t": TD[k][0], "d": TD[k][1], "beat": obj(b)}
        clip = fill(fr.get("clip", "=input.clip"), ns); words = fill(fr.get("words", "${text}"), ns); at = _num(fill(fr.get("at", "=hold"), ns), -1)
        alt = fill(fr["alt"], ns) if fr.get("alt") else None
        if not clip or not os.path.isfile(str(clip)) or at < 0 or not str(words).strip(): missed += 1; continue
        r = F.cut(str(clip), str(words).strip(), at, fr.get("cut", "strip"), alt=alt)
        if r:
            for slot, key in gives(K[b["kind"]]): b[slot] = r.get(key, b.get(slot))
            b["seen"] = r.get("text"); found += 1
        else:
            missed += 1; b["seen"] = "not found"
            box = next((x for x, y in gives(K[b["kind"]]) if y == "crop"), None)
            if fr.get("otherwise") is not None and box and b.get(box) is None: b[box] = fr["otherwise"]
            if note: note(f"not found on screen: '{words}' near {at} s")
    return edl, found, missed

# ---------- asking a model once (no tools, no app needed) ----------
def spend_file(): return os.environ.get("FORMAT_SPEND") or os.path.join(TEST, "spend.jsonl")
def book(what, worth, **more):
    f = spend_file(); os.makedirs(os.path.dirname(f), exist_ok=True)
    with _open(f, "a", encoding="utf-8") as h: h.write(json.dumps({"at": time.strftime("%H:%M:%S"), "what": what, "worth": round(worth, 4), **more}, ensure_ascii=False) + "\n")
def ask(what, model, system, text, pics=(), effort="low"):
    """one model, one question -> (answer, dollars); every dollar is booked"""
    import crew, chat
    w = crew.Worker(what, {"model": model, "effort": effort, "tools": [], "prompt": system}, ("", ""), chat.program(), lambda o: None)
    try:
        try: a = w.ask(text, pics)
        except RuntimeError as e: a = f"(failed: {e})"
        return a, w.worth
    finally: w.close(); book(what, w.worth, model=model)
def json_in(a):
    a = re.sub(r"^```(?:json)?\s*|\s*```\s*$", "", a.strip())
    s = a.find("{")
    if s < 0: raise ValueError("no JSON in the answer: " + a[:300])
    try: return json.JSONDecoder().raw_decode(a[s:])[0]
    except ValueError:
        m = re.search(r"\{.*\}", a, re.S)
        if not m: raise ValueError("no JSON in the answer: " + a[:300])
        return json.loads(m[0])
def gap(name, what):
    """something a skill needs that the general pieces cannot express: a line for the app's builders (never a refusal)"""
    os.makedirs(TEST, exist_ok=True)
    with _open(GAPS, "a", encoding="utf-8") as h: h.write(f"- {now()} {name}: {what}\n")

# ---------- the test by code: an example's own beats, expanded, against the accepted video ----------
def _example_files(name, n):
    d = formats.home(name, "examples", n); return os.path.join(d, "project.json"), os.path.join(d, "measured.json")
def media_of(name, n):
    m = formats.read(name, f"examples/{n}/media.json") or []
    return [os.path.join(APP, x) if not os.path.isabs(x) else x for x in m]
def inputs_of(skill, files):
    """files given for a video -> the input names of the skill's needs (input.clip, input.sounds, ...); the material given is added"""
    files = __import__("builtins").list(files) + [m for m in material_files(skill) if m not in files]
    files = [os.path.abspath(f).replace("\\", "/") for f in files if f]; inp = {}; left = _list(files)
    kinds = {"video": (".mp4", ".mov", ".mkv", ".webm"), "audio": (".wav", ".mp3", ".m4a", ".ogg"), "picture": (".png", ".jpg", ".jpeg", ".webp")}
    N = skill.get("needs") or []
    for nd in sorted(N, key=lambda x: (not x.get("pattern"), x.get("many", False))):
        ext = kinds.get(nd.get("kind"), ()); pat = nd.get("pattern")
        ok = [f for f in left if (not ext or f.lower().endswith(ext)) and (not pat or __import__("fnmatch").fnmatch(os.path.basename(f).lower(), pat.lower()))]
        if nd.get("many"):
            if not ok and pat and files and nd.get("beside", True):
                ok = sorted(f.replace("\\", "/") for f in glob.glob(os.path.join(os.path.dirname(files[0]), "*")) if __import__("fnmatch").fnmatch(os.path.basename(f).lower(), pat.lower()) and (not ext or f.lower().endswith(ext)))
            inp[nd["id"]] = ok; left = [f for f in left if f not in ok]
        elif ok: inp[nd["id"]] = ok[0]; left.remove(ok[0])
    inp["files"] = files; return inp
def compare(name, skill, n, beats):
    """expand the example's own beats with the pieces, apply them offline to an empty copy of its project, compare with the accepted one
    -> {score 0-10, ok, why, diff (plain lines for the take-apart), refused?}"""
    import edit as E
    pj, mj = _example_files(name, n)
    if not os.path.isfile(pj): return {"score": None, "why": "the example's project is gone", "diff": ""}
    ref = json.load(_open(pj, encoding="utf-8"))
    inp = inputs_of(skill, media_of(name, n)); have = {_name(f) for f in inp["files"]}
    try: C = expand(skill, beats, inp, have)
    except SkillError as e: return {"score": 0.0, "why": f"the pieces could not be expanded: {e}", "diff": f"EXPANSION FAILED: {e}", "refused": str(e)}
    d = os.path.join(TEST, "test", name, n); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    blank = copy.deepcopy(ref); blank["styles"] = {}; blank["markers"] = {}; blank["end"] = 1.0
    for t in blank["tracks"]: t["items"] = []
    for r in blank.get("resources", {}).values(): r.pop("regions", None)
    E.write_project(os.path.join(d, "project.json"), blank); shutil.copyfile(mj, os.path.join(d, "measured.json"))
    res = set(ref.get("resources", {})); C2 = [c for c in C if not (c.get("do") == "bring_in" and c.get("id") in res)]
    json.dump(C, _open(os.path.join(d, "calls.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    ok, said = E.Edit(os.path.join(d, "project.json")).run(C2, "skill test")
    if not ok:
        m = re.search(r"at call (\d+)", str(said)); bad = C2[int(m[1]) - 1] if m and int(m[1]) <= len(C2) else None
        return {"score": 0.0, "why": "the app refused the calls", "diff": "THE APP REFUSED THE CALLS (nothing else could be compared): " + " ".join(str(said).split())[:900] + (f"\nTHE REFUSED CALL (as expanded): {json.dumps(bad, ensure_ascii=False)[:800]}" if bad else ""), "refused": str(said)[:900], "calls": len(C)}
    got = json.load(_open(os.path.join(d, "project.json"), encoding="utf-8"))
    A, B = formats.cutlist(marks_out(ref)), formats.cutlist(marks_out(got)); s, why = formats.score(A, B, None, ["cut", "aim", "captions", "fx", "sound"])
    lt = 1 - min(1, abs(A["total"] - B["total"]) / max(1, A["total"]))
    st = sum(1 for k in A["styles"] if k in B["styles"]) / max(1, len(A["styles"]))
    score = round(2 * s * 0.85 + 10 * 0.1 * lt + 10 * 0.05 * st, 2)
    return {"score": score, "why": f"{why}; length {A['total']:.1f}/{B['total']:.1f} s; styles {st:.2f}", "diff": diff(A, B), "calls": len(C)}
def marks_out(p):
    """times written as "marker(m) + 0.6" -> seconds, so two projects compare"""
    p = copy.deepcopy(p); M = p.get("markers") or {}
    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k in ("start", "at", "end") and isinstance(v, str) and "marker(" in v: x[k] = round(formats.fact_time(v, M), 3)
                else: walk(v)
        elif isinstance(x, _list):
            for v in x: walk(v)
    walk(p.get("tracks"))
    R = p.get("resources") or {}
    def boxes(x):                                                            # a cut-out's crop named by a region of its resource -> the box
        if isinstance(x, dict):
            if isinstance(x.get("crop"), str) and x.get("resource") in R: x["crop"] = ((R[x["resource"]].get("regions") or {}).get(x["crop"])) or x["crop"]
            for v in x.values(): boxes(v)
        elif isinstance(x, _list):
            for v in x: boxes(v)
    boxes(p.get("tracks")); return p
def diff(A, B, n=40):
    """what differs between the accepted video (A) and the one made from the pieces (B), as short lines"""
    L = [f"length: accepted {A['total']:.2f} s, made {B['total']:.2f} s; shots {len(A['shots'])} / {len(B['shots'])}; texts {len(A['texts'])} / {len(B['texts'])}; sounds {len(A['sounds'])} / {len(B['sounds'])}"]
    miss = [k for k in A["styles"] if k not in B["styles"]]
    if miss: L.append("styles missing: " + ", ".join(miss))
    for k in A["styles"]:
        if k in B["styles"] and A["styles"][k] != B["styles"][k]: L.append(f"style {k}: accepted {json.dumps(A['styles'][k])} made {json.dumps(B['styles'][k])}")
    def sh(s): return {x: s[x] for x in ("a", "b", "src", "view", "effects", "enter", "cutouts") if s.get(x)}
    for k in range(max(len(A["shots"]), len(B["shots"]))):
        a = A["shots"][k] if k < len(A["shots"]) else None; b = B["shots"][k] if k < len(B["shots"]) else None
        if a and b and json.dumps(sh(a), sort_keys=True) == json.dumps(sh(b), sort_keys=True): continue
        L.append(f"shot {k + 1}: accepted {json.dumps(sh(a)) if a else '-'}\n   made {json.dumps(sh(b)) if b else '-'}")
    tk = lambda t: (t["a"], t["text"], t.get("style"))
    for t in A["texts"]:
        if not any(tk(t) == tk(u) for u in B["texts"]): L.append(f"text missing or different: {json.dumps(t, ensure_ascii=False)}")
    for u in B["texts"]:
        if not any(tk(t) == tk(u) for t in A["texts"]): L.append(f"text made but not accepted: {json.dumps(u, ensure_ascii=False)}")
    sa = sorted((s["a"], s["resource"]) for s in A["sounds"]); sb = sorted((s["a"], s["resource"]) for s in B["sounds"])
    if sa != sb: L.append(f"sounds accepted {sa}\n   made {sb}")
    return "\n".join(L[:n])[:7000]

# ---------- create: the state a page sees (create.json) ----------
STEPS = [("gather", "Reading the examples, the style and your words"), ("take_apart", "Taking the examples apart into the parts a video is made of"),
         ("test", "Rebuilding the examples from those parts to check them"), ("who", "Finding the cheapest model that does each job well enough"), ("save", "Saving the skill file")]
def status(name): return formats.read(name, "create.json") if os.path.isdir(formats.home(name)) else None
def stop(name):
    st = status(name)
    if not st or st.get("state") not in ("working", "waiting"): return {"stopped": False}
    formats.write(name, "create/stop.json", {"when": now()})
    if st.get("state") == "waiting": st["state"] = "stopped"; formats.write(name, "create.json", st)
    return {"stopped": True}
def kind_of(videos, examples, words):
    return "full" if examples else "learning" if videos else "rules" if words else None
def estimate(videos, examples, words):
    """the plan: the steps, what each may cost, and why"""
    k = kind_of(videos, examples, words); new_videos = [v for v in videos if not _style_folder(v)]
    cost = {"gather": (0.0, 0.0), "take_apart": (0.0, 0.0), "test": (0.0, 0.0), "who": (0.0, 0.0), "save": (0.0, 0.0)}; why = []
    if new_videos: cost["gather"] = (0.4 * len(new_videos), 1.0 * len(new_videos)); why.append(f"{len(new_videos)} finished video{'s' if len(new_videos) != 1 else ''} watched by helper models")
    if k == "full":
        cost["take_apart"] = (0.5, 1.6); cost["test"] = (0.0, 1.6); cost["who"] = (0.1, 0.5)
        why.append(f"Opus takes {len(examples)} example{'s' if len(examples) != 1 else ''} apart once; code then checks for free that the parts rebuild them, and only what does not match goes back to Opus (at most twice); cheaper models then write the examples again to find the cheapest one that is good enough")
    elif k == "learning": cost["take_apart"] = (0.15, 0.5); why.append("a temporary skill from the style: Opus writes a first guess of the jobs and the instruction the flagship follows")
    elif k == "rules": why.append("your words become rules marked sure, by code: nothing to pay")
    full = k == "full"; fl = 2.2; sk = 0.1 if full else fl                     # one video: the flagship in a fresh chat (measured $1.3-2.4), the skill's (measured $0.07-0.11)
    mid = sum(a + b for a, b in cost.values()) / 2; first = 0.0 if full or k is None else 2 * fl
    money = {"so_far": 0.0, "to_come": round(mid + first, 2), "video": {"flagship": fl, "skill": sk if full else None},
             "pays_back_after": (int(-(-(mid + first) // max(0.01, fl - sk))) if full else None),
             "note": "the first two videos by the flagship, about $" + f"{fl:.2f}" + " each, are still to come" if not full else "the examples were made already"}
    steps = [{"id": i, "title": t, "state": "waiting", "cost": 0.0, "note": "", "may_cost": [round(cost[i][0], 2), round(cost[i][1], 2)]} for i, t in STEPS]
    if k != "full":
        for s in steps:
            if s["id"] in ("test", "who"): s["state"] = "skipped"; s["note"] = "needs an example made in the app"
    return {"kind": k, "steps": steps, "estimate": {"low": round(sum(a for a, _ in cost.values()), 2), "high": round(sum(b for _, b in cost.values()), 2), "why": "; ".join(why) or "nothing to pay", **money}}
def _style_folder(v):
    v = str(v); return os.path.isdir(v) and os.path.isfile(os.path.join(v, "style.json"))
def create(name, about, videos=(), examples=(), words="", go=False, title=None):
    """go=False: the plan and the cost, nothing paid; go=True: the creator starts in the background"""
    name = _slug(name); videos, examples = [str(v) for v in videos or ()], [str(e) for e in examples or ()]
    if not (videos or examples or (words or "").strip()):
        old = formats.read(name, "create/args.json") if os.path.isdir(formats.home(name)) else None
        if not old: raise SkillError("a skill is made from finished videos, examples made in the app, or your own words: give at least one")
        about, videos, examples, words, title = old["about"], old["videos"], old["examples"], old["words"], old.get("title")
    if _has(name) and (status(name) or {}).get("state") == "done" and not go: raise SkillError(f"there is a skill '{name}' already: choose another name")
    os.makedirs(formats.home(name), exist_ok=True); args = {"name": name, "about": about, "videos": videos, "examples": examples, "words": words, "title": title}
    formats.write(name, "create/args.json", args); cmd = [sys.executable.replace("pythonw.exe", "python.exe"), os.path.join(TOOLS, "skill_create.py"), name, "--go"]
    st = status(name)
    if st and st.get("steps") and st.get("state") in ("failed", "stopped"): st["state"] = "waiting"; formats.write(name, "create.json", st)
    if not st or not st.get("steps"):
        e = estimate(videos, examples, words); st = {"name": name, "state": "waiting", "steps": e["steps"], "estimate": e["estimate"], "file": None, "cost": 0.0, "kind": e["kind"], "started": None, "updated": now()}
        formats.write(name, "create.json", st)
    if not go: return {"name": name, "plan": {"steps": st["steps"], "estimate": st["estimate"]}, "command": cmd}
    log = _open(formats.home(name, "create", "log.txt"), "a", encoding="utf-8")
    p = subprocess.Popen(cmd, cwd=APP, stdout=log, stderr=subprocess.STDOUT, env={**os.environ, "PYTHONIOENCODING": "utf-8"}, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return {"job": name, "pid": p.pid, "command": cmd}
def run(name, input, go=False):  # noqa: A002
    """input = {files, text, title} -> the plan, or the run started in the background"""
    d = show(name); cmd = [sys.executable.replace("pythonw.exe", "python.exe"), os.path.join(TOOLS, "skill_run.py"), name, "--text", input.get("text", ""), "--title", input.get("title") or d.get("title", name)]
    for f in input.get("files") or []: cmd += ["--file", f]
    w = (d.get("measured") or {}).get("now", {}).get("price")
    lo, hi = round((w or 0.05) * 0.6, 2), round((w or 0.2) * 2, 2); who_ = str((d.get("writer") or {}).get("who", "opus")).capitalize()
    plan = {"steps": [{"id": "write", "title": f"{who_} writes the list of moments of the video", "low": lo, "cost": hi}, {"id": "find", "title": "Finding things on screen", "low": 0, "cost": 0},
                      {"id": "build", "title": "Building the video", "low": 0, "cost": 0}, {"id": "check", "title": "Checking the video", "low": 0, "cost": 0}],
            "estimate": {"low": lo, "high": hi, "why": "the price of the last videos of this skill; finding, building and checking are done by code and are free" if w else "a first guess; finding, building and checking are done by code and are free"}}
    if d.get("state") in ("learning", "rules"): plan["note"] = "This skill is still learning: the chat's Claude makes this video by its style and rules."
    if not go: return {"plan": plan, "command": cmd}
    cmd.append("--go"); os.makedirs(formats.home(name, "runs"), exist_ok=True)
    p = subprocess.Popen(cmd, cwd=APP, stdout=_open(formats.home(name, "runs", "last_log.txt"), "w", encoding="utf-8"), stderr=subprocess.STDOUT, env={**os.environ, "PYTHONIOENCODING": "utf-8"}, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return {"job": f"{name}-run", "pid": p.pid, "command": cmd}

# ---------- learn: one note from the owner ----------
LEARN = ("You keep a video SKILL up to date: JSON data (no code) that says how the app makes one kind of video. The owner gave a note. "
         "Change ONLY what the note touches: the writer's instruction, a job's text, a beat kind, a piece (its calls), the frame (styles and calls before/after the beats), a constant, or a check. Keep everything else exactly as it is. "
         "Pieces are lists of the app's edit calls; a string \"=expr\" is an expression, \"${expr}\" puts a value inside a text; {\"if\": expr} keeps a call only when true; {\"each\": expr} repeats it (item, n). "
         "Answer with JSON only: {\"rule\": \"the note as one short rule in plain words\", \"changes\": {\"writer\": {...whole new writer...} or absent, "
         "\"jobs\": {\"<id>\": {...whole new job...}}, \"beats\": {\"<kind>\": {...whole new kind...}}, \"pieces\": {\"<name>\": {...whole new piece...}}, \"frame\": {...whole new frame...} or absent, \"consts\": {...whole new consts...} or absent, \"checks\": [...whole new list...] or absent}, "
         "\"touched\": [\"writer\" | \"jobs.<id>\" | \"beats.<kind>\" | \"pieces.<name>\" | \"checks\"], \"why\": \"one sentence\"}")
def learn(name, note, scope="from now on", model="opus"):
    d = show(name); rule = {"id": f"r{len(d.get('rules', [])) + 1}", "rule": note, "scope": scope, "jobs": [], "sure": "sure", "source": {"note": note, "how": "owner"}, "added": now(), "active": True}
    if scope != "from now on":
        d.setdefault("rules", []).append(rule); _put(name, d, f"a note for this video only: {note[:80]}"); return {"version": d["version"], "changed": [], "check": {"ok": True, "why": "nothing built changed"}, "cost": 0.0, "file": _file_of(name)}
    part = {k: d.get(k) for k in ("writer", "jobs", "beats", "pieces", "checks", "frame", "consts")}
    a, w = ask(f"learn {name}", model, "You change JSON data carefully and minimally.", LEARN + "\n\nTHE NOTE\n" + note + "\n\nTHE SKILL (the parts you may change)\n" + json.dumps(part, ensure_ascii=False), effort="low")
    try: o = json_in(a); ch = o.get("changes") or {}
    except ValueError: return {"version": d.get("version"), "changed": [], "check": {"ok": False, "why": "the answer could not be read"}, "cost": w, "file": _file_of(name)}
    before = {n: (compare(name, d, n, b) or {}).get("score") for n, b in _example_beats(name).items()}
    new = copy.deepcopy(d)
    if isinstance(ch.get("writer"), dict): new["writer"] = ch["writer"]
    for sec in ("jobs",):
        for k, v in (ch.get(sec) or {}).items():
            J = new.setdefault("jobs", []); i = next((x for x, j in enumerate(J) if j.get("id") == k), None)
            if i is None: J.append({"id": k, **v})
            else: J[i] = {**J[i], **v, "id": k}
    for sec in ("beats", "pieces"):
        for k, v in (ch.get(sec) or {}).items(): new.setdefault(sec, {})[k] = v
    if isinstance(ch.get("checks"), _list): new["checks"] = ch["checks"]
    for k in ("frame", "consts"):
        if isinstance(ch.get(k), dict): new[k] = ch[k]
    after = {n: (compare(name, new, n, b) or {}).get("score") for n, b in _example_beats(name).items()}
    broke = [n for n in after if before.get(n) is not None and (after[n] is None or after[n] < before[n] - 2.5 and not ch.get("pieces"))]
    rule.update(rule=o.get("rule") or note, jobs=o.get("touched") or [], source={**rule["source"], "why": o.get("why", "")})
    new.setdefault("rules", []).append(rule); new = _put(name, new, f"from now on: {(o.get('rule') or note)[:80]}", w)
    return {"version": new["version"], "changed": o.get("touched") or [], "check": {"ok": not broke, "why": f"the examples rebuilt from their beats: before {before}, after {after} (0-10; a note that changes the look moves them on purpose)"},
            "cost": round(w, 4), "file": _file_of(name)}
def _example_beats(name):
    out = {}
    for n in formats.examples(name):
        b = formats.read(name, f"examples/{n}/skill_beats.json")
        if b: out[n] = b
    return out
