# drawer data, checks (written BEFORE any run) and helpers for job 5, recipe card
import json, re, math, os
from PIL import ImageFont

CARD = (60, 100, 1020, 1820)
INK = "#3a2a1a"
BASE_ING = ["flour", "eggs", "milk", "salt"]
STEPS = ["whisk", "rest", "fry"]
TEXT = {"title": "Pancakes", "flour": "200 g flour", "eggs": "2 eggs", "milk": "300 ml milk", "salt": "Pinch of salt",
        "whisk": "Whisk", "rest": "Rest 10 minutes", "fry": "Fry 1 minute a side", "sugar": "1 tbsp sugar"}
FONT = "C:/Windows/Fonts/arialbd.ttf"
_fonts = {}

def text_w(s, size):
    size = int(round(size))
    if size not in _fonts: _fonts[size] = ImageFont.truetype(FONT, max(1, size))
    return _fonts[size].getlength(s)

def load(text):
    """-> the JSON object in a worker's answer (fences and prose around it dropped)"""
    a, b = text.find("{"), text.rfind("}")
    return json.loads(text[a:b + 1])

def num(v): return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)
def colour(c): return isinstance(c, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", c) is not None
def lum(c):
    def f(v):
        v /= 255; return v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4
    return .2126 * f(int(c[1:3], 16)) + .7152 * f(int(c[3:5], 16)) + .0722 * f(int(c[5:7], 16))
def contrast(a, b):
    x, y = sorted([lum(a), lum(b)], reverse=True); return (x + .05) / (y + .05)

SHAPE = {"rect": ["x", "y", "w", "h"], "circle": ["cx", "cy", "r"], "ellipse": ["cx", "cy", "rx", "ry"], "line": ["x1", "y1", "x2", "y2", "width"], "poly": ["pts"]}
def shape_fault(s):
    if not isinstance(s, dict) or s.get("t") not in SHAPE: return "unknown shape kind"
    for k in SHAPE[s["t"]]:
        if k == "pts":
            p = s.get(k)
            if not (isinstance(p, list) and len(p) >= 3 and all(isinstance(q, list) and len(q) == 2 and all(num(v) and -2 <= v <= 102 for v in q) for q in p)): return "bad pts"
        elif not num(s.get(k)) or not -2 <= s[k] <= 102: return f"{k} missing or outside 0..100"
    paint = s.get("stroke") if s["t"] == "line" else s.get("fill")
    if not colour(paint): return "no colour"
    return ""

def pos(it, t):
    """top-left of the icon at time t, and the offset to where it settles"""
    k = 1.0
    if it["dur"] > 0: k = min(1, max(0, (t - it["at"]) / it["dur"]))
    k = 1 - (1 - k) ** 3
    fx, fy = it.get("from") or [it["x"], it["y"]]
    return (fx + (it["x"] - fx) * k - it["x"], fy + (it["y"] - fy) * k - it["y"])

def boxes(it, t):
    dx, dy = pos(it, t); out = []
    if it["id"] != "title": out.append(("icon", it["x"] + dx, it["y"] + dy, it["x"] + dx + it["size"], it["y"] + dy + it["size"]))
    out.append(("text", it["tx"] + dx, it["ty"] + dy, it["tx"] + dx + text_w(it["text"], it["font"]), it["ty"] + dy + it["font"] * 1.2))
    return out

def inter(a, b): return max(0, min(a[3], b[3]) - max(a[1], b[1])) * max(0, min(a[4], b[4]) - max(a[2], b[2]))
def gap(a, b): return math.hypot(max(0, a[1] - b[3], b[1] - a[3]), max(0, a[2] - b[4], b[2] - a[4]))

def check(d, ing=BASE_ING):
    """-> list of fault lines; empty = code found none of what it looks for"""
    F = []
    if not isinstance(d, dict): return ["file is not a JSON object"]
    for k in ("background", "card"):
        if not colour(d.get(k)): F.append(f'"{k}" is not a #rrggbb colour')
    parts = d.get("parts"); items = d.get("items")
    if not isinstance(parts, dict) or not isinstance(items, list): return F + ['"parts" (object) or "items" (list) is missing']
    card = d.get("card") if colour(d.get("card")) else "#ffffff"
    for name, sh in parts.items():
        if not isinstance(sh, list): F.append(f"part {name}: not a list of shapes"); parts[name] = []; continue
        for i, s in enumerate(sh):
            why = shape_fault(s)
            if why: F.append(f"part {name}, shape {i + 1}: {why}")
        parts[name] = [s for s in sh if not shape_fault(s)]
    want = ["title"] + ing + STEPS
    got = {}
    for it in items:
        if not isinstance(it, dict) or it.get("id") not in want: F.append(f"item with unknown id {it.get('id') if isinstance(it, dict) else it}"); continue
        if it["id"] in got: F.append(f"{it['id']}: listed twice"); continue
        i = it["id"]
        need = ["tx", "ty", "font", "at"] + ([] if i == "title" else ["x", "y", "size"])
        bad = [k for k in need if not num(it.get(k))]
        if bad: F.append(f"{i}: missing number(s) {bad}"); continue
        it = dict(it); it.setdefault("x", it["tx"]); it.setdefault("y", it["ty"]); it.setdefault("size", 0)
        if not num(it.get("dur")): it["dur"] = 0
        fr = it.get("from")
        if not (isinstance(fr, list) and len(fr) == 2 and all(num(v) for v in fr)): it["from"] = None
        if it.get("text") != TEXT[i]: F.append(f'{i}: text must be exactly "{TEXT[i]}", is "{it.get("text")}"'); it["text"] = str(it.get("text"))
        got[i] = it
    for i in want:
        if i not in got: F.append(f"{i}: item missing")
    for i, it in got.items():
        if it["font"] < (80 if i == "title" else 46): F.append(f"{i}: font {it['font']} too small (least {80 if i == 'title' else 46})")
        if i != "title":
            if it["size"] < 140: F.append(f"{i}: icon size {it['size']} under 140")
            sh = parts.get(it.get("part")) or []
            if len(sh) < 4: F.append(f"{i}: icon part '{it.get('part')}' has {len(sh)} usable shapes, least 4")
            elif sum(contrast(s.get("stroke") if s["t"] == "line" else s["fill"], card) >= 1.5 for s in sh) < 2: F.append(f"{i}: icon is almost the card colour, cannot be seen (2 shapes at least must differ clearly)")
    used = [it.get("part") for i, it in got.items() if i != "title"]
    if len(set(used)) < len(used): F.append("two items share one icon part; each needs its own")
    if INK and contrast(INK, card) < 4: F.append("card colour too dark for the brown text")
    for i in ing:
        it = got.get(i)
        if not it: continue
        if not 0.5 <= it["dur"] <= 2: F.append(f"{i}: flight dur {it['dur']} must be 0.5 to 2 s")
        fr = it["from"]
        if not fr or math.hypot(fr[0] - it["x"], fr[1] - it["y"]) < 300: F.append(f"{i}: does not fly in ('from' must be at least 300 px from where it lands)")
    seq = [got[i] for i in ing if i in got]
    for a, b in zip(seq, seq[1:]):
        if not b["at"] > a["at"]: F.append(f"{b['id']}: must start after {a['id']} (order of ingredients)")
    st = [got[i] for i in STEPS if i in got]
    for a, b in zip(st, st[1:]):
        if not b["at"] >= a["at"] + 1.0: F.append(f"{b['id']}: must appear at least 1 s after {a['id']}")
    if seq and st:
        landed = max(x["at"] + x["dur"] for x in seq)
        if min(x["at"] for x in st) < landed - 1e-9: F.append(f"first step appears at {min(x['at'] for x in st)} s before the last ingredient has landed ({landed:.1f} s)")
    if "title" in got and got["title"]["at"] > 1: F.append("title: appears after 1 s")
    for i, it in got.items():
        if it["at"] < 0 or it["at"] + it["dur"] > 18.5 + 1e-9: F.append(f"{i}: not settled between 0 and 18.5 s (ends {it['at'] + it['dur']:.1f})")
    ends = sorted([0] + [it["at"] for it in got.values()])
    for a, b in zip(ends, ends[1:]):
        if b - a > 4: F.append(f"dead time: nothing new between {a} s and {b} s (most 4 s)")
    for i, it in got.items():
        for kind, x0, y0, x1, y1 in boxes(it, 20):
            if x0 < CARD[0] + 10 - .5 or y0 < CARD[1] + 10 - .5 or x1 > CARD[2] - 10 + .5 or y1 > CARD[3] - 10 + .5:
                F.append(f"{i}: its {kind} box ({x0:.0f},{y0:.0f} to {x1:.0f},{y1:.0f}) leaves the card (x 70..1010, y 110..1810)")
    seen = {}
    for n in range(201):
        t = n / 10
        live = [(i, b) for i, it in got.items() if it["at"] <= t for b in boxes(it, t)]
        for a in range(len(live)):
            for b in range(a + 1, len(live)):
                (i, p), (j, q) = live[a], live[b]
                v = inter(p, q)
                if v > 100 and (i, p[0], j, q[0]) not in seen: seen[(i, p[0], j, q[0])] = (t, v)
    for (i, ka, j, kb), (t, v) in seen.items(): F.append(f"overlap: {i} {ka} and {j} {kb} from {t:.1f} s ({v:.0f} px2)")
    icons = {i: boxes(it, 20)[0] for i, it in got.items() if i != "title"}
    for i, ic in icons.items():
        tb = boxes(got[i], 20)[-1]
        for j, other in icons.items():
            if j != i and gap(tb, other) < gap(tb, ic): F.append(f"{i}: its text is nearer the icon of {j} than its own"); break
    ys = [v for it in got.values() for b in boxes(it, 20) for v in (b[2], b[4])]
    if ys and (max(ys) - min(ys)) < .6 * (CARD[3] - CARD[1]): F.append(f"things fill only {(max(ys) - min(ys)) / (CARD[3] - CARD[1]):.0%} of the card's height (least 60%)")
    return F

DRAW_JS = r"""
function shape(g,s){g.lineWidth=s.width||1.5;g.lineCap='round';g.beginPath();
 if(s.t=='rect'){g.roundRect(s.x,s.y,s.w,s.h,Math.min(s.r||0,s.w/2,s.h/2))}
 else if(s.t=='circle'){g.arc(s.cx,s.cy,Math.abs(s.r),0,7)}
 else if(s.t=='ellipse'){g.ellipse(s.cx,s.cy,Math.abs(s.rx),Math.abs(s.ry),0,0,7)}
 else if(s.t=='line'){g.moveTo(s.x1,s.y1);g.lineTo(s.x2,s.y2);g.strokeStyle=s.stroke;g.stroke();return}
 else{s.pts.forEach((p,i)=>i?g.lineTo(p[0],p[1]):g.moveTo(p[0],p[1]));g.closePath()}
 g.fillStyle=s.fill;g.fill();if(s.stroke){g.strokeStyle=s.stroke;g.stroke()}}
function frame(g,d,t){g.fillStyle=d.background||'#888';g.fillRect(0,0,1080,1920);g.fillStyle=d.card||'#fff';g.beginPath();g.roundRect(60,100,960,1720,40);g.fill();
 for(const it of d.items||[]){if(!(it.at<=t))continue;let k=it.dur>0?Math.min(1,Math.max(0,(t-it.at)/it.dur)):1;k=1-Math.pow(1-k,3);
  const x=it.x??it.tx,y=it.y??it.ty,f=it.from||[x,y],dx=(f[0]-x)*(1-k),dy=(f[1]-y)*(1-k);
  const sh=(d.parts||{})[it.part];if(it.id!='title'&&Array.isArray(sh)){g.save();g.translate(x+dx,y+dy);g.scale(it.size/100,it.size/100);for(const s of sh){try{shape(g,s)}catch(e){}}g.restore()}
  g.fillStyle='#3a2a1a';g.font='bold '+it.font+'px Arial';g.textBaseline='alphabetic';g.fillText(it.text,it.tx+dx,it.ty+dy+it.font*0.95)}}
"""
