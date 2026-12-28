# The code tools of a "studio explainer" (25 December 2026, research/inside the app/style): somebody speaks in a dark studio, and between the views of him stand light pages on which
# grey clay things act out what is said. Nobody is filmed: the speaker's place is a flat area, green or black. The agents choose and place; every number, every movement's
# timing and every log is worked out here. Loaded by the last lines of engine/flow_tools.py.
#   st_style    the project's kept style (numbers, letters, colours, the speaker's views) and its shelf of clay things, for all agents; sheets of the reference for the reviewer
#   st_speaker  the plan -> where the speaker stands in every moment (a change log)
#   st_things   the clay things this video lacks, from their forms (research/night of roles/objects/clay.py) -> pictures, kept on the project's shelf for the next videos
#   st_stills   five pictures of every moment, with words and effects, before anything is filmed
#   st_cut      all of it -> the video (green), the same with a black place, sheets, and what was measured, also against the earlier videos
#   st_moments  the reviewer's moments on strips
#   checks: st_plan, st_objects, st_anim, st_words, st_fx, st_orders. Their FINISH writes the logs; their MERGE lets an agent give only the moments it changes.
# A MOMENT is what one picture stands for: "## Moment 3 | page | the exact words said in it". Time is always said by a spoken word ("on": "rings"), never by a number.
import collections, glob, html, json, math, os, re, shutil, sys
import numpy as np
import safe, programs, places
import flow_tools_short as SH
from flow import Broke, content
from flow_tools import tool, latest, one_of, MERGE
from flow_tools_short import check, finish, give, received, rows_json, cross, area, cards
RUNS_CODE = False
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); W, H, FPS = 1920, 1080, 30; CLAY = os.path.join(APP, "research", "night of roles", "objects"); SHELF = os.path.join(APP, "resources", "files", "objects")
STYLE = {"seconds": 36, "pace": 175, "voice": "Puck", "music_under": 19, "page": ["#E6E6E8", "#C6C6CA"], "studio": "#050506", "accent": ["#2B2F9E", "#2F78BE"], "warn": "#D8404A", "ink": "#1D1D22", "run": .066, "key": .195, "huge": .36, "moment": 1.7, "page_share": .5, "settle": 9, "from": 2.3, "blur": 34, "drift": .035, "word_in": 5, "flash": 2,
         "views": {"right": [60, 36, 46], "left": [35, 36, 42], "centre": [50, 34, 42], "wide": [50, 58, 17]}, "speaker": "#00B140", "reference": ""}
def style(run):
    t = next((x.get("text") for a in run.skill["agents"] for x in a["fixed"] if x["name"] == "The numbers of this kind" and x.get("text")), "{}")
    try: return {**STYLE, **json.loads(t)}
    except ValueError: return dict(STYLE)
def home(job, *more): d = os.path.join(job.run.folder, "flow", "studio", *more); os.makedirs(d, exist_ok=True); return d
def key(t): return re.sub(r"[^a-z0-9]", "", str(t or "").lower())
def num(v, d=0.0):
    try: return float(v)
    except (TypeError, ValueError): return d

# ---------- letters ----------
FONT = {"run": ("bahnschrift.ttf", [600, 82], "'Run'", "font-weight:600;font-stretch:82%"), "key": ("SitkaVF.ttf", [27, 400], "'Key'", "font-weight:400;font-variant-numeric:lining-nums;font-variation-settings:'opsz' 27"), "slant": ("SitkaVF-Italic.ttf", [27, 400], "'Slant'", "font-weight:400;font-variant-numeric:lining-nums;font-variation-settings:'opsz' 27")}
_F = {}
def text_w(t, size, f="run"):
    """how wide a line of letters is, in pixels of the frame"""
    if f not in _F:
        from PIL import ImageFont
        q = ImageFont.truetype("C:/Windows/Fonts/" + FONT[f][0], 100); q.set_variation_by_axes(FONT[f][1]); _F[f] = q
    return _F[f].getlength(str(t)) * size / 100
def font_css(f, size, colour, more=""): return f"font-family:{FONT[f][2]};{FONT[f][3]};font-size:{size:.0f}px;color:{colour};white-space:nowrap;line-height:1.12;{more}"
def esc(t): return html.escape(str(t))

# ---------- the shelf of clay things: the app's own, and what this project's videos made ----------
def kept(run): d = os.path.join(places.SKILLS, run.d.get("skill") or "x"); d += " (its things)"; return d
def shelf(run):
    """-> {name: {"what", "views": {front|turned: {"file", "picture", "object", "corners"}}, "mine"}}"""
    out = {}
    for c in safe.read_json(os.path.join(APP, "resources", "cards", "objects.json"), []) or []:
        if not c["id"].startswith("clay-"): continue
        j = safe.read_json(os.path.join(SHELF, c["id"] + ".json")) or {}; V = {k: {**v, "file": os.path.join(SHELF, v["file"])} for k, v in j.items() if k in ("front", "turned") and isinstance(v, dict)}
        if V: out[c["id"][5:]] = {"what": re.sub(r"\b(grey|clay) ", "", c["what"]), "views": V, "mine": False}
    me = " @" + os.path.basename(str(run.name)); F = sorted(glob.glob(os.path.join(glob.escape(kept(run)), "*.json")), key=lambda f: " @" in f)
    for f in F:                                                                # "bowl @video.json": another thing of the same name, only for that video; what an earlier video made is never drawn over
        j = safe.read_json(f) or {}; name, _, whose = os.path.splitext(os.path.basename(f))[0].partition(" @")
        if whose and " @" + whose != me: continue
        if j.get("views"): out[name] = {"what": j["what"], "views": {k: {**v, "file": os.path.join(kept(run), v["file"])} for k, v in j["views"].items()}, "mine": True}
    return out
def shelf_text(run): return "\n".join(f"- {n}: {x['what']}" + (" (made for an earlier video of this project)" if x["mine"] else "") for n, x in shelf(run).items())
def thing_of(S, name): return next((n for n in S if key(n) == key(name) or key(n) == key(re.sub(r"^(clay|grey)-", "", str(name)))), None)
def ref_sheets(K, d):
    """two stills a second of the reference, from the app's cache; never copied into the project"""
    r = K.get("reference") or ""; F = sorted(glob.glob(os.path.join(glob.escape(r), "stills", "*.jpg"))); out = []
    if not r or not F: return []
    P = [(F[i], f"{i / 10:.1f} s") for i in range(0, len(F), 11)]; k = 0
    for i in range(0, len(P), 24):
        k += 1; f = os.path.join(r, f"sheet for the reviewer {k}.jpg"); out.append(f)
        if not os.path.isfile(f): sheet(P[i:i + 24], 6, 300, f)
    return out[:4]
def sheet(P, cols, w, png, foot=""):
    from PIL import Image, ImageDraw, ImageFont
    h = w * H // W; f = ImageFont.truetype("arialbd.ttf", 17); s = Image.new("RGB", (cols * w, -(-len(P) // cols) * (h + 22)), (70, 20, 70)); d = ImageDraw.Draw(s)
    for k, (p, t) in enumerate(P): x, y = k % cols * w, k // cols * (h + 22); s.paste(Image.open(p).convert("RGB").resize((w - 4, h), Image.LANCZOS), (x + 2, y + 20)); d.text((x + 6, y + 1), t, font=f, fill=(255, 230, 0))
    if foot:
        q = ImageFont.truetype("arial.ttf", 19); L = []
        for para in foot.split("\n"):
            cur = ""
            for x in para.split():
                if d.textlength(cur + " " + x, font=q) > s.width - 24: L.append(cur); cur = x
                else: cur = (cur + " " + x).strip()
            L.append(cur)
        b = Image.new("RGB", (s.width, s.height + 25 * len(L) + 14), (250, 250, 246)); b.paste(s, (0, 0)); D = ImageDraw.Draw(b)
        for k, l in enumerate(L): D.text((12, s.height + 7 + 25 * k), l, font=q, fill=(15, 15, 15))
        s = b
    s.save(png, **({"quality": 86} if png.endswith("jpg") else {}))
@tool("st_style", "Hands out the style this project keeps: colours, letters, sizes, movement, the speaker's views, and the shelf of clay things")
def st_style(job, maker):
    K = style(job.run); d = home(job); S = shelf(job.run); from PIL import Image; P = []
    for n, x in S.items():
        f = os.path.join(d, f"thing {n}.jpg"); P.append((f, n))
        if not os.path.isfile(f): v = x["views"].get("front") or next(iter(x["views"].values())); im = Image.open(v["file"]).convert("RGBA"); b = Image.new("RGB", (960, 540), K["page"][0]); im.thumbnail((900, 500)); b.paste(im, ((960 - im.width) // 2, (540 - im.height) // 2), im); b.save(f, quality=85)
    f = os.path.join(d, f"shelf {len(S)}.jpg"); sheet(P, 6, 260, f); R = ref_sheets(K, d); v = K["views"]
    T = (f"THE STYLE, the same in every video of this project (numbers by code; the owner changes them in Style keeper).\nTwo grounds take turns: the STUDIO (near black, the speaker in it) and the PAGE (light grey, nothing but the thing and the words). About {K['page_share'] * 100:.0f} in 100 of the time is page. A picture stays about {K['moment']} s, never under 0.6, seldom over 3.2.\n"
         f"One colour only: blue, {K['accent'][0]} to {K['accent'][1]}, for the ONE word or line that carries the moment. Red {K['warn']} only for a loss. Everything else is grey clay, white cards, dark ink.\nLetters: a narrow plain one for the running words ({K['run'] * 100:.0f}% of the height), a serif for the one big word ({K['key'] * 100:.0f}%), slanted serif for the word that carries a sentence in the studio.\n"
         f"Things come out of a blur, far too large, and settle in {K['settle']} pictures; they are never still: the whole page drifts slowly. A word comes with the voice, grey first.\nThe speaker's views (middle of the head in % from the left and top, height of the head in %): " + ", ".join(f"{n} {a[0]}/{a[1]}, {a[2]}" for n, a in v.items()) + "\n\nTHE SHELF OF CLAY THINGS (use the exact name):\n" + shelf_text(job.run))
    res = {}
    for g in job.gives: res[g] = content("A still a second of the reference: this look is the measure, not its subject." if R else "(the reference's stills are not on this PC any more)", R) if "ref" in g else content(T, [], {"things": len(S)})
    return {**res, "said": f"{len(S)} clay things on the shelf, {sum(x['mine'] for x in S.values())} of them made by this project"}

# ---------- moments and time ----------
HEAD = re.compile(r"^## *Moment (\d+)[ \t]*\|[ \t]*(?:pictures? *\d+ *- *\d+[ \t]*\|[ \t]*)?([^|\n]+?)[ \t]*\|[ \t]*(.+?)[ \t]*$", re.M); ANY = re.compile(r"^## *Moment (\d+)\b.*$", re.M)
GROUNDS = ("page", "studio right", "studio left", "studio centre", "studio wide")
def blocks(t):
    """{number: the text of its block, heading and all}"""
    M = list(ANY.finditer(t or "")); return collections.OrderedDict((int(m[1]), (t[m.start():n.start() if n else len(t)]).strip()) for m, n in zip(M, M[1:] + [None]))
def words_of(job):
    t = next((job.read(x)["text"] for x in job.used if "word@picture" in job.read(x)["text"]), "") or latest(job.run, "seconds"); m = re.search(r"The video has (\d+) pictures", t); L = [w for l in t.splitlines() if l.startswith("Line ") for w in re.findall(r"(\S+)@(\d+)", l)]
    return [(w, int(p)) for w, p in L], int(m[1]) if m else 0
def moments_of(t, Wd, whole):
    """the plan laid on the spoken words -> ([{n, ground, words: [(word, picture)], a, b, text}], what is wrong)"""
    out, bad, i = [], [], 0; B = blocks(t)
    for n, b in B.items():
        m = HEAD.match(b)
        if not m: bad.append(f"Moment {n}: its heading has to be: ## Moment {n} | page | the exact words said in it"); continue
        g = " ".join(m[2].lower().split()); g = "studio right" if g == "studio" else g; w = m[3].strip().strip('"').split(); have = Wd[i:i + len(w)]
        if g not in GROUNDS: bad.append(f"Moment {n}: the ground is one of {', '.join(GROUNDS)}, not \"{m[2]}\""); g = "page"
        if [key(x) for x in w] != [key(x[0]) for x in have]: bad.append(f"Moment {n}: after \"{' '.join(x[0] for x in Wd[max(0, i - 3):i])}\" the script goes on \"{' '.join(x[0] for x in Wd[i:i + 6])}\", but this heading says \"{m[3][:60]}\": every spoken word once, in order, as in the script"); break
        out.append({"n": n, "ground": g, "words": have, "text": b, "a": 1 if not out else max(1, have[0][1] - 2)}); i += len(w)
    if not bad and i < len(Wd): bad.append(f"the words from \"{' '.join(x[0] for x in Wd[i:i + 6])}\" on have no moment")
    for p, q in zip(out, out[1:] + [None]): p["b"] = q["a"] - 1 if q else whole
    return out, bad
def plan_of(job, t=None): Wd, whole = words_of(job); return moments_of(t if t is not None else latest(job.run, "plan"), Wd, whole)[0]
def when(m, on, d=None):
    """a spoken word of the moment -> its picture; None: there is no such word"""
    s = str(on if on is not None else "start").strip(); q = re.match(r"(.+?)(?:#(\d))?$", s); k = key(q[1]) if q else ""
    if k in ("start", "") : return m["a"]
    if k == "end": return max(m["a"], m["b"] - 12)
    if s.lstrip("-").isdigit() and not any(key(w) == k for w, _ in m["words"]): return None
    L = [p for w, p in m["words"] if key(w) == k] or [p for w, p in m["words"] if len(k) > 3 and (key(w).startswith(k) or k.startswith(key(w)) and len(key(w)) > 3)] or ([m["words"][i][1] for i in range(len(m["words"])) if k.startswith(key(m["words"][i][0])) and len(key(m["words"][i][0])) > 0 and k == key(" ".join(w for w, _ in m["words"][i:i + len(s.split())]))])
    return max(m["a"], L[min(len(L), int(q[2] or 1)) - 1] - 1) if L else None
def merge_moments(rid):
    def f(job, out):
        old = job.earlier(rid)
        if not old or rid not in out: return out
        A, B = blocks(old["text"]), blocks(out[rid])
        if not B or not A or set(A) <= set(B): return out
        first = re.search(r"^.*?Received:.*$", out[rid], re.M) or re.search(r"^.*?Received:.*$", old["text"], re.M); A.update({n: b for n, b in B.items()}); said = {}
        for n in sorted(A):                                                    # moments were joined and counted anew: the last ones of the old counting would stand there twice
            m = HEAD.match(A[n])
            if m and len(m[3].split()) > 3 and key(m[3]) == said.get("was"): del A[n]
            elif m: said["was"] = key(m[3])
        return {**out, rid: (first[0].strip() + "\n\n" if first else "") + "\n\n".join(A[n] for n in sorted(A))}
    return f

# ---------- the plan ----------
MERGE["st_plan"] = merge_moments("plan")
def field(b, n): m = re.search(rf"^{n}:[ \t]*(.*)$", b, re.M | re.I); return m[1].strip() if m else ""
def new_things(t): return collections.OrderedDict((m[1].strip().lower().replace(" ", "-"), m[2].strip()) for m in re.finditer(r"\bNEW ([a-z][a-z0-9 -]{1,30}?) *\(([^)]{6,200})\)", t or ""))
@check("st_plan")
def st_plan(job, out):
    t = out.get("plan")
    if t is None: return []
    K = style(job.run); Wd, whole = words_of(job); L, bad = moments_of(t, Wd, whole); S = shelf(job.run); N = new_things(t); used = collections.Counter(); has = {key(n) for n in S} | {key(n) for n in N}
    if bad: return bad[:10]
    for m in L:
        s = (m["b"] - m["a"] + 1) / FPS; b = m["text"]; k = field(b, "key"); T = [x.strip() for x in re.split(r"[;,]", re.sub(r"\([^)]*\)", "", field(b, "things"))) if x.strip() and x.strip().lower() not in ("none", "-", "no")]
        if s < .55: bad.append(f"Moment {m['n']} lasts only {s:.1f} s: join it with its neighbour")
        if s > 3.6: bad.append(f"Moment {m['n']} lasts {s:.1f} s: cut it into two pictures")
        if not field(b, "shows"): bad.append(f"Moment {m['n']} has no line \"shows: ...\"")
        if not k or not any(key(w) in key(k) for w, _ in m["words"]): bad.append(f"Moment {m['n']}: \"key:\" has to be a word spoken in it")
        for x in T:
            x = re.sub(r"^NEW ", "", x); used[key(x)] += 1
            if key(x) not in has and not thing_of(S, x): bad.append(f"Moment {m['n']}: there is no thing \"{x}\" on the shelf. Take one of the shelf by its exact name, or ask for a new one: NEW {x} (how it looks, in 8 to 20 words)")
    pages = sum(m["b"] - m["a"] + 1 for m in L if m["ground"] == "page") / max(1, whole)
    if abs(pages - K["page_share"]) > .2: bad.append(f"{pages * 100:.0f} in 100 of the time is page; this style has about {K['page_share'] * 100:.0f}")
    run = 1
    for p, q in zip(L, L[1:]):
        run = run + 1 if (p["ground"] == "page") == (q["ground"] == "page") else 1
        if run == 4: bad.append(f"Moments {p['n'] - 2} to {q['n']} all have the same ground: let page and studio take turns, at most three in a row")
    if len(N) > 6: bad.append(f"{len(N)} new things are too many: at most 6, use the shelf for the others")
    bare = [m["n"] for m in L if m["ground"] != "page" and re.search(r"nothing|none|no change|^-?$", field(m["text"], "acts"), re.I) and not re.search(r"card|tag|crowd|behind|giant|number|meter|list|badge", field(m["text"], "shows"), re.I)]; st = sum(m["ground"] != "page" for m in L)
    if len(bare) > max(2, .4 * st): bad.append(f"{len(bare)} of {st} studio moments show nothing but the speaker (Moments {', '.join(map(str, bare))}); at most {max(2, int(.4 * st))}. Every sentence that names a thing or a deed gets a page, or a card, a number or a crowd beside or behind him")
    bad += [f"\"{n}\" stands in {c} moments: at most 3" for n, c in used.items() if c > 3]
    return bad[:14]
@finish("st_plan")
def st_plan_done(job, out):
    if "plan" not in out: return out
    Wd, whole = words_of(job); L, bad = moments_of(out["plan"], Wd, whole)
    if bad: return out
    return {**out, "plan": "\n\n".join(f"## Moment {m['n']} | pictures {m['a']}-{m['b']} | {m['ground']} | {' '.join(w for w, _ in m['words'])}\n" + "\n".join(m["text"].splitlines()[1:]).strip() for m in L)}

# ---------- the speaker's place ----------
def view_of(K, L, i):
    """the speaker's view in moment i: [x, y, head height] in %; two moments in a row from the same side: the second one is nearer"""
    g = L[i]["ground"].split()[-1]; x, y, h = (K["views"].get(g) or STYLE["views"].get(g) or [50, 34, 42])[:3]; j = i - 1
    near = sum(1 for k in range(i) if L[k]["ground"] == L[i]["ground"]) % 2; return [x, y + 3 * near, h * (1.14 if near else 1)] if g != "wide" else [x, y, h]
def bust(v):
    """the flat area of a person, head and shoulders down to the lower edge -> (svg path in frame pixels, box of all in %, box of the head in %)"""
    x, y, h = v[0] / 100 * W, v[1] / 100 * H, v[2] / 100 * H; w = h * .74; top = y - h / 2; neck = y + h * .42; sh = w * 1.42; low = H + 60
    p = f"M{x - w * .26:.0f},{neck:.0f} C{x - w * .3:.0f},{neck + h * .2:.0f} {x - sh * .7:.0f},{neck + h * .22:.0f} {x - sh * .93:.0f},{neck + h * .5:.0f} C{x - sh * 1.05:.0f},{neck + h * .8:.0f} {x - sh * 1.08:.0f},{low:.0f} {x - sh * 1.1:.0f},{low:.0f} L{x + sh * 1.1:.0f},{low:.0f} C{x + sh * 1.08:.0f},{low:.0f} {x + sh * 1.05:.0f},{neck + h * .8:.0f} {x + sh * .93:.0f},{neck + h * .5:.0f} C{x + sh * .7:.0f},{neck + h * .22:.0f} {x + w * .3:.0f},{neck + h * .2:.0f} {x + w * .26:.0f},{neck:.0f} Z"
    pc = lambda a, b, c, d: [max(0, round(a / W * 100)), max(0, round(b / H * 100)), min(100, round(c / W * 100)), min(100, round(d / H * 100))]
    return p, (x, y, w / 2, h / 2), pc(x - sh, top, x + sh, H), pc(x - w / 2, top, x + w / 2, y + h / 2)
def where(b): return f"x{b[0]}-{b[2]} y{b[1]}-{b[3]}"
@tool("st_speaker", "Says where the speaker stands in every moment of the plan: the size and place the reference shows him in, kept free as a flat area")
def st_speaker(job, maker):
    K = style(job.run); L = plan_of(job); out = ["CHANGE LOG of the speaker's place (numbers by code; x from the left, y from the top, in % of the picture)"]
    for i, m in enumerate(L):
        if m["ground"] == "page": out.append(f"Moment {m['n']} | {m['a']}-{m['b']} | (page: he is not in it)"); continue
        _, _, a, h = bust(view_of(K, L, i)); out.append(f"Moment {m['n']} | {m['a']}-{m['b']} | speaker {where(a)} | speaker's head {where(h)}")
    return give(job, "\n".join(out), said=f"he stands in {sum(m['ground'] != 'page' for m in L)} of {len(L)} moments")

# ---------- new clay things ----------
FORMS = {"box": ("at", "size"), "ball": ("at", "r"), "egg": ("at", "r"), "cyl": ("at", "r", "h"), "cone": ("at", "r1", "r2", "h"), "cap": ("a", "b", "r"), "ring": ("at", "r", "tube"), "dome": ("at", "r", "d")}
def no_new_things(job):
    """nothing to make, nothing to look at: then no model is asked"""
    if "object_pics" in job.used:
        F = job.read("object_pics").get("files") or []; was = job.was("object_pics") if job.mode else None; return "Nothing new was made." if not F else "The things are as they were." if was and set(F) <= set(was.get("files") or []) else ""
    want = {key(n) for n in new_things(latest(job.run, "plan"))}; O = {key(n) for n in objects_of((job.earlier("objects") or {}).get("text") or "")}; old = {key(n) for n, x in shelf(job.run).items() if x["mine"]}
    return "Every thing of this video stands on the shelf: nothing new is needed." if want <= O or want <= old else ""
def objects_of(t):
    """## Object name | what it is, then one JSON form on each line -> {name: (what, [forms], [faults])}"""
    out = collections.OrderedDict(); M = list(re.finditer(r"^## *Object ([^|\n]+?)(?: *\| *(.+?))? *$", t or "", re.M))
    for m, n in zip(M, M[1:] + [None]):
        R, bad = rows_json(t[m.end():n.start() if n else len(t)]); F = []
        for k, o in enumerate(R, 1):
            p = o.get("p"); lack = [f for f in FORMS.get(p, ()) if o.get(f) is None]; three = [f for f in ("at", "a", "b", "size", "rot") if f in o and not (isinstance(o[f], list) and len(o[f]) == 3 and all(isinstance(v, (int, float)) for v in o[f]))]
            if p not in FORMS: bad.append(f"form {k}: there is no \"{p}\"; there are {', '.join(FORMS)}")
            elif lack: bad.append(f"form {k} ({p}) lacks {', '.join(lack)}")
            elif three or p == "egg" and not isinstance(o["r"], list): bad.append(f"form {k} ({p}): {', '.join(three) or 'r'} has to be three numbers")
            else: F.append({q: v for q, v in o.items() if q not in ("why", "part", "note")})
        out[m[1].strip().lower().replace(" ", "-")] = ((m[2] or "").strip(), F, bad)
    return out
def merge_objects(job, out):
    old = job.earlier("objects")
    if not old or "objects" not in out: return out
    cut = lambda t: {re.match(r"## *Object ([^|\n]+)", b)[1].strip().lower().replace(" ", "-"): b.strip() for b in re.split(r"\n(?=## *Object )", "\n" + (t or "")) if re.match(r"## *Object ", b)}
    A, B = cut(old["text"]), cut(out["objects"]); return out if not A or not B else {**out, "objects": "\n\n".join({**A, **B}.values())}
MERGE["st_objects"] = merge_objects
def clay():
    if CLAY not in sys.path: sys.path.append(CLAY)
    import clay as C; return C
@check("st_objects")
def st_objects(job, out):
    t = out.get("objects")
    if t is None: return []
    want = new_things(latest(job.run, "plan")); O = objects_of(t); bad = []
    if not want: return []
    for n, about in want.items():
        o = next((o for q, o in O.items() if key(q) == key(n)), None)
        if not o: bad.append(f"the plan wants \"{n}\" ({about}), and you did not give it: ## Object {n} | what it is"); continue
        what, F, faults = o; bad += [f"{n}: {x}" for x in faults[:4]]
        if not faults and not 5 <= len(F) <= 60: bad.append(f"{n} has {len(F)} forms: 5 to 60")
        if F and not faults:
            lo, hi = clay().bbox(F)
            if lo[1] < -.06 or lo[1] > .3: bad.append(f"{n} does not stand on the ground: its lowest point is at {lo[1]:.2f}, it should be 0")
            if max(hi[i] - lo[i] for i in range(3)) < .3: bad.append(f"{n} is tiny ({max(hi[i] - lo[i] for i in range(3)):.2f}): give it a size between 1 and 2")
    return bad[:12]
@tool("st_things", "Draws the clay things this video lacks from their forms, in the project's one material and light, and keeps them on its shelf")
def st_things(job, maker):
    t = next((job.read(x)["text"] for x in job.used if re.search(r"^## *Object ", job.read(x)["text"], re.M)), ""); O = objects_of(t); d = kept(job.run); files, rows = [], []
    if not O: return give(job, "Nothing new was needed: every thing of this video stood on the shelf.", said="nothing new")
    os.makedirs(d, exist_ok=True); C = clay()
    for n, (what, F, faults) in O.items():
        if not F: rows.append(f"- {n}: could not be drawn ({'; '.join(faults[:2])})"); continue
        n = re.sub(r"[^a-z0-9-]", "", n); h = safe_hash(F); jf = os.path.join(d, n + ".json"); had = safe.read_json(jf) or {}; V = {}; stem = n
        if had and had.get("hash") != h and had.get("video") != job.run.name: stem = f"{n} @{os.path.basename(str(job.run.name))}"; jf = os.path.join(d, stem + ".json"); had = safe.read_json(jf) or {}
        if had.get("hash") != h:
            for view, yaw, pitch in (("front", 14, 10), ("turned", 38, 14)):
                j, info = C.build({"models": {"a": F}, "place": [["a", [0, 0, 0], 0, 1]]}, yaw, pitch, 1024); j["out"] = os.path.join(d, f"{stem}{'' if view == 'front' else '-turned'}.png"); q = os.path.join(home(job, "things"), f"{n} {view}.json"); safe.write_json(q, j); job.tell(f"Draws {n}")
                with safe.heavy("drawing a clay thing", sort="stills"): r = programs.run(["node", os.path.join(CLAY, "render.mjs"), q], 300, "drawing " + n)
                if r.returncode: raise Broke(f"{n} could not be drawn: {(r.stderr or '')[-400:]}")
                V[view] = {"picture": [info["W"], info["H"]], "object": info["object"], "file": os.path.basename(j["out"])}
            safe.write_json(jf, {"what": what or new_things(latest(job.run, "plan")).get(n, n), "hash": h, "views": V, "video": job.run.name})
        f = os.path.join(home(job, "things"), f"{n} {h}.jpg"); files.append(f); rows.append(f"- {n}: {what}")
        if not os.path.isfile(f):
            from PIL import Image
            P = []
            for v in (safe.read_json(jf))["views"].values(): im = Image.open(os.path.join(d, v["file"])).convert("RGBA"); b = Image.new("RGB", (960, 540), (226, 226, 228)); im.thumbnail((940, 520)); b.paste(im, ((960 - im.width) // 2, (540 - im.height) // 2), im); q = f + f".{len(P)}.jpg"; b.save(q, quality=88); P.append((q, "from the front" if not P else "turned"))
            sheet(P, 2, 640, f); [os.remove(p) for p, _ in P]
    return give(job, "NEW CLAY THINGS, now on the project's shelf; use them by these exact names:\n" + "\n".join(rows), files, None, f"{len(files)} new things drawn")
def safe_hash(x): import hashlib; return hashlib.sha1(json.dumps(x, sort_keys=True).encode()).hexdigest()[:10]

# ---------- the scene: what the agents wrote -> boxes with keys (engine/studio_page.js) ----------
ADDS = {"thing": ("thing", "at", "h"), "many": ("thing", "count", "form", "at", "w", "h"), "list": ("lines", "at", "w"), "badge": ("name", "at", "h"), "meter": ("title", "from", "to", "at", "w"), "number": ("from", "to", "at", "h"), "bars": ("bars", "at", "w", "h"), "hub": ("labels", "at", "w", "h"),
        "chain": ("steps", "at", "w"), "line": ("from", "to"), "scribble": ("at", "h"), "phone": ("at", "h"), "bubble": ("text", "at"), "tag": ("text", "at"), "clock": ("at", "h")}
FORMS_MANY = ("row", "grid", "crowd", "pile", "ring", "eight", "stairs"); COMES = ("big", "left", "right", "top", "bottom", "small", "stand")
DOES = {"move": ("to",), "grow": ("k",), "shrink": ("k",), "shake": (), "tilt": ("deg",), "fall": (), "fly": ("to",), "go": (), "swap": ("thing",), "tick": ("line",), "cross": (), "ring": (), "squash": (), "pulse": (), "dim": (), "turn": (), "jump": (), "land": ()}
def V_(keys, f):
    if f <= keys[0][0]: return keys[0][1]
    for (a, u, *_), (b, v, *e) in zip(keys, keys[1:]):
        if f <= b: t = (f - a) / max(1, b - a); t = 1 - (1 - t) ** 3; return u + (v - u) * t
    return keys[-1][1]
def turned(w, h, deg):
    """how much room a box takes when it is turned"""
    a = math.radians(deg); c, s = abs(math.cos(a)), abs(math.sin(a)); return w * c + h * s, w * s + h * c
class Node(dict):
    """one box of the page. w, h: its size in pixels, for the logs"""
    def key_(self, p, f, v, e="out"):
        K = self["keys"].setdefault(p, []); d = {"o": 1, "s": 1, "sx": 1, "sy": 1}.get(p, 0)
        if not K: K.append([1, d])
        K[:] = [k for k in K if k[0] < f] or [[max(0, f - 1), K[0][1]]]; K.append([round(f), v, e]); return self
    def hold(self, p, f): K = self["keys"].get(p); return self.key_(p, f, V_(K, f) if K else {"o": 1, "s": 1, "sx": 1, "sy": 1}.get(p, 0), "line")
    def go(self, p, f, dur, v, e="out"): self.hold(p, f); return self.key_(p, f + max(1, dur), v, e)
    def box(self, f):
        K = self["keys"]; g = lambda p, d: V_(K[p], f) if p in K else d; s = g("s", 1); w, h = self["w"] * s * abs(g("sx", 1)), self["h"] * s * abs(g("sy", 1)); w, h = turned(w, h, g("r", 0)); x, y = g("x", 0), g("y", 0); return [round((x - w / 2) / W * 100), round((y - h / 2) / H * 100), round((x + w / 2) / W * 100), round((y + h / 2) / H * 100)]
def node(id, m, x, y, w, h, html_, a, b, z=10, **k): return Node(id=id, m=m, html=html_, a=a, b=b, z=z, w=w, h=h, name=k.pop("name", id), keys={"x": [[1, x]], "y": [[1, y]]}, **k)
def enters(n, f, how, K):
    """how a thing comes: out of a blur and far too large, as in the reference, or from a side"""
    s = int(K["settle"]); x, y = n["keys"]["x"][0][1], n["keys"]["y"][0][1]; n["a"] = f; n["keys"]["o"] = [[f, 0], [f + 3, 1, "line"]]
    if how == "stand": n["keys"]["o"] = [[f, 1]]; return n
    n["keys"]["bl"] = [[f, K["blur"] if how == "big" else K["blur"] * .5], [f + s, 0, "out"]]
    if how == "big": n["keys"]["s"] = [[f, K["from"]], [f + s, 1, "hard"]]
    elif how == "small": n["keys"]["s"] = [[f, .25], [f + s, 1, "back"]]
    elif how in ("left", "right"): n["keys"]["x"] = [[f, x + (-1 if how == "left" else 1) * W * .55], [f + s + 2, x, "hard"]]
    elif how == "top": n["keys"]["y"] = [[f, y - H * .9], [f + s, y, "in"]]; n["keys"]["bl"] = [[f, K["blur"] * .4], [f + s, 0, "line"]]; n["keys"]["sy"] = [[f + s, 1], [f + s + 3, .93], [f + s + 8, 1, "back"]]
    elif how == "bottom": n["keys"]["y"] = [[f, y + H * .8], [f + s + 2, y, "hard"]]
    return n
CARD = "background:#fff;border-radius:18px;box-shadow:0 14px 34px rgba(20,20,40,.18),0 2px 5px rgba(20,20,40,.12);"
DARK = "background:#1A1B20;border-radius:20px;box-shadow:0 18px 50px rgba(0,0,0,.6),inset 0 0 0 1px rgba(255,255,255,.08);"
def url(f): return "file:///" + os.path.abspath(f).replace("\\", "/").replace("#", "%23").replace("?", "%3F").replace("'", "%27")
def picture(S, name, h, view="front"):
    """a clay thing h pixels high -> (html, width, height); its shadow lies outside the box"""
    x = S[thing_of(S, name)]; v = x["views"].get(view) or next(iter(x["views"].values())); a, b, c, d = v["object"]; k = h / max(1, d - b); w = (c - a) * k; return f'<div style="width:{w:.0f}px;height:{h:.0f}px;position:relative"><img src="{url(v["file"])}" style="position:absolute;left:{-a * k:.1f}px;top:{-b * k:.1f}px;width:{v["picture"][0] * k:.1f}px;height:{v["picture"][1] * k:.1f}px"></div>', w, h
def spots(form, n, w, h, tall):
    """where n copies stand -> [(x, y, scale)] from the middle; the nearer ones lower and larger"""
    out = []; r = np.random.default_rng(7)
    if form == "row": out = [((i - (n - 1) / 2) * w / max(1, n), 0, 1) for i in range(n)]
    elif form == "ring": out = [(w / 2 * math.sin(2 * math.pi * i / n), -h / 2 * math.cos(2 * math.pi * i / n), .85 - .15 * math.cos(2 * math.pi * i / n)) for i in range(n)]
    elif form == "eight": out = [(w / 2 * math.sin(t), h / 2 * math.sin(2 * t), 1) for t in (2 * math.pi * i / n for i in range(n))]
    elif form == "stairs": out = [((i - (n - 1) / 2) * w / max(1, n), h / 2 - (i + .5) * h / n, 1) for i in range(n)]
    elif form == "pile":
        rows = max(1, round((math.sqrt(8 * n + 1) - 1) / 2)); i = 0
        for q in range(rows, 0, -1):
            for c in range(q):
                if i < n: out.append(((c - (q - 1) / 2) * w / rows + float(r.uniform(-.06, .06)) * w / rows, h / 2 - (rows - q + .5) * h / rows, 1)); i += 1
    else:
        c = max(1, round(math.sqrt(n * w / max(1, h) * .55))); rows = math.ceil(n / c)
        for i in range(n): y = i // c; m = min(c, n - y * c); p = (y + .5) / rows; j = r.uniform(-.28, .28, 2) if form == "crowd" else (0, 0); s = .72 + .5 * p; out.append((((i % c) - (m - 1) / 2 + (.5 if form == "crowd" and y % 2 else 0) + float(j[0])) * w / c * s, (p - .5 + float(j[1]) / rows) * h, s))
    return sorted(out, key=lambda q: q[1])
def pc(at, d=(50, 50)):
    try: return float(at[0]) / 100 * W, float(at[1]) / 100 * H
    except (TypeError, ValueError, IndexError): return d[0] / 100 * W, d[1] / 100 * H
def build_add(o, m, k, K, S, page, bad, get):
    """one "add" of the Animator -> its boxes"""
    d, mi = o["add"], m["i"]; f = when(m, o.get("on")); say = lambda t: bad.append(f"Moment {m['n']}, {o.get('id') or d}: {t}")
    if f is None: say(f"\"{o.get('on')}\" is not spoken in this moment; its words are: {' '.join(w for w, _ in m['words'])}"); f = m["a"]
    i = str(o.get("id") or d); u = f"m{m['n']}_{key(i)}"; x, y = pc(o.get("at")); h = num(o.get("h"), 40) / 100 * H; w = num(o.get("w"), 40) / 100 * W; b = m["b"]; ink = K["ink"] if page else "#FFFFFF"; card = CARD if page else DARK; how = o.get("comes") if o.get("comes") in COMES else ("stand" if f <= m["a"] and page else "big"); z = 12 + k; A, B = K["accent"]; back = bool(o.get("behind")); out = []
    if back: z = 3
    N = lambda html_, w_, h_, **q: out.append(node(u, mi, x, y, w_, h_, html_, f, b, z, name=i, sort=d, **q)) or out[-1]
    sub = lambda id_, dx, dy, w_, h_, html_, a, **q: out.append(node(f"{u}_{id_}", mi, dx, dy, w_, h_, html_, a, b, 1, parent=u, name=f"{i} {id_}", sort="part", **q)) or out[-1]
    if d in ("thing", "many") and not thing_of(S, o.get("thing")): say(f"there is no thing \"{o.get('thing')}\" on the shelf"); return []
    if d == "thing": t, w_, h_ = picture(S, o["thing"], h, o.get("view", "front")); N(t, w_, h_); out[0].update(thing=o["thing"], view=o.get("view", "front"), css="" if page else "filter:brightness(.62)")
    elif d == "many":
        n = int(max(2, min(240, num(o.get("count"), 6)))); F = o.get("form") if o.get("form") in FORMS_MANY else "crowd"; till = when(m, o.get("until")) if o.get("until") else None; till = max(f + 6, till or min(b - 8, f + 24)); q = num(o.get("size")) / 100 * H
        if not q:
            _, a1, h1 = picture(S, o["thing"], 100); r = a1 / 100; q = {"row": min(h, w / n / r * .92), "ring": min(h * .3, w * .22 / r), "eight": min(h * .2, 3.4 * (w + h) / n / max(.5, r)), "stairs": min(h / n * 1.5, w / n / r), "pile": h / max(1, round((math.sqrt(8 * n + 1) - 1) / 2)) * 1.25}.get(F, 1.5 * math.sqrt(w * h / n / max(.4, r)) * .62)
        t, w1, h1 = picture(S, o["thing"], q); N("", w, h); out[0]["group"] = True
        for j, (dx, dy, s) in enumerate(spots(F, n, w - w1 * .6, h - h1 * .6, q)): c = sub(j, dx, dy, w1, h1, t, f + round((till - f) * (j if F != "crowd" else j) / n)); c["keys"]["s"] = [[c["a"], .3 * s], [c["a"] + 6, s, "back"]]; c["keys"]["o"] = [[c["a"], 0], [c["a"] + 3, 1]]; c["z"] = j; c["css"] = "" if page else "filter:brightness(.5)"
        out[0]["w"], out[0]["h"] = w, h
        if how == "big": how = "stand"
    elif d == "list":
        L = [str(t) for t in o["lines"]][:7]; s = min(58, max(30, w / max(1, max(text_w(t, 1) for t in L)) * .76)); rh = s * 1.95; N("", w, rh * len(L) * 1.12)
        for j, t in enumerate(L):
            c = sub(f"line{j + 1}", 0, (j - (len(L) - 1) / 2) * rh * 1.12, w, rh, f'<div style="{card}width:{w:.0f}px;height:{rh:.0f}px;position:relative"><div style="position:absolute;left:{rh * .26:.0f}px;top:{rh * .23:.0f}px;width:{rh * .54:.0f}px;height:{rh * .54:.0f}px;border-radius:50%;background:{"#DCDCE1" if page else "#3A3B44"}"></div><div style="{font_css("run", s, ink)}position:absolute;left:{rh * 1.05:.0f}px;top:{(rh - s * 1.12) / 2:.0f}px">{esc(t)}</div></div>', f + 3 * j, words=t); c["keys"]["o"] = [[c["a"], 0], [c["a"] + 5, 1]]; c["keys"]["bl"] = [[c["a"], 14], [c["a"] + 7, 0]]; c["keys"]["y"] = [[c["a"], c["keys"]["y"][0][1] - 40], [c["a"] + 8, c["keys"]["y"][0][1], "hard"]]; c["rh"], c["lw"] = rh, w
        how = "stand"
    elif d == "badge":
        w = h * .92; s = min(h * .15, w * .84 / max(1, text_w(o["name"], 1, "key"))); face = f'<div style="position:absolute;left:{w * .39:.0f}px;top:{h * .23:.0f}px;width:{w * .22:.0f}px;height:{w * .22:.0f}px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#B9B9BD,#66666B)"></div><div style="position:absolute;left:{w * .31:.0f}px;top:{h * .45:.0f}px;width:{w * .38:.0f}px;height:{h * .2:.0f}px;border-radius:{w * .16:.0f}px {w * .16:.0f}px 0 0;background:linear-gradient(135deg,#ABABAF,#5E5E63)"></div>'
        if o.get("thing") and thing_of(S, o["thing"]): t, w1, h1 = picture(S, o["thing"], h * .46); face = f'<div style="position:absolute;left:{(w - w1) / 2:.0f}px;top:{h * .17:.0f}px">{t}</div>'
        N(f'<div style="{CARD}width:{w:.0f}px;height:{h:.0f}px;position:relative;overflow:hidden"><div style="position:absolute;left:{w * .41:.0f}px;top:{h * .06:.0f}px;width:{w * .18:.0f}px;height:{h * .035:.0f}px;border-radius:9px;background:#C9C9CE"></div>{face}<div style="position:absolute;left:0;top:{h * .65:.0f}px;width:100%;height:{max(4, h * .014):.0f}px;background:{B}"></div><div style="{font_css("key", s, A)}position:absolute;left:0;width:100%;text-align:center;top:{h * .74:.0f}px">{esc(o["name"])}</div></div>', w, h); out[0]["keys"]["r"] = [[f, -9], [f + 16, -2.5]]; out[0]["words"] = str(o["name"])
    elif d in ("meter", "number"):
        a, e = num(o.get("from")), num(o.get("to")); till = max(f + 8, (when(m, o.get("until")) if o.get("until") else None) or min(b - 8, f + 30)); pre, suf = str(o.get("before") or ""), re.sub(r"^(?=[A-Za-z]{1,12}\b)(?!x\b)", " ", str(o.get("unit") or "")); wide = max(len(f"{pre}{int(v):,}{suf}") and text_w(f"{pre}{int(v):,}{suf}", 1, "key") for v in (a, e)); col = K["warn"] if e < a else B
        if d == "meter": s = min(120, w * .82 / wide); h = s * 2.75; top = max(abs(a), abs(e), num(o.get("full")), 1); N(f'<div style="{card}width:{w:.0f}px;height:{h:.0f}px;position:relative"><div style="{font_css("run", s * .36, "#8A8A92")}position:absolute;left:{w * .08:.0f}px;top:{h * .1:.0f}px">{esc(o["title"])}</div><div data-num style="{font_css("key", s, ink)}position:absolute;left:{w * .08:.0f}px;top:{h * .27:.0f}px"></div><div style="position:absolute;left:{w * .08:.0f}px;top:{h * .78:.0f}px;width:{w * .84:.0f}px;height:9px;border-radius:5px;background:{"#DADADF" if page else "#3A3B44"}"><div data-bar style="height:9px;border-radius:5px;background:{col}"></div></div></div>', w, h, pre=pre, suf=suf, words=str(o["title"])); out[0]["keys"]["bar"] = [[f, abs(a) / top], [till, abs(e) / top, "both"]]
        else: s = min(h * .95, W * .9 / wide); N(f'<div data-num style="{font_css("key", s, A, grad(K))}"></div>', wide * s, s * 1.05, pre=pre, suf=suf, words=f"{pre}{int(e):,}{suf}")
        out[0]["keys"]["num"] = [[f, a], [till, e, "both"]]
    elif d == "bars":
        L = [(str(q[0]), num(q[1])) for q in o["bars"] if isinstance(q, list) and len(q) > 1][:7] or [("", 1)]; top = max(v for _, v in L) or 1; bw = w / len(L); st = str(o.get("stress") or ""); N(f'<div style="width:{w:.0f}px;height:{h:.0f}px;position:relative"><div style="position:absolute;left:0;right:0;bottom:{h * .14:.0f}px;height:4px;background:#9C9CA2"></div></div>', w, h)
        for j, (t, v) in enumerate(L):
            hh = max(8, h * .72 * v / top); blue = key(t) == key(st); s = min(34, bw * .92 / max(1, text_w(t, 1))); col = f"linear-gradient(90deg,{A},{B})" if blue else "linear-gradient(90deg,#B4B4B8 0%,#98989D 45%,#77777C 100%)"; c = sub(f"bar{j + 1}", (j - (len(L) - 1) / 2) * bw, h / 2 - h * .14 - hh / 2, bw * .6, hh, f'<div style="width:{bw * .6:.0f}px;height:{hh:.0f}px;border-radius:9px 9px 0 0;background:{col};box-shadow:12px 6px 22px rgba(0,0,0,.16)"></div>', f + 3 * j); y1 = c["keys"]["y"][0][1]; c["keys"].update(sy=[[c["a"], .02], [c["a"] + 13, 1, "back"]], y=[[c["a"], y1 + hh / 2], [c["a"] + 13, y1, "back"]]); sub(f"label{j + 1}", (j - (len(L) - 1) / 2) * bw, h / 2 - h * .06, bw, s, f'<div style="{font_css("run", s, ink)}">{esc(t)}</div>', f + 3 * j, words=t)
        how = "stand"
    elif d == "hub":
        L = [str(t) for t in o["labels"]][:6]; s = 40; mid, _ = get(o.get("around")), 0; cx, cy = ((mid["keys"]["x"][-1][1], mid["keys"]["y"][-1][1]) if mid else (x, y)); N("", w, h); out[0]["keys"]["x"], out[0]["keys"]["y"] = [[1, cx]], [[1, cy]]; out[0]["group"] = True; till = max(f + 5 * len(L), (when(m, o.get("until")) if o.get("until") else None) or 0)
        for j, t in enumerate(L):
            left = j < math.ceil(len(L) / 2); q = math.ceil(len(L) / 2) if left else len(L) // 2; r = j if left else j - math.ceil(len(L) / 2); sw = text_w(t, s) + 56; dx = (-1 if left else 1) * (w / 2 - sw / 2); dy = (r - (q - 1) / 2) * h / max(1, q); a = f + round((till - f) * j / len(L)); x1 = dx + (sw / 2 if left else -sw / 2); x0 = (-1 if left else 1) * (mid["w"] * .36 if mid else 40)
            c = sub(f"curve{j + 1}", 0, 0, w, h, f'<svg width="{w:.0f}" height="{h:.0f}" style="overflow:visible"><path data-draw d="M{w / 2 + x0:.0f},{h / 2:.0f} C{w / 2 + (x0 + x1) / 2:.0f},{h / 2:.0f} {w / 2 + (x0 + x1) / 2:.0f},{h / 2 + dy:.0f} {w / 2 + x1:.0f},{h / 2 + dy:.0f}" fill="none" stroke="{B}" stroke-width="5"/></svg>', a); c["keys"]["part"] = [[a, 0], [a + 9, 1]]; c["quiet"] = True; e = sub(f"label{j + 1}", dx, dy, sw, s * 1.9, f'<div style="{card}width:{sw:.0f}px;height:{s * 1.9:.0f}px;display:flex;align-items:center;justify-content:center;{font_css("run", s, ink)}">{esc(t)}</div>', a + 4, words=t); e["keys"]["o"] = [[a + 4, 0], [a + 9, 1]]; e["keys"]["s"] = [[a + 4, .8], [a + 11, 1, "back"]]
        how = "stand"
    elif d == "chain":
        L = [q if isinstance(q, dict) else {"text": str(q)} for q in o["steps"]][:5]; n = len(L); ch = num(o.get("h"), 34) / 100 * H; N("", w, ch); out[0]["group"] = True; till = max(f + 8 * n, (when(m, o.get("until")) if o.get("until") else None) or 0); gap = w / n
        c = sub("line", 0, -ch * .08, w - gap * .5, 8, f'<svg width="{w - gap * .5:.0f}" height="8" style="overflow:visible"><path data-draw d="M0,4 L{w - gap * .5:.0f},4" stroke="{B}" stroke-width="6" fill="none"/></svg>', f); c["keys"]["part"] = [[f, 0], [till, 1, "both"]]; c["quiet"] = True
        for j, q in enumerate(L):
            a = f + round((till - f) * j / n); t = str(q.get("text") or ""); dx = (j - (n - 1) / 2) * gap
            if q.get("thing") and thing_of(S, q["thing"]): _, w0, _ = picture(S, q["thing"], 100); p, w1, h1 = picture(S, q["thing"], min(ch * .74, gap * .8 / max(.01, w0 / 100)))
            else: w1 = h1 = min(ch * .5, gap * .5); p = f'<div style="{card}width:{w1:.0f}px;height:{h1:.0f}px;display:flex;align-items:center;justify-content:center;{font_css("key", h1 * .6, A)}">{j + 1}</div>'
            e = sub(f"step{j + 1}", dx, -ch * .08, w1, h1, p, a); e["keys"]["o"] = [[a, 0], [a + 4, 1]]; e["keys"]["s"] = [[a, 1.6], [a + 9, 1, "hard"]]; e["keys"]["bl"] = [[a, 16], [a + 8, 0]]; s = min(42, gap * .95 / max(1, text_w(t, 1)))
            if t: sub(f"label{j + 1}", dx, ch * .44, text_w(t, s), s, f'<div style="{font_css("run", s, ink)}">{esc(t)}</div>', a + 3, words=t)
        how = "stand"
    elif d == "line":
        P, Q = get(o.get("from")), get(o.get("to")); 
        if not P or not Q: say("\"from\" and \"to\" have to be ids of things in this moment"); return []
        px, py, qx, qy = P["keys"]["x"][-1][1], P["keys"]["y"][-1][1], Q["keys"]["x"][-1][1], Q["keys"]["y"][-1][1]; s = 1 if qx >= px else -1; px += s * (P["w"] / 2 + 14); qx -= s * (Q["w"] / 2 + 26); x, y = (px + qx) / 2, (py + qy) / 2; w, h = abs(qx - px), max(20, abs(qy - py)); x0, y0, x1, y1 = px - x + w / 2, py - y + h / 2, qx - x + w / 2, qy - y + h / 2; till = max(f + 8, (when(m, o.get("until")) if o.get("until") else None) or f + 14)
        N(f'<svg width="{w:.0f}" height="{h:.0f}" style="overflow:visible"><path data-draw d="M{x0:.0f},{y0:.0f} C{(x0 + x1) / 2:.0f},{y0:.0f} {(x0 + x1) / 2:.0f},{y1:.0f} {x1:.0f},{y1:.0f}" stroke="{B}" stroke-width="7" fill="none"/>' + (f'<path data-draw d="M{x1 - s * 26:.0f},{y1 - 22:.0f} L{x1:.0f},{y1:.0f} L{x1 - s * 26:.0f},{y1 + 22:.0f}" stroke="{B}" stroke-width="7" fill="none"/>' if o.get("arrow", True) else "") + "</svg>", w, h, quiet=True); out[0]["keys"]["part"] = [[f, 0], [till, 1, "both"]]; how = "stand"
    elif d == "scribble":
        r = np.random.default_rng(len(m["words"]) + 3); w = h * 1.12; P = [(w / 2 + w * .46 * math.cos(t * 2.9) * float(r.uniform(.6, 1)), h / 2 + h * .46 * math.sin(t * 2.1 + .6) * float(r.uniform(.6, 1))) for t in np.linspace(0, 6 * math.pi, 34)]; p = f"M{P[0][0]:.0f},{P[0][1]:.0f} " + " ".join(f"Q{P[j][0]:.0f},{P[j][1]:.0f} {(P[j][0] + P[j + 1][0]) / 2:.0f},{(P[j][1] + P[j + 1][1]) / 2:.0f}" for j in range(1, 33)); N(f'<svg width="{w:.0f}" height="{h:.0f}" style="overflow:visible"><path data-draw d="{p}" stroke="{ink}" stroke-width="6" fill="none" stroke-linecap="round"/></svg>', w, h); out[0]["keys"]["part"] = [[f, 0], [f + 20, 1, "both"]]; how = "stand"
    elif d == "phone":
        w = h * .485; inner = ""; T = [str(t) for t in o.get("lines") or []][:6]
        if o.get("thing") and thing_of(S, o["thing"]): _, w0, _ = picture(S, o["thing"], 100); t, w1, h1 = picture(S, o["thing"], min(h * .5, w * .74 / max(.01, w0 / 100))); inner = f'<div style="position:absolute;left:{(w - w1) / 2:.0f}px;top:{(h * (.42 if T else .5)) - h1 / 2:.0f}px">{t}</div>'
        N(f'<div style="width:{w:.0f}px;height:{h:.0f}px;border-radius:{w * .14:.0f}px;background:#0E0F12;position:relative;box-shadow:0 26px 60px rgba(10,10,30,.34),inset 0 0 0 3px #3B3C42"><div style="position:absolute;inset:{w * .035:.0f}px;border-radius:{w * .11:.0f}px;background:linear-gradient(#EDEDF0,#D3D3D8);overflow:hidden"><div style="position:absolute;left:{-w * .035:.0f}px;top:{-w * .035:.0f}px">{inner}</div></div><div style="position:absolute;left:{w * .35:.0f}px;top:{h * .03:.0f}px;width:{w * .3:.0f}px;height:{h * .026:.0f}px;border-radius:20px;background:#0E0F12"></div></div>', w, h)
        for j, t in enumerate(T): s = min(h * .042, w * .74 / max(1, text_w(t, 1))); a = f + 6 + 6 * j; c = sub(f"line{j + 1}", 0, h * ((-.3 if not inner else .16) + j * .115), w * .84, s * 2, f'<div style="{CARD}width:{w * .84:.0f}px;height:{s * 2.1:.0f}px;display:flex;align-items:center;padding-left:{w * .05:.0f}px;box-sizing:border-box;{font_css("run", s, K["ink"])}">{esc(t)}</div>', a, words=t); c["keys"]["s"] = [[a, .7], [a + 7, 1, "back"]]; c["keys"]["o"] = [[a, 0], [a + 4, 1]]
    elif d in ("bubble", "tag"):
        s = 74 if d == "tag" else 62; w = text_w(o["text"], s) + (36 if d == "tag" else 76); h = s * (1.4 if d == "tag" else 1.9); N(f'<div style="{"background:#fff;" if d == "tag" else CARD + "border-radius:40px;"}width:{w:.0f}px;height:{h:.0f}px;display:flex;align-items:center;justify-content:center;{font_css("run", s, "#0E0E12")}">{esc(o["text"])}</div>', w, h, words=str(o["text"])); how = "small" if not o.get("comes") else how
    elif d == "clock":
        w = h; r = h / 2; a0, a1 = num(o.get("from_hour"), 7), num(o.get("to_hour"), num(o.get("from_hour"), 7) + 1); till = max(f + 10, (when(m, o.get("until")) if o.get("until") else None) or b - 6); N(f'<div style="width:{h:.0f}px;height:{h:.0f}px;border-radius:50%;background:radial-gradient(circle at 38% 30%,#FFFFFF,#D9D9DD);box-shadow:0 22px 46px rgba(10,10,30,.25),inset 0 0 0 {h * .05:.0f}px #8E8E94"></div>' + "".join(f'<div style="position:absolute;left:{r + math.sin(q * math.pi / 6) * r * .74 - 4:.0f}px;top:{r - math.cos(q * math.pi / 6) * r * .74 - 4:.0f}px;width:8px;height:8px;border-radius:50%;background:#77777C"></div>' for q in range(12)), h, h)
        for nm, ln, wd, turns, col in (("hour", .42, .055, 30, K["ink"]), ("minute", .64, .035, 360, B)): c = sub(nm, 0, 0, h, h, f'<div style="width:{h:.0f}px;height:{h:.0f}px;position:relative"><div style="position:absolute;left:{r - r * wd / 2:.0f}px;top:{r - r * ln:.0f}px;width:{r * wd:.0f}px;height:{r * ln:.0f}px;border-radius:9px;background:{col}"></div></div>', f); c["keys"]["r"] = [[f, a0 * turns % 3600], [till, a0 * turns % 3600 + (a1 - a0) * turns, "both"]]; c["quiet"] = True
    rel = next((q for q in RELATE if o.get(q)), None); base = get(o[rel]) if rel else None
    if rel and not base: say(f"\"{rel}\": nothing before it in this moment has the id \"{o[rel]}\"")
    if out and base: X, Y = beside(rel, base, out[0]["w"], out[0]["h"], x if o.get("at") else None); out[0]["keys"]["x"], out[0]["keys"]["y"] = [[1, X]], [[1, Y]]; out[0]["onto"] = base["name"]; out[0]["z"] = base["z"] + (-1 if rel == "under" else 1)
    if out and not base and d == "thing" and out[0]["h"] < H * .93 and out[0]["keys"]["y"][0][1] < H: Y = out[0]["keys"]["y"][0][1]; out[0]["keys"]["y"] = [[1, min(max(Y, out[0]["h"] / 2 + H * .02), H * .93 - out[0]["h"] / 2)]]      # whole inside the picture, whatever the agent guessed
    if out:
        if how != "stand" or not page: enters(out[0], f, how, K)
        if o.get("tilt"): out[0]["keys"].setdefault("r", [[f, num(o["tilt"])]])
    return out
RELATE = ("onto", "under", "worn_by")
def beside(rel, base, w, h, x=None):
    """the middle of a thing that stands on another, lies half under it, or is worn on its chest"""
    s = V_(base["keys"]["s"], 9e9) if "s" in base["keys"] else 1; bx, by, bw, bh = V_(base["keys"]["x"], 9e9), V_(base["keys"]["y"], 9e9), *turned(base["w"] * s, base["h"] * s, V_(base["keys"]["r"], 9e9) if "r" in base["keys"] else 0)
    X = bx if x is None or rel == "worn_by" else max(bx - bw * .42, min(bx + bw * .42, x)); return X, in_frame(rel, by, bh, h)
def in_frame(rel, by, bh, h): return min(H * .94 - h / 2, by - bh / 2 - h * .45 if rel == "onto" else by + bh / 2 + h * .12 if rel == "under" else by - bh * .16)
def grad(K): return f"background:linear-gradient(90deg,{K['accent'][0]},{K['accent'][1]});-webkit-background-clip:text;background-clip:text;color:transparent;"
def build_do(o, m, K, S, page, bad, get, nodes):
    d = o["do"]; n = get(o.get("id")); f = when(m, o.get("on")); say = lambda t: bad.append(f"Moment {m['n']}, {d} {o.get('id')}: {t}")
    if n is None: say(f"nothing of this moment has the id \"{o.get('id')}\""); return []
    if f is None: say(f"\"{o.get('on')}\" is not spoken in this moment; its words are: {' '.join(w for w, _ in m['words'])}"); return []
    f = max(f, n["a"] + 2); x, y = V_(n["keys"]["x"], 9e9), V_(n["keys"]["y"], 9e9); s = V_(n["keys"]["s"], 9e9) if "s" in n["keys"] else 1; r = V_(n["keys"]["r"], 9e9) if "r" in n["keys"] else 0; dur = max(6, min(40, int(num(o.get("lasts"), .4) * FPS)))
    rel = next((q for q in RELATE if o.get(q)), None)
    if d == "move" and rel:
        P = get(o[rel])
        if not P: say(f"\"{rel}\": nothing of this moment has the id \"{o[rel]}\""); return []
        X, Y = beside(rel, P, n["w"] * s, n["h"] * s); n["onto"] = P["name"]; n["z"] = P["z"] + (-1 if rel == "under" else 1); n.go("x", f, dur, X, "both").go("y", f, dur, Y, "both")
    elif d == "move": X, Y = pc(o["to"]); Y = min(Y, H * .93 - turned(n["w"] * s, n["h"] * s, r)[1] / 2) if Y < H else Y; n.go("x", f, dur, X, "both").go("y", f, dur, Y, "both")
    elif d in ("grow", "shrink"): q = max(.05, min(4, num(o.get("k"), 1.4 if d == "grow" else .5))); n.go("s", f, dur, s * q, "back" if d == "grow" else "both"); up = n["h"] * s * (q - 1) / 2; Y = max(n["h"] * s * q / 2 + H * .03, y - up) if n["h"] * s * q < H * .94 else H / 2; n["sort"] == "thing" and n.go("y", f, dur, Y, "back" if d == "grow" else "both")      # it grows from its feet and shrinks to them
    elif d == "shake": n.hold("x", f); [n.key_("x", f + 2 * i, x + (14 if i % 2 else -14) * (1 - i / 10), "line") for i in range(1, 10)]; n.key_("x", f + 20, x); n.hold("r", f); [n.key_("r", f + 2 * i, r + (4 if i % 2 else -4) * (1 - i / 10), "line") for i in range(1, 10)]; n.key_("r", f + 20, r)
    elif d == "tilt":                                                          # it stays on its ground: a man who falls over lies where his feet were, and stands up again from there
        q = max(-180, min(180, num(o.get("deg"), 12))); n.go("r", f, dur, q, "back"); dy = (turned(n["w"] * s, n["h"] * s, r)[1] - turned(n["w"] * s, n["h"] * s, q)[1]) / 2
        if n["sort"] == "thing": n.go("y", f, dur, y + dy, "both")
    elif d == "land": g = H * .9 - n["h"] * s / 2; n.go("y", f, 8, g, "in").key_("y", f + 12, g - H * .035).key_("y", f + 16, g, "in"); n.hold("sy", f + 8).key_("sy", f + 10, .86).key_("sy", f + 16, 1, "back")      # it hits the ground, bounces and stays whole
    elif d == "fall": n.go("y", f, 14, H * 1.7, "in").go("r", f, 14, r + 25, "in")
    elif d == "fly": X = {"left": -W * .5, "right": W * 1.5}.get(str(o.get("to")), x); Y = {"up": -H * .7, "down": H * 1.7}.get(str(o.get("to")), y); n.go("x", f, 14, X, "in").go("y", f, 14, Y, "in"); n.hold("bl", f).key_("bl", f + 12, 18, "in")
    elif d == "go": n.go("o", f, 6, 0).go("bl", f, 6, 16)
    elif d == "dim": n.go("o", f, 8, .3)
    elif d == "jump":
        if "sy" in n["keys"] and V_(n["keys"]["sy"], f) < .6: y -= n["h"] * s * .39; n.hold("sx", f).key_("sx", f + 6, 1)      # out of a pancake: up to its own height again
        n.go("y", f, 6, y - H * .09).key_("y", f + 12, y, "in"); n.hold("sy", f + 12).key_("sy", f + 14, .92).key_("sy", f + 19, 1, "back")
    elif d == "pulse": n.go("s", f, 5, s * 1.12).key_("s", f + 12, s)
    elif d == "squash": n.hold("sy", f).key_("sy", f + 5, .22, "in"); n.hold("sx", f).key_("sx", f + 5, 1.35, "in"); n.go("y", f, 5, y + n["h"] * s * .39, "in")
    elif d in ("swap", "turn"):
        t = o.get("thing") if d == "swap" else n.get("thing")
        if not t or not thing_of(S, t): say("needs a thing of the shelf" if d == "swap" else "only a clay thing can turn"); return []
        if "sy" in n["keys"] and V_(n["keys"]["sy"], f) < .6: y -= n["h"] * s * .39      # it was a pancake: the new one stands up again
        view = ("turned" if n.get("view") != "turned" else "front") if d == "turn" else "front"; p, w, h = picture(S, t, n["h"], view)
        if d == "swap" and w > n["w"]: p, w, h = picture(S, t, n["h"] * math.sqrt(n["w"] / w), view); y += (n["h"] - h) * s / 2      # as large as before, on the same ground, not as high
        q = node(n["id"] + f"_{len(nodes)}", n["m"], x, y, w, h, p, f + 3, m["b"], n["z"], name=n["name"], sort="thing", thing=t, css=n.get("css", "")); n.hold("sx", f).key_("sx", f + 4, .05, "in"); n["b"] = f + 4; q["keys"].update(sx=[[f + 4, .05], [f + 10, 1, "back"]], s=[[1, s]]); q["now"] = o["id"]; return [q]
    elif d == "tick":
        L = [q for q in nodes if q.get("parent") == n["id"] and re.search(rf" line{int(num(o.get('line'), 1))}$", q["name"])]
        if not L or "rh" not in L[0]: say("the list has no such line"); return []
        q = L[0]; k = q["rh"] * .54; red = o.get("bad"); p = f'<div style="width:{k:.0f}px;height:{k:.0f}px;border-radius:50%;background:{K["warn"] if red else K["accent"][1]}"><svg width="{k:.0f}" height="{k:.0f}" viewBox="0 0 24 24"><path data-draw d="{"M8,8 L16,16 M16,8 L8,16" if red else "M6.5,12.5 L10.5,16.5 L17.5,8.5"}" stroke="#fff" stroke-width="2.6" fill="none" stroke-linecap="round"/></svg></div>'; c = node(q["id"] + "_tick", n["m"], q["rh"] * .53 - q["lw"] / 2, 0, k, k, p, f, m["b"], 3, parent=q["id"], name="tick", sort="part"); c["keys"].update(s=[[f, .3], [f + 6, 1, "back"]], part=[[f + 1, 0], [f + 7, 1]]); c["quiet"] = True; return [c]
    elif d in ("cross", "ring"):
        w, h = n["w"] * s, n["h"] * s; k = max(6, min(w, h) * .045); col = K["warn"] if d == "cross" else K["accent"][1]; p = f'<path data-draw d="M{w * .12:.0f},{h * .12:.0f} L{w * .88:.0f},{h * .88:.0f}" /><path data-draw d="M{w * .88:.0f},{h * .12:.0f} L{w * .12:.0f},{h * .88:.0f}" />' if d == "cross" else f'<path data-draw d="M{w * .5:.0f},{-h * .06:.0f} C{w * 1.2:.0f},{-h * .06:.0f} {w * 1.2:.0f},{h * 1.06:.0f} {w * .5:.0f},{h * 1.06:.0f} C{-w * .2:.0f},{h * 1.06:.0f} {-w * .2:.0f},{-h * .06:.0f} {w * .54:.0f},{-h * .07:.0f}" />'; c = node(f"{n['id']}_{d}{len(nodes)}", n["m"], x, y, w, h, f'<svg width="{w:.0f}" height="{h:.0f}" style="overflow:visible" stroke="{col}" stroke-width="{k:.0f}" fill="none" stroke-linecap="round">{p}</svg>', f, m["b"], n["z"] + 30, name=d, sort="part"); c["keys"]["part"] = [[f, 0], [f + 11, 1, "both"]]; c["quiet"] = True; return [c]
    return []
def acts_of(t):
    """the Animator's answer -> {moment: ([objects], [faults])}"""
    return {n: rows_json(b) for n, b in blocks(t).items()}
def compile_(job, shots=None, words=None, effects=None):
    """-> {"moments", "nodes", "bad": {who: [faults]}, "L": the plan's moments}. The same input always gives the same film"""
    K, S = style(job.run), shelf(job.run); L = plan_of(job); T = acts_of(shots if shots is not None else latest(job.run, "shots")); bad = {"anim": [], "words": [], "fx": []}; nodes, MM = [], []
    for i, m in enumerate(L):
        m["i"] = i; page = m["ground"] == "page"; R, wrong = T.get(m["n"], ([], [])); bad["anim"] += [f"Moment {m['n']}: {w}" for w in wrong[:3]]; mine = []; d = K["drift"] if page else K["drift"] / 2; far = i % 2
        MM.append({"a": m["a"], "b": m["b"], "ground": "page" if page else "studio", "zoom": [[m["a"], 1 + (d if far else 0)], [m["b"], 1 + (0 if far else d), "line"]], "pan": [[m["a"], 0]], "blur": [[m["a"], 0]]}); s = int(K["settle"]); z0, z1 = MM[-1]["zoom"][0][1], MM[-1]["zoom"][1][1]
        if page and (i == 0 or L[i - 1]["ground"] != "page"): MM[-1].update(zoom=[[m["a"], z0 * K["from"] * .8], [m["a"] + s, z0, "hard"], [m["b"], z1, "line"]], blur=[[m["a"], K["blur"]], [m["a"] + s, 0, "out"]])      # the page comes as in the reference: far too near and out of focus, and settles
        elif page: MM[-1].update(pan=[[m["a"], W * .42 * (1 if i % 2 else -1)], [m["a"] + s - 1, 0, "hard"]], blur=[[m["a"], K["blur"] * .6], [m["a"] + s - 1, 0, "out"]])
        def get(q): n = [x for x in mine if (key(x["name"]) == key(q) or key(x.get("now")) == key(q)) and "parent" not in x and x["sort"] != "part"]; return n[-1] if n else None
        if not page:
            v = view_of(K, L, i); p, (hx, hy, rx, ry), al, _ = bust(v); c = node(f"m{m['n']}_speaker", i, W / 2, H / 2, W, H, f'<svg width="{W}" height="{H}" style="overflow:visible"><g class="who"><ellipse cx="{hx:.0f}" cy="{hy:.0f}" rx="{rx:.0f}" ry="{ry:.0f}"/><path d="{p}"/></g></svg>', m["a"], m["b"], 8, name="speaker", sort="speaker"); c["quiet"] = True; mine.append(c)
        if page and not any(x.get("add") for x in R):                          # a page is never empty: what the plan names for it stands there, and turns into the second thing on the word that carries the moment
            N_ = [q for x in re.split(r"[;,]", re.sub(r"\([^)]*\)", "", field(m["text"], "things"))) for q in [thing_of(S, re.sub(r"^\s*NEW ", "", x).strip().replace(" ", "-"))] if q][:2]
            if N_: bad["anim"].append(f"Moment {m['n']} is a page with nothing on it; code put {' and '.join(N_)} there") if shots is not None else None; R = [{"add": "thing", "id": "it", "thing": N_[0], "at": [73, 50], "h": 74, "on": "start"}] + ([{"do": "swap", "id": "it", "thing": N_[1], "on": next((w for w, _ in m["words"] if key(w) and key(w) in key(field(m["text"], "key"))), "end")}] if len(N_) > 1 else [])
        for k, o in enumerate(x for x in R if x.get("add")):
            if o["add"] not in ADDS: bad["anim"].append(f"Moment {m['n']}: there is no \"add\":\"{o['add']}\"; there are {', '.join(ADDS)}"); continue
            lack = [q for q in ADDS[o["add"]] if o.get(q) in (None, "", []) and not (q == "at" and any(o.get(z) for z in RELATE))]
            if lack: bad["anim"].append(f"Moment {m['n']}, {o.get('id') or o['add']}: it lacks {', '.join(lack)}"); continue
            try: mine += build_add(o, m, k, K, S, page, bad["anim"], get)
            except (TypeError, ValueError, KeyError, IndexError, AttributeError) as e: bad["anim"].append(f"Moment {m['n']}, {o.get('id') or o['add']}: a value in it cannot be used ({e})")
        for o in (x for x in R if x.get("do")):
            if o["do"] not in DOES: bad["anim"].append(f"Moment {m['n']}: there is no \"do\":\"{o['do']}\"; there are {', '.join(DOES)}"); continue
            lack = [q for q in DOES[o["do"]] if o.get(q) in (None, "") and not (o["do"] == "move" and any(o.get(z) for z in RELATE))]
            if lack: bad["anim"].append(f"Moment {m['n']}, {o['do']} {o.get('id')}: it lacks {', '.join(lack)}"); continue
            try: mine += build_do(o, m, K, S, page, bad["anim"], get, mine)
            except (TypeError, ValueError, KeyError, IndexError, AttributeError) as e: bad["anim"].append(f"Moment {m['n']}, {o['do']} {o.get('id')}: a value in it cannot be used ({e})")
        nodes += mine
    A = list(nodes); W_ = lay_words(job, K, L, words if words is not None else latest(job.run, "words"), A, bad["words"]) if words is not None or latest(job.run, "words") else []; nodes += W_
    X = lay_fx(K, L, effects if effects is not None else latest(job.run, "effects"), MM, nodes, bad["fx"]) if effects is not None or latest(job.run, "effects") else ([], []); nodes += X[0]
    return {"K": K, "L": L, "moments": MM, "nodes": nodes, "anim": A, "words": W_, "fx": X[0], "sounds": X[1], "bad": bad}

# ---------- words ----------
PLACES = {"left": (5.5, 47, 10, 90, "l"), "right": (54, 95.5, 10, 90, "l"), "above": (8, 92, 6, 36, "c"), "below": (8, 92, 64, 95, "c"), "under": (12, 88, 70, 94, "c"), "middle": (8, 92, 25, 75, "c")}
ROW = re.compile(r"^[ \t]*(small|BIG|HUGE)[ \t]*:[ \t]*(.+?)[ \t]*$", re.M | re.I)
def body(v):
    """what nobody may write on: the speaker's head and his body below it -> [box, box] in %"""
    _, _, a, h = bust(v); neck = round(v[1] + v[2] * .62); return [h, [a[0], min(98, neck), a[2], 100]]
def region(K, L, i, place, late=False):
    """where a block of words may stand: on a page the five places; in the studio only the free room beside or over the speaker, never on him (somebody is laid in there later). late: what is said after the giant word, below it"""
    if L[i]["ground"] == "page": return PLACES[place]
    h, b = body(view_of(K, L, i)); side = place if place in ("left", "right") else "left" if h[0] >= 100 - h[2] else "right"
    if L[i]["ground"] == "studio wide" and place != "left" and place != "right" and h[1] > 34: return (8, 92, 10, h[1] - 4, "c")
    if late: return ((5.5, max(22, b[0] - 1), 57, 94, "t") if h[0] >= 100 - h[2] else (min(78, b[2] + 1), 95.5, 57, 94, "t"))
    return (5.5, h[0] - 2, 10, b[1] - 1, "l") if side == "left" else (h[2] + 2, 95.5, 10, b[1] - 1, "l")
def lay_block(K, m, place, rows, page, R_=None):
    """the rows of a moment in their place -> ([(word, picture, x, y, w, size, font, role)], box in %), all middles in pixels"""
    x0, x1, y0, y1, al = R_ or PLACES[place]; x0, x1, y0, y1 = x0 / 100 * W, x1 / 100 * W, y0 / 100 * H, y1 / 100 * H; wide = x1 - x0; scale = 1.0
    for _ in range(12):
        lines, y = [], 0
        for role, R in rows:
            if role == "HUGE": continue
            f = "run" if role == "small" else ("key" if page else "slant"); s = K["run"] * H * max(.86, scale) if role == "small" else K["key"] * H * (1 if page else .78) * scale; total = text_w(" ".join(w for w, *_ in R), s, f)
            if role == "BIG": s *= min(1, wide / max(1, total)); LL = [R]
            else:
                LL, cur = [], []
                for q in R:
                    if cur and text_w(" ".join(w for w, *_ in cur + [q]), s, f) > min(wide, W * .52): LL.append(cur); cur = []
                    cur = cur + [q]
                LL.append(cur)
            for l in LL: hh = s * (1.2 if role == "small" else 1.12); lines.append((l, s, f, role, y + hh / 2)); y += hh
        if y <= y1 - y0: break
        scale *= .9
    out = []; top = y0 if al == "t" or place == "above" and page else y1 - y if place == "below" and page else (y0 + y1 - y) / 2; bx = [9e9, 9e9, -9e9, -9e9]
    for l, s, f, role, yy in lines:
        ff = [("slant" if st else f) for *_, st in l]; ww = [text_w(w, s, g) for (w, *_), g in zip(l, ff)]; gap = text_w(" ", s, f) * (1 if f == "run" else 1.1); tw = sum(ww) + gap * (len(l) - 1); x = x0 if al in "lt" else (W - tw) / 2
        for (w, p, st), g, q in zip(l, ff, ww): out.append((w, p, x + q / 2, top + yy, q, s, g, role)); x += q + gap
        bx = [min(bx[0], x - gap - tw), min(bx[1], top + yy - s * .5), max(bx[2], x - gap), max(bx[3], top + yy + s * .45)]
    return out, [round(bx[0] / W * 100), round(bx[1] / H * 100), round(bx[2] / W * 100), round(bx[3] / H * 100)] if out else None
def rows_of(b, m):
    """a moment's rows on its spoken words -> ([(role, [(word, picture, slanted)])], what is wrong)"""
    out, i = [], 0; have = m["words"]
    for q in ROW.finditer(b):
        role = {"small": "small", "big": "BIG", "huge": "HUGE"}[q[1].lower()]; on = False; R = []
        for w in q[2].split():
            if w.startswith("*") or w.startswith('"*'): on = True
            c = w.replace("*", ""); end = "*" in w[1:]
            if not key(c): 
                if R: R[-1] = (R[-1][0] + " " + c, *R[-1][1:])
                continue
            if i >= len(have) or key(have[i][0]) != key(c): return out, f"Moment {m['n']}: its spoken words are \"{' '.join(w for w, _ in have)}\", each once and in this order; your rows go wrong at \"{c}\""
            R.append((c, have[i][1], on)); i += 1; on = on and not end
        out.append((role, R))
    if i < len(have): return out, f"Moment {m['n']}: the words \"{' '.join(w for w, _ in have[i:])}\" are missing"
    return out, ""
def until(n): O = n["keys"].get("o") or []; return min(n["b"], O[-1][0] if O and O[-1][1] < .1 else 9e9)      # the last picture on which it is seen
def solid(n): return "parent" not in n and not n.get("quiet") and n["sort"] != "part"
def stands(A, i, a, b, back=False):
    """the boxes of what is on the picture in moment i between two pictures, settled -> [(name, box)]"""
    out = []
    for n in A:
        if n["m"] != i or not solid(n) or n["z"] < 5 and not back: continue
        F = [f for f in range(max(a, n["a"] + 9), min(b, n["b"]) + 1, 6)] or [min(b, max(a, n["a"] + 9))] if n["b"] >= a and n["a"] <= b else []
        F = [f for f in F if "o" not in n["keys"] or V_(n["keys"]["o"], f) > .4]; B = [n.box(f) for f in F]
        if B: out.append((n["name"], [max(-20, min(q[0] for q in B)), max(-20, min(q[1] for q in B)), min(120, max(q[2] for q in B)), min(120, max(q[3] for q in B))]))
    return out
def in_the_way(K, L, A, i, box, a):
    """what a block of words would lie on in moment i -> [(name, box)]"""
    m = L[i]; B = stands(A, i, a, m["b"])
    if m["ground"] != "page": B += [("the speaker's " + q, b) for q, b in zip(("head", "body"), body(view_of(K, L, i)))]
    return [(n, b) for n, b in B if cross(box, b) > .035 * max(1, area(box))]
def free_places(K, L, A, i, rows):
    page = L[i]["ground"] == "page"; out = []
    for p in PLACES:
        if p == "under" and page or not page and p not in ("left", "right", "above"): continue
        T, b = lay_block(K, L[i], p, rows, page, region(K, L, i, p))
        if b and not in_the_way(K, L, A, i, b, L[i]["a"]): out.append(p)
    return out
def lay_words(job, K, L, t, A, bad, moved=None):
    B = blocks(t); out = []; moved = [] if moved is None else moved
    for i, m in enumerate(L):
        page = m["ground"] == "page"; b = B.get(m["n"]); place = field(b or "", "place").lower().strip(". ")
        if not b: bad.append(f"Moment {m['n']} has no words: ## Moment {m['n']}"); continue
        R, wrong = rows_of(b, m)
        if wrong: bad.append(wrong); continue
        if place not in PLACES and any(q[0] == "HUGE" for q in R): place = "left"
        if place not in PLACES: bad.append(f"Moment {m['n']}: \"place:\" is one of {', '.join(PLACES)}"); place = "left" if page else "left"
        hg = next((k for k, q in enumerate(R) if q[0] == "HUGE"), None); T, box = lay_block(K, m, place, R, page, region(K, L, i, place)) if hg is None else lay_block(K, m, "late", R[hg + 1:], page, region(K, L, i, "left", True)) if R[hg + 1:] else ([], None); ink = K["ink"] if page else "#FFFFFF"; q0 = min((p for _, p, *_ in T), default=m["a"])
        if hg is None and box and in_the_way(K, L, A, i, box, max(m["a"], q0 - 1)) and (free := free_places(K, L, A, i, R)): place = next((p for p in ("left", "right", "above", "below", "middle") if p in free), free[0]); T, box = lay_block(K, m, place, R, page, region(K, L, i, place)); moved.append(f"Moment {m['n']}: code moved the words to \"{place}\", where nothing stands")      # what code can put right is not sent back
        if box and (hit := in_the_way(K, L, A, i, box, max(m["a"], q0 - 1))): f = free_places(K, L, A, i, R); bad.append(f"Moment {m['n']}: the words at \"{place}\" ({where(box)}) would lie on {hit[0][0]} ({where(hit[0][1])}). " + (f"Free for these words: {', '.join(f)}" if f else "No place is free for them: fewer words in BIG, or ask the Animator for room (cannot do: shots)"))
        for role, X in R:
            if role != "small" and len(X) > 3: bad.append(f"Moment {m['n']}: {role} holds {len(X)} words; one or two")
        for k, (w, p, x, y, ww, s, f, role) in enumerate(T):
            p = max(m["a"], p - 1); big = role == "BIG"; css = font_css(f, s, ink, "" if not (big and page) else grad(K)) + "text-align:center;"; n = node(f"m{m['n']}_w{k}", i, x, y, ww + 8, s * 1.12, f'<div style="{css}padding:0 4px">{esc(w)}</div>', p, m["b"], 60, name=f"word {w}", sort="word", words=w, block=box, role=role, size=s); n["keys"]["o"] = [[p, .12], [p + int(K["word_in"]), 1, "line"]]; n["keys"]["bl"] = [[p, 14 if big else 5], [p + int(K["word_in"]) + (3 if big else 0), 0]]
            if big: n["keys"]["s"] = [[p, 1.12], [p + 9, 1]]
            out.append(n)
        if not page:
            for n in out:
                if n["m"] == i: n["top"] = True                                # a punch nearer moves the speaker, not the words before him
        for role, X in R:
            if role != "HUGE": continue
            f = "key" if page else "run"; s = K["huge"] * H; t_ = " ".join(w for w, *_ in X); s = min(s, W * .86 / max(1e-6, text_w(t_, 1, f))); tw = text_w(t_, s, f); hx = 50 if page else view_of(K, L, i)[0]; x = (W - tw) / 2 if 45 <= hx <= 55 else W * .08 if hx > 55 else W * .92 - tw; y = H * (.5 if page else .39)
            if not page and not 45 > hx > 55:                                  # it stands beside him, only its end goes behind him, and as large as that allows
                hd = bust(view_of(K, L, i))[3]; free = max(hd[0] - 7, 93 - hd[2]) / 100 * W
                if tw > free and s * free / tw >= .19 * H: s *= free / tw; tw = free; x = W * .07 if hd[0] - 7 >= 93 - hd[2] else W * .93 - tw; hb = [0] * 4
            if not page:                                                       # a short word would vanish behind his head: then it stands beside it, only its end behind him
                hd = bust(view_of(K, L, i))[3]; a_, b_ = hd[0] / 100 * W, hd[2] / 100 * W
                if min(b_, x + tw) - max(a_, x) > .02 * tw: x = max(W * .07, a_ - .01 * W - tw) if hx >= 45 else min(W * .93 - tw, b_ + .01 * W)
            hb = [round(x / W * 100), round((y - s * .42) / H * 100), round((x + tw) / W * 100), round((y + s * .36) / H * 100)]
            if box and cross(box, hb) > .06 * area(box): bad.append(f"Moment {m['n']}: the small words at \"{place}\" lie on the HUGE word ({where(hb)}): put them under or above")
            hid = sum(cross(hb, q) for n_, q in stands(A, i, m["a"], m["b"])) / max(1, area(hb))
            if hid > .6: bad.append(f"Moment {m['n']}: {hid * 100:.0f} in 100 of the HUGE word is hidden behind things: use BIG at a free place")
            pre = [q for role_, Q_ in R[:hg] for q in Q_]
            if pre:
                z = K["run"] * H * .95; ww = [text_w(q[0], z, "slant" if q[2] else "run") for q in pre]; gap = text_w(" ", z); xx = x + text_w(" ", s, f) * .1; yy = hb[1] / 100 * H - z * .62; pb = [round(xx / W * 100), round((yy - z / 2) / H * 100), round((xx + sum(ww) + gap * len(pre)) / W * 100), round((yy + z / 2) / H * 100)]
                for k, (q, v) in enumerate(zip(pre, ww)): a_ = max(m["a"], q[1] - 1); n = node(f"m{m['n']}_p{k}", i, xx + v / 2, yy, v + 8, z * 1.12, f'<div style="{font_css("slant" if q[2] else "run", z, ink)}padding:0 4px">{esc(q[0])}</div>', a_, m["b"], 60, name=f"word {q[0]}", sort="word", words=q[0], block=pb, role="small", size=z); n["keys"]["o"] = [[a_, .12], [a_ + int(K["word_in"]), 1, "line"]]; n["keys"]["bl"] = [[a_, 5], [a_ + int(K["word_in"]), 0]]; out.append(n); xx += v + gap
            for k, (w, p, _) in enumerate(X): p = max(m["a"], p - 1); ww = text_w(w, s, f); n = node(f"m{m['n']}_h{k}", i, x + ww / 2, y, ww + 12, s * 1.12, f'<div style="{font_css(f, s, "#A9A9B0", grad(K) if page else "background:linear-gradient(#C2C2C8,#77777F);-webkit-background-clip:text;background-clip:text;color:transparent;")}padding:0 6px">{esc(w)}</div>', p, m["b"], 4, name=f"word {w}", sort="word", words=w, block=hb, role=role, size=s); n["keys"].update(o=[[p, .1], [p + 6, 1, "line"]], bl=[[p, 18], [p + 8, 0]], s=[[p, 1.1], [p + 11, 1]]); out.append(n); x += ww + text_w(" ", s, f)
    return out
# ---------- effects ----------
FX = {"flash": ("moment",), "brackets": ("moment",), "punch": ("moment",), "shake": ("moment",), "sound": ("card", "moment")}
def lay_fx(K, L, t, MM, nodes, bad):
    X, wrong = rows_json(t); bad += wrong[:3]; out, snd = [], []; have = cards("sounds"); at = {m["n"]: m for m in L}; n_ = collections.Counter()
    for k, x in enumerate(X, 1):
        d = x.get("do"); me = f"row {k} ({d})"
        if d not in FX: bad.append(f"row {k}: there is no effect \"{d}\"; there are {', '.join(FX)}"); continue
        lack = [f for f in FX[d] if x.get(f) in (None, "")]
        if lack: bad.append(f"{me} lacks {', '.join(lack)}"); continue
        m = at.get(int(num(x["moment"], -1)))
        if not m: bad.append(f"{me}: there is no moment {x['moment']}"); continue
        f = when(m, x.get("on")); i = m["i"]
        if f is None: bad.append(f"{me}: \"{x.get('on')}\" is not spoken in moment {m['n']}: {' '.join(w for w, _ in m['words'])}"); continue
        n_[d] += 1; page = m["ground"] == "page"
        if d == "flash":
            if i == 0: bad.append(f"{me}: nothing comes before moment {m['n']}"); continue
            e = L[i - 1]["b"]; lit = f'<div style="width:{W}px;height:{H}px;background:#fff"></div>'      # the whole picture goes white and comes back: white blocks over the speaker were taken for a broken picture
            c = node(f"fx{k}_a", i - 1, W / 2, H / 2, W, H, lit, e - 3, e, 95, name="flash", sort="fx", top=True, quiet=True); c["keys"]["o"] = [[e - 3, .25], [e, .9, "line"]]; q = node(f"fx{k}_b", i, W / 2, H / 2, W, H, lit, m["a"], m["a"] + 7, 95, name="flash", sort="fx", top=True, quiet=True); q["keys"]["o"] = [[m["a"], .9], [m["a"] + 7, 0, "line"]]; out += [c, q]
        elif d == "brackets":
            if page: bad.append(f"{me}: brackets stand around the speaker's head, and moment {m['n']} is a page"); continue
            _, (hx, hy, rx, ry), _, _ = bust(view_of(K, L, i)); w, h = rx * 2.7, ry * 2.4; q = min(w, h) * .16; c = node(f"fx{k}", i, hx, hy, w, h, f'<svg width="{w:.0f}" height="{h:.0f}" style="overflow:visible" stroke="#fff" stroke-width="5" fill="none"><path d="M0,{q:.0f} V0 H{q:.0f} M{w - q:.0f},0 H{w:.0f} V{q:.0f} M{w:.0f},{h - q:.0f} V{h:.0f} H{w - q:.0f} M{q:.0f},{h:.0f} H0 V{h - q:.0f}"/></svg>', f, m["b"], 40, name="brackets", sort="fx", quiet=True); c["keys"].update(s=[[f, 1.35], [f + 8, 1, "hard"]], o=[[f, 0], [f + 4, 1]]); out.append(c)
        elif d == "punch":
            if page: bad.append(f"{me}: a punch is for the speaker's moments only; moment {m['n']} is a page, its words would leave the picture"); continue
            Z = MM[i]["zoom"]; z = V_(Z, f); MM[i]["zoom"] = [q for q in Z if q[0] < f] + [[f, z, "line"], [f + 5, z * 1.07, "hard"], [m["b"], z * 1.085, "line"]]
        elif d == "shake": MM[i]["pan"] = [q for q in MM[i]["pan"] if q[0] < f] + [[f, 0]] + [[f + 2 * q, (20 if q % 2 else -20) * (1 - q / 8), "line"] for q in range(1, 9)]
        elif d == "sound":
            if x["card"] not in have: bad.append(f"{me}: the app has no sound \"{x['card']}\""); continue
            snd.append({"do": "sound", "card": x["card"], "at": f, "under": num(x.get("under"))})
    long = L[-1]["b"] / FPS if L else 1
    if n_["flash"] > K["flash"] + 1: bad.append(f"{n_['flash']} flashes: at most {K['flash'] + 1}")
    if n_["sound"] > long / 2.5: bad.append(f"{n_['sound']} sounds are too many for {long:.0f} s: at most {int(long / 2.5)}")
    if n_["punch"] + n_["shake"] > max(1, long / 6): bad.append(f"{n_['punch'] + n_['shake']} punches and shakes: at most {max(1, int(long / 6))}")
    s = sorted(q["at"] for q in snd)
    if any(b - a < 12 for a, b in zip(s, s[1:])): bad.append("two sounds lie closer than 0.4 s to each other")
    return out, snd

# ---------- the checks and the logs of the picture's agents ----------
MERGE["st_anim"] = lambda job, out: merge_log("anim_log")(job, merge_moments("shots")(job, out)); MERGE["st_words"] = lambda job, out: merge_moments("words")(job, out)
def says(t): return {int(m[1]): m[2].strip() for m in re.finditer(r"^\W*Moment (\d+)\s*\|\s*(main:.*)$", t or "", re.M | re.I)}
def merge_log(rid):
    def f(job, out):
        old = job.earlier(rid)
        if not old or rid not in out: return out
        A = {**says(old["text"]), **says(out[rid])}; return {**out, rid: "\n".join([received(out[rid])] + [f"Moment {n} | {A[n]}" for n in sorted(A)])}
    return f
@check("st_anim")
def st_anim(job, out):
    if not {"shots", "anim_log"} & set(out): return []
    C = compile_(job, shots=one_of(job, out, "shots"), words="", effects=""); bad = list(C["bad"]["anim"]); L, A, K = C["L"], C["anim"], C["K"]; D = says(one_of(job, out, "anim_log")); T = blocks(one_of(job, out, "shots"))
    for i, m in enumerate(L):
        n = m["n"]; page = m["ground"] == "page"; mine = [x for x in A if x["m"] == i and solid(x)]; long = (m["b"] - m["a"] + 1) / FPS
        if n not in T: bad.append(f"Moment {n} is missing: ## Moment {n}"); continue
        if page and not mine: bad.append(f"Moment {n} is a page with nothing on it"); continue
        S = stands(A, i, m["a"], m["b"]); end = [(x["name"], x.box(m["b"])) for x in mine if x["b"] >= m["b"]]
        first = [(x["name"], x.box(min(m["b"], x["a"] + 12))) for x in mine]
        for q, b in first:
            if min(b[2], 100) - max(b[0], 0) < .72 * (b[2] - b[0]) or min(b[3], 100) - max(b[1], 0) < .8 * (b[3] - b[1]): bad.append(f"Moment {n}: {q} is cut by the edge ({where(b)}): smaller, or nearer to the middle")
        if page and max((area([max(0, b[0]), max(0, b[1]), min(100, b[2]), min(100, b[3])]) for _, b in first), default=0) < 780: bad.append(f"Moment {n}: the largest thing fills only {max(area(b) for _, b in first) / 100:.0f} in 100 of the picture, the usual is 10 to 30: make it larger (h 65 to 85), or many of it")
        if page and mine and min(x["a"] for x in mine) > m["a"] + 6: bad.append(f"Moment {n}: the page is empty until picture {min(x['a'] for x in mine)}: something has to stand there from the \"start\", the rest may come later")
        gone = {key(o.get("id")) for o in rows_json(T[n])[0] if o.get("do") in ("fall", "fly", "go")}
        for q, b in end:
            if key(q) not in gone and dict(first).get(q) != b and (min(b[3], 100) - max(b[1], 0) < .85 * (b[3] - b[1]) or min(b[2], 100) - max(b[0], 0) < .8 * (b[2] - b[0])): bad.append(f"Moment {n}: at its end {q} is cut by the edge ({where(b)}): it has to stay whole, its feet not lower than 92")
        for j, (p, x) in enumerate(first):
            for q, y in first[j + 1:]:
                if p == q: continue                                            # one thing that turned into another
                o = next(z for z in mine if z["name"] == p), next(z for z in mine if z["name"] == q)
                if min(area(x), area(y)) > .14 * max(area(x), area(y)) and cross(x, y) > .3 * min(area(x), area(y)) and not (o[0].get("onto") == q or o[1].get("onto") == p) and not any(z["z"] < 5 or z["sort"] in ("bubble", "tag", "hub", "line") or z.get("now") for z in o) and "phone" not in (o[0]["sort"], o[1]["sort"]) and until(o[0]) > o[1]["a"] + 6: bad.append(f"Moment {n}: {p} ({where(x)}) and {q} ({where(y)}) lie on each other"); break
        if not page:
            head = bust(view_of(K, L, i))[3]
            for q, b in first:
                if cross(b, head) > .12 * area(head) and next(z for z in mine if z["name"] == q)["z"] >= 5: bad.append(f"Moment {n}: {q} ({where(b)}) covers the speaker's head ({where(head)}): beside it, or \"behind\": true")
        there = {key(o.get("thing")) for o in rows_json(T[n])[0]} | {key(s_.get("thing")) for o in rows_json(T[n])[0] for s_ in o.get("steps") or [] if isinstance(s_, dict)}; lost = [q for q in new_things(m["text"]) if key(q) not in there]
        if lost: bad.append(f"Moment {n}: the plan had {', '.join(lost)} made for this moment, it stands on the shelf now, and you do not use it")
        ev = {when(m, o.get("on")) for o in rows_json(T[n])[0]} - {None, m["a"]}
        if page and long > 1.5 and not ev: bad.append(f"Moment {n} lasts {long:.1f} s and nothing happens after its start: let something act on one of its words ({' '.join(w for w, _ in m['words'])})")
        if page or mine:
            k = key(field(m["text"], "key")); W1 = [(w, p, False) for w, p in m["words"]]; j = next((j for j, (w, _, _) in enumerate(W1) if key(w) and key(w) in k), None); rows = [("small", W1)] if j is None or not page else [r for r in (("small", W1[:j]), ("BIG", W1[j:j + 1]), ("small", W1[j + 1:])) if r[1]]
            if not free_places(K, L, A, i, rows): bad.append(f"Moment {n}: there is no room left for the spoken words. Leave the left half (x 5 to 47), the right half (x 54 to 95), the top 36% or the lowest 34% free from beginning to end; now stand there {'; '.join(f'{q} {where(b)}' for q, b in S[:4])}")
        if n not in D and mine: bad.append(f"the log has no line \"Moment {n} | main: <id> | ...\"")
    return bad[:18]
def log_of(C, A, D, head, rec):
    out = [head, rec]
    for i, m in enumerate(C["L"]):
        mine = [x for x in A if x["m"] == i and solid(x)]
        if m["n"] in D: out.append(f"Moment {m['n']} | {D[m['n']]}")
        F = sorted({m["a"], *[min(m["b"], max(m["a"], x["a"])) for x in mine], *[k[0] for x in mine for p in ("x", "y", "s") for k in x["keys"].get(p, [])[1:] if m["a"] < k[0] < m["b"]]}); G = [F[0]] + [q for p, q in zip(F, F[1:]) if q - p >= 8] if F else []
        for a, b in zip(G, G[1:] + [m["b"] + 1]):
            S = stands(A, i, a, b - 1, True)
            if S: out.append(f"Moment {m['n']} | {a}-{b - 1} | " + " | ".join(f"{n} {where(b_)}" for n, b_ in S))
    return "\n".join(out)
@finish("st_anim")
def st_anim_done(job, out):
    if not {"shots", "anim_log"} & set(out): return out
    C = compile_(job, shots=one_of(job, out, "shots"), words="", effects=""); log = one_of(job, out, "anim_log"); return {**out, "anim_log": log_of(C, C["anim"], says(log), "CHANGE LOG of the Animator: what is where on the picture (numbers by code; x from the left, y from the top, in %)", received(log))}
@check("st_words")
def st_words(job, out):
    if "words" not in out: return []
    C = compile_(job, words=out["words"], effects=""); bad = list(C["bad"]["words"]); K = C["K"]; B = [len({x["m"] for x in C["words"] if x["role"] in ("BIG", "HUGE")}), len(C["L"])]
    if B[0] > .75 * B[1]: bad.append(f"{B[0]} of {B[1]} moments have a BIG or HUGE word: at most three in four, or none is big any more")
    st = [i for i, m in enumerate(C["L"]) if m["ground"] != "page"]; hg = {x["m"] for x in C["words"] if x["role"] == "HUGE"}
    if len(st) >= 4 and not hg & set(st): bad.append(f"no HUGE word stands behind the speaker: this style has two or three. Studio moments: {', '.join(str(C['L'][i]['n']) for i in st)}; take the ones with one short strong word (at most 9 letters)")
    if len(hg) > 4: bad.append(f"{len(hg)} HUGE words: at most 4")
    return bad[:16]
@finish("st_words")
def st_words_done(job, out):
    if "words" not in out: return out
    C = compile_(job, words=out["words"], effects=""); R = ["CHANGE LOG of the words (numbers by code)", received(one_of(job, out, "words_log"))]
    for i, m in enumerate(C["L"]):
        G = collections.OrderedDict()
        for x in C["words"]:
            if x["m"] == i: G.setdefault(tuple(x["block"]), []).append(x)
        for b, X in G.items(): R.append(f"Moment {m['n']} | {X[0]['a']}-{m['b']} | words \"{' '.join(x['words'] for x in X)}\" {where(b)}" + (f" | the big one: {' '.join(x['words'] for x in X if x['role'] != 'small')}, from picture {next(x['a'] for x in X if x['role'] != 'small')}" if any(x["role"] != "small" for x in X) else ""))
    return {**out, "words_log": "\n".join(R)}
@check("st_fx")
def st_fx(job, out): return compile_(job, effects=out["effects"])["bad"]["fx"][:12] if "effects" in out else []
@finish("st_fx")
def st_fx_done(job, out):
    if "effects" not in out: return out
    C = compile_(job, effects=out["effects"]); return {**out, "fx_log": "\n".join(["CHANGE LOG of Effects (numbers by code)", received(one_of(job, out, "fx_log"))] + [f"Moment {C['L'][x['m']]['n']} | {x['a']}-{x['b']} | {x['name']} {where(x.box(x['b']))}" for x in C["fx"]] + [f"(sound) {x['at']}: {x['card']}" for x in C["sounds"]])}

# ---------- pictures ----------
def page_of(C, d):
    K = C["K"]; js = open(os.path.join(HERE, "studio_page.js"), encoding="utf-8").read(); faces = "".join(f"@font-face{{font-family:{f[2]};src:url('{url('C:/Windows/Fonts/' + f[0])}');font-weight:{'300 700' if n == 'run' else '400 700'};font-stretch:75% 100%}}" for n, f in FONT.items())
    N = [{"id": n["id"], "m": n["m"], "a": n["a"], "b": n["b"], "z": n["z"], "html": n["html"], "css": f"width:{n['w']:.1f}px;height:{n['h']:.1f}px;" + (n.get("css") or ""), "keys": n["keys"], **{k: n[k] for k in ("parent", "pre", "suf", "top") if k in n}} for n in C["nodes"]]; s = json.dumps({"n": C["L"][-1]["b"], "moments": C["moments"], "nodes": N}, ensure_ascii=False).replace("</", "<\\/")
    t = f"""<!doctype html><meta charset="utf-8"><style>{faces}*{{margin:0}}body{{background:#000;overflow:hidden;width:{W}px;height:{H}px}}#stage,.moment,.cam{{position:absolute;left:0;top:0;width:{W}px;height:{H}px;overflow:hidden}}.cam{{overflow:visible;transform-origin:50% 50%}}
.page{{background:radial-gradient(ellipse at 50% 46%,{K['page'][0]} 0%,{K['page'][0]} 30%,{K['page'][1]} 100%)}}.studio{{background:radial-gradient(ellipse at 50% 60%,#101013 0%,{K['studio']} 62%)}}.n{{position:absolute;left:0;top:0;transform-origin:50% 50%}}.n .n{{left:50%;top:50%}}.who{{fill:{K['speaker']}}}body[data-who=black] .who{{fill:#000}}</style><body><div id="stage"></div><script>window.SCENE={s}</script><script>{js}</script></body>"""
    f = os.path.join(d, "page.html"); safe.write_text(f, t); return f
def shoot(page, d, F, who=""):
    os.makedirs(d, exist_ok=True); q = os.path.join(d, "frames.json"); safe.write_json(q, F); r = programs.run(["node", os.path.join(HERE, "studio_shot.mjs"), page, d, q, *([who] if who else [])], 1800, "the pictures of the film")
    if r.returncode: raise Broke("the page of the film does not run: " + (r.stderr or "")[-600:])
@tool("st_stills", "Pictures five moments of every shot with its things and words, on one strip with the plan's words, before the whole is filmed")
def st_stills(job, maker):
    C = compile_(job); d = home(job, "stills"); page = page_of(C, d); L = C["L"]; big = os.path.join(d, "big"); P = blocks(latest(job.run, "plan")); jobs = []
    for i, m in enumerate(L):
        a, b = m["a"], m["b"]; F = sorted({a + 2, *[round(a + 9 + (b - a - 10) * q / 3) for q in range(4)]} if b - a > 16 else {a + 2, (a + b) // 2, b - 1}); h = safe_hash([[{k: v for k, v in n.items() if k not in ("m",)} for n in C["nodes"] if n["m"] == i], {k: v for k, v in C["moments"][i].items()}, C["K"], P.get(m["n"])]); jobs.append((m, F, os.path.join(d, f"Moment {m['n']:02d} {h}.jpg")))
    todo = [j for j in jobs if not os.path.isfile(j[2])]
    if todo:
        with safe.heavy("stills of a film", sort="stills"): shoot(page, big, [f for _, F, _ in todo for f in F])
    for m, F, png in todo:
        bad = [x for v in C["bad"].values() for x in v if re.match(rf"Moment {m['n']}\b", x)]; sheet([(os.path.join(big, f"f{f:05d}.jpg"), str(f)) for f in F], 3, 500, png, "THE PLAN: " + P[m["n"]].lstrip("# ") + "".join("\nCODE: " + x for x in bad))
    return give(job, "\n".join(f"- Moment {m['n']} ({m['a']}-{m['b']}, {m['ground']}): {'new stills' if (m, F, p) in todo else 'as it was'}" for m, F, p in jobs), [p for *_, p in jobs], None, f"{len(todo)} moments pictured, {len(jobs) - len(todo)} as they were")
ROOM = {"length_s": .15, "moments": .2, "moment_s": .2, "moment_longest_s": .3, "page_share": .2, "words_a_minute": .07, "run_px": .02, "key_px": .2, "big_words_share": .3, "changes_a_s": .25, "moving": .3, "light": .2, "colour_strength": .3, "things_a_page": .35, "sounds_a_10s": .4}      # how far a number may lie from the earlier videos' and still feel the same (a share of it). Claude's own values
def measures(C, tiny, wpm):
    import watch_reference as WR
    L = C["L"]; s = [(m["b"] - m["a"] + 1) / FPS for m in L]; whole = L[-1]["b"]; long = whole / FPS; T = np.array(tiny); D = np.abs(np.diff(T.astype(np.int16), axis=0)).max(3) > 14; f = T.astype(np.float32) / 255; big = [n["size"] for n in C["words"] if n["role"] == "BIG" and L[n["m"]]["ground"] == "page"]; small = [n["size"] for n in C["words"] if n["role"] == "small"]
    ev = {(n["m"], n["a"]) for n in C["nodes"] if n["sort"] != "word" and n["sort"] != "speaker"} | {(n["m"], k[0]) for n in C["anim"] for p in ("x", "y", "s", "r") for k in n["keys"].get(p, [])[2:]}; pages = [i for i, m in enumerate(L) if m["ground"] == "page"]
    return {"length_s": round(long, 1), "moments": len(L), "moment_s": round(float(np.median(s)), 2), "moment_longest_s": round(max(s), 2), "page_share": round(sum(s[i] for i in pages) / long, 2), "words_a_minute": wpm, "run_px": round(float(np.median(small))) if small else 0, "key_px": round(float(np.median(big))) if big else 0, "big_words_share": round(len({n["m"] for n in C["words"] if n["role"] != "small"}) / len(L), 2),
            "changes_a_s": round(len(ev) / long, 2), "moving": round(float(D.mean()), 3), "light": round(float(f.mean()), 3), "colour_strength": round(float((f.max(3) - f.min(3)).mean()), 3), "things_a_page": round(sum(n["m"] in pages and solid(n) for n in C["anim"]) / max(1, len(pages)), 2), "sounds_a_10s": round(len(C["sounds"]) / long * 10, 2), "colours": WR.colours(T, 6, .02)}
def earlier_videos(run):
    out = []; made = lambda d: os.path.getctime(os.path.join(d, "project.json"))
    for f in glob.glob(os.path.join(glob.escape(places.PROJECTS), "*", "flow", "studio", "measures.json")):
        d = os.path.dirname(os.path.dirname(os.path.dirname(f)))
        try:
            if os.path.normcase(d) != os.path.normcase(run.folder) and (safe.read_json(os.path.join(d, "flow.json"), {}) or {}).get("skill") == run.d.get("skill") and made(d) < made(run.folder): out.append((made(d), os.path.basename(d), safe.read_json(f)))
        except OSError: continue
    return [(n, m) for _, n, m in sorted(out, key=lambda x: x[0]) if m]
def consistent(m, old):
    import watch_reference as WR
    rows = []
    for k, room in ROOM.items():
        L = [o[k] for _, o in old if o.get(k) is not None]
        if L and m.get(k) is not None: there = float(np.median(L)); rows.append((k, m[k], round(there, 3), abs(m[k] - there) <= room * max(abs(there), 1e-6) + (.3 if k.endswith("10s") else 0)))
    if old: far = min(WR._palettes(m["colours"], o["colours"]) for _, o in old); rows.append(("colours, how far apart (0 to 1)", far, 0, far <= .3))
    return (round(sum(r[3] for r in rows) / len(rows), 2) if rows else None), rows
def with_sound(job, silent, out, voice, music, X, length, K):
    """the voice, and under it what the app owns. A sound is set by how loud it is on average while it is heard, 7 dB under the voice, not by its peak (a spring set by its peak was as loud as the voice), and always fades out before the film ends"""
    snd, mus = cards("sounds"), cards("music"); v_db, _ = SH.level(voice); In, fc, tags, told = ["-i", silent, "-i", voice], ["[1:a]aresample=48000,aformat=channel_layouts=stereo,apad[v]"], ["[v]"], []; n = 2; form = "aresample=48000,aformat=channel_layouts=stereo"
    if music.get("card") in mus:
        c = mus[music["card"]]; f = os.path.join(APP, "resources", c["use"]["file"]); at = num(music.get("from")); db, _ = SH.level(f, at, length); In += ["-ss", str(at), "-i", f]; fc.append(f"[{n}:a]{form},volume={v_db - K['music_under'] - db:.1f}dB,afade=t=in:d=0.15,afade=t=out:st={max(0, length - .9):.2f}:d=0.9[m]"); tags.append("[m]"); n += 1; told.append(f"{c['what'][:50]}, {K['music_under']} dB under the voice")
    for i, x in enumerate(X):
        f = os.path.join(APP, "resources", snd[x["card"]]["use"]["file"]); at = (int(x["at"]) - 1) / FPS; long = min(1.6, length - at - .05)
        if long < .3: continue
        mean, top = SH.level(f, 0, long); g = min(v_db - 7 - min(8, num(x.get("under"))) / 2 - mean, v_db + 7 - top); In += ["-i", f]; fc.append(f"[{n}:a]{form},atrim=0:{long:.2f},afade=t=out:st={max(0, long - .5):.2f}:d=0.5,volume={g:.1f}dB,adelay={round(at * 1000)}|{round(at * 1000)}[s{i}]"); tags.append(f"[s{i}]"); n += 1; told.append(f"{x['card']} at {at:.1f} s")
    r = programs.run(["ffmpeg", "-y", "-v", "error", "-nostdin", *In, "-filter_complex", ";".join(fc + ["".join(tags) + f"amix=inputs={len(tags)}:duration=longest:normalize=0,volume={max(0, min(9, -16 - v_db)):.1f}dB,alimiter=limit=0.89[a]"]), "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{length:.3f}", out], 300, "laying the sound")
    if r.returncode: raise Broke("the sound could not be laid: " + (r.stderr or "")[-300:])
    return told
@tool("st_cut", "Films the page picture by picture and lays voice, music and sounds under it: the video with a green place for the speaker, the same with a black one, sheets, and what was measured")
def st_cut(job, maker):
    from PIL import Image
    C = compile_(job); K, L = C["K"], C["L"]; D = [job.read(x).get("data") or {} for x in job.used]; voice = next((d["voice"] for d in D if d.get("voice")), None); wpm = next((d["wpm"] for d in D if d.get("wpm")), None); whole = L[-1]["b"]; long = whole / FPS
    if not voice or not os.path.isfile(voice): raise Broke("there is no voice to lay under the video", True)
    music = next((o for x in job.used for o in [SH.music_of(job.read(x)["text"])] if "card" in o), {}); d = home(job, "cut"); page = page_of(C, d); v = max([int(re.search(r"video v(\d+)", q)[1]) for q in glob.glob(os.path.join(glob.escape(d), "video v[0-9]*.mp4"))] + [0]) + 1; small = home(job, "final"); tiny = []; out = {}
    with safe.heavy("filming a page", sort="stills"):
        big = safe.tmpdir("studio_"); dark = safe.tmpdir("studio_b_")
        try:
            job.tell("Films every picture"); shoot(page, big, list(range(1, whole + 1))); black = [f for m in L if m["ground"] != "page" for f in range(m["a"], m["b"] + 1)]; job.tell("The same with a black place for the speaker"); shoot(page, dark, black, "black")
            for f in range(1, whole + 1):
                s = Image.open(os.path.join(big, f"f{f:05d}.jpg")).convert("RGB").resize((640, 360), Image.BILINEAR); s.save(os.path.join(small, f"f{f:05d}.jpg"), quality=86)
                if f % 6 == 1: tiny.append(np.asarray(s.resize((128, 72), Image.BOX)))
                if not os.path.isfile(os.path.join(dark, f"f{f:05d}.jpg")): shutil.copyfile(os.path.join(big, f"f{f:05d}.jpg"), os.path.join(dark, f"f{f:05d}.jpg"))
            for name, q in (("", big), (" black", dark)):
                silent = os.path.join(d, "silent.mp4"); f = os.path.join(d, f"video v{v}{name}.mp4")
                if programs.run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-framerate", str(FPS), "-i", os.path.join(q, "f%05d.jpg"), "-an", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "veryfast", "-threads", "6", silent], 900, "joining the pictures").returncode: raise Broke("the pictures could not be joined")
                told = with_sound(job, silent, f, voice, music, C["sounds"], long, K); os.remove(silent); out[name] = f.replace("\\", "/")
        finally: shutil.rmtree(big, ignore_errors=True); shutil.rmtree(dark, ignore_errors=True)
    m = measures(C, tiny, wpm); m["loud_db"], m["peak_db"] = SH.level(out[""]); safe.write_json(os.path.join(home(job), "measures.json"), m); old = earlier_videos(job.run); share, rows = consistent(m, old); files = []; at = lambda f: next((q["n"] for q in L if q["a"] <= f <= q["b"]), 0); P = list(range(8, whole + 1, 15))
    for k in range(0, len(P), 24): f = os.path.join(d, f"sheet v{v} part {k // 24 + 1}.jpg"); files.append(f); sheet([(os.path.join(small, f"f{q:05d}.jpg"), f"{q}  M{at(q)}") for q in P[k:k + 24]], 6, 300, f)
    bad = [x for w in C["bad"].values() for x in w]; text = [f"Version {v}: {long:.1f} s, {len(L)} moments. Under the voice: {'; '.join(told) or 'nothing'}. The speaker's place is green in the first file, black in the second."] + [f"CODE still sees: {x}" for x in bad[:8]] + ["MEASURED: " + ", ".join(f"{k} {x}" for k, x in m.items() if k != "colours")]
    text += [f"AGAINST THE {len(old)} EARLIER VIDEO{'S' if len(old) > 1 else ''} OF THIS PROJECT (the same feeling, not better or worse): {share * 100:.0f}% of the numbers are the same"] + [f"- {k}: {a} here, {b} there" + ("" if ok else "   <- OTHER") for k, a, b, ok in rows] if rows else ["This is the first video of the project: nothing to compare with yet"]
    res = {}
    for g in job.gives: k = job.run.Q[g]["kind"]; res[g] = content(text[0], [out[""], out[" black"]], {"film": out[""], "version": v}) if k == "video" else content("Two pictures a second of the finished video. Above each stands its picture number and its moment (M). The green shape is where the speaker will be laid in: it is meant.", files, {"version": v}) if k == "list" else content("\n".join(text), [], {"measures": m, "same": share})
    return {**res, "said": text[0]}
check("st_orders")(SH.ms_orders)
def tidy_orders(job, out):
    """a moment too long or too short, or one too many, is put right by code: asking the dearest agent again for it costs as much as its whole look"""
    if not out.get("look_orders"): return out
    L = SH.moments_of(out["look_orders"])[:7]
    if not L: return out
    return {**out, "look_orders": "\n".join(f"## Moment {x['n']} | {a}-{b} | {x['ask']}" for x in L for a, b in [(x["a"], min(x["a"] + 89, max(x["a"] + 11, x["b"])))])}
MERGE["st_orders"] = tidy_orders
@tool("st_moments", "Lays each moment the reviewer named on a strip of twelve pictures, with its question under it, for its watchers")
def st_moments(job, maker):
    d = home(job, "moments"); small = home(job, "final"); L = SH.moments_of(next((job.read(x)["text"] for x in job.used if SH.MOMENT.search(job.read(x)["text"])), "")); v = next(((job.read(x).get("data") or {}).get("version") for x in job.used if (job.read(x).get("data") or {}).get("version")), 0); last = len(glob.glob(os.path.join(glob.escape(small), "f*.jpg"))); files = []
    for x in L:
        a, b = max(1, min(x["a"], last)), max(1, min(x["b"], last)); F = sorted({round(a + (b - a) * k / 11) for k in range(12)}); f = os.path.join(d, f"Moment {x['n']} v{v} {safe_hash([a, b, x['ask']])}.jpg"); files.append(f); sheet([(os.path.join(small, f"f{q:05d}.jpg"), str(q)) for q in F], 4, 420, f, f"MOMENT {x['n']}, pictures {a} to {b} of the video (30 are one second), in their order. The green shape stands for the speaker, who is laid in later. THE QUESTION: {x['ask']}")
    return give(job, "\n".join(f"Moment {x['n']}: pictures {x['a']}-{x['b']}: {x['ask']}" for x in L), files, None, f"{len(L)} moments")
import flow_tools_bench                                                       # one agent that makes the whole picture at its own workbench (research/inside the app/level)
import flow_tools_talkshort                                                   # a short out of a raw talk, by an editor and a maker (research/inside the app/talk)
import importlib, sys as _sys; importlib.reload(_sys.modules["flow_tools_talkshort"])      # so the route tools/fresh renews these boxes too
import flow_tools_talkfew; importlib.reload(_sys.modules["flow_tools_talkfew"])      # the same short by the fewest agents (research/inside the app/breakdown few)
import flow_tools_talkform3; importlib.reload(_sys.modules["flow_tools_talkform3"])      # the same short, form 3: a team inside every agent (research/inside the app/structure)
import flow_tools_piece; importlib.reload(_sys.modules["flow_tools_piece"])      # a piece of a reference in three forms (research/inside the app/who tells whom)
