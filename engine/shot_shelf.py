# THE SHELF OF THINGS (25 December 2026): what the Animator built for one video out of many blocks (an elephant, a car, a tower) is kept for the next ones, so nobody
# thinks it out and pays it again, and the elephant of the third video is the elephant of the first. By code only: no model writes or judges anything here.
#   harvest(run)  a finished video -> every helper of its shots that can stand alone (it is run with plain values, and measured) goes onto the project's shelf
#   told(skill)   the shelf as the Animator reads it: one line a thing, its call and its size. Never its code
#   code(skill)   the code itself, laid before the shots where they run (engine/flow_tools_mc.py)
import ast, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import places, safe
def file(skill): import flow_skill as FS; return os.path.join(FS.home(), re.sub(r"[^\w ]", "", skill) + " shelf.json")
def read(skill): return safe.read_json(file(skill), {}) or {}
PLAIN = {"s": None, "at": (0, 0, 0), "base": (0, 0, 0), "mid": (0, 1, 0), "name": "x", "t": "x", "f": 9000, "k": 1, "x": 0, "y": 0, "z": 0, "d": 1, "n": 5, "dy": 0, "turn": 0, "cx": 0, "cz": 0, "side": 0}
def values(fn):
    """plain values for what has to be given, or None when nobody can know them"""
    a = fn.args; must = a.args[:len(a.args) - len(a.defaults)]; names = [x.arg for x in must]
    return None if not names or names[0] != "s" or any(n not in PLAIN for n in names) or a.vararg else {n: PLAIN[n] for n in names[1:]}
def told(skill):
    S = read(skill)
    return "\n".join(f"- {x['sig']}: about {x['size'][0]:g} wide, {x['size'][1]:g} high, {x['size'][2]:g} deep with these values; of {', '.join(x['blocks'][:3])}; from \"{x['from']}\"" for x in sorted(S.values(), key=lambda x: x["sig"]))
def code(skill): return "\n".join(x["code"] for x in read(skill).values())
def names(skill): return set(read(skill))
def harvest(run, source=None, title=None):
    """-> the names that are new on the shelf"""
    import flow_tools_mc as M, flow_tools_short as T
    skill = run.d.get("skill"); r = run.R.get("shots")
    text = source if source is not None else (run.load_content("shots", r["v"]) or {}).get("text") if r and r["v"] else None
    if not text: return []
    try: tops = T.tops(M.fenced(text)); tree = {n.name: n for n in ast.parse(M.fenced(text)).body if isinstance(n, ast.FunctionDef)}
    except SyntaxError: return []
    shots = [src for k, src in tops if re.fullmatch(r"shot_\d+", k)]; have = read(skill); new = []; D = dict(tops)
    for k, src in tops:
        fn = tree.get(k)
        if not fn or re.fullmatch(r"shot_\d+", k) or sum(bool(re.search(rf"\b{re.escape(k)}\(", s)) for s in shots) < 1 or len(src) < 350: continue      # small helpers are written faster than they are read
        v = values(fn); name = k.strip("_").lower()
        if v is None or name in have: continue
        used = [D[q] for q in D if q != k and not re.fullmatch(r"shot_\d+", q) and re.search(rf"\b{re.escape(q)}\b", src)]
        if any(isinstance(ast.parse(u).body[0], ast.FunctionDef) and any(q != k and q in u and not re.fullmatch(r"shot_\d+", q) for q in tree if q != ast.parse(u).body[0].name) for u in used): continue      # it hangs on too much
        body = "\n".join(used + [src]); call = ", ".join(["s"] + [repr(x) for x in v.values()])
        test = f"{body}\ndef shot_01(f, s):\n    {k}({call})\n    s.cam((0, 3, -30), (0, 2, 0))"; out = M.compiled([{"do": "size", "code": test, "n": 1, "i": 0, "first": 9000, "last": 9000}])[0]
        if out.get("error") or not out.get("size") or max(out["size"]) < .6: continue
        fix = lambda t: re.sub(rf"\b{re.escape(k)}\b", name, t); have[name] = {"code": fix(body), "sig": fix(src.split("\n", 1)[0].strip()[4:].rstrip(":")), "size": out["size"], "blocks": out["blocks"], "from": title or run.title()}; new.append(name)
    if new: safe.write_json(file(skill), have)
    return new
