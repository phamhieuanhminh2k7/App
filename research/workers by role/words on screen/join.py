import json, re
plain = lambda w: re.sub(r"[^\w%]", "", str(w).lower().replace("’", "").replace("'", ""))
def parse(text):
    a, b = text.find("{"), text.rfind("}")
    if a < 0 or b < a: raise ValueError("no JSON object in the answer")
    return json.loads(text[a:b + 1])
def _screens(part):
    s = (part or {}).get("screens", {})
    if isinstance(s, list): return {int(x.get("n", i + 1)): x for i, x in enumerate(s)}
    return {int(k): v for k, v in s.items()}
def line_words(ln):
    if isinstance(ln, str): return ln
    return ln.get("say") or ln.get("show") or ""
def sheet_colours(o, out):
    """every "name": "#hex" anywhere in the shared sheet is a declared colour: the names live in ONE place"""
    for k, v in (o.items() if isinstance(o, dict) else enumerate(o) if isinstance(o, list) else []):
        if isinstance(v, str) and re.fullmatch(r"#[0-9A-Fa-f]{6}", v) and isinstance(k, str) and k not in ("ground", "text"): out.setdefault(k, v)
        else: sheet_colours(v, out)
    return out
def join(files, sheet=None):
    """files: {role: parsed JSON} -> score dict (without times)"""
    if "solo" in files:
        sc = dict(files["solo"]); sc.setdefault("look", {}); return sc
    base = _screens(files.get("typo") or files.get("layout"))
    if not base and "cutter" in files: base = {n: {"n": n, "lines": [x.get("words", "")]} for n, x in _screens(files["cutter"]).items()}
    screens = {n: {k: v for k, v in s.items() if k != "n"} for n, s in sorted(base.items())}
    for s in screens.values(): s["lines"] = [dict(l) if isinstance(l, dict) else {"say": l} for l in s.get("lines", [])]
    def line_of(s, w):
        for l in s["lines"]:
            if any(plain(t) == plain(w) for t in re.sub(r"[\[\]{}*]", "", line_words(l)).split()): return l
    look = {"colours": sheet_colours(sheet or {}, {})}
    for role in ("motion", "entrance", "actor", "colour", "stage", "shapes"):
        if role not in files: continue
        for k, v in (files[role].get("look") or {}).items():
            if k == "colours" and isinstance(v, dict): look["colours"].update(v)
            else: look[k] = v
        for n, m in _screens(files[role]).items():
            s = screens.get(n)
            if s is None: continue
            for k in ("enter", "ground", "text", "acts", "marks", "camera", "shapes"):
                if m.get(k) not in (None, [], ""): s[k] = m[k]
            for w, how in (m.get("in") or {}).items():
                l = line_of(s, w)
                if l is not None: l["in"] = how
            for w, c in (m.get("words") or {}).items():
                l = line_of(s, w)
                if l is not None and len(line_words(l).split()) <= 2: l["colour"] = c
            for r in m.get("rows") or []:
                r = dict(r); after = r.pop("after", None); l = line_of(s, after) if after else None
                s["lines"].insert(s["lines"].index(l) + 1 if l is not None else len(s["lines"]), r)
    return {"look": look, "screens": list(screens.values())}
