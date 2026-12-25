# What a block (engine/flow_block.py) needs of its own to make the shots of a Minecraft film with small workers: the checks and the steps made by code. No model here.
# Loaded by flow_block when a design names something it does not know. The kit that draws is engine/flow_tools_mc.py; nothing of it is copied here.
#   code   mc_sheet  the shot plan -> {"sheet": one row for each shot}: the shared sheet the workers write into
#          mc_join   what the workers side by side decided ({"things", "acts", "labels", "cameras"}, the contract below) -> {"code": the function of every shot}
#          mc_log    the functions -> {"log": what is where on the picture from when to when}: worked out from the drawing itself, so it is never a guess
#          mc_text   the functions -> the text the film tools read, one part for each shot
#   check  mc_code   every shot of the plan has its function, and it runs; what the kit itself complains of (a label cut by the edge) is a fault too
#          mc_rows   {table, column}: every shot of the plan has a row, and no other
#          mc_names  the contract: what an act, a label or a camera speaks of is among the things of its shot; seconds lie inside the shot
# THE CONTRACT: he, main, second, third, many are the only names a thing may have in a shot. So three workers can speak of the same thing without having seen each other's work.
import math, re, threading
import flow_tools                                                              # first: it loads the film tools itself, at its end
import flow_tools_mc as M
from flow_block import check, code, name_of, num, read, rows
NAMES = ("he", "main", "second", "third", "fourth", "fifth", "sixth", "many"); KINDS = ("button", "cake", "block", "item", "mob", "tool", "shield", "boat", "built"); TABLES = ("things", "acts", "labels", "cameras")
POSES = {                                                                      # arm_l, arm_r, out_l, out_r, lean, nod, look, both legs forward
    "stand": (4, 4, 6, 6, 0, 0, 0, 0), "tap": (58, 58, 3, 3, 10, 14, 0, 0), "hold_out": (10, 80, 6, -8, 3, 2, 0, 0), "hold_up": (8, 168, 6, 4, -4, -14, 0, 0), "present": (62, 62, -2, -2, 6, 0, 0, 0), "carry": (72, 72, -4, -4, 4, 4, 0, 0),
    "overhead": (172, 172, 8, 8, 0, -8, 0, 0), "catch": (30, 172, 20, 4, 14, -10, 0, 0), "arms_up": (165, 165, 32, 32, -8, -14, 0, 0), "slump": (22, 22, 4, 4, 44, 30, 0, 0), "chop": (60, 60, -4, -4, 24, 16, 0, 0), "point": (6, 86, 6, 6, 0, 0, 20, 0),
    "hug": (82, 82, 26, 26, 8, -10, 0, 0), "jump_back": (70, 70, 34, 34, -18, -6, 0, 0), "fall_back": (110, 110, 34, 34, 0, 0, 0, 0), "look_up": (4, 4, 10, 10, -10, -34, 0, 0), "look_side": (4, 4, 6, 6, 0, -8, -45, 0), "look_down": (10, 10, 6, 6, 8, 32, 0, 0),
    "clap": (84, 84, -20, -20, 8, 8, 0, 0), "lick": (20, 20, 8, 8, 4, 10, 8, 0), "kneel": (60, 60, 8, 8, 22, 12, 0, 0), "push": (86, 86, -2, -2, 26, 4, 0, 0),
    "dip": (14, 34, 6, 0, 52, 14, 0, 0), "pour": (20, 78, 8, -6, 16, 18, 0, 0), "drink": (132, 132, -16, -16, -10, -22, 0, 0), "wave": (6, 160, 6, 26, 0, 0, 0, 0), "shrug": (34, 34, 38, 38, -4, 4, 0, 0)}
HEAD = ("look_up", "look_side", "look_down")
QUICK, WOBBLE = ("jump_back", "catch", "fall_back", "arms_up"), {"wave": 18, "tap": 16, "clap": 16, "catch": 3, "kneel": 3, "hug": 3, "lick": 3}
MOODS = ("plain", "happy", "shock", "sad", "angry"); DOES = ("appear", "vanish", "drop", "fall", "grow", "level", "state", "go", "break", "shake", "take")
def sid(n): return f"shot_{int(n):02d}"
def shots(ctx, c=None): return M.shots_of(str(ctx.get((c or {}).get("plan", "plan"), "")))
def shot_id(r): m = re.search(r"(\d+)", str(r.get("shot") or name_of(r))); return sid(m[1]) if m else ""

# ---------- checks ----------
def shelf_of(ctx):
    """the things of many pieces this film can use: {name: {code, sig, size, ...}}: the project's shelf (engine/shot_shelf.py)"""
    import shot_shelf
    j = ctx.get("_job"); return shot_shelf.read(j.run.d.get("skill") or "") if j is not None else ctx.get("_shelf") or {}
def films(R, S, P, ctx=None):
    """the functions, run without the game -> {shot id: what run_shot gives}"""
    shelf = shelf_of(ctx) if ctx else {}; row = M.fixed_row(ctx["_job"]) if ctx and ctx.get("_job") and hasattr(M, "fixed_row") else None
    J = [(s, next((r["code"] for r in R if name_of(r) == sid(s["n"])), None)) for s in S]; J = [(s, c) for s, c in J if c]
    out = M.compiled([{"do": "shot", "code": c, "n": s["n"], "i": P.index(s["place"]) if s["place"] in P else 0, "first": s["first"], "last": s["last"], "row": row, "shelf": "\n".join(x["code"] for k, x in shelf.items() if re.search(rf"\b{re.escape(k)}\(", c))} for s, c in J]) if J else []
    return {sid(s["n"]): r for (s, _), r in zip(J, out)}
def of_plan(ctx, c=None): return shots(ctx, c), M.places_of(str(ctx.get((c or {}).get("plan", "plan"), "")))
@check("mc_code")
def c_code(v, ctx, c):
    S, P = of_plan(ctx, c); F = films(rows(v, {"table": "code"}), S, P, ctx); out = []; say = lambda i, t: out.append({"text": f"{i}: {t}", "table": "code", "row": i})
    for s in S:
        i = sid(s["n"]); f = F.get(i)
        if f is None: say(i, f"there is no function {i}(f, s)")
        elif "error" in f: say(i, f"it does not run: {f['error']}")
        else: [say(i, n) for n in f.get("notes") or []]
    return out
@check("mc_rows")
def c_rows(v, ctx, c):
    want = [sid(s["n"]) for s in shots(ctx, c)]; have = {shot_id(r) for r in rows(v, c)}
    if not have: return [f"the table \"{c['table']}\" is missing"]
    return [f"{c['table']}: nothing is there for {n}" for n in want if n not in have] + [f"{c['table']}: {n} is not in the plan" for n in sorted(have - set(want)) if n]
@check("mc_eyes")
def c_eyes(v, ctx, c):
    """a shot the plan sees through his eyes is seen through his eyes, and no other"""
    E = {sid(s["n"]) for s in shots(ctx, c) if re.search(r"^Camera:.*(his|the figure's) eyes", s["text"], re.M | re.I)}; return [{"text": f"{shot_id(r)}: the plan says {'through his eyes: give eyes true and look' if shot_id(r) in E else 'nothing of his eyes: leave eyes out'}", "table": "cameras", "row": name_of(r)} for r in rows(v, {"table": "cameras"}) if bool(r.get("eyes")) != (shot_id(r) in E)]
@check("mc_names")
def c_names(v, ctx, c):
    S = {sid(s["n"]): s for s in shots(ctx, c)}; T = {}; out = []; say = lambda t, r, text: out.append({"text": f"{t}, row {name_of(r)}: {text}", "table": t, "row": name_of(r)})
    for r in rows(v, {"table": "things"}):
        T.setdefault(shot_id(r), {})[r.get("name")] = r
        if r.get("name") not in NAMES: say("things", r, f"the name is \"{r.get('name')}\"; allowed: {', '.join(NAMES)}")
        elif r["name"] != "he" and r.get("kind") not in KINDS: say("things", r, f"the kind is \"{r.get('kind')}\"; allowed: {', '.join(KINDS)}")
        if r.get("kind") == "built" and KINDS_(ctx) and str(r.get("of")) not in KINDS_(ctx): say("things", r, f"there is no built thing \"{r.get('of')}\"; there are: {', '.join(KINDS_(ctx))}")
        if r.get("on") in ("hand", "up", "arms", "head", "lens", *NAMES[1:]): continue
        if any(num(r.get(x)) is None for x in ("x", "y", "z")): say("things", r, "x, y and z are numbers")
        elif abs(num(r["x"])) > 6 or not -4 <= num(r["z"]) <= 6 or not -1 <= num(r["y"]) <= 12: say("things", r, "it stands outside the stage (x -6 to 6, y 0 to 12, z -4 to 6)")
    for r in rows(v, {"table": "things"}):
        if r.get("on") in NAMES[1:] and r["on"] not in T.get(shot_id(r), {}): say("things", r, f"it stands on \"{r['on']}\", which is not among the things of its shot")
    for t, col in (("acts", "name"), ("labels", "on"), ("cameras", "see")):
        for r in rows(v, {"table": t}):
            i = shot_id(r); W = r.get(col); W = W if isinstance(W, list) else [W]; have = T.get(i, {})
            if have: [say(t, r, f"it speaks of \"{w}\", which is not among the things of {i}; there: {', '.join(map(str, have))}") for w in W if w not in have]
            for k in ("at", "till", "from", "shake_at"):
                x = num(r.get(k))
                if x and i in S and not S[i]["first"] - 12 <= x <= S[i]["last"] + 12: say(t, r, f"{k} is picture {x:g}; {i} runs from {S[i]['first']} to {S[i]['last']}")
            if t == "acts" and r.get("name") == "he" and r.get("do") not in (*POSES, "go", "mood"): say(t, r, f"he cannot do \"{r.get('do')}\"; allowed: go, mood, {', '.join(POSES)}")
            if t == "acts" and r.get("name") != "he" and r.get("do") not in DOES: say(t, r, f"a thing cannot do \"{r.get('do')}\"; allowed: {', '.join(DOES)}")
    return out

# ---------- the sheet ----------
@code("mc_sheet")
def k_sheet(ctx):
    P = lambda t, k: (re.search(rf"^{k}: *(.*)$", t, re.M) or [0, ""])[1].strip()
    sizes = re.search(r"^## Sizes[^\n]*\n(.*?)(?=^## )", str(ctx.get("plan", "")), re.M | re.S); return {"sizes": sizes[1].strip() if sizes else "", "sheet": [{"id": sid(s["n"]), "pictures": f"{s['first']}-{s['last']}", "place": s["place"], **{k.lower(): P(s["text"], k) for k in ("Words", "Seen", "Happens", "Camera", "Label")}} for s in shots(ctx)]}

# ---------- tables -> functions ----------
UNIT = {"button": .375, "cake": .875, "shield": .75, "boat": 2.0, "tool": .9}      # the contract speaks in metres only; the kit wants "times its size in the game" for these
SIZE = {"button": (.38, .25, .13), "cake": (.88, .5, .88), "shield": (.75, 1.38, .2), "boat": (1.25, .6, 2.0), "item": (.9, .9, .1), "tool": (.4, .9, .1)}
def KINDS_(ctx): return {name_of(r): r for r in first_table(ctx, "kinds")}
def first_table(ctx, t): return next((v[t] for v in ctx.values() if isinstance(v, dict) and isinstance(v.get(t), list)), [])
def unit_of(r): return (r.get("_d") or (1,))[0] if r["kind"] == "built" else UNIT.get(r["kind"], 1)
def dressed(L, ctx):
    """the things of a shot, each built one with its measured size and its call"""
    K = KINDS_(ctx); return [{**r, "_d": (g(K[str(r.get("of"))].get("wide"), 1), g(K[str(r.get("of"))].get("high"), 1), g(K[str(r.get("of"))].get("deep"), 1)), "_k": K[str(r.get("of"))]} if r.get("kind") == "built" and str(r.get("of")) in K else r for r in L]
def g(x, d=0.0): x = num(x); return d if x is None else x
def n3(x): return f"{round(float(x), 3):g}"
def pt(p): return f"({', '.join(n3(x) for x in p)})"
def keyed(L):
    """[(picture, value)] -> the words of the kit for a value that changes; two values on one picture: the later one, a hair after"""
    out = []
    for t, v in sorted(L, key=lambda x: x[0]):
        if out and t <= out[-1][0]: out[-1] = (out[-1][0], v) if t == out[-1][0] else out[-1]; continue
        out.append((t, v))
    return n3(out[0][1]) if len({v for _, v in out}) < 2 else "keys(f, " + ", ".join(f"({n3(a)}, {n3(v)})" for a, v in out) + ")"
def dims(r, k):
    if r["kind"] == "built": w, h, d = r.get("_d") or (1, 1, 1); return w * k, h * k, d * k
    w, h, d = getattr(M, "MOBS", {}).get(plain(r.get("of"), "cow"), (.9, 1.4, 1.5)) if r["kind"] == "mob" else SIZE.get(r["kind"], (1, 1, 1)); return w * k, h * k * (g(r.get("high"), 1) if r["kind"] == "block" else 1), d * k
def plain(b, other):
    b = str(b or ""); return M.plain_id(b)[0] if re.fullmatch(r"[a-z0-9_:]+(\[[a-z0-9_=,]*\])?", b) else other
def built_call(r, nm, at, st, turn):
    """the call of a thing from the shelf, with what its first line asks for"""
    K = r.get("_k") or {}; sig = str(K.get("call") or "x(s, name, at)"); fn, args = sig.split("(", 1); have = [x.split("=")[0].strip() for x in args.rstrip(")").split(",")][1:]
    give = {"name": nm, "t": nm, "at": at, "base": at, "mid": at, "k": "k", "f": "f", "turn": n3(g(r.get("turn"))), "state": st}; return f"{fn}(s, " + ", ".join(f"{x}={give[x]}" for x in have if x in give) + ")"
def one_shot(s, T, A, L, C_):
    """one shot of the contract -> its function in the words of the kit"""
    i, a, b = sid(s["n"]), s["first"], s["last"]; out = [f"def {i}(f, s):"]; add = lambda t: out.append("    " + t); T = {r["name"]: r for r in T if r.get("name") in NAMES and (r["name"] == "he" or r.get("kind") in KINDS and (r["kind"] != "built" or r.get("_k")))}; box = {}; eyes = bool(C_.get("eyes")) and "he" in T
    done, order = set(), []
    while len(order) < len(T):                                                 # what stands on another thing is drawn after it
        L_ = [n for n in T if n not in done and (T[n].get("on") not in T or T[n]["on"] in done or T[n]["on"] == n)] or [n for n in T if n not in done]; done |= set(L_); order += L_
    T = {n: T[n] for n in order}; add(f's.light("{s.get("light") or "noon"}")')
    acts = lambda n: sorted((r for r in A if r.get("name") == n), key=lambda r: g(r.get("at"), a)); to = lambda r: tuple(g(x) for x in r["to"]) if isinstance(r.get("to"), list) and len(r["to"]) == 3 else None; till = lambda q, more: g(q.get("till"), g(q.get("at"), a) + more)
    def path(r, name):
        """where it is: from its place, one move after the other"""
        first = (g(r.get("x")), g(r.get("y")), g(r.get("z"))); on = "up" if r.get("on") == "hand" and any(x.get("on") == name for x in T.values()) else r.get("on"); on = "lens" if eyes and on in ("hand", "up", "arms", "head") else "hand" if on == "lens" and not eyes else on; held = name != "he" and "he" in T and (on in ("hand", "up", "arms", "head", "lens") or on in T and on not in ("he", name)); p, P = (f"top_{on}" if on in T else f"at_{on}") if held else pt(first), [] if held else [first]
        if held and on == "lens": p = pt(lens(r))
        for q in acts(name):
            if q.get("do") == "go" and to(q): p = f"mix({p}, {pt(to(q))}, ss(f, {n3(g(q.get('at'), a))}, {n3(till(q, 10))}))"; P.append(to(q))
            elif q.get("do") == "take" and "he" in T and name != "he": p = f"mix({p}, at_hand, ss(f, {n3(g(q.get('at'), a))}, {n3(g(q.get('at'), a) + 8)}))"; held = True
        return p, P, held
    if eyes:                                                                   # through his eyes: he is not drawn; what is "on the lens" lies before it: x to the right, y up, z ahead, in metres
        h = T["he"]; e0 = (g(h.get("x")), g(h.get("y")) + 1.6, g(h.get("z"))); w0 = next((n for n in [C_.get("look"), *(C_.get("see") if isinstance(C_.get("see"), list) else [C_.get("see")]), "main"] if isinstance(n, str) and n in T and n != "he" and T[n].get("on") not in ("lens", "hand", "up", "arms", "head")), None); t0 = next((q["to"] for q in reversed(acts(w0)) if q.get("do") == "go" and to(q)), None) if w0 else None
        a0 = math.radians(g(h.get("face"), 180)); goal = tuple(g(x) for x in C_["look"]) if isinstance(C_.get("look"), list) and len(C_["look"]) == 3 else (g(T[w0].get("x")), g(T[w0].get("y")) + dims(T[w0], g(T[w0].get("size"), unit_of(T[w0])) / unit_of(T[w0]))[1] / 2, g(T[w0].get("z"))) if w0 else (e0[0] + 2 * math.sin(a0), .9, e0[2] - 2 * math.cos(a0))
        v0 = [q - p for p, q in zip(e0, goal)]; n0 = math.sqrt(sum(x * x for x in v0)) or 1; v0 = [x / n0 for x in v0]; h0 = math.hypot(v0[0], v0[2]) or 1e-6; r0 = (v0[2] / h0, 0, -v0[0] / h0) if h0 > 1e-3 else (1, 0, 0); u0 = (-v0[1] * v0[0] / h0, h0, -v0[1] * v0[2] / h0)
        def lens(r): x, y, z = (g(r.get("x")), g(r.get("y")), max(.9, g(r.get("z"), 1.2))) if r.get("on") == "lens" else (.12, -.62, 1.3); return tuple(e0[j] + r0[j] * x + u0[j] * y + v0[j] * z for j in range(3))
        add(f"he = {pt((e0[0], e0[1] - 1.6, e0[2]))}")
    elif (h := T.get("he")):
        p, P, _ = path(h, "he"); W = acts("he"); up_ = any(r.get("on") == "up" or r.get("on") in T and T[r["on"]].get("on") in ("hand", "up") for r in T.values()); last = (4, 168, 6, 4, *POSES["stand"][4:]) if up_ else POSES["stand"]; pose, fall, wob = [[(a, v)] for v in last], [(a, 0)], []
        for q in (q for q in W if q.get("do") in POSES):
            t, d = g(q.get("at"), a), q["do"]; now = POSES[d]
            if d in HEAD: now = (*last[:4], *now[4:])                          # who looks up does not let go of what he holds up
            if up_: now = (now[0], 168, now[2], 4, *now[4:])                   # something stands on his raised hand: that arm stays up, whatever else he does
            soon = t <= a + 1; n = 5 if d in QUICK else 8
            for k, v in enumerate(now):
                if d == "chop" and k < 2: pose[k] += [(t - 9, last[k]), (t - 3, 165), (t, v), (t + 8, 40)]
                elif soon: pose[k] = [(a, v)]
                else: pose[k] += [(t, last[k]), (t + n, v)]
            fall = [(a, -85 if d == "fall_back" else 0)] if soon else fall + [(t, fall[-1][1]), (t + 7, -85 if d == "fall_back" else 0)]; last = (40, 40, *now[2:]) if d == "chop" else now
            if d in WOBBLE: e = next((g(x.get("at")) for x in W if x.get("do") in POSES and g(x.get("at")) > t), b + 1); wob.append(f" + {WOBBLE[d]} * math.sin((f - {n3(t)}) * .6) * ({n3(t)} <= f < {n3(e)})")
        k, wob = [keyed(x) for x in pose], "".join(wob); step = "".join(f"28 * math.sin(f * .38) * ({n3(g(q.get('at'), a))} <= f <= {n3(till(q, 10))})" + " + " for q in W if q.get("do") == "go") + "0"
        mood = sorted(((g(q.get("at"), a), q.get("value") if q["do"] == "mood" else q["do"]) for q in W if q.get("do") in ("mood", *MOODS)), reverse=True); m = " else ".join([f'"{v}" if f >= {n3(t)}' for t, v in mood if v in MOODS] + ['"plain"'])
        add(f"he = {p}"); add(f's.man("he", he, face={n3(g(h.get("face")))}, arm_l={k[0]}{wob} + 2 * math.sin(f * .2), arm_r={k[1]}{wob}, out_l={k[2]}, out_r={k[3]}, lean={k[4]}, nod={k[5]}, look={k[6]}, leg_l={step}, leg_r=-({step}), fall={keyed(fall)}, mood={m})')
        add('r_, l_ = s.hand("he", "right"), s.hand("he", "left"); at_hand = (r_[0], r_[1], r_[2] - .1); at_arms = ((r_[0] + l_[0]) / 2, (r_[1] + l_[1]) / 2, (r_[2] + l_[2]) / 2 - .15); at_head = (he[0], he[1] + 1.85, he[2]); u_ = r_ if r_[1] > l_[1] else l_; at_up = (u_[0], u_[1] + .06, u_[2])')
        up = 2.35 if any(q.get("do") in ("hold_up", "overhead", "catch", "arms_up", "wave") for q in W) else 1.9; box["he"] = [(min(x[0] for x in P) - .4, min(x[1] for x in P), min(x[2] for x in P)), (max(x[0] for x in P) + .4, max(x[1] for x in P) + up, max(x[2] for x in P))]
    for name, r in T.items():
        if name == "he": continue
        W = acts(name); p, P, held = path(r, name); kind = r["kind"]; unit = unit_of(r); level, states = [(a, g(r.get("high"), 1))], [(a, str(r.get("state") or ""))]; big = k0 = max(.02, g(r.get("size"), unit) / unit); size = n3(k0); of = plain(r.get("of"), {"item": "egg", "mob": "cow", "tool": "iron_axe"}.get(kind, "oak_planks")); born, gone, drops, bursts, roll, falls = a, None, [], [], "", []
        for n, q in enumerate(W):
            t, d, v = g(q.get("at"), a), q.get("do"), num(q.get("value"))
            if d == "appear": born = max(born, t)
            elif d == "drop":
                drops.append((t, v or 6))
                if n == 0: born = max(born, t - 9)
            elif d == "fall": falls.append(t)
            elif d in ("vanish", "break"): gone = t if gone is None else min(gone, t); d == "break" and bursts.append(t)
            elif d == "level" and v is not None: level += [(t, level[-1][1]), (till(q, 10), max(.02, v))]
            elif d == "state": states.append((t, str(q.get("value") or "")))
            elif d == "grow" and v: v /= unit; size = f"mix({size}, {n3(v)}, pop(f, {n3(t)}, {n3(till(q, 9))}))"; big = max(big, v)
            elif d == "shake": roll += f" + 5 * math.sin((f - {n3(t)}) * .9) * ({n3(t)} <= f <= {n3(till(q, 12))})"
        if falls:                                                              # out of his hands: to the ground before him; from its place: straight down
            z = f"lin(f, {n3(falls[0] - 4)}, {n3(falls[0] + 5)}) ** 2"; p = f"mix({p}, (he[0], 0, he[2] - .75), {z})" if held else f"mix({p}, {pt((P[-1][0], 0, P[-1][2]))}, {z})"
            if held: h0 = T["he"]; P.append((g(h0.get("x")), 0, g(h0.get("z")) - .75))
        nx, ny = max(1, min(12, int(g(r.get("across"), 1)))), max(1, min(20, int(g(r.get("up"), 1)))); w, hh, dd = dims(r, big); w1, h1, _ = dims(r, 1); turn = (f", turn={n3(g(r['turn']))}" if g(r.get("turn")) else "") + (f", roll=0{roll}" if roll else ""); many = nx * ny > 1; ind = "    " if many else ""
        end = next((g(q["till"]) for q in W if q.get("do") in ("appear", "drop") and num(q.get("till")) is not None), None); start = drops[0][0] if drops else born; one = f" + i // {nx} * {n3((end - start) / max(1, ny - 1))}" if many and end else ""      # a group comes row by row, the last one on "till"
        add(f"p = {p}; k = {size}"); add(f"for i in range({nx * ny}):" if many else "q = p"); carries = any(x.get("on") == name for x in T.values()); kind == "item" and held and (r.get("on") == "up" or carries) and not eyes and add(f"p = (p[0], p[1] + {n3(h1 / 2)} * k, p[2]); q = p"); kind == "built" and r.get("on") == "hand" and not carries and not eyes and add(f"p = (p[0], p[1] - {n3(h1 * .82)} * k, p[2]); q = p"); many and add(f"    q = (p[0] + (i % {nx} - {n3((nx - 1) / 2)}) * {n3(w1 * 1.06)} * k, p[1] + i // {nx} * {n3(h1 * 1.03)} * k, p[2])")
        y = f" + fall(f, {n3(drops[0][0])}{one}, {n3(drops[0][1])})" if drops else ""; cond = " and ".join(([f"f >= {n3(born)}{one}"] if born > a or one else []) + ([f"f < {n3(gone)}"] if gone is not None else [])); nm = f'f"{name}/{{i}}"' if many and kind != "built" else f'f"{name}_{{i}}"' if many else f'"{name}"'; at = f"(q[0], q[1]{y}, q[2])"
        lv = keyed(level); st = " else ".join([f'"{v}" if f >= {n3(t)}' for t, v in reversed(states[1:])] + [f'"{states[0][1]}"'])
        parts = [(a, of, nm)] if kind not in ("item", "block") or len(states) < 2 else [(t, plain(v, of) if n else of, f'{nm[:-1]}/{n}"' if "/" not in nm else nm[:-1] + f'_{n}"') for n, (t, v) in enumerate(states)]      # another block or item in its place from that picture on
        for n, (t0, of, nm) in enumerate(parts):
            c1 = " and ".join(x for x in (cond, f"f >= {n3(t0)}" if n else "", f"f < {n3(parts[n + 1][0])}" if n + 1 < len(parts) else "") if x)
            add(ind + (f"if {c1}: " if c1 else "") + {"built": built_call(r, nm, at, st, turn), "button": f's.button({nm}, {at}, k=k, on="{"floor" if r.get("on") in ("ground", "floor", "head") else "wall"}"{turn})', "cake": f"s.cake({nm}, {at}, k=k{turn})", "block": f's.block({nm}, "{of}", {at}, size=(k, k * {lv}, k){turn})' if of != "water" else f's.block({nm[:-1]}{"_" if "/" in nm else "/"}in", "light_blue_concrete", (q[0], q[1]{y} + .05 * k * {lv}, q[2]), size=(.87 * k, .87 * k * {lv}, .87 * k){turn}); s.block({nm[:-1]}{"_" if "/" in nm else "/"}out", "blue_stained_glass", {at}, size=(.99 * k, .99 * k * {lv}, .99 * k){turn})', "item": f's.item({nm}, "{of}", {at}, size=k{turn})',
            "mob": f's.mob({nm}, "{of}", {at}, face={n3(g(r.get("face"), g(r.get("turn"))))})', "tool": f's.tool({nm}, "{of}", {at}, k=k{turn})', "shield": f"s.shield({nm}, {at}, k=k{turn})", "boat": f"s.boat({nm}, {at}, k=k{turn})"}[kind])
        for z, t in enumerate(bursts): add(f's.burst("{name}_bits{z}", f, {n3(t)}, (p[0], p[1] + {n3(hh / 2)}, p[2]), ["{of if kind == "block" else "oak_planks"}"], n=24)')
        add(f"top_{name} = (p[0], p[1]{f" - {n3(h1 / 2)} * k" if kind == "item" else ""}{' + fall(f, ' + n3(drops[0][0]) + ', ' + n3(drops[0][1]) + ')' if drops and not many else ''} + {n3(ny * h1 * 1.03 if many else h1 if kind != 'block' else 1)} * k{' * (' + lv + ')' if kind == 'block' and not many else ''}, p[2])")
        if drops and w > .7: add(f's.ring("{name}_dust", f, {n3(drops[0][0])}, (p[0], max(0, p[1]), p[2]), "coarse_dirt")')
        half, low, tall = nx * w * 1.06 / 2, hh / 2 if kind in ("item", "shield") else 0, hh / 2 if kind in ("item", "shield") else ny * hh * 1.03; deep = 0 if kind == "button" and r.get("on") != "ground" else dd / 2; base = r.get("on") if r.get("on") in box and held else None; P = [((box[base][0][0] + box[base][1][0]) / 2, box[base][1][1], (box[base][0][2] + box[base][1][2]) / 2), *P] if base else [((box["he"][0][0] + box["he"][1][0]) / 2, box["he"][0][1] + 2.2, (box["he"][0][2] + box["he"][1][2]) / 2), *P] if held and (r.get("on") == "up" or carries) and "he" in box else [lens(r), *P] if held and eyes else P
        E = [*(box["he"] if held and "he" in box and not base and r.get("on") != "up" and not carries else ()), *(z for x in P for z in ((x[0] - half, x[1] - low, x[2] - deep), (x[0] + half, x[1] + tall, x[2] + dd / 2)))]
        box[name] = [tuple(f_(z[j] for z in E) for j in range(3)) for f_ in (min, max)]
    W = C_.get("see"); see = [n for n in (W if isinstance(W, list) else [W]) if n in box] or list(box); E = [z for n in see for z in box[n]] or [(-1, 0, 0), (1, 2, 0)]; lo, hi = [tuple(f_(z[j] for z in E) for j in range(3)) for f_ in (min, max)]; stand = {}; top = hi[1]
    for r in sorted(L, key=lambda r: g(r.get("from"), a)):                     # a label stands over its thing; two that stand at the same time, one over the other
        n = r.get("on") if r.get("on") in box else (see[0] if see else None); w = re.sub(r'["\\]', "", str(r.get("words") or ""))[:18]
        if not w or n is None: continue
        tall = max(40, min(int(max(50, min(90, g(r.get("px"), 64)))), int(600 / (.95 * len(w)))))      # a letter with its dark ground is nearly as wide as it is high (seen on stills): the whole label stays inside the picture
        t, e, B = g(r.get("from"), a), num(r.get("till")), box[n]; H_ = max(1.0, hi[1] - lo[1]); y = B[1][1] + .06 * H_ + .1 * H_ * sum(x is None or x > t for x in stand.get(n, [])); stand.setdefault(n, []).append(e); mid = (lo[0] + hi[0]) / 2; room = max(0, max(hi[0] - lo[0], .56 * (hi[1] - lo[1])) / 2 / max(1, g(C_.get("zoom_from"), 1), g(C_.get("zoom_to"), 1)) * (1 - .0017 * tall * len(w))); top = max(top, y + .07 * H_)
        add((f"if f < {n3(e)}: " if e else "") + f's.label("l{len(stand[n])}_{n}", "{w}", {pt((max(mid - room, min(mid + room, (B[0][0] + B[1][0]) / 2)), y, B[0][2] - .05))}, px={tall}, on=pop(f, {n3(t)}, {n3(t + 7)}))')
    two = lambda k, d, u, v: "mix({}, {}, lin(f, {}, {}))".format(*(n3(max(u, min(v, g(C_.get(f"{k}_{e}"), d)))) for e in ("from", "to")), a, b); sh = f", shake=shake(f, {n3(num(C_['shake_at']))}, .18)" if num(C_.get("shake_at")) else ""
    if eyes: add(f"s.cam(mix({pt(e0)}, {pt(tuple(e0[j] + .25 * v0[j] for j in range(3)))}, lin(f, {a}, {b})), {pt(goal)}, fov=66{sh})"); return {"id": i, "code": "\n".join(out)}
    add(f"s.shoot([{pt(lo)}, {pt((hi[0], lo[1], hi[2]))}, {pt((lo[0], top, lo[2]))}, {pt((hi[0], top, hi[2]))}], side={two('side', 0, -60, 60)}, up={two('up', 4, -20, 50)}, zoom={two('zoom', 1, .6, 2)}{sh})"); return {"id": i, "code": "\n".join(out)}
@code("mc_join")
def k_join(ctx):
    X = {}; [X.setdefault(t, L) for v in ctx.values() if isinstance(v, dict) for t, L in v.items() if t in TABLES]; plan = str(ctx.get("plan", "")); light = {m[1].lower(): m[2].lower() for m in re.finditer(r"^- *([a-z]\w*):.*?(noon|afternoon|sunset|night)\.?[ \t]*$", plan, re.M | re.I)}; out = []
    for s in shots(ctx):
        mine = lambda t: [r for r in rows(X, {"table": t}) if shot_id(r) == sid(s["n"])]; s["light"] = light.get(s["place"])
        try: out.append(one_shot(s, dressed(mine("things"), ctx), mine("acts"), mine("labels"), (mine("cameras") or [{}])[0]))
        except Exception as e: print("mc_join:", sid(s["n"]), repr(e), flush=True)      # the shot is missing, and mc_code says so
    return {"code": out}

# ---------- what is where on the picture ----------
def newest(ctx): return next((v["code"] for v in ctx.values() if isinstance(v, dict) and isinstance(v.get("code"), list) and (not v["code"] or any(re.match(r"shot_\d", name_of(r)) for r in v["code"]))), [])      # the shots, not the built things
def together(now):
    """many small things of one name (many0, many1 ...) are one thing on the picture"""
    G = {}
    for x in now: G.setdefault(re.sub(r"\d+$", "", x), []).append(x)
    out = {}
    for n, L in G.items():
        if len(L) < 4: out.update({x: now[x] for x in L}); continue
        B = [now[x] for x in L]; b = [min(b[1] for b in B), min(b[2] for b in B), max(b[3] for b in B), max(b[4] for b in B)]; out[n] = [B[0][0], *b, round((b[2] - b[0]) * (b[3] - b[1]) / 100)]
    return out
def whole(v):
    """how much of a thing is inside the picture, 0 to 1 (v: what the kit's seen() says of it)"""
    return min(1, (v[3] - v[1]) * (v[4] - v[2]) / 100 / v[5]) if len(v) > 5 and v[5] else 1
def places(T, A):
    """the things of one shot as they stand at its end: {name: (x, y, z, w, h, d)}, without what is held, hangs on the wall or is gone; and what hangs in the air"""
    out, air = {}, []
    for r in T:
        n = r.get("name"); W = [q for q in A if q.get("name") == n]; go = next((q["to"] for q in reversed(W) if q.get("do") == "go" and isinstance(q.get("to"), list) and len(q["to"]) == 3), None); p = [g(r.get(k)) for k in ("x", "y", "z")] if go is None else [g(x) for x in go]
        if n == "he": out[n] = (*p, .5, 1.8, .3); continue
        if r.get("kind") not in KINDS or r.get("on") in ("hand", "up", "arms", "head", "wall", "lens", *NAMES[1:]) and go is None or any(q.get("do") in ("vanish", "break", "take") for q in W): continue
        if any(q.get("do") == "fall" for q in W): p[1] = 0
        unit = unit_of(r); k = next((num(q.get("value")) for q in reversed(W) if q.get("do") == "grow" and num(q.get("value"))), None) or g(r.get("size"), unit); w, h, d = dims(r, k / unit); out[n] = (*p, w * max(1, g(r.get("across"), 1)), h * max(1, g(r.get("up"), 1)), d)
    for n, (x, y, z, w, h, d) in out.items():
        solid = next((r.get("kind") for r in T if r.get("name") == n), "") in ("block", "cake", "boat")
        if solid and y > .1 and not any(m != n and abs(b[1] + b[4] - y) < .25 and abs(b[0] - x) < (b[3] + w) / 2 and abs(b[2] - z) < (b[5] + d) / 2 for m, b in out.items()): air.append(n)
    return out, air
def log_of(F):
    out = []
    for i, r in F.items():
        open_ = {}; seen = {int(k): v for k, v in (r.get("seen") or {}).items()}; K = sorted(seen)
        for n, k in enumerate(K):
            now = together({x: v for x, v in seen[k].items() if v[0] != "dust"}); end = K[n + 1] - 1 if n + 1 < len(K) else k
            for x in list(open_):
                if x not in now or max(abs(p - q) for p, q in zip(open_[x][1], now[x][1:5])) > 14: open_.pop(x)      # gone, or somewhere else: a new line
            for x, v in now.items():
                if x in open_: open_[x][0]["to"] = end; continue
                q = {"id": f"{i}.{x}.{k}", "shot": i, "what": x, "kind": v[0], "from": k, "to": end, **dict(zip(("left", "top", "right", "bottom"), v[1:5]))}; out.append(q); open_[x] = (q, v[1:5])
    return out
@code("mc_log")
def k_log(ctx): return {"log": log_of(films(newest(ctx), *of_plan(ctx), ctx))}
@code("mc_seen")
def k_seen(ctx): return "WHAT IS WHERE ON THE PICTURE (worked out from the film itself; % of the picture from the left and from the top; the numbers in the middle are pictures)\n" + "\n".join(f"{r['shot']} | {r['what']} ({r['kind']}) | {r['from']}-{r['to']} | left {r['left']} right {r['right']} top {r['top']} bottom {r['bottom']}" for r in log_of(films(newest(ctx), *of_plan(ctx), ctx)))
@check("mc_join_code")
def c_join(v, ctx, c):
    """the joined film, run without the game: what only the join shows goes to who can change it"""
    S, P = of_plan(ctx, c); out = []; say = lambda t, i, x: out.append({"text": f"{i}: {x}", "table": t, "row": next((name_of(r) for r in rows(v, {"table": t}) if shot_id(r) == i), "")})
    for i, f in films(newest({"v": v}), S, P, ctx).items():
        if "error" in f: say("things", i, f"it does not run: {f['error']}"); continue
        for n in f.get("notes") or []: say("cameras", i, n + (" (see less, or a zoom of 1)" if "label" in n else ""))
        last = together((f.get("seen") or {}).get(str(max(map(int, f["seen"])))) or {}) if f.get("seen") else {}; T = {r.get("name") for r in rows(v, {"table": "things"}) if shot_id(r) == i}; gone = {r.get("name") for r in rows(v, {"table": "acts"}) if shot_id(r) == i and r.get("do") in ("vanish", "break")}
        mine_cam = next((r for r in rows(v, {"table": "cameras"}) if shot_id(r) == i), {}); end = lambda n: last.get(n) or next((v for x, v in last.items() if x.rstrip("0123456789") == n), None)
        for n in ("main", "he's face"):
            if n.split("'")[0] not in T or n in gone or n == "he's face" and (mine_cam or {}).get("eyes"): continue
            if not end(n): say("cameras", i, f"{n} is not in the picture at the end of the shot")
            elif whole(end(n)) < .6: q = end(n); say("cameras", i, f"{n} is cut by the edge: only {100 * whole(q):.0f}% of it is in the picture (left {q[1]} right {q[3]} top {q[2]} bottom {q[4]}); name it in see, or zoom less")
        mine = lambda t: (dressed([r for r in rows(v, {"table": t}) if shot_id(r) == i], ctx) if t == "things" else [r for r in rows(v, {"table": t}) if shot_id(r) == i]); B, air = places(mine("things"), mine("acts")); h = B.get("he"); fell = any(q.get("name") == "he" and q.get("do") == "fall_back" for q in mine("acts")); row = lambda n: next((name_of(r) for r in mine("things") if r.get("name") == n), "")
        for n, b in B.items():
            if n != "he" and h and not fell and abs(b[0] - h[0]) < (b[3] + h[3]) / 2 - .1 and abs(b[2] - h[2]) < (b[5] + h[5]) / 2 - .1 and b[1] < h[1] + 1.6 and b[1] + b[4] > h[1] + .1: out.append({"text": f"{i}: he stands inside {n} (he x {h[0]:g} z {h[2]:g}; at the end {n} is {b[3]:.2f} wide and {b[5]:.2f} deep around x {b[0]:g} z {b[2]:g})", "table": "things", "row": row("he")})
        for n in ("main", "many"):                                             # he is nearer to the camera and before it: what the words speak of is hidden. A thing three times as wide as he is still seen
            b = B.get(n)
            if b and h and not fell and h[2] < b[2] - .05 and b[1] < 1.2 and b[4] > .6 and b[3] < 1.5 and abs(b[0] - h[0]) < (b[3] + h[3]) / 2 - .15: out.append({"text": f"{i}: he stands before {n} and hides it (he x {h[0]:g} z {h[2]:g}, {n} x {b[0]:g} z {b[2]:g}): put him beside it, his x at least {(b[3] + h[3]) / 2 + .1:.1f} away from its x", "table": "things", "row": row("he")})
        W_ = [r for r in mine("things") if r.get("on") == "hand" and dims(r, g(r.get("size"), unit_of(r)) / unit_of(r))[0] > 1.6]
        out += [{"text": f"{i}: {r['name']} is {dims(r, g(r.get('size'), unit_of(r)) / unit_of(r))[0]:.1f} m wide and hangs from his hand, so it hides him: what is that large stands on his raised hand (on: up)", "table": "things", "row": name_of(r)} for r in W_]
        for q in mine("acts"):
            r = next((r for r in mine("things") if r.get("name") == q.get("name")), None)
            if q.get("do") == "fall" and r and r.get("on") not in ("hand", "arms", "head") and g(r.get("y")) < .3 and not any(x.get("do") in ("take", "go") and x.get("name") == r["name"] for x in mine("acts")): out.append({"text": f"{i}: {r['name']} falls at picture {q.get('at')}, but it lies on the ground from the start: it begins in his hands (on: arms or hand)", "table": "things", "row": name_of(r)})
        out += [{"text": f"{i}: {n} hangs in the air at the end: its underside is at y {B[n][1]:g} and nothing is under it", "table": "things", "row": row(n)} for n in air]
    return out
@code("mc_short_log")
def k_short(ctx):
    """the Animator's own part of the change log of a short (engine/flow_tools_short.py puts the numbers in): the contract knows by itself what the main thing is"""
    X = {}; [X.setdefault(t, L) for v in ctx.values() if isinstance(v, dict) for t, L in v.items() if t in TABLES]; out = ["Received: plan ok, places ok"]; F = films(newest(ctx), *of_plan(ctx), ctx)
    for s in shots(ctx):
        i = sid(s["n"]); T = [r.get("name") for r in rows(X, {"table": "things"}) if shot_id(r) == i]; Z = list((F.get(i, {}).get("seen") or {}).values()); there = lambda n: sum(n in z for z in Z) >= .4 * max(1, len(Z)); main = next((n for n in ("main", "many", *NAMES[2:-1], "he") if n in T and there(n)), "he"); what = (re.search(r"^Happens: *(?:at picture \d+,? *)?(.*)$", s["text"], re.M) or [0, ""])[1]
        out.append(f"Shot {s['n']} | main: {main} | look: {' '.join(what.replace('|', ',').split()[:14])}")
    return "\n".join(out)
@code("mc_text")
def k_text(ctx): return "\n\n".join(f"## part {k}\n{r['code']}" for k, r in enumerate(sorted(newest(ctx), key=name_of), 1)) or "(no shot was written)"


# ---------- things of many pieces: from the shelf, or built once ----------
#   mc_new    what the plan needs and the shelf has not -> {"new": [...]}: only these are built, each by one strong worker
#   mc_kinds  what was built goes onto the project's shelf, measured -> {"kinds": [{id, wide, high, deep, states, call}]}: all the cheap workers see of it
#   mc_prop   (check) a built thing runs in each of its states, has the size it was asked for and is more than one box
SHELVING = threading.RLock()
def usable(x): return {q.split("=")[0].strip() for q in x["sig"].split("(", 1)[1].rstrip(")").split(",") if "=" not in q} <= {"s", "name", "t", "at", "base", "mid", "f", "k", "turn"}
@code("mc_new")
def k_new(ctx):
    S = shelf_of(ctx); return {"new": [r for r in first_table(ctx, "built") if name_of(r) and not (name_of(r) in S and usable(S[name_of(r)]) and set(map(str, r.get("states") or [])) <= {"", *map(str, S[name_of(r)].get("states") or [])})]}
def sized(name, code_, states):
    """-> [(state, {"size", "blocks"} or {"error"})]"""
    test = lambda st: f"{code_}\ndef shot_01(f, s):\n    {name}(s, 'x', (0, 0, 0), k=1, turn=0, f=f, state={st!r})\n    s.cam((0, 3, -30), (0, 2, 0))"; L = [str(x) for x in states] or [""]; return list(zip(L, M.compiled([{"do": "size", "code": test(st), "n": 1, "i": 0, "first": 9000, "last": 9000} for st in L])))
@check("mc_prop")
def c_prop(v, ctx, c):
    w = read(ctx["piece"]["text"])[0].get("new", [{}])[0] if ctx.get("piece", {}).get("text") else {}; n = name_of(w); r = next((r for r in rows(v, {"table": "code"}) if name_of(r) == n), None)
    if r is None: return [f"there is no function {n}(s, name, at, k=1, turn=0, f=0, state=...)"]
    out = []
    for st, q in sized(n, r["code"], w.get("states") or []):
        if q.get("error"): out.append(f"in the state \"{st}\" it does not run: {q['error']}"); continue
        for k, x in enumerate(("wide", "high", "deep")):
            ask = num(w.get(x))
            if ask and not .6 * ask <= q["size"][k] <= 1.5 * ask + .15: out.append(f"in the state \"{st}\" it is {q['size'][k]} {x}; it has to be about {ask:g}")
    return out + ([] if r["code"].count("part(") + r["code"].count("s.block(") >= 4 else ["it is made of too few pieces to be recognised"])
@code("mc_kinds")
def k_kinds(ctx):
    import shot_shelf, safe
    mine = {}; j, S, want = ctx.get("_job"), dict(shelf_of(ctx)), {name_of(r): r for r in first_table(ctx, "built")}; new = {name_of(r): r["code"] for r in first_table({"b": ctx.get("build")}, "code")}
    for n, c in new.items():
        Q = [(st, q) for st, q in sized(n, c, (want.get(n) or {}).get("states") or []) if not q.get("error")]
        if n in want and Q: mine[n] = S[n] = {"code": c, "sig": c.split("\n", 1)[0].strip()[4:].rstrip(":"), "size": [max(q["size"][k] for _, q in Q) for k in range(3)], "blocks": Q[0][1]["blocks"], "states": [st for st, _ in Q], "from": j.run.title() if j is not None else ""}
    if mine and j is not None:
        with SHELVING: safe.write_json(shot_shelf.file(j.run.d.get("skill") or ""), {**shelf_of(ctx), **mine})      # read again under the lock: two videos of one project that worked at once lost each other's things
    return {"kinds": [{"id": n, "wide": S[n]["size"][0], "high": S[n]["size"][1], "deep": S[n]["size"][2], "states": S[n].get("states") or [], "look": str(want[n].get("look") or "")[:90], "call": S[n]["sig"]} for n in want if n in S and usable(S[n])]}
@code("mc_shelf")
def k_shelf(ctx): return {"shelf": [{"id": n, "wide": x["size"][0], "high": x["size"][1], "deep": x["size"][2], "states": x.get("states") or [], "of": ", ".join(x["blocks"][:3])} for n, x in shelf_of(ctx).items() if usable(x)]}
