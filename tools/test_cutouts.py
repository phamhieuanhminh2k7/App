# The free test of the cut-outs (chat lines, vote cards, the vote grid, the meeting banners) of the Among Us Shorts. No model is paid.
# For each case: find it (code), draw it exactly as it will stand in the 1080 x 1920 Short (the app's own Drawer), read the drawn picture
# back with the same text reading (Windows OCR) and measure:
#   words  the right words are read back from the drawn picture (similarity 0.8 or more)
#   tall   the line of those words is at least TALL px high on the 1920 px frame. Why 50: the owner's accepted chat lines (video 03) measure
#          65-69 px; the captions are a 62 px font; below 50 px a line reads as small print on a phone (50 px is about 3.5 mm on a 6" phone)
#   sharp  the edge width of the letters (contrast / steepest step, in px) is at most SHARP. A crisp source letter measures 1.3-1.4,
#          a plain 2x enlargement 2.4-2.6, the accepted video 2.5-2.8 after video compression: we ask for better than that, before encoding
#   whole  nothing is cut off: the words lie wholly inside the cut (in the recording) and do not touch the edge of the drawn picture
#   alone  the cut holds only that line or card: no other chat line or other player's name of the same size is read in it (the
#          speaker's name above the words and the colour under the avatar belong to the line)
#   count  (the vote grid) every vote count asked for is read back as a number at least TALL px high (the right part of the grid is
#          read on its own too: Windows' reader skips a big lone number in a busy picture)
#   python tools/test_cutouts.py cases                 the cases from the state files (kept in cache/short/cutouts/cases.json)
#   python tools/test_cutouts.py run old|new [--only chat,card,grid,banner] [--first N] [--ids a,b] [--tag x]  -> cache/short/cutouts/<way>/results.json, sheets
#      "old" = the cut-outs as the flow laid them before (find's box + the styles bubble/card/screen/banner); run it with
#      CUTOUT_ENGINE=<the app's engine as it was> for a true baseline. "new" = the ready-made pieces (engine/cutout.py)
#   python tools/test_cutouts.py pairs --ids a,b,...   before and after side by side for the owner (cache/short/cutouts/before-after*.jpg)
# The recordings are private: they are read where they lie, nothing is copied out of cache\. Without them the test says so and stops.
import os, sys, re, json, time, glob, argparse, difflib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path[:0] = [os.environ.get("CUTOUT_ENGINE") or os.path.join(APP, "engine"), HERE]      # CUTOUT_ENGINE: another copy of the engine (the baseline: the app as it was)
os.environ.setdefault("HEAVY_LOCK", os.path.join(APP if os.path.basename(os.path.dirname(APP)) != "cache" else os.path.dirname(os.path.dirname(APP)), "cache", "heavy.lock"))
from PIL import Image, ImageDraw, ImageFont
import find as F
if os.path.basename(os.path.dirname(APP)) == "cache": F.CACHE = os.path.join(os.path.dirname(os.path.dirname(APP)), "cache", "find")      # a worktree reads what the app read before
OUT =os.path.join(APP, "cache", "short", "cutouts") if os.path.basename(os.path.dirname(APP)) != "cache" else os.path.join(os.path.dirname(os.path.dirname(APP)), "cache", "short", "cutouts")
FOOT = r"D:\Claude\Among us (2)\analyzed footage"
RECS = ["2026-12-17/Recording 2026-12-17 205822", "2026-12-16/Recording 2026-12-16 214402", "2026-12-14/Recording 2026-12-14 135808"]
TALL, SHARP, WORDS = 50, 2.2, 0.8
COLOURS = set(F.norm("red blue green pink orange yellow black white purple brown cyan lime maroon rose banana gray grey tan coral"))     # the colour under an avatar is part of the card
EXAMPLE = next((p for p in (os.path.join(APP, "example", "i_solved_it", "project.json"), r"D:\Claude\App\example\i_solved_it\project.json") if os.path.exists(p)), "example/i_solved_it").replace("\\", "/")

FLOW = [("card", 230, "Xavier", {}), ("card", 60, "impostor", {}), ("card", 89.5, "Terminal", {}), ("card", 252, "Salami", {}), ("card", 225, "impostor", {}),
        ("card", 230, "GABO", {}), ("chat", 223.5, "yellow viper", {"who": "Salami", "colour": "Rose"}), ("chat", 235.5, "100%", {})]

# ---------- the cases, from the state files ----------
def sec(m, s): return int(m) * 60 + int(s)
def cases():
    out = []
    for n, r in enumerate(RECS):
        st = os.path.join(FOOT, r + " - state.md"); rec = os.path.join(FOOT, r + ".mp4")
        if not os.path.exists(st) or not os.path.exists(rec): continue
        text = open(st, encoding="utf-8").read(); who = {}
        for c, name in re.findall(r"^\|\s*([A-Z][a-z]+)\s*\|\s*([^|]+?)(?:\s*\(the owner\))?\s*\|\s*(?:alive|voted|found|left|killed|dead|ejected|disconnected)[^|]*\|", text, re.M): who[c] = name.strip()
        chats, votes = [], []
        for m in re.finditer(r"^\|\s*(\d+):(\d\d)\s*\|(.*)$", text, re.M):
            t = sec(m[1], m[2]); row = m[3]
            for c, name, w in re.findall(r'CHAT \[([A-Za-z]+)\] ([^:"]+?): "([^"]+)"', row):
                if "*" in w or len(w) < 2 or "typ" in row[row.find(w) + len(w):row.find(w) + len(w) + 30]: continue
                if any(x["words"] == w and abs(x["t"] - t) < 20 for x in chats): continue
                chats.append({"rec": n, "t": t, "kind": "chat", "words": w, "who": name.strip(), "colour": c})
            v = re.search(r"VOTE (?!\(notice)(.*?)(?:\| *$|$)", row)
            if v:
                vt, counts = v[1], {}
                fin = re.search(r"Final at (?:00:)?(\d+):(\d\d)", vt); tt = sec(*fin.groups()) if fin else t
                for c, name in who.items():
                    k = re.search(rf"(?:\b{c}\s+)?\b{re.escape(name)}\s+(\d+)\b", vt) or re.search(rf"\b{c}\s+(\d+)\b", vt)
                    if k: counts[name] = int(k[1])
                k = re.search(r"Skipped(?: Voting)?\s+(\d+)", vt)
                if k: counts["Skipped"] = int(k[1])
                if len(counts) >= 2: votes.append({"rec": n, "t": tt + 0.5, "counts": counts})
        for m in re.finditer(r"^### (\d+):(\d\d) Meeting \d+ starts: (Dead body reported|Emergency meeting)", text, re.M):
            out.append({"rec": n, "t": sec(m[1], m[2]), "kind": "banner", "words": m[3].upper()})
        step = max(1, len(chats) // 14); pick = chats[::step][:14]
        longs = [c for c in chats if len(c["words"]) >= 22 and c not in pick][:2]; out += pick + longs
        for v in votes:
            out.append({"rec": n, "t": v["t"], "kind": "grid", "counts": v["counts"], "words": max(v["counts"], key=v["counts"].get)})
            for name, k in sorted(v["counts"].items(), key=lambda x: -x[1])[:2]:
                if name != "Skipped": out.append({"rec": n, "t": v["t"], "kind": "card", "words": name})
    for k, c in enumerate(out): c["id"] = f"{c['kind']}{k:03d}"
    if os.path.exists(os.path.join(FOOT, RECS[0] + ".mp4")):                   # the cases agent `flow` found failing in its run of video 05 (cache/short-log/for-cutouts.md)
        for k, (kind, t, w, more) in enumerate(FLOW): out.append({"rec": 0, "t": t, "kind": kind, "words": w, **more, "id": f"flow_{kind}{k:02d}"})
    os.makedirs(OUT, exist_ok=True); json.dump(out, open(os.path.join(OUT, "cases.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    from collections import Counter; print(Counter(c["kind"] for c in out)); return out

# ---------- the cut-out as the flow lays it ----------
def found_old(f, words, hold):
    """the call in engine/crew_slots.py found(), as it was: find over hold +-5 s, the block's box"""
    d = F.find(f, str(words), max(0, float(hold) - 5), float(hold) + 5)
    return {"hold": round(float(d["at"]), 2), "box": [int(x) for x in d["box"]]} if d.get("found") else None
def item_old(c, rid, f):
    k = c["kind"]
    if k in ("chat", "card"):
        fd = found_old(f, c["words"], c["t"]); hold, box = (fd["hold"], fd["box"]) if fd else (c["t"], "chat_3" if k == "chat" else "card_11")
        if k == "chat": return {"kind": "scene", "style": "chat", "parts": [{"kind": "cutout", "style": "bubble", "resource": rid, "source": {"hold": hold}, "crop": box}]}, hold, box
        return {"kind": "scene", "style": "on_blur", "parts": [{"kind": "cutout", "style": "card", "resource": rid, "source": {"hold": hold}, "crop": box}]}, hold, box
    if k == "grid": return {"kind": "scene", "style": "on_blur", "parts": [{"kind": "cutout", "style": "screen", "resource": rid, "source": {"hold": c["t"]}, "crop": "grid"}]}, c["t"], "grid"
    return {"kind": "scene", "style": "on_blur", "parts": [{"kind": "cutout", "style": "banner", "resource": rid, "source": {"from": c["t"] + 0.5, "to": c["t"] + 1.5}, "crop": "banner"}]}, c["t"] + 1.0, "banner"
def item_new(c, rid, f):
    """the named pieces: the agent gives recording, second, words (and who, colour, counts); code finds and draws"""
    k = c["kind"]; extra = {x: c[x] for x in ("who", "colour") if c.get(x)}
    if k == "chat": return {"kind": "scene", "style": "chat", "parts": [{"kind": "cutout", "piece": "chat_line", "resource": rid, "source": {"hold": c["t"]}, "words": c["words"], **extra}]}, None, None
    if k == "card": return {"kind": "scene", "style": "on_blur", "parts": [{"kind": "cutout", "piece": "vote_card", "resource": rid, "source": {"hold": c["t"]}, "words": c["words"]}]}, None, None
    if k == "grid": return {"kind": "scene", "style": "on_blur", "parts": [{"kind": "cutout", "piece": "vote_grid", "resource": rid, "source": {"hold": c["t"]}, "counts": c["counts"]}]}, None, None
    return {"kind": "scene", "style": "on_blur", "parts": [{"kind": "cutout", "piece": "banner_line", "resource": rid, "source": {"hold": c["t"]}, "words": c["words"]}]}, None, None

# ---------- measuring ----------
def edge_width(im):
    g = np.asarray(im.convert("L"), dtype=np.float32)
    if g.size < 40: return 9.0
    C = np.percentile(g, 98) - np.percentile(g, 2); d = np.concatenate([np.abs(np.diff(g, axis=1)).ravel(), np.abs(np.diff(g, axis=0)).ravel()])
    return round(float(C / max(np.percentile(d, 99.5), 1)), 2)
def redmask(im):
    a = np.asarray(im.convert("RGB")).astype(int); red = (a[..., 0] > 150) & (a[..., 1] < 90) & (a[..., 2] < 110)
    return Image.fromarray(np.where(red, 0, 255).astype(np.uint8)).convert("RGB")
def measure(c, frame, rect, f, hold, src_box):
    """the drawn picture of one case -> the checks"""
    W, H = frame.size; r = [max(0, int(rect[0]) - 4), max(0, int(rect[1]) - 4), min(W, int(rect[2]) + 4), min(H, int(rect[3]) + 4)]
    pic = frame.crop(tuple(r)); k = c["kind"]
    def read(scale):
        """Windows' reader misses letters taller than about 90 px: big words are read on a smaller copy, boxes put back in place"""
        im = redmask(pic) if k == "banner" else pic
        if scale != 1: im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
        up = lambda b: [int(v / scale) for v in b]
        return [{**x, "box": up(x["box"]), "h": int(x["h"] / scale), "words": [{**w, "box": up(w["box"])} for w in x["words"]]} for x in F.ocr(im)]
    tries = []
    for scale in (1, 0.5, 0.35):
        L = read(scale); blk = {"text": " / ".join(x["text"] for x in L), "box": [0, 0, pic.width, pic.height], "lines": L}
        tries.append((F.match(c["words"], blk) if L else (0.0, None, None), L, blk))
        if tries[-1][0][0] >= 0.95: break
    (s, wb, line), L, blk = max(tries, key=lambda x: x[0][0])
    if wb == blk["box"]:                                                        # the whole read matched: the box of the words themselves
        own = [w["box"] for x in L for w in x["words"] if set(F.norm(w["text"])) & set(F.norm(c["words"]))] or [x["box"] for x in L]
        wb = F._union(own); line = max(L, key=lambda x: F.iou(x["box"], wb))
    out = {"read": blk["text"][:160], "score": round(s, 2), "rect": [int(v) for v in rect]}
    out["words"] = s >= WORDS; out["wb"] = wb; out["pic"] = list(pic.size)
    if not wb: out.update(tall=False, sharp=False, whole=False, alone=k in ("grid", "banner"), height=0, edge=None); return out
    hit = [x for x in L if F.iou(x["box"], wb) > 0 or F._inside(x["box"], wb, 2)] or [line]
    h = max(x["h"] for x in hit if x) if any(hit) else wb[3] - wb[1]; out["height"] = h; out["tall"] = h >= TALL
    e = edge_width(pic.crop((max(0, wb[0] - 4), max(0, wb[1] - 4), min(pic.width, wb[2] + 4), min(pic.height, wb[3] + 4)))); out["edge"] = e; out["sharp"] = e <= SHARP
    edge = min(wb[0], wb[1], pic.width - wb[2], pic.height - wb[3]) > 2 + 3
    srcok = True
    if src_box is not None and f:                                               # in the recording: the words wholly inside the cut
        fr = F.at(f, hold); M = [(o, *F.match(c["words"], o)[:2]) for o in fr["cands"]]; M = [x for x in M if x[1] >= 0.6]
        cc, ss, swb = max(M, key=lambda x: F.iou(x[0]["box"], src_box)) if M else (None, 0, None)     # the block the cut was made from
        if cc and swb:
            own = [x["box"] for x in cc["lines"] if F.match(c["words"], {"text": x["text"], "box": x["box"], "lines": [x]})[0] > 0.5] or [swb]
            T = F._union(own); i = F._area([max(T[0], src_box[0]), max(T[1], src_box[1]), min(T[2], src_box[2]), min(T[3], src_box[3])])
            srcok = i >= 0.97 * F._area(T)
    out["whole"] = edge and srcok and s >= WORDS; out["why_not_whole"] = [] if out["whole"] else [x for x, ok in (("touches the edge", edge), ("cut in the recording", srcok), ("words not all read", s >= WORDS)) if not ok]
    if k in ("chat", "card"):
        mine = set(F.norm(c["words"] + " " + c.get("who", "") + " " + c.get("colour", "")))
        name_above = lambda x: k == "chat" and x["box"][3] <= wb[1] + 4 and wb[1] - x["box"][3] < 1.6 * h       # the speaker's name, just above the words
        others = [x["text"] for x in L if x not in hit and x["h"] >= 0.8 * h and len(re.sub(r"[^A-Za-z]", "", x["text"])) >= 3 and len([w for w in set(F.norm(x["text"])) - mine if max(F._sim([w], [k]) for k in COLOURS) < 0.6]) > 0
                  and not name_above(x) and difflib.SequenceMatcher(None, " ".join(F.norm(x["text"])), " ".join(F.norm(c.get("who", "")))).ratio() < 0.7]
        out["alone"] = not others; out["others"] = others[:3]
    else: out["alone"] = True
    if k == "grid":
        one = lambda t: (lambda u: "1" if u in ("l", "I", "|") else u)(t.strip("()[]{}.,:;'"))    # a "1" read as the letter l, or with the badge's round edge as "("
        digits = lambda LL, k=1: sorted(int(one(w["text"])) for x in LL for w in x["words"] if re.fullmatch(r"\d{1,2}", one(w["text"])) and (w["box"][3] - w["box"][1]) / k >= TALL)
        right = pic.crop((int(pic.width * 0.7), 0, pic.width, pic.height))       # Windows' reader skips big lone numbers in a busy picture: the right part is read alone too
        got = max([digits(F.ocr(right)), digits(F.ocr(right.resize((right.width // 2, right.height // 2))), 0.5), digits(L)], key=len)
        g = np.asarray(right.convert("L")); bright = (g > 200).mean(1) > 0.35; per = []      # each white badge read alone too (a lone "1" is skipped in a column of them)
        for y0, y1 in [(s, e) for s, e in zip(*[np.where(np.diff(np.r_[0, bright.astype(int), 0]) == v)[0] for v in (1, -1)]) if e - s > TALL]:
            b = right.crop((0, y0, right.width, y1)); per += max([digits(F.ocr(b))] + [digits(F.ocr(b.resize((int(b.width * q), int(b.height * q)), Image.LANCZOS)), q) for q in (0.75, 0.5)], key=len)[:1]
        got = max([got, sorted(per)], key=len)
        want = sorted(v for v in c["counts"].values()); out["count"] = all(got.count(v) >= want.count(v) for v in set(want)); out["counts_read"] = got
    return out
CHECKS = {"chat": ("words", "tall", "sharp", "whole", "alone"), "card": ("words", "tall", "sharp", "whole", "alone"), "grid": ("count", "sharp", "whole"), "banner": ("words", "tall", "whole")}
def passed(c, m): return all(m.get(x) for x in CHECKS[c["kind"]])

# ---------- one run ----------
def run(way, only=None, first=None, ids=None, tag=""):
    import safe
    cf = os.path.join(OUT, "cases.json")
    recs = [os.path.join(FOOT, r + ".mp4") for r in RECS]
    if not os.path.exists(cf) or not all(os.path.exists(r) for r in recs):
        print("The private recordings (or the case list in cache\\short\\cutouts\\) are not on this PC: the cut-out test is skipped."); return None
    C = [c for c in json.load(open(cf, encoding="utf-8")) if (not only or c["kind"] in only) and (not ids or c["id"] in ids)][:first]
    from edit import Edit
    from draw import Drawer
    d = os.path.join(OUT, way + (f"_{tag}" if tag else "")); os.makedirs(d, exist_ok=True); pj = os.path.join(d, "project.json")
    for x in glob.glob(os.path.join(d, "*.json")) + glob.glob(os.path.join(d, "history", "*")):
        os.remove(x)
    e = Edit(pj)
    ok, a = e.run([{"do": "new", "title": f"cut-out test {way}", "zones": {"band": [0, 388, 1080, 1137]}, "picture_zone": "band", "outside": {"fill": "blurred_copy", "of": "band", "brightness": 0.8}},
                   {"do": "take_over", "from": EXAMPLE}] +
                  [{"do": "bring_in", "id": f"rec{n}", "file": r.replace("\\", "/"), "type": "footage", "private": True, "regions": REGIONS} for n, r in enumerate(recs)])
    if not ok: print(a); return None
    calls, meta = [], []
    for k, c in enumerate(C):
        f = recs[c["rec"]]; t0 = time.time()
        with safe.heavy("cut-out test: find"): sc, hold, box = (item_old if way == "old" else item_new)(c, f"rec{c['rec']}", f)
        sc = {**sc, "id": f"s{k}", "start": k * 1.0, "parts": [{**p, "id": f"s{k}_c"} for p in sc["parts"]]}
        calls.append({"do": "add", "to": "picture", **sc}); meta.append((c, f, hold, box))
        print(f"{c['id']} laid ({time.time() - t0:.1f} s)", flush=True)
    calls.append({"do": "end", "at": len(C) * 1.0})
    ok, a = Edit(pj).run(calls)
    if not ok: print(a); return None
    dr = Drawer(pj); res = []; band = dr.zones["band"]
    with safe.heavy("cut-out test: frames"): dr.media.fetch(dr.needs([k * 1.0 + 0.55 for k in range(len(meta))]))
    for k, (c, f, hold, box) in enumerate(meta):
        t = k * 1.0 + 0.55; i = f"s{k}_c"
        with safe.heavy("cut-out test: draw"):
            frame = dr.frame(t).convert("RGB")
            im, area = dr.piece(i, t); s = dr.cutout_scale(i, t); x, y = dr.where(i, t); w, h = im.width * s, im.height * s
            rect = [band[0] + x - w / 2, band[1] + y - h / 2, band[0] + x + w / 2, band[1] + y + h / 2]
            hold = dr.second(i, t); m = measure(c, frame, rect, f, hold, area)
            if c["kind"] == "grid" and way == "new": rs = dr.resolved(i); m["whole"] = bool(rs.get("found")) and not rs.get("missing"); m["missing"] = rs.get("missing")      # a grid is whole when no card asked for is left out
        m.update(id=c["id"], kind=c["kind"], want=c["words"], t=c["t"], hold=round(hold, 2), crop=[int(v) for v in area], ok=passed(c, m)); res.append(m)
        frame.resize((540, 960)).save(os.path.join(d, f"{c['id']}.jpg"), quality=88)
        print(json.dumps({x: m[x] for x in ("id", "ok", "score", "height", "edge", "words", "tall", "sharp", "whole", "alone") if x in m} | ({"count": m["count"]} if "count" in m else {}), ensure_ascii=False), flush=True)
    json.dump(res, open(os.path.join(d, "results.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    summary(res, way); sheets(res, os.path.basename(d)); return res
REGIONS = {f"chat_{n}": [358, 10 + 148 * (n - 1), 1346, 140 + 148 * (n - 1)] for n in range(1, 6)} | {"banner": [0, 100, 1914, 1078], "grid": [170, 60, 1760, 900]} | {f"card_{r}{c}": [192 + 524 * (c - 1), 203 + 137 * (r - 1), 692 + 524 * (c - 1), 323 + 137 * (r - 1)] for r in range(1, 6) for c in range(1, 4)}

def summary(res, way):
    by = {}
    for r in res: by.setdefault(r["kind"], []).append(r)
    print(f"\n{way}: {sum(r['ok'] for r in res)} of {len(res)} pass ({100 * sum(r['ok'] for r in res) / max(1, len(res)):.0f}%)")
    for k, R in by.items():
        print(f"  {k}: {sum(r['ok'] for r in R)} of {len(R)}" + "".join(f" | {x} {sum(bool(r.get(x)) for r in R)}" for x in CHECKS[k]) + f" | median height {sorted(r.get('height') or 0 for r in R)[len(R) // 2]} px, median edge {sorted(r.get('edge') or 9 for r in R)[len(R) // 2]}")
def sheets(res, way, per=12):
    d = os.path.join(OUT, way)
    try: font = ImageFont.truetype("arialbd.ttf", 22)
    except OSError: font = ImageFont.load_default()
    for n in range(0, len(res), per):
        S = Image.new("RGB", (6 * 270, 2 * 520), (20, 20, 20)); g = ImageDraw.Draw(S)
        for j, r in enumerate(res[n:n + per]):
            p = os.path.join(d, f"{r['id']}.jpg")
            if not os.path.exists(p): continue
            im = Image.open(p).resize((270, 480)); x, y = (j % 6) * 270, (j // 6) * 520; S.paste(im, (x, y + 40))
            g.text((x + 6, y + 4), f"{r['id']} {'PASS' if r['ok'] else 'FAIL'}", fill=(90, 230, 90) if r["ok"] else (255, 90, 90), font=font)
        S.save(os.path.join(d, f"sheet_{n // per + 1:02d}.jpg"), quality=85)

def pairs(ids, name="before-after", per=2):
    """before (left) and after (right), the whole 1080 x 1920 frame, two cases a sheet: for the owner's phone"""
    try: font = ImageFont.truetype("arialbd.ttf", 34)
    except OSError: font = ImageFont.load_default()
    R = {}
    for way in ("old", "new", "old_flow", "new_flow", "new_grid"):
        f = os.path.join(OUT, way, "results.json")
        if os.path.exists(f): R.update({(way.split("_")[0], r["id"]): (r, os.path.join(OUT, way, r["id"] + ".jpg")) for r in json.load(open(f, encoding="utf-8"))})
    out = []
    for n in range(0, len(ids), per):
        S = Image.new("RGB", (1080, per * 1010), (15, 15, 15)); g = ImageDraw.Draw(S)
        for j, i in enumerate(ids[n:n + per]):
            for k, way in enumerate(("old", "new")):
                r, p = R.get((way, i), (None, None))
                if not r or not os.path.exists(p): continue
                S.paste(Image.open(p).resize((540, 960)), (k * 540, j * 1010 + 50))
                g.text((k * 540 + 12, j * 1010 + 8), f"{'BEFORE' if way == 'old' else 'AFTER'}  {'pass' if r['ok'] else 'fail'}  {r.get('height') or 0} px", fill=(90, 230, 90) if r["ok"] else (255, 110, 110), font=font)
        f = os.path.join(OUT, f"{name}{'' if n == 0 else '_' + str(n // per + 1)}.jpg"); S.save(f, quality=90); out.append(f)
    print("\n".join(out)); return out

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(); ap.add_argument("what"); ap.add_argument("way", nargs="?", default="new"); ap.add_argument("--only"); ap.add_argument("--first", type=int); ap.add_argument("--ids"); ap.add_argument("--tag", default=""); g = ap.parse_args()
    if g.what == "cases": cases()
    elif g.what == "run": run(g.way, g.only.split(",") if g.only else None, g.first, g.ids.split(",") if g.ids else None, g.tag)
    elif g.what == "pairs": pairs(g.ids.split(","))
    elif g.what == "summary": summary(json.load(open(os.path.join(OUT, g.way, "results.json"), encoding="utf-8")), g.way)
