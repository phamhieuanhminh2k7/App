"""The fix-note path on this one video. Versions live in work/vN (a JOB copy + rows.json of fixes). Floor code is imported, not changed."""
import os, sys, json, re, shutil, time, base64
sys.stdout.reconfigure(encoding="utf-8")
T4 = "research/night of roles/fresh trials/t4b"
sys.path[:0] = ["research/night of roles/design to film/floor", "tools", "engine"]
import floor, role_run
W, H = 1080, 1920
RUN = f"{T4}/work/run"
def jl(p): return json.load(open(p, encoding="utf-8-sig"))
def jw(p, o): 
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8", newline="\n").write(o if isinstance(o, str) else json.dumps(o, indent=1, ensure_ascii=False))
def vdir(n): return f"{T4}/work/v{n}"

# ---- build a version: the floor's build, then the rows of fixes applied by one extra call that runs last ----
FIXJS = r"""
PIECES["__fix"] = function(c, kit){
  const R = __ROWS;
  const ids = (pre) => { const s = new Set(); for (let t = 0; t <= kit.length; t += 0.1) kit.ids(pre, t).forEach(i => s.add(i)); return [...s]; };
  for (const r of R) {
    if (r.op === "scale") ids(r.id).filter(i => i === r.id).forEach(i => kit.to(i, {scale: r.by}, 0, 0));
    if (r.op === "start_on") { const at = kit.t(r.word), num = kit.get(r.id).num;
      kit.to(r.id, {a: 0}, r.from, 0.001); kit.to(r.id, {a: 1, num: num}, at, 0.001); }
    if (r.op === "no_row") { const d = KINDS.kv_person.draw, b = KINDS.kv_person.box;
      KINDS.kv_person.draw = (x, p, k) => { const q = Math.max(0, Math.min(1, (0.80 * H_ - p.y) / (0.05 * H_))); if (q <= 0) return; x.globalAlpha *= q; d(x, p, k); };
      KINDS.kv_person.box = p => p.y >= 0.80 * H_ ? [0, 0, 0, 0] : b(p); }
    if (r.op === "add") { const at = kit.t(r.word); kit.add(r.id, r.kind, r.props, at, {how: "pop", dur: 0.35}); }
    if (r.op === "replace") { for (const i of r.hide) kit.to(i, {a: 0}, r.from + 0.15, 0.001);
      kit.add(r.id, r.kind, r.props, r.from, {how: "none"}); kit.to(r.id, {grow: 1}, r.from, r.dur, "inout"); for (const k of r.keys) kit.to(r.id, {x: k[1], y: k[2], w: k[3], h: k[4]}, k[0], 0.1, "linear"); if (r.until) kit.remove(r.id, r.until, 0.2); }
  }
};
"""
def build(n):
    d = vdir(n); job = floor.Job(d); floor.build(job)
    R = jl(f"{d}/rows.json"); html = open(f"{d}/out/page.html", encoding="utf-8").read()
    for r in R:
        if r["op"] == "recolour":
            for a, b in r["map"].items(): html = re.sub(a, b, html, flags=re.I)
    extra = "".join(open(r["js"], encoding="utf-8").read() + "\n" for r in R if "js" in r)
    add = f"<script>var H_={H}, __ROWS={json.dumps(R)};\n{extra}{FIXJS}</script>\n<script>window.__DATA="
    html = html.replace("<script>window.__DATA=", add, 1)
    html = html.replace("FLOOR.start(__DATA", "__DATA.calls.push({n:99,name:'__fix',first:0,last:0,t0:0,t1:0,settings:{},row:{}});FLOOR.start(__DATA")
    open(f"{d}/out/page.html", "w", encoding="utf-8").write(html)
def trace(n):
    job = floor.Job(vdir(n)); tj = job.o("trace.json")
    err = floor.shot(job, ["trace", tj], "fresh trial t4b: trace")
    if err: raise RuntimeError(err)
    R = jl(tj)
    for f in R["frames"]: f.pop("img", None)
    jw(tj, json.dumps(R)); 
    if R["faults"]: print("PAGE FAULTS", R["faults"][:5])
    return R
def new_version(n, prev, rows=None, words=None):
    d = vdir(n); shutil.rmtree(d, True); os.makedirs(d + "/out")
    for x in ["design", "video"]: shutil.copytree(f"{vdir(prev)}/{x}", f"{d}/{x}")
    shutil.copy(f"{vdir(prev)}/pieces.js", d)
    for x in ["words.json", "plan.txt", "tables.json"]: shutil.copy(f"{vdir(prev)}/out/{x}", f"{d}/out")
    jw(f"{d}/rows.json", jl(f"{vdir(prev)}/rows.json") + (rows or []))
    if words: jw(f"{d}/out/words.json", words)
    build(n); return trace(n)
def v0():
    d = vdir(0); shutil.rmtree(d, True); os.makedirs(d + "/out")
    for x in ["design", "video"]: shutil.copytree(f"{T4}/data/{x}", f"{d}/{x}")
    shutil.copy(f"{T4}/data/pieces.js", d)
    for x in ["words.json", "plan.txt", "tables.json"]: shutil.copy(f"{T4}/data/out/{x}", f"{d}/out")
    jw(f"{d}/rows.json", []); build(0); trace(0)

# ---- the video as one line a screen, from the trace ----
GROUP = {"top": "richest ten", "mid": "middle forty", "bot": "poorest fifty"}
def colour(c, teal=False):
    if not c or not re.match("^#[0-9a-fA-F]{6}$", c): return ""
    r, g, b = (int(c[i:i+2], 16) for i in (1, 3, 5))
    if r > 200 and g < 130 and b < 80: return "orange"
    if g > 120 and b > 110 and r < 90: return "teal"
    l = .3*r + .6*g + .1*b
    return "white" if l > 215 else "black" if l < 45 else "grey"
def place(b):
    cx, cy = (b[0]+b[2])/2, (b[1]+b[3])/2
    return ("top" if cy < .33*H else "middle" if cy < .72*H else "bottom") + " " + ("left" if cx < .36*W else "centre" if cx < .64*W else "right")
def col(b): return ["top", "mid", "bot"][min(2, max(0, int((b[0]+b[2])/2 // 360)))]
def things_at(f):
    """name -> {ids, colour, place, height, texts}"""
    out = {}
    def put(name, x, c="", text=None):
        e = out.setdefault(name, {"ids": [], "colour": set(), "box": list(x["b"]), "text": []}); e["ids"].append(x["id"])
        if c: e["colour"].add(c)
        b = x["b"]; e["box"] = [min(e["box"][0], b[0]), min(e["box"][1], b[1]), max(e["box"][2], b[2]), max(e["box"][3], b[3])]
        if text: e["text"].append(text)
    for x in f["words"]:
        if x["a"] < .3: continue
        i = x["id"]; c = colour(x["color"])
        if i.startswith("cap"): put("caption line", x, "", x["txt"])
        elif i == "val_open": put(f"big opening number {x['txt']}", x, c)
        elif i.startswith("val_"): put(f"number {x['txt']} of the {GROUP[i.split('_')[1]]}", x, c)
        elif i.startswith("label_"): put(f"label {x['txt']}", x, c)
        elif i.startswith("ask"): put("question mark", x, c)
        elif i == "heading": put("heading", x, c, x["txt"])
        elif i == "small": put("small line", x, c, x["txt"])
        elif i == "source": put("source line", x, c)
        elif i.startswith("size_"): put(f"head count {x['txt']}", x, c)
        elif i.startswith("outline_text"): put("old values on the dashed outlines", x, c, x["txt"])
        else: put(f"text {x['txt']}", x, c)
    for x in f["things"]:
        if x["a"] < .3 or x["b"] == [0, 0, 0, 0]: continue
        i = x["id"]; m = re.search(r'"fill":"(#[0-9a-fA-F]{6})"', x["sig"]); c = colour(m.group(1)) if m else ""
        if i.startswith("person_"):
            put("row of little people at the bottom" if x["b"][1] > .78*H else "little people on the stage", x, c)
        elif i.startswith("unit_") or i.startswith("lift_"): put(f"coin pile of the {GROUP[col(x['b'])] if i.startswith('unit_') else ('poorest fifty' if x['b'][0] < 540 else 'richest ten')}", x, c)
        elif i.startswith("outline_"): put("dashed outlines of old piles", x, c)
        elif i == "empty_box": put("dashed empty place", x, c)
        elif i.startswith("fix_"): put(i[4:].replace("_", " "), x, c)
    return out
def frame(R, t): return R["frames"][min(len(R["frames"])-1, max(0, int(round(t*10))))]
def describe(n, R, second):
    d = vdir(n); job = floor.Job(d); words = jl(f"{d}/out/words.json")["words"]; _, calls, _ = floor.parse_plan(job)
    scr = [c for c in calls if not c["top"]]; lines = []; names = set()
    for k, c in enumerate(scr):
        a = words[c["first"]]["s"] if k else 0; b = words[scr[k+1]["first"]]["s"] if k+1 < len(scr) else len(R["frames"])/10
        seen = {}
        for t in (a + .6*(b-a), b - .15): 
            for name, e in things_at(frame(R, t)).items(): seen[name] = e
        names |= set(seen)
        desc = "; ".join(f"{nm} ({'/'.join(sorted(e['colour']))}{', ' if e['colour'] else ''}{place(e['box'])})" + (f" \"{' '.join(e['text'])}\"" if e['text'] and nm != 'caption line' else "") for nm, e in seen.items() if nm != "caption line")
        said = " ".join(f"{i}:{words[i]['w']}" for i in range(c["first"], c["last"]+1))
        lines.append(f"screen {k+1} | {a:.1f}-{b:.1f} s | said: {said} | shown: {desc}")
    now = things_at(frame(R, second))
    names |= set(now)
    return "\n".join(lines), sorted(names), sorted(x for x in now if x != "caption line")

def read_note(k, n, R, note, second, earlier, retry=""):
    text, names, now = describe(n, R, second)
    p = f"""You read ONE note a user wrote on a finished short video and fill in a form. You change nothing.
THE VIDEO, one line a screen (word numbers before the words):
{text}
THE NOTE WAS WRITTEN WITH THE PLAYER AT {second} s. On screen at that second: {', '.join(now)}. "This" means something there.
THE EARLIER NOTE: {earlier or 'none'}
THE NOTE: {note}
Answer with only JSON: {{"wishes": [{{"kind": one of size|colour|move|time|speed|energy|simpler|remove|add|idea|text|longer|look|undo|nothing, "target": "thing" or "screen" or "video", "name": the name of the thing as written above (for add: the name of the new thing; if the video has no such thing, the user's own word), "exists": true or false (is the named thing in the video; for add: false), "next_to": for add the existing thing it goes beside else "", "screens": [screen numbers], "direction": e.g. bigger|smaller|slower|faster|later|earlier|teal or "", "spoken_word": word number the note is tied to or null, "text": "", "assumed": what you had to guess, or ""}}]}}
One entry a wish. "I don't like this" and nothing more = kind idea, for the thing at that second. "The X part" is where X is said.{retry}"""
    r = role_run.call(RUN, f"read note {k}", "haiku", p, f"{T4}/work/form {k}.json", effort="low")
    jw(f"{T4}/work/prompt {k}.txt", p)
    print(f"read: ${r['dollars']:.4f} {r['seconds']} s\n{r['text']}")
    return floor.json_of(r["text"]), names, now

# ---- compare: every moment of before beside after ----
def near(p, q):
    rx = r"#[0-9a-fA-F]{6}"
    if p == q: return True
    if not p or not q or re.sub(rx, "#", p) != re.sub(rx, "#", q): return False
    return all(abs(int(x[i:i+2], 16) - int(y[i:i+2], 16)) <= 3 for x, y in zip(re.findall(rx, p), re.findall(rx, q)) for i in (1, 3, 5))
def compare(A, B, allowed, tmap=lambda t: t, edge=True, skip=lambda t: False):
    """allowed(id) -> may change. tmap: a second of the old video -> the same moment of the new."""
    bad = {}; changed = set(); newedge = set()
    for i, fa in enumerate(A["frames"]):
        t = i/10
        if skip(t): continue
        fb = frame(B, tmap(t))
        ka = {x["id"]: x for x in fa["things"] + fa["words"] if x["a"] > .05 and x["b"] != [0,0,0,0]}
        kb = {x["id"]: x for x in fb["things"] + fb["words"] if x["a"] > .05 and x["b"] != [0,0,0,0]}
        for k in set(ka) | set(kb):
            a, b = ka.get(k), kb.get(k)
            same = a and b and all(abs(p-q) <= 4 for p, q in zip(a["b"], b["b"])) and abs(a["a"]-b["a"]) < .15 and near(a.get("sig"), b.get("sig")) and a.get("txt") == b.get("txt") and a.get("color") == b.get("color")
            if not same:
                changed.add(k)
                if not allowed(k): bad.setdefault(k, round(t, 1))
                if edge and b and (b["b"][0] < -2 or b["b"][2] > W+2 or b["b"][1] < -2) and not (a and (a["b"][0] < -2 or a["b"][2] > W+2 or a["b"][1] < -2)): newedge.add(k)
    print(f"compare: {len(changed)} things changed, outside the list: {len(bad)} {list(bad.items())[:8]}, newly over the edge: {sorted(newedge)[:5]}")
    return changed, bad, newedge

def still(n, times, name, w=270):
    job = floor.Job(vdir(n)); d = job.o("stills/" + name); shutil.rmtree(d, True)
    err = floor.shot(job, ["stills", ",".join(f"{t:.2f}" for t in times), d, str(w)], "fresh trial t4b: stills", 300)
    if err: raise RuntimeError(err)
    return [f"{d}/{f}" for f in sorted(os.listdir(d))]
def sheet(k, a, ta, b, tb, title):
    from PIL import Image, ImageDraw, ImageFont
    fa, fb = still(a, ta, f"cmp{k}a"), still(b, tb, f"cmp{k}b")
    ims = [Image.open(p) for p in fa + fb]; w, h = ims[0].size
    S = Image.new("RGB", (2*w+6, 2*h+6+30), (120, 120, 120)); g = ImageDraw.Draw(S); f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 16)
    g.text((6, 6), title, font=f, fill=(0, 0, 0))
    for i, im in enumerate(ims):
        x, y = (i % 2)*(w+6), 30 + (i//2)*(h+6); S.paste(im, (x, y))
        g.text((x+4, y+4), f"{'before' if i < 2 else 'after'} {(ta+tb)[i]:.1f}", font=f, fill=(255, 220, 0), stroke_width=2, stroke_fill=(0, 0, 0))
    S.save(f"{T4}/note {k}.png"); return f"{T4}/note {k}.png"

def boxes_between(R, a, b, skip=("ground", "band")):
    out = []
    for f in R["frames"]:
        if not a <= f["t"] <= b: continue
        out += [x["b"] for x in f["things"] + f["words"] if x["a"] > .15 and not x["id"].startswith(skip) and x["b"] != [0, 0, 0, 0]]
    return out
def free_spot(obst, target, limit=0.646*H):
    """the free box (1.3 as wide as high) nearest to the target box; the largest sizes first"""
    tx, ty = (target[0]+target[2])/2, (target[1]+target[3])/2
    for w in (300, 260, 220, 190, 160):
        h = round(w/1.3); best = None
        for y in range(150, int(limit)-h, 10):
            for x in range(40, W-w-40, 10):
                if any(x < b[2]+10 and x+w > b[0]-10 and y < b[3]+10 and y+h > b[1]-10 for b in obst): continue
                d = ((x+w/2-tx)**2 + (y+h/2-ty)**2)**.5
                if best is None or d < best[0]: best = (d, x, y)
        if best and best[0] < 650: return {"x": best[1], "y": best[2], "w": w, "h": h}
