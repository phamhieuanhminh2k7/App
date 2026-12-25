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
import math, re
import flow_tools                                                              # first: it loads the film tools itself, at its end
import flow_tools_mc as M
from flow_block import check, code, name_of, num, rows
NAMES = ("he", "main", "second", "third", "many"); KINDS = ("button", "cake", "block", "item", "mob", "tool", "shield", "boat"); TABLES = ("things", "acts", "labels", "cameras")
POSES = {                                                                      # arm_l, arm_r, out_l, out_r, lean, nod, look, both legs forward
    "stand": (4, 4, 6, 6, 0, 0, 0, 0), "tap": (58, 58, 3, 3, 10, 14, 0, 0), "hold_out": (10, 80, 6, -8, 3, 2, 0, 0), "hold_up": (8, 168, 6, 4, -4, -14, 0, 0), "present": (62, 62, -2, -2, 6, 0, 0, 0), "carry": (72, 72, -4, -4, 4, 4, 0, 0),
    "overhead": (172, 172, 8, 8, 0, -8, 0, 0), "catch": (30, 172, 20, 4, 14, -10, 0, 0), "arms_up": (165, 165, 32, 32, -8, -14, 0, 0), "slump": (22, 22, 4, 4, 44, 30, 0, 0), "chop": (60, 60, -4, -4, 24, 16, 0, 0), "point": (6, 86, 6, 6, 0, 0, 20, 0),
    "hug": (82, 82, 26, 26, 8, -10, 0, 0), "jump_back": (70, 70, 34, 34, -18, -6, 0, 0), "fall_back": (110, 110, 34, 34, 0, 0, 0, 0), "look_up": (4, 4, 10, 10, -10, -34, 0, 0), "look_side": (4, 4, 6, 6, 0, -8, -45, 0), "look_down": (10, 10, 6, 6, 8, 32, 0, 0),
    "clap": (84, 84, -20, -20, 8, 8, 0, 0), "lick": (20, 20, 8, 8, 4, 10, 8, 0), "kneel": (60, 60, 8, 8, 22, 12, 0, 0), "push": (86, 86, -2, -2, 26, 4, 0, 0)}
QUICK, WOBBLE = ("jump_back", "catch", "fall_back", "arms_up"), {"tap": 16, "clap": 16, "catch": 3, "kneel": 3, "hug": 3, "lick": 3}
MOODS = ("plain", "happy", "shock", "sad", "angry"); DOES = ("appear", "vanish", "drop", "fall", "grow", "go", "break", "shake", "take")
def sid(n): return f"shot_{int(n):02d}"
def shots(ctx, c=None): return M.shots_of(str(ctx.get((c or {}).get("plan", "plan"), "")))
def shot_id(r): m = re.search(r"(\d+)", str(r.get("shot") or name_of(r))); return sid(m[1]) if m else ""

# ---------- checks ----------
def films(R, S, P):
    """the functions, run without the game -> {shot id: what run_shot gives}"""
    J = [(s, next((r["code"] for r in R if name_of(r) == sid(s["n"])), None)) for s in S]; J = [(s, c) for s, c in J if c]
    out = M.compiled([{"do": "shot", "code": c, "n": s["n"], "i": P.index(s["place"]) if s["place"] in P else 0, "first": s["first"], "last": s["last"]} for s, c in J]) if J else []
    return {sid(s["n"]): r for (s, _), r in zip(J, out)}
def of_plan(ctx, c=None): return shots(ctx, c), M.places_of(str(ctx.get((c or {}).get("plan", "plan"), "")))
@check("mc_code")
def c_code(v, ctx, c):
    S, P = of_plan(ctx, c); F = films(rows(v, {"table": "code"}), S, P); out = []; say = lambda i, t: out.append({"text": f"{i}: {t}", "table": "code", "row": i})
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
@check("mc_names")
def c_names(v, ctx, c):
    S = {sid(s["n"]): s for s in shots(ctx, c)}; T = {}; out = []; say = lambda t, r, text: out.append({"text": f"{t}, row {name_of(r)}: {text}", "table": t, "row": name_of(r)})
    for r in rows(v, {"table": "things"}):
        T.setdefault(shot_id(r), {})[r.get("name")] = r
        if r.get("name") not in NAMES: say("things", r, f"the name is \"{r.get('name')}\"; allowed: {', '.join(NAMES)}")
        elif r["name"] != "he" and r.get("kind") not in KINDS: say("things", r, f"the kind is \"{r.get('kind')}\"; allowed: {', '.join(KINDS)}")
        if r.get("on") in ("hand", "arms", "head"): continue
        if any(num(r.get(x)) is None for x in ("x", "y", "z")): say("things", r, "x, y and z are numbers")
        elif abs(num(r["x"])) > 6 or not -4 <= num(r["z"]) <= 6 or not -1 <= num(r["y"]) <= 12: say("things", r, "it stands outside the stage (x -6 to 6, y 0 to 12, z -4 to 6)")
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
    w, h, d = getattr(M, "MOBS", {}).get(plain(r.get("of"), "cow"), (.9, 1.4, 1.5)) if r["kind"] == "mob" else SIZE.get(r["kind"], (1, 1, 1)); return w * k, h * k * (g(r.get("high"), 1) if r["kind"] == "block" else 1), d * k
def plain(b, other):
    b = str(b or ""); return M.plain_id(b)[0] if re.fullmatch(r"[a-z0-9_:]+(\[[a-z0-9_=,]*\])?", b) else other
def one_shot(s, T, A, L, C_):
    """one shot of the contract -> its function in the words of the kit"""
    i, a, b = sid(s["n"]), s["first"], s["last"]; out = [f"def {i}(f, s):"]; add = lambda t: out.append("    " + t); T = {r["name"]: r for r in T if r.get("name") in NAMES and (r["name"] == "he" or r.get("kind") in KINDS)}; box = {}; add(f's.light("{s.get("light") or "noon"}")')
    acts = lambda n: sorted((r for r in A if r.get("name") == n), key=lambda r: g(r.get("at"), a)); to = lambda r: tuple(g(x) for x in r["to"]) if isinstance(r.get("to"), list) and len(r["to"]) == 3 else None; till = lambda q, more: g(q.get("till"), g(q.get("at"), a) + more)
    def path(r, name):
        """where it is: from its place, one move after the other"""
        first = (g(r.get("x")), g(r.get("y")), g(r.get("z"))); held = name != "he" and "he" in T and r.get("on") in ("hand", "arms", "head"); p, P = f"at_{r['on']}" if held else pt(first), [] if held else [first]
        for q in acts(name):
            if q.get("do") == "go" and to(q): p = f"mix({p}, {pt(to(q))}, ss(f, {n3(g(q.get('at'), a))}, {n3(till(q, 10))}))"; P.append(to(q))
            elif q.get("do") == "take" and "he" in T and name != "he": p = f"mix({p}, at_hand, ss(f, {n3(g(q.get('at'), a))}, {n3(g(q.get('at'), a) + 8)}))"; held = True
        return p, P, held
    if (h := T.get("he")):
        p, P, _ = path(h, "he"); W = acts("he"); last = POSES["stand"]; pose, fall, wob = [[(a, v)] for v in last], [(a, 0)], []
        for q in (q for q in W if q.get("do") in POSES):
            t, d = g(q.get("at"), a), q["do"]; now = POSES[d]; soon = t <= a + 1; n = 5 if d in QUICK else 8
            for k, v in enumerate(now):
                if d == "chop" and k < 2: pose[k] += [(t - 9, last[k]), (t - 3, 165), (t, v), (t + 8, 40)]
                elif soon: pose[k] = [(a, v)]
                else: pose[k] += [(t, last[k]), (t + n, v)]
            fall = [(a, -85 if d == "fall_back" else 0)] if soon else fall + [(t, fall[-1][1]), (t + 7, -85 if d == "fall_back" else 0)]; last = (40, 40, *now[2:]) if d == "chop" else now
            if d in WOBBLE: e = next((g(x.get("at")) for x in W if x.get("do") in POSES and g(x.get("at")) > t), b + 1); wob.append(f" + {WOBBLE[d]} * math.sin((f - {n3(t)}) * .6) * ({n3(t)} <= f < {n3(e)})")
        k, wob = [keyed(x) for x in pose], "".join(wob); step = "".join(f"28 * math.sin(f * .38) * ({n3(g(q.get('at'), a))} <= f <= {n3(till(q, 10))})" + " + " for q in W if q.get("do") == "go") + "0"
        mood = sorted(((g(q.get("at"), a), q.get("value") if q["do"] == "mood" else q["do"]) for q in W if q.get("do") in ("mood", *MOODS)), reverse=True); m = " else ".join([f'"{v}" if f >= {n3(t)}' for t, v in mood if v in MOODS] + ['"plain"'])
        add(f"he = {p}"); add(f's.man("he", he, face={n3(g(h.get("face")))}, arm_l={k[0]}{wob} + 2 * math.sin(f * .2), arm_r={k[1]}{wob}, out_l={k[2]}, out_r={k[3]}, lean={k[4]}, nod={k[5]}, look={k[6]}, leg_l={step}, leg_r=-({step}), fall={keyed(fall)}, mood={m})')
        add('r_, l_ = s.hand("he", "right"), s.hand("he", "left"); at_hand = (r_[0], r_[1], r_[2] - .1); at_arms = ((r_[0] + l_[0]) / 2, (r_[1] + l_[1]) / 2, (r_[2] + l_[2]) / 2 - .15); at_head = (he[0], he[1] + 1.85, he[2])')
        up = 2.35 if any(q.get("do") in ("hold_up", "overhead", "catch", "arms_up") for q in W) else 1.9; box["he"] = [(min(x[0] for x in P) - .4, min(x[1] for x in P), min(x[2] for x in P)), (max(x[0] for x in P) + .4, max(x[1] for x in P) + up, max(x[2] for x in P))]
    for name, r in T.items():
        if name == "he": continue
        W = acts(name); p, P, held = path(r, name); kind = r["kind"]; unit = UNIT.get(kind, 1); big = k0 = max(.02, g(r.get("size"), unit) / unit); size = n3(k0); of = plain(r.get("of"), {"item": "egg", "mob": "cow", "tool": "iron_axe"}.get(kind, "oak_planks")); born, gone, drops, bursts, roll, falls = a, None, [], [], "", []
        for n, q in enumerate(W):
            t, d, v = g(q.get("at"), a), q.get("do"), num(q.get("value"))
            if d == "appear": born = max(born, t)
            elif d == "drop":
                drops.append((t, v or 6))
                if n == 0: born = max(born, t - 9)
            elif d == "fall": falls.append(t)
            elif d in ("vanish", "break"): gone = t if gone is None else min(gone, t); d == "break" and bursts.append(t)
            elif d == "grow" and v: v /= unit; size = f"mix({size}, {n3(v)}, pop(f, {n3(t)}, {n3(till(q, 9))}))"; big = max(big, v)
            elif d == "shake": roll += f" + 5 * math.sin((f - {n3(t)}) * .9) * ({n3(t)} <= f <= {n3(till(q, 12))})"
        if falls:                                                              # out of his hands: to the ground before him; from its place: straight down
            z = f"lin(f, {n3(falls[0] - 4)}, {n3(falls[0] + 5)}) ** 2"; p = f"mix({p}, (he[0], 0, he[2] - .75), {z})" if held else f"mix({p}, {pt((P[-1][0], 0, P[-1][2]))}, {z})"
            if held: h0 = T["he"]; P.append((g(h0.get("x")), 0, g(h0.get("z")) - .75))
        nx, ny = max(1, min(12, int(g(r.get("across"), 1)))), max(1, min(20, int(g(r.get("up"), 1)))); w, hh, dd = dims(r, big); w1, h1, _ = dims(r, 1); turn = (f", turn={n3(g(r['turn']))}" if g(r.get("turn")) else "") + (f", roll=0{roll}" if roll else ""); many = nx * ny > 1; ind = "    " if many else ""
        end = next((g(q["till"]) for q in W if q.get("do") in ("appear", "drop") and num(q.get("till")) is not None), None); start = drops[0][0] if drops else born; one = f" + i // {nx} * {n3((end - start) / max(1, ny - 1))}" if many and end else ""      # a group comes row by row, the last one on "till"
        add(f"p = {p}; k = {size}"); add(f"for i in range({nx * ny}):" if many else "q = p"); many and add(f"    q = (p[0] + (i % {nx} - {n3((nx - 1) / 2)}) * {n3(w1 * 1.06)} * k, p[1] + i // {nx} * {n3(h1 * 1.03)} * k, p[2])")
        y = f" + fall(f, {n3(drops[0][0])}{one}, {n3(drops[0][1])})" if drops else ""; cond = " and ".join(([f"f >= {n3(born)}{one}"] if born > a or one else []) + ([f"f < {n3(gone)}"] if gone is not None else [])); nm = f'f"{name}{{i}}"' if many else f'"{name}"'; at = f"(q[0], q[1]{y}, q[2])"
        add(ind + (f"if {cond}: " if cond else "") + {"button": f's.button({nm}, {at}, k=k, on="{"floor" if r.get("on") in ("ground", "floor", "head") else "wall"}"{turn})', "cake": f"s.cake({nm}, {at}, k=k{turn})", "block": f's.block({nm}, "{of}", {at}, size=(k, k * {n3(g(r.get("high"), 1))}, k){turn})', "item": f's.item({nm}, "{of}", {at}, size=k{turn})',
            "mob": f's.mob({nm}, "{of}", {at}, face={n3(g(r.get("face"), g(r.get("turn"))))})', "tool": f's.tool({nm}, "{of}", {at}, k=k{turn})', "shield": f"s.shield({nm}, {at}, k=k{turn})", "boat": f"s.boat({nm}, {at}, k=k{turn})"}[kind])
        for z, t in enumerate(bursts): add(f's.burst("{name}_bits{z}", f, {n3(t)}, (p[0], p[1] + {n3(hh / 2)}, p[2]), ["{of if kind == "block" else "oak_planks"}"], n=24)')
        if drops and w > .7: add(f's.ring("{name}_dust", f, {n3(drops[0][0])}, (p[0], max(0, p[1]), p[2]), "coarse_dirt")')
        half, low, tall = nx * w * 1.06 / 2, hh / 2 if kind in ("item", "shield") else 0, hh / 2 if kind in ("item", "shield") else ny * hh * 1.03; deep = 0 if kind == "button" and r.get("on") != "ground" else dd / 2; E = [*(box["he"] if held and "he" in box else ()), *(z for x in P for z in ((x[0] - half, x[1] - low, x[2] - deep), (x[0] + half, x[1] + tall, x[2] + dd / 2)))]
        box[name] = [tuple(f_(z[j] for z in E) for j in range(3)) for f_ in (min, max)]
    W = C_.get("see"); see = [n for n in (W if isinstance(W, list) else [W]) if n in box] or list(box); E = [z for n in see for z in box[n]] or [(-1, 0, 0), (1, 2, 0)]; lo, hi = [tuple(f_(z[j] for z in E) for j in range(3)) for f_ in (min, max)]; stand = {}; top = hi[1]
    for r in sorted(L, key=lambda r: g(r.get("from"), a)):                     # a label stands over its thing; two that stand at the same time, one over the other
        n = r.get("on") if r.get("on") in box else (see[0] if see else None); w = re.sub(r'["\\]', "", str(r.get("words") or ""))[:18]
        if not w or n is None: continue
        tall = max(40, min(int(max(50, min(90, g(r.get("px"), 64)))), int(600 / (.95 * len(w)))))      # a letter with its dark ground is nearly as wide as it is high (seen on stills): the whole label stays inside the picture
        t, e, B = g(r.get("from"), a), num(r.get("till")), box[n]; H_ = max(1.0, hi[1] - lo[1]); y = B[1][1] + .06 * H_ + .1 * H_ * sum(x is None or x > t for x in stand.get(n, [])); stand.setdefault(n, []).append(e); mid = (lo[0] + hi[0]) / 2; room = max(0, max(hi[0] - lo[0], .56 * (hi[1] - lo[1])) / 2 / max(1, g(C_.get("zoom_from"), 1), g(C_.get("zoom_to"), 1)) * (1 - .0017 * tall * len(w))); top = max(top, y + .07 * H_)
        add((f"if f < {n3(e)}: " if e else "") + f's.label("l{len(stand[n])}_{n}", "{w}", {pt((max(mid - room, min(mid + room, (B[0][0] + B[1][0]) / 2)), y, B[0][2] - .05))}, px={tall}, on=pop(f, {n3(t)}, {n3(t + 7)}))')
    two = lambda k, d, u, v: "mix({}, {}, lin(f, {}, {}))".format(*(n3(max(u, min(v, g(C_.get(f"{k}_{e}"), d)))) for e in ("from", "to")), a, b); sh = f", shake=shake(f, {n3(num(C_['shake_at']))}, .18)" if num(C_.get("shake_at")) else ""
    add(f"s.shoot([{pt(lo)}, {pt((hi[0], lo[1], hi[2]))}, {pt((lo[0], top, lo[2]))}, {pt((hi[0], top, hi[2]))}], side={two('side', 0, -60, 60)}, up={two('up', 4, -20, 50)}, zoom={two('zoom', 1, .6, 2)}{sh})"); return {"id": i, "code": "\n".join(out)}
@code("mc_join")
def k_join(ctx):
    X = {}; [X.setdefault(t, L) for v in ctx.values() if isinstance(v, dict) for t, L in v.items() if t in TABLES]; plan = str(ctx.get("plan", "")); light = {m[1].lower(): m[2].lower() for m in re.finditer(r"^- *([a-z]\w*):.*?(noon|afternoon|sunset|night)\.?[ \t]*$", plan, re.M | re.I)}; out = []
    for s in shots(ctx):
        mine = lambda t: [r for r in rows(X, {"table": t}) if shot_id(r) == sid(s["n"])]; s["light"] = light.get(s["place"])
        try: out.append(one_shot(s, mine("things"), mine("acts"), mine("labels"), (mine("cameras") or [{}])[0]))
        except (ValueError, TypeError, KeyError, IndexError) as e: print("mc_join:", sid(s["n"]), repr(e), flush=True)      # the shot is missing, and mc_code says so
    return {"code": out}

# ---------- what is where on the picture ----------
def newest(ctx): return next((v["code"] for v in ctx.values() if isinstance(v, dict) and isinstance(v.get("code"), list)), [])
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
        if r.get("kind") not in KINDS or r.get("on") in ("hand", "arms", "head", "wall") and go is None or any(q.get("do") in ("vanish", "break", "take") for q in W): continue
        if any(q.get("do") == "fall" for q in W): p[1] = 0
        unit = UNIT.get(r["kind"], 1); k = next((num(q.get("value")) for q in reversed(W) if q.get("do") == "grow" and num(q.get("value"))), None) or g(r.get("size"), unit); w, h, d = dims(r, k / unit); out[n] = (*p, w * max(1, g(r.get("across"), 1)), h * max(1, g(r.get("up"), 1)), d)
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
def k_log(ctx): return {"log": log_of(films(newest(ctx), *of_plan(ctx)))}
@code("mc_seen")
def k_seen(ctx): return "WHAT IS WHERE ON THE PICTURE (worked out from the film itself; % of the picture from the left and from the top; the numbers in the middle are pictures)\n" + "\n".join(f"{r['shot']} | {r['what']} ({r['kind']}) | {r['from']}-{r['to']} | left {r['left']} right {r['right']} top {r['top']} bottom {r['bottom']}" for r in log_of(films(newest(ctx), *of_plan(ctx))))
@check("mc_join_code")
def c_join(v, ctx, c):
    """the joined film, run without the game: what only the join shows goes to who can change it"""
    S, P = of_plan(ctx, c); out = []; say = lambda t, i, x: out.append({"text": f"{i}: {x}", "table": t, "row": next((name_of(r) for r in rows(v, {"table": t}) if shot_id(r) == i), "")})
    for i, f in films(newest({"v": v}), S, P).items():
        if "error" in f: say("things", i, f"it does not run: {f['error']}"); continue
        for n in f.get("notes") or []: say("cameras", i, n + (" (see less, or a zoom of 1)" if "label" in n else ""))
        last = together((f.get("seen") or {}).get(str(max(map(int, f["seen"])))) or {}) if f.get("seen") else {}; T = {r.get("name") for r in rows(v, {"table": "things"}) if shot_id(r) == i}; gone = {r.get("name") for r in rows(v, {"table": "acts"}) if shot_id(r) == i and r.get("do") in ("vanish", "break")}
        end = lambda n: last.get(n) or next((v for x, v in last.items() if x.rstrip("0123456789") == n), None)
        for n in ("main", "he's face"):
            if n.split("'")[0] not in T or n in gone: continue
            if not end(n): say("cameras", i, f"{n} is not in the picture at the end of the shot")
            elif whole(end(n)) < .6: q = end(n); say("cameras", i, f"{n} is cut by the edge: only {100 * whole(q):.0f}% of it is in the picture (left {q[1]} right {q[3]} top {q[2]} bottom {q[4]}); name it in see, or zoom less")
        mine = lambda t: [r for r in rows(v, {"table": t}) if shot_id(r) == i]; B, air = places(mine("things"), mine("acts")); h = B.get("he"); fell = any(q.get("name") == "he" and q.get("do") == "fall_back" for q in mine("acts")); row = lambda n: next((name_of(r) for r in mine("things") if r.get("name") == n), "")
        for n, b in B.items():
            if n != "he" and h and not fell and abs(b[0] - h[0]) < (b[3] + h[3]) / 2 - .1 and abs(b[2] - h[2]) < (b[5] + h[5]) / 2 - .1 and b[1] < h[1] + 1.6 and b[1] + b[4] > h[1] + .1: out.append({"text": f"{i}: he stands inside {n} (he x {h[0]:g} z {h[2]:g}; at the end {n} is {b[3]:.2f} wide and {b[5]:.2f} deep around x {b[0]:g} z {b[2]:g})", "table": "things", "row": row("he")})
        for n in ("main", "many"):                                             # he is nearer to the camera and before it: what the words speak of is hidden. A thing three times as wide as he is still seen
            b = B.get(n)
            if b and h and not fell and h[2] < b[2] - .05 and b[1] < 1.2 and b[4] > .6 and b[3] < 1.5 and abs(b[0] - h[0]) < (b[3] + h[3]) / 2 - .15: out.append({"text": f"{i}: he stands before {n} and hides it (he x {h[0]:g} z {h[2]:g}, {n} x {b[0]:g} z {b[2]:g}): put him beside it, his x at least {(b[3] + h[3]) / 2 + .1:.1f} away from its x", "table": "things", "row": row("he")})
        for q in mine("acts"):
            r = next((r for r in mine("things") if r.get("name") == q.get("name")), None)
            if q.get("do") == "fall" and r and r.get("on") not in ("hand", "arms", "head") and g(r.get("y")) < .3 and not any(x.get("do") in ("take", "go") and x.get("name") == r["name"] for x in mine("acts")): out.append({"text": f"{i}: {r['name']} falls at picture {q.get('at')}, but it lies on the ground from the start: it begins in his hands (on: arms or hand)", "table": "things", "row": name_of(r)})
        out += [{"text": f"{i}: {n} hangs in the air at the end: its underside is at y {B[n][1]:g} and nothing is under it", "table": "things", "row": row(n)} for n in air]
    return out
@code("mc_short_log")
def k_short(ctx):
    """the Animator's own part of the change log of a short (engine/flow_tools_short.py puts the numbers in): the contract knows by itself what the main thing is"""
    X = {}; [X.setdefault(t, L) for v in ctx.values() if isinstance(v, dict) for t, L in v.items() if t in TABLES]; out = ["Received: plan ok, places ok"]
    for s in shots(ctx):
        i = sid(s["n"]); T = [r.get("name") for r in rows(X, {"table": "things"}) if shot_id(r) == i]; main = next((n for n in ("main", "many", "he") if n in T), "he"); what = (re.search(r"^Happens: *(?:at picture \d+,? *)?(.*)$", s["text"], re.M) or [0, ""])[1]
        out.append(f"Shot {s['n']} | main: {main} | look: {' '.join(what.replace('|', ',').split()[:14])}")
    return "\n".join(out)
@code("mc_text")
def k_text(ctx): return "\n\n".join(f"## part {k}\n{r['code']}" for k, r in enumerate(sorted(newest(ctx), key=name_of), 1)) or "(no shot was written)"
