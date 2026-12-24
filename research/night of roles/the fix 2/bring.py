# BROUGHT INTO THE FLOOR'S FORM: a video made by a words-on-screen workflow (its own score, stage and drawing files, read only)
# becomes a floor job. Drawings are recorded as lists of primitives, one list a step; words become text things. Code only.
import os, sys, json, math, re, importlib.util
HERE = os.path.dirname(os.path.relpath(os.path.abspath(__file__))); N = os.path.dirname(HERE)
sys.dont_write_bytecode = True
TOOL = os.path.join(N, "../kinds by skill/words on screen/tool")
def load(p, n):
    if n in sys.modules: return sys.modules[n]
    s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); sys.modules[n] = m; s.loader.exec_module(m); return m
J = lambda p: json.load(open(p, encoding="utf-8"))
K = load(os.path.join(TOOL, "kinetic.py"), "kinetic")
ink = K.ink                                                  # paints.tool(k) looks in the module of the pen: this one
def hx(c, pal):
    if isinstance(c, str):
        c2 = pal.get(c, c)
        if c2.startswith("#"): return c2.lower()
        c = K.rgb(c2) if c2.startswith("#") else (255, 255, 255)
    return "#" + "".join(f"{max(0, min(255, int(round(v)))):02x}" for v in c[:3])
class Pen:
    """records instead of painting"""
    def __init__(s, pal): s.pal, s.L, s.k, s.look = pal, [], 1.0, {"font": "impact"}; s.M = __import__("numpy").eye(3); s.alpha = 1.0
    def put(s, t, a, c, alpha=1.0, turn=0):
        if alpha > .02: s.L.append([t, [round(v, 1) if isinstance(v, float) else v for v in a], hx(c, s.pal), round(min(1.0, alpha), 2), round(turn, 1)])
    def rect(s, x, y, w, h, colour="ink", turn=0, alpha=1.0, round=0, M=None): s.put("r", [float(x), float(y), float(w), float(h), float(round)], colour, alpha, turn)
    def circle(s, x, y, r, colour="ink", alpha=1.0, M=None): s.put("c", [float(x), float(y), float(r)], colour, alpha)
    def ring(s, x, y, rx, ry, thick, colour="accent", part=1.0, start=-90, turn=0, alpha=1.0, M=None): s.put("o", [float(x), float(y), float(rx), float(ry), float(thick), float(start), float(part)], colour, alpha, turn)
    def line(s, x1, y1, x2, y2, thick=12, colour="ink", part=1.0, alpha=1.0, round=True, M=None):
        if part > 0: s.put("l", [float(x1), float(y1), float(x1 + (x2 - x1) * min(1, part)), float(y1 + (y2 - y1) * min(1, part)), float(thick)], colour, alpha)
    def arrow(s, x1, y1, x2, y2, thick=14, colour="ink", part=1.0, alpha=1.0):
        x, y = x1 + (x2 - x1) * min(1, part), y1 + (y2 - y1) * min(1, part); s.line(x1, y1, x, y, thick, colour, alpha=alpha)
        a = math.atan2(y - y1, x - x1)
        s.poly([(x + thick * 1.6 * math.cos(a), y + thick * 1.6 * math.sin(a)), (x + thick * 1.3 * math.cos(a + 2.4), y + thick * 1.3 * math.sin(a + 2.4)), (x + thick * 1.3 * math.cos(a - 2.4), y + thick * 1.3 * math.sin(a - 2.4))], colour, alpha)
    def poly(s, pts, colour="paper", alpha=1.0): s.put("p", [[round(float(a), 1), round(float(b), 1)] for a, b in pts], colour, alpha)
    def text(s, words, x, y, size, colour="ink", font=None, turn=0, alpha=1.0, track=-.01, sx=1.0, sy=1.0): s.put("t", [str(words), float(x), float(y), float(size)], colour, alpha, turn)
def paint_poly(k, pts, colour, alpha=1.0): k.poly(pts, colour, alpha)

def screens_of(sc, words):
    out, i = [], 0
    for q in sc["screens"]:
        lines = []
        for l in q["lines"]:
            toks = []
            for w in l["say"].split():
                toks.append({"i": i, "key": w.startswith("*")}); i += 1
            lines.append({"words": toks, "colour": l.get("colour")})
        a, b = lines[0]["words"][0]["i"], lines[-1]["words"][-1]["i"]
        out.append({"a": a, "b": b, "zone": q["zone"], "lines": lines, "ground": q.get("ground"), "text": q.get("text")})
    return out

PIECES_JS = r"""PIECES.always.push(function(kit){
  const A = kit.assets.video, W = kit.W, H = kit.H;
  const end = s => s.b + 1 < kit.words.length ? kit.t(s.b + 1) : kit.length;
  kit.owner("words voice", 1);
  A.screens.forEach((s, n) => {
    const t0 = n ? kit.t(s.a) : 0, t1 = end(s);
    kit.owner("background", 0);
    kit.add("ground_" + (n + 1), "rect", {x: 0, y: 0, w: W, h: H, fill: s.groundHex, z: -10}, t0, {how: "none"}); kit.remove("ground_" + (n + 1), t1, 0.02);
    kit.owner("words voice", n + 1);
    const [x0, y0, x1, y1] = s.zone, zw = x1 - x0, zh = y1 - y0;
    const texts = s.lines.map(l => l.words.map(w => kit.words[w.i].w.toUpperCase()).join(" "));
    const size = Math.min(230, zh / (texts.length * 1.12), ...texts.map(x => zw / kit.measure(x, 100) * 100));
    s.lines.forEach((l, j) => {
      const y = y0 + zh / 2 + (j - (texts.length - 1) / 2) * size * 1.12; let x = x0 + zw / 2 - kit.measure(texts[j], size) / 2;
      l.words.forEach(w => {
        const txt = kit.words[w.i].w.toUpperCase(), wd = kit.measure(txt, size), id = "word" + (n + 1) + "_" + w.i;
        kit.add(id, "text", {x: x, y: y, align: "left", text: txt, size: size, color: w.key ? s.accent : (l.colour || s.ink), z: 5}, Math.max(t0, kit.t(w.i) - 0.05), {how: "pop", dur: 0.2});
        kit.remove(id, t1, 0.02); x += wd + kit.measure(" ", size);
      });
    });
  });
  A.things.forEach(th => {
    kit.owner(th.seat, th.n);
    kit.add(th.id, th.kind, Object.assign({}, th.props), th.born, {how: th.how || "none", dur: 0.3});
    (th.keys || []).forEach(k => kit.to(th.id, k.p, k.t, k.d, k.e || "linear"));
    if (th.gone < kit.length - 0.05) kit.remove(th.id, th.gone - (th.fade || 0.02), th.fade || 0.02);
  });
});
"""

def job(name, words, length, video, drawings, about, items):
    d = f"{HERE}/jobs/{name}"
    for s in ("design", "video", "out"): os.makedirs(f"{d}/{s}", exist_ok=True)
    words = [{"i": i, "w": w["w"], "s": w["s"], "e": w["e"]} for i, w in enumerate(words)]
    json.dump({"words": words, "length": length}, open(f"{d}/out/words.json", "w", encoding="utf-8"))
    json.dump({"name": name, "frame": [1080, 1920], "font": "Impact", "colours": {"ground": "#000000"}, "assets": {"video": f"video.json"}}, open(f"{d}/design/design.json", "w"))
    json.dump(video, open(f"{d}/video.json", "w", encoding="utf-8"))
    json.dump(drawings, open(f"{d}/drawings.json", "w"), separators=(",", ":"))
    json.dump({"about": about, "items": items}, open(f"{d}/out/about.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    open(f"{d}/out/plan.txt", "w").write("")
    json.dump({"settings": {}, "rows": {}}, open(f"{d}/out/tables.json", "w"))
    open(f"{d}/video/script.txt", "w", encoding="utf-8").write(" ".join(w["w"] for w in words))
    open(f"{d}/pieces.js", "w", encoding="utf-8", newline="\n").write(PIECES_JS)

def bees():
    R = f"{N}/the drawer"; D = load(f"{R}/drawer.py", "drawer"); D.P.poly = paint_poly
    plan = J(f"{R}/plans/bees.json"); T = J(f"{R}/plans/bees times.json"); W = T["words"]; sc = J(f"{R}/videos/bees/score.json"); st = J(f"{R}/videos/bees/stage.json")
    L = T["length"]; pal = D.colours("warm", "")
    screens = screens_of(sc, W)
    for s in screens: s.update(groundHex=pal["ground"], ink=pal["paper"], accent=pal["accent"])
    drawings, info = {}, {}
    for name, d in st["drawings"].items():
        spec = next(x for x in plan["drawings"] if x["name"] == name); n = len(spec["states"]); fn = D.load_drawing(os.path.join(R, d["path"]))
        frames = []
        for q in range(10 * (n - 1) + 1):
            pen = Pen(pal); fn(D.Pen(pen, D.STYLE), q / 10, .4, D.colours("warm", d.get("label", ""))); frames.append(pen.L)
        drawings[name] = frames; info[name] = {"what": spec.get("what", ""), "states": [x.get("seen", x.get("name")) for x in spec["states"]]}
    PLACES = {"big": (540, 745, 860), "low": (540, 1125, 640), "top": (540, 630, 660), "small": (330, 1290, 340)}
    things, prev = [], None; count = {}
    for n, sh in enumerate(st["shots"]):
        a, b = sh["from"] / 30, min(L, sh["to"] / 30); cx, cy, size = PLACES[sh["place"]]; name = sh["name"]; goes = st["drawings"][name]["goes"]
        state = 0
        for f, s in goes:
            if f < sh["from"]: state = s
        if prev and prev["props"]["set"] == name and abs(prev["gone"] - a) < .1:
            th = prev; th["gone"] = b; th["keys"].append({"p": {"x": cx, "y": cy, "size": size}, "t": a, "d": .47, "e": "inout"})
        else:
            count[name] = count.get(name, 0) + 1
            th = {"id": name + ("" if count[name] == 1 else f"_{count[name]}"), "seat": "drawer", "n": n + 1, "kind": "shapes", "born": a, "gone": b, "how": "pop", "props": {"set": name, "x": cx, "y": cy, "size": size, "s": 10 * state, "pal": {}, "z": 1}, "keys": []}
            things.append(th)
        for f, s in goes:
            if sh["from"] <= f < sh["to"]: th["keys"].append({"p": {"s": 10 * s}, "t": f / 30, "d": min(18, max(8, abs(s - state) * 14)) / 30, "e": "inout"}); state = s
        prev = th
    job("bees", W, L, {"screens": screens, "things": things}, drawings, "a words-on-screen short about bees and honey: the narrator's words big on an orange ground, with one small drawing at a time", info)

def paper():
    D_ = f"{N}/words D carried"; ST = load(f"{D_}/stage.py", "stageD"); ST.P.poly = paint_poly; ST.P.tool = lambda k: sys.modules[__name__]
    T = J(f"{D_}/times yesterday.json"); W = T["words"]; L = T["length"]; sc = J(f"{D_}/runs/y1/score.json"); tr = ST.track(f"{D_}/runs/y1/track.json")
    screens = screens_of(sc, W)
    for s in screens:
        for l in s["lines"]: l["colour"] = (l["colour"] or s["text"] or "#16161a").lower()
        t = W[s["a"]]["s"] + .4; i = min(tr.n - 1, int(t * 30)); g = ST.GROUNDS[tr.ground[i]]; s.update(groundHex=g.lower(), ink=(s["text"] or "#16161a").lower(), accent=next((l["colour"] for l in s["lines"] if l["colour"] != (s["text"] or "").lower()), "#d9301a"))
    drawings, things = {}, []; step = 3; pal = {}
    states = json.load(open(f"{D_}/runs/y1/track.json", encoding="utf-8"))["states"]
    for n, s in enumerate(screens, 1):
        a = W[s["a"]]["s"] if n > 1 else 0; b = W[s["b"] + 1]["s"] if s["b"] + 1 < len(W) else L
        sheet, near, labels = [], {}, []
        frames = list(range(int(a * 30), int(b * 30), step))
        for f in frames:
            kn, x, base, sc_, pos = tr.layout(f); i = min(tr.n - 1, f); g = ST.rgb(ST.GROUNDS[tr.ground[i]]); dark = ST.lum(g) <= .5; inkc = (242, 238, 230) if dark else (20, 21, 28)
            pen = Pen(pal); d = ST.D(pen, tr.main, g, inkc, math.sin(f / 46), f / 30); w, h = tr.m.size(kn); box = tr.at(tr.box, f); face = None
            if box[1] <= 1950:
                d.shadow(x, base, w * sc_); face = tr.m.draw(d, kn, x, base, sc_)
            sheet.append(pen.L)
            for name, nx, p in pos:
                nw, nh = tr.m.BESIDE[name]["size"]
                if nx - nw * sc_ / 2 < 1080 and min(nw, nh) * sc_ > 1.5:
                    q = Pen(pal); e = ST.D(q, tr.main, g, inkc, math.sin(f / 46), f / 30); e.shadow(nx, base, nw * sc_); tr.m.draw_beside(e, name, nx, base, sc_)
                    if min(1, p) > .8 and nw * sc_ > 40: e.text(tr.m.BESIDE[name].get("say", name).upper(), nx, base + 46, 62, inkc, maxw=max(230, nw * sc_))
                    near.setdefault(name, {})[f] = q.L
            if tr.label[i] and face:
                fx, fy, fw, fh = face; px = min(330, fh * .72)
                if px > 34 and fw > 60: labels.append((f, tr.label[i], fx, min(max(fy, 340), 1400), min(px, fw * .84 / max(.1, K.ink(tr.label[i], "impact", -.01)[2] - K.ink(tr.label[i], "impact", -.01)[0])), d.dark))
        keys_at = sorted({max(0, min(len(frames) - 1, (st["at"] - frames[0]) // step)) for st in states if a * 30 <= st["at"] < b * 30} | {len(frames) - 1})
        def keys(idx_first, idx_last):
            out, p = [], idx_first
            for q in [k for k in keys_at if idx_first < k <= idx_last] + ([idx_last] if idx_last not in keys_at else []):
                if q > p: out.append({"p": {"s": q}, "t": frames[p] / 30, "d": (frames[q] - frames[p]) / 30}); p = q
            return out
        def thing(ident, seat, lists, first, last):
            drawings[ident] = lists
            things.append({"id": ident, "seat": seat, "n": n, "kind": "shapes", "born": frames[first] / 30, "gone": b if last == len(frames) - 1 else frames[last] / 30 + .1, "props": {"set": ident, "x": 0, "y": 0, "size": 1000, "s": 0 if first == 0 else first, "pal": {}, "z": 1}, "keys": keys(first, last)})
        if any(sheet): thing(f"sheet{n}", "carrier", sheet, 0, len(frames) - 1)
        for name, fr in near.items():
            idx = [frames.index(f) for f in fr]; thing(f"{name}{n}", "carrier neighbour", [fr.get(f, []) for f in frames], min(idx), max(idx))
        if labels:
            runs = []
            for f, text, x, y, px, col in labels:
                if runs and runs[-1]["text"] == text: runs[-1]["to"] = f
                else: runs.append({"text": text, "from": f, "to": f, "x": x, "y": y, "px": px, "col": col})
            for j, r in enumerate(runs):
                mid = [l for l in labels if r["from"] <= l[0] <= r["to"]]; m = mid[len(mid) // 2]
                things.append({"id": f"label{n}_{j}", "seat": "carrier", "n": n, "kind": "text", "born": r["from"] / 30, "gone": r["to"] / 30 + .1, "how": "pop", "props": {"x": float(m[2]), "y": float(m[3]), "text": r["text"].upper(), "size": float(m[4]), "color": hx(m[5], {}), "z": 3}, "keys": []})
    job("paper", W, L, {"screens": screens, "things": things}, drawings, "a words-on-screen short: one sheet of paper that folds again and again and grows past a finger, a hand, a tower, space and the Moon, with the narrator's words big", {})

if __name__ == "__main__":
    bees(); paper(); print("ok")
