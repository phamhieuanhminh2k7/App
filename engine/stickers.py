# The sticker chooser: code, so no agent ever searches the whole library.
#   lib = load()                      the pieces of the skill's sticker library that are kept (index.json of "among_us_short resources")
#   v = Video(rules=Rules())          one video's memory: what was used, the feelings in a row, the seconds
#   choose("I wanted them to sweat.", around=("prev", "next"), t=12.5, video=v, lib=lib, avoid=[[x0,y0,x1,y1], ...], canvas=(1080,1920))
#       -> {"picks": [up to 3 {"id", "file", "feeling", "score", "box"}], "none": None or the reason, "feelings": {...}}
#   commit(v, pick, t)                the chosen piece is now used (the rules look at it for the next sentence)
# Rules kept by code: never the same piece (nor the same emoji, still or moving) twice in a video; never two of the same feeling in a row;
# at most `per_minute` in any minute and `min_gap` seconds between; never on top of a box in `avoid` (text and faces, found by engine/find.py);
# a piece used often in earlier videos counts less. Most sentences get "none": a sentence needs a clear feeling in its words.
# Tags alone can choose (free); ask_pick() lets a cheap model choose among the 3 (finder.md form CHOOSE).
import os, sys, re, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
import resources as R, safe

SKILL = "among_us_short"
STOP = set("a an the and or of on in at to for each every with that this from by is are it its i me my he she they them his her we you was were be been had has have not no so as but if then than do did".split())

# (words, feeling, weight): what a sentence of a first-person Among Us story says about itself. A sentence needs 3 points to want a sticker (set after the first judged test: at 2 points most picks were judged "should be none").
LEXICON = [
 (r"\b(plan|planned|calculat\w*|think|thought|figure[ds]?|realiz\w*|strategy|logic\w*|deduc\w*|reason\w*|assum\w*|stage[ds]?|impersonat\w*)\b", "thinking", 1),
 (r"\b(idea|brilliant|genius|clever|smart|simple|trick|outsmart\w*|mastermind)\b", "idea", 2),
 (r"\b(watch\w*|shadow\w*|follow\w*|stared?|noticed?|saw|seen|eyes|suspect\w*|suspicious|sus|doubt\w*|spy|spied|cameras?|cams?|trusted no one|trust no one)\b", "suspicion", 2),
 (r"\b(shock\w*|gasp\w*|impossible|no way|screamed|scream\w*|couldn'?t believe|unbelievable|suddenly|out of nowhere|bang)\b", "shock", 2),
 (r"\b(lie[ds]?|lying|fake[ds]?|pretend\w*|innocent|alibi|swear|swore|disguise\w*|deceiv\w*|fool\w*|convinc\w*|cover\w*|mislead\w*)\b", "lying", 2),
 (r"\b(caught|busted|exposed|found out)\b", "alert", 3),
 (r"\b(revealed?|accus\w*|blame[ds]?|voted? (?:me|out)|thrown out|ejected)\b", "alert", 1),
 (r"\b(nervous\w*|panic\w*|scared|afraid|tense|sweat\w*|heart|pounding|risk\w*|hold my breath|trembl\w*|frozen|trapped|corner\w*|no way out|one wrong)\b", "sweat", 2),
 (r"\b(funny|laugh\w*|joke[ds]?|haha|lol|ridiculous|hilarious|easy|pathetic|mindless|statue|clueless|dumb|stupid)\b", "laughing", 2),
 (r"\b(alone|lonely|quit|abandon\w*|lost|gone|sad|cry\w*|failed|ruined|defeat\w*|lose|losing|doomed|hopeless)\b", "crying", 2),
 (r"\b(angry|furious|rage|raging|hate[ds]?|betray\w*|furiously|livid)\b", "anger", 2),
 (r"\b(won|win|victory|perfect\w*|worked|success\w*|flawless|triumph\w*|outplayed|checkmate|ahead|mastered|nobody could|untouchable)\b", "victory", 2),
 (r"\b(seconds?|minutes?|clock|timer|countdown|too late|ticking|running out|hurry|in time|deadline)\b", "time", 1),
 (r"\b(\d+|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty\S*|thirty\S*|sixteen|fifteen) (seconds?|minutes?)\b", "time", 2),
 (r"\b(body reported|dead body reported|reported the body|used? vent|inside a vent|out of a vent|came out of the vent)\b", "alert", 3),
 (r"\b(kill\w*|knife|blood\w*|murder\w*|dead|die[ds]?|dying|eject\w*|corpse|body|bodies|stab\w*|victim\w*|buried)\b", "danger", 1),
 (r"\b(why|wondering|mystery|unknown|nobody knew|who|how)\b|\?", "question", 1),
 (r"\b(wait|but|except|however|only one|until|turns out|twist|then everything)\b", "alert", 1),
]
FEELING_LINKS = {"alert": ["suspicion", "shock", "danger"], "fear": ["sweat", "shock"], "sweat": ["fear"], "idea": ["thinking"], "thinking": ["idea", "question"], "danger": ["dead", "anger", "alert"],
                 "dead": ["danger", "crying"], "question": ["thinking", "suspicion"], "laughing": ["cool"], "victory": ["cool", "laughing"], "crying": ["tired", "dead"], "lying": ["suspicion", "cool", "laughing"],
                 "shock": ["fear", "alert"], "suspicion": ["thinking", "alert"], "anger": ["danger"], "time": ["alert", "sweat"], "cool": ["victory", "laughing"], "tired": ["crying"]}
SLOTS = [(0.74, 0.04), (0.04, 0.04), (0.39, 0.04), (0.74, 0.30), (0.04, 0.30), (0.74, 0.62), (0.04, 0.62)]        # top-right first, then top-left, top-middle, the sides (fractions of the picture)

class Rules:
    def __init__(self, per_minute=4, min_gap=6.0, size=0.22, threshold=3.0, repeat_penalty=0.35):
        self.per_minute, self.min_gap, self.size, self.threshold, self.repeat_penalty = per_minute, min_gap, size, threshold, repeat_penalty

class Video:
    """one video's memory"""
    def __init__(self, rules=None): self.rules = rules or Rules(); self.used = []; self.ids = set(); self.groups = set()

def words(x): return [w for w in re.findall(r"[a-z]+", str(x).lower()) if w not in STOP and len(w) > 2]

def usage_file(skill=SKILL): return os.path.join(R.skill_folder(skill), "stickers", "usage.json")
def usage(skill=SKILL): return safe.read_json(usage_file(skill), {}) or {}

def prepare(e):
    """one index entry -> a piece the chooser knows (or None when it is not kept)"""
    if not e.get("feeling") or e.get("keep") is False: return None
    kw = set(words(" ".join([str(e.get("shows", "")), str(e.get("use_when", "")), " ".join(e.get("tags") or []), str(e.get("group", ""))])))
    return {"id": e["id"], "file": e["file"], "path": e.get("path"), "feeling": e["feeling"], "tone": e.get("tone", "quiet"), "group": e.get("group") or e["id"], "shows": e.get("shows", ""),
            "use_when": e.get("use_when", ""), "never_when": e.get("never_when", ""), "animated": bool(e.get("animated")), "transparent": e.get("transparent"), "kw": kw, "tags": set(e.get("tags") or [])}

def load(skill=SKILL):
    return [p for p in (prepare(e) for e in R.items("skill", skill, "picture")) if p]

def feelings(sentence, around=()):
    """-> {feeling: points}: what the words of the sentence (and, a quarter as much, of its neighbours) say"""
    out = {}
    for k, text in enumerate([sentence] + list(around)):
        for rx, f, w in LEXICON:
            n = len(set(m.group(0).lower() for m in re.finditer(rx, text.lower())))
            if n: out[f] = out.get(f, 0) + (w * min(n, 2) if k == 0 else 0.25 * w)
    return out

def overlap(a, b):
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])

def place(rules, canvas, avoid, margin=24):
    """the first slot where a piece does not touch any box of `avoid` -> [x0,y0,x1,y1] or None"""
    W, H = canvas; s = int(rules.size * W)
    for fx, fy in SLOTS:
        box = [int(fx * W), int(fy * H), int(fx * W) + s, int(fy * H) + s]; pad = [box[0] - margin, box[1] - margin, box[2] + margin, box[3] + margin]
        if not any(overlap(pad, a) for a in avoid): return box
    return None

def blocked(video, t):
    """why no piece may be laid now (the rate), or None"""
    r = video.rules
    if t is None: return None
    if video.used and t - video.used[-1][0] < r.min_gap: return f"the last piece was {t - video.used[-1][0]:.1f} s ago (at least {r.min_gap:.0f})"
    if len([1 for a, *_ in video.used if t - 60 < a <= t]) >= r.per_minute: return f"{r.per_minute} pieces in the last minute already"
    return None

def choose(sentence, around=(), t=None, video=None, lib=None, avoid=(), canvas=(1080, 1920), n=3, skill=SKILL, use_usage=True):
    video = video or Video(); lib = load(skill) if lib is None else lib; F = feelings(sentence, around); r = video.rules
    top = sorted(F.items(), key=lambda kv: -kv[1])
    if not top or top[0][1] < r.threshold: return {"picks": [], "none": "the sentence carries no clear feeling", "feelings": F}
    why = blocked(video, t)
    if why: return {"picks": [], "none": why, "feelings": F}
    last = video.used[-1][2] if video.used else None; use = usage(skill) if use_usage else {}
    sw = set(words(sentence)); aw = set(words(" ".join(around))); scored = []
    for p in lib:
        if p["id"] in video.ids or p["group"] in video.groups: continue
        if last and p["feeling"] == last: continue
        s = F.get(p["feeling"], 0) * 1.0
        for f, pts in F.items():
            if f != p["feeling"] and (f in FEELING_LINKS.get(p["feeling"], []) or f in p["tags"]): s += pts * 0.4
        if s <= 0: continue
        s += 0.5 * len(sw & p["kw"]) + 0.15 * len(aw & p["kw"]) - r.repeat_penalty * math.log1p(use.get(p["group"], 0))
        scored.append((s, p))
    scored.sort(key=lambda x: (-x[0], x[1]["id"])); picks, groups = [], set()
    for s, p in scored:
        if p["group"] in groups: continue
        box = place(r, canvas, avoid)
        if box is None: return {"picks": [], "none": "no free place that is clear of text and faces", "feelings": F}
        groups.add(p["group"]); picks.append({"id": p["id"], "file": p["file"], "feeling": p["feeling"], "score": round(s, 2), "box": box, "shows": p["shows"], "use_when": p["use_when"], "never_when": p["never_when"], "animated": p["animated"]})
        if len(picks) >= n: break
    return {"picks": picks, "none": None if picks else "nothing in the library fits what is left", "feelings": F}

def commit(video, pick, t, lib=None):
    """the chosen piece is used: the rules see it from now on"""
    g = next((p["group"] for p in (lib or load()) if p["id"] == pick["id"]), pick["id"])
    video.used.append((t if t is not None else 0.0, pick["id"], pick["feeling"])); video.ids.add(pick["id"]); video.groups.add(g)

def finish(video, skill=SKILL, lib=None):
    """at the end of a video: its pieces counted into the library's use (a piece that is used a lot is chosen less)"""
    u = usage(skill); G = {p["id"]: p["group"] for p in (lib or load(skill))}
    for _, i, _ in video.used: u[G.get(i, i)] = u.get(G.get(i, i), 0) + 1
    os.makedirs(os.path.dirname(usage_file(skill)), exist_ok=True); safe.write_json(usage_file(skill), u); return u

def ask_pick(sentence, around, picks, model="haiku"):
    """a cheap model chooses among the code's picks (finder.md form CHOOSE) -> (index or None, dollars)"""
    import finder
    if not picks: return None, 0.0
    rows = "\n".join(f"{i + 1}. {p['shows']} | feeling: {p['feeling']} | use when: {p.get('use_when', '')} | never when: {p.get('never_when', '')}" for i, p in enumerate(picks))
    ctx = f"BEFORE: {around[0]}\n" if len(around) > 0 and around[0] else ""; ctx += f"AFTER: {around[1]}\n" if len(around) > 1 and around[1] else ""
    d, w = finder._ask(f"stickers: choose ({model})", f"CHOOSE\n{ctx}SENTENCE: {sentence}\nPIECES (data):\n{rows}", model=model)
    k = d.get("pick"); return (int(k) - 1 if str(k).isdigit() and 0 < int(k) <= len(picks) else None), w

def for_lines(lines, canvas=(1080, 1920), avoid=None, skill=SKILL, model=None, rules=None, lib=None):
    """one video (or one part of it) at once: lines = [{"id", "text", "a", "b"}] in the order they are said (a, b: seconds). avoid(t) -> the boxes
    of text and faces at second t (from engine/find.py; none given: nothing in the way). model: None = tags only (free), "sonnet" or "haiku" chooses
    among the 3. -> [{"line", "a", "b", "pick": {...} or None, "none": why, "dollars"}]. Nothing is written: the caller lays the piece."""
    lib = load(skill) if lib is None else lib; v = Video(rules); out = []; money = 0.0
    for k, l in enumerate(lines):
        around = (lines[k - 1]["text"] if k else "", lines[k + 1]["text"] if k + 1 < len(lines) else "")
        r = choose(l["text"], around, l["a"], v, lib, (avoid(l["a"]) if avoid else []), canvas, skill=skill); pick = r["picks"][0] if r["picks"] else None; w = 0.0
        if pick and model:
            i, w = ask_pick(l["text"], around, r["picks"], model); pick = r["picks"][i] if i is not None else None; money += w
        if pick: commit(v, pick, l["a"], lib)
        out.append({"line": l["id"], "a": l["a"], "b": l["b"], "pick": pick, "none": None if pick else (r["none"] or "the model chose none"), "dollars": w})
    return out

def as_text(plan, skill=SKILL):
    """the plan as the lines an effects agent reads (one per line that has a piece; the lines with none are left out)"""
    rows = []
    for x in plan:
        p = x["pick"]
        if p: rows.append(f"{x['line']} ({x['a']:.1f}-{x['b']:.1f} s): sticker {p['id']} ({'moving' if p['animated'] else 'still'}, {p['feeling']}: {p['shows']}), file {os.path.join(R.folder_of('skill', skill), p['file']).replace(chr(92), '/')}, place box {p['box']}")
    return "STICKERS (chosen by code, use exactly these and no others; a line not listed gets none)\n" + ("\n".join(rows) if rows else "none in this part")
