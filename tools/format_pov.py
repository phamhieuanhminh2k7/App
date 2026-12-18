# The format pov_meme (a YASB-style POV meme Short from a meeting of the owner's game): its edit list ("beats"), code that turns the
# beats into the app's calls, the two model jobs (write the beats; aim each chat card), their replay test, and the run with eyes.
#   python tools/format_pov.py example <n> <project folder> <input.md> <media...>      an accepted flagship video -> examples/<n>/ (+ beats.json)
#   python tools/format_pov.py replay beats|aim --cands code,haiku:L2,sonnet:L2,opus:L2 [--dry]
#   python tools/format_pov.py run <input.md> <clip.mp4> --title "..." [--beats <file>] [--eyes '{"aim": "sonnet", "check": "sonnet", "review": "opus"}']
# The recipes (sizes, punches, sounds, the bubble, the eject text) are read from the accepted examples and are code: no model is paid for them.
import os, sys, re, json, time, glob, argparse, io, subprocess, tempfile, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE)
os.environ.setdefault("FORMAT_SPEND", os.path.join(APP, "cache", "formats-test", "spend2.jsonl"))
from format_lib import formats, ask, json_in, tool, post, get, plan_now, frames as look_frames, book, edit
from format_pair import parse, render, frames as file_frames, sheets as file_sheets, length
from PIL import Image, ImageDraw, ImageFont
FMT = "pov_meme"
BAND = (0, 388, 1080, 1137)                                                    # the middle band of a "short" video (the app's own zone)

# ---------- an accepted video as its beats (code) ----------
def edl_of(p):
    """project.json of a pov_meme video -> {"bubble", "total", "beats": [...]}: what each shot is, as a model would have to write it"""
    P = next(t for t in p["tracks"] if t["id"] == "picture")["items"]; regions = p["resources"].get("rec", {}).get("regions", {})
    bub = next((i["text"] for t in p["tracks"] if t["id"] in ("over_frame", "over_picture") for i in t["items"] if i.get("style") == "pov"), "")
    S = sorted(P, key=lambda i: float(i["start"]) if isinstance(i["start"], (int, float)) else 0); out = []
    for k, i in enumerate(S):
        a = float(i["start"]); b = float(S[k + 1]["start"]) if k + 1 < len(S) else float(p["end"]); d = round(b - a, 2); src = i.get("source", {})
        if i["kind"] == "scene" and any(x.get("kind") == "cutout" for x in i.get("parts", [])):
            c = next(x for x in i["parts"] if x.get("kind") == "cutout"); big = any(c2["set"].get("scale", 1) >= 1.5 for c2 in i.get("changes", []))
            r = regions.get(c.get("crop")) if isinstance(c.get("crop"), str) else c.get("crop")
            out.append({"kind": "card", "hold": c["source"].get("hold"), "region": r, "big": big, "dur": d})
        elif i.get("resource", "").startswith("r_"): out.append({"kind": "react", "clip": "react_" + i["resource"][2:], "from": src.get("from", 0), "dur": d})
        elif any(x.get("style") == "arrow" for x in i.get("parts", [])) or ("hold" in src and i.get("resource") == "rec"):
            ar = next((x["place"].get("on_footage") for x in i.get("parts", []) if x.get("style") == "arrow"), None); v = (i.get("view") or [[0, 960, 600, 1]])[0]
            out.append({"kind": "votes", "hold": src.get("hold"), "dur": d, "arrow": ar, "at": [v[1], v[2]]})
        elif any((x.get("reveal") or {}).get("how") == "letters" for x in i.get("parts", [])):
            out.append({"kind": "eject", "src": [src.get("from"), src.get("to")], "dur": d, "lines": [x["text"] for x in i["parts"] if x.get("kind") == "text"]})
        elif (i.get("enter") or {}).get("how") == "dissolve" and k >= len(S) - 3: out.append({"kind": "victory", "src": [src.get("from"), src.get("to")], "dur": d})
        else:
            v = i.get("view"); out.append({"kind": "game", "src": [src.get("from"), src.get("to")], "dur": d, "punch": [v[0][1], v[0][2]] if v else None})
    return {"bubble": bub, "total": float(p["end"]), "beats": out}

# ---------- the beats -> the app's calls (code) ----------
STYLES = [{"do": "style", "name": "pov", "font": "Arial", "color": [0, 0, 0], "size": 54, "label_box": {"color": [255, 255, 255], "opacity": 1, "corners": 30}},
          {"do": "style", "name": "arrow", "font": "Segoe UI Symbol", "color": [230, 30, 30], "size": 230, "outline": True},
          {"do": "style", "name": "eject", "font": "Arial", "color": [255, 255, 255], "size": 64, "label_box": {"color": [0, 0, 0], "opacity": 1, "corners": 0}}]
VOICE = {"what_wait", "what_scoff", "what_laugh", "what_low", "what_drawn", "what_no", "dang_come_on", "dang_ugh", "dang_tch", "dang_sigh", "dang_teeth", "dang_bark"}
def rid(f): return re.sub(r"[^a-z0-9_]+", "_", os.path.splitext(os.path.basename(f))[0].lower()).strip("_")
def calls(edl, media):
    """every call of the video, in one edit. media: the clip (first .mp4 that is not react_*) and the sound/reaction files"""
    clip = next(f for f in media if f.lower().endswith(".mp4") and not rid(f).startswith("react_")); have = {rid(f): f for f in media}
    C = [{"do": "set", "items": "video", "outside": {"fill": "color", "color": [0, 0, 0]}}] + STYLES + [{"do": "bring_in", "id": "rec", "file": clip.replace("\\", "/"), "type": "footage", "private": True}]
    used = set(); regions = {}
    for b in edl["beats"]:
        if b["kind"] == "react": used.add(b["clip"])
        if b.get("voice"): used.add(b["voice"])
    used |= {"hit_deep", "hit_deep2", "vine_boom", "whoosh_long"}
    for u in sorted(used):
        if u in have: C.append({"do": "bring_in", "id": "r_" + u[6:] if u.startswith("react_") else u, "file": have[u].replace("\\", "/"), "type": "footage" if u.startswith("react_") else "sound"})
    items, snd, t = [], [], 0.0
    for k, b in enumerate(edl["beats"]):
        i = f"b{k + 1:02d}"; d = float(b.get("dur") or 1.2); kind = b["kind"]
        if kind == "card":
            r = [int(x) for x in b["region"]]; name = f"c{k + 1:02d}"; regions[name] = r; big = b.get("big", True)
            it = {"do": "add", "to": "picture", "kind": "scene", "id": i, "start": round(t, 2), "background": {"color": [0, 0, 0]}, "layout": {"stack": True, "max_width": 1060, "max_scale": 4},
                  "changes": [{"at": f"{i}.start", "set": {"scale": 1.6 if big else 1.25}}, {"at": f"{i}.start", "over": 0.18, "ease": "out", "set": {"scale": 1}}],
                  "parts": [{"id": f"{i}_p", "kind": "cutout", "resource": "rec", "source": {"hold": float(b["hold"])}, "crop": name}]}
            if big: it["effects"] = [{"type": "flash", "start": round(t, 2), "length": 0.1}]
            snd.append(("vine_boom" if k == len(edl["beats"]) - 1 else "hit_deep", i))
        elif kind == "react":
            it = {"do": "add", "to": "picture", "kind": "clip", "id": i, "start": round(t, 2), "resource": "r_" + b["clip"][6:], "source": {"from": float(b.get("from", 0)), "to": round(float(b.get("from", 0)) + d, 2)}}
            snd.append((b.get("voice") if b.get("voice") in have else "hit_deep2", i))
        elif kind == "votes":
            x, y = b.get("at") or [700, 560]
            it = {"do": "add", "to": "picture", "kind": "clip", "id": i, "start": round(t, 2), "resource": "rec", "source": {"hold": float(b["hold"])}, "view": [[0, x, y, 1.25], [0.08, x, y, 1], [1, x, y, 1.04]], "effects": [{"type": "flash", "start": round(t, 2), "length": 0.1}]}
            if b.get("arrow"): it["parts"] = [{"id": f"{i}_arrow", "kind": "text", "style": "arrow", "text": "⬇", "start": f"{i}.start + 0.35", "place": {"on_footage": [int(v) for v in b["arrow"]]}, "enter": {"how": "pop", "length": 0.15}}]
            snd.append(("vine_boom", i))
        elif kind == "eject":
            s0, s1 = b["src"]; L = b.get("lines") or []
            it = {"do": "add", "to": "picture", "kind": "clip", "id": i, "start": round(t, 2), "resource": "rec", "source": {"from": float(s0), "to": float(s1)}, "own_sound": {"volume": 1}, "enter": {"how": "dissolve", "length": 0.4},
                  "parts": [{"id": f"{i}_t{n}", "kind": "text", "style": "eject", "text": line, "start": f"{i}.start + {0.9 + 1.8 * n:.1f}", "place": {"x": 540, "y": 575 + 90 * n}, "reveal": {"how": "letters", "length": 1.4 if n == 0 else 0.9}} for n, line in enumerate(L[:2])]}
            snd.append(("whoosh_long", i))
        elif kind == "victory":
            s0, s1 = b["src"]; it = {"do": "add", "to": "picture", "kind": "clip", "id": i, "start": round(t, 2), "resource": "rec", "source": {"from": float(s0), "to": float(s1)}, "own_sound": {"volume": 1}, "enter": {"how": "dissolve", "length": 0.8}}
        else:
            s0, s1 = b["src"]; it = {"do": "add", "to": "picture", "kind": "clip", "id": i, "start": round(t, 2), "resource": "rec", "source": {"from": float(s0), "to": float(s1)}, "own_sound": {"volume": 1}}
            if b.get("punch"): x, y = b["punch"]; it["view"] = [[0, x, y, 1], [0.05, x, y, 1.5], [0.15, x, y, 1.15], [1, x, y, 1.25]]; it["effects"] = [{"type": "flash", "start": round(t + 0.25, 2), "length": 0.1}]
            elif k: it["effects"] = [{"type": "flash", "start": round(t, 2), "length": 0.1}]; snd.append(("hit_deep", i))
        items.append(it); t += d
    C.append({"do": "set", "items": "rec", "regions": regions}); C += items
    C.append({"do": "add", "to": "over_frame", "kind": "text", "id": "pov", "style": "pov", "text": edl.get("bubble") or "POV :", "start": 0, "length": round(t, 2), "place": {"x": 540, "y": 250}})
    C += [{"do": "add", "to": "sounds", "kind": "sound", "id": f"s{n + 1:02d}", "resource": r, "start": f"{i}.start" if r != "whoosh_long" else f"{i}.start - 0.1", "align": "peak"} for n, (r, i) in enumerate(snd) if r]
    C.append({"do": "end", "at": round(t, 2)}); return C

# ---------- pictures for the model jobs ----------
def grid(clip, t, w=960):
    """the recording at second t with a coordinate grid in the recording's own pixels (every 100 px), for an aimer"""
    d = tempfile.mkdtemp(prefix="pov_")
    try:
        f = os.path.join(d, "f.jpg"); subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", clip, "-frames:v", "1", f], check=True); im = Image.open(f).convert("RGB")
    finally: pass
    W, H = im.size; s = w / W; im = im.resize((w, int(H * s))); g = ImageDraw.Draw(im)
    try: font = ImageFont.truetype("arial.ttf", 12)
    except OSError: font = ImageFont.load_default()
    for x in range(0, W, 100): g.line([(x * s, 0), (x * s, im.size[1])], fill=(255, 0, 255) if x % 500 == 0 else (255, 120, 255), width=1); g.text((x * s + 2, 2), str(x), fill=(255, 255, 0), font=font)
    for y in range(0, H, 100): g.line([(0, y * s), (w, y * s)], fill=(255, 0, 255) if y % 500 == 0 else (255, 120, 255), width=1); g.text((2, y * s + 2), str(y), fill=(255, 255, 0), font=font)
    shutil.rmtree(d, ignore_errors=True); b = io.BytesIO(); im.save(b, "JPEG", quality=85); return b.getvalue(), (W, H)
def clip_sheet(clip, every=1.0): return formats.sheet(clip, every, 300, 6)

# ---------- the two model jobs ----------
def style_lines(fmt=FMT):
    s = formats.read(fmt, "style.md") or ""; return s[:3500]
def beats_prompt(level, example=None):
    """the beat writer: the creative core (which lines become cards, which get a reaction, the bubble, the ending)"""
    t = ("You edit a POV meme Short in the style of the channel YASB from a meeting of an Among Us game. You write its BEATS (an edit list); code builds the video from them.\n"
         "The look is fixed by code: the game in a middle band on black, a white POV bubble at the top all the time, each chat line a card alone on black (a cut-out of that line from the recording) "
         "with a flash and zoom punch and a hit, reaction clips of Light Yagami (react_*.mp4) after the lines that deserve one, the ejection with its text typed in, Victory (or Defeat), and one last chat card as the punchline.\n"
         "RULES: 25 to 45 s in all. Start on 1-2 s of gameplay or the meeting banner. Cards 0.9-1.6 s (long lines up to 2.5 s). Reactions 1.0-1.2 s, at most one per 2-3 cards, after the funniest or most damning lines. "
         "Alternate big (flash, x1.6) and small (x1.25) punches. Votes screen about 2 s. Ejection 4-5 s with the game's lines as text. Victory/Defeat 2.5-3.5 s. Last beat: one chat card that lands as the punchline (a line from earlier that is now ironic, or the last word). "
         "Use only lines of the input; a card's hold is a second a little AFTER the line appears (0.5-1.5 s after the input's second), when it is still on screen. The bubble: lowercase internet speak, 'POV : ...', under 45 characters.\n"
         "Answer with JSON only: {\"bubble\": \"POV : ...\", \"beats\": [{\"kind\": \"game\", \"src\": [a, b], \"dur\": d, \"punch\": [x, y] or null}, {\"kind\": \"card\", \"hold\": s, \"who\": \"name\", \"text\": \"the line\", \"big\": true, \"dur\": d}, "
         "{\"kind\": \"react\", \"clip\": \"react_shock\", \"from\": 0, \"dur\": 1.0, \"voice\": \"what_wait\" or null}, {\"kind\": \"votes\", \"hold\": s, \"dur\": 2.2, \"at\": [x, y], \"arrow\": null}, {\"kind\": \"eject\", \"src\": [a, b], \"dur\": d, \"lines\": [\"X was An Impostor.\", \"0 Impostors remain.\"]}, {\"kind\": \"victory\", \"src\": [a, b], \"dur\": 3}]}\n"
         "Reaction clips: react_shock, react_shock2, react_cold, react_laugh, react_grin, react_smirk, react_think, react_rage, react_planned, react_defeat. Voices (short, optional): what_wait, what_scoff, what_laugh, what_low, what_no, dang_come_on, dang_ugh, dang_tch.")
    if level in ("L2", "L3") and example: t += "\n\nAN ACCEPTED EDIT LIST OF THIS FORMAT (for its rhythm; your moment differs):\n" + json.dumps({"bubble": example["bubble"], "beats": [{k: v for k, v in b.items() if k != "region"} for b in example["beats"]]}, ensure_ascii=False)
    if level == "L3": t += "\n\nTHE CHANNEL'S STYLE\n" + style_lines()
    for r in formats.rules_for(FMT, "beats"): t += f"\nRULE: {r}"
    return t
AIM = ("You aim chat cards. The picture is one frame of an Among Us meeting recording with a grid in the recording's own pixels. Find the chat message named below "
       "(the speaker's small avatar and name, and the text line under it) and give the box around it: from just left of the avatar to just right of the LAST letter of the text "
       "(not the whole empty white strip), from the top of the name to the bottom of the text, with about 8 px to spare. A box cut too tight cuts letters off; a box with a long empty white strip makes the words small. "
       "If the message is not on this frame, say so. Answer with JSON only: {\"box\": [x0, y0, x1, y1] or null, \"seen\": \"the words you read in the box\"}")
def aim(beats, clip, who="haiku", what="aim"):
    """one region per card: a model looks at the frame (or code: the bottom slot) -> beats with "region"; and the cost"""
    worth = 0.0
    for b in beats["beats"]:
        if b["kind"] != "card": continue
        if who == "code": b["region"] = [330, 602, 850, 732]; continue
        if who.endswith("-look"):                                           # a model aims with pictures and may look at its cut-out and correct it 3 times
            from find_check import by_opus
            box, w, _ = by_opus({"id": f"{what} {b.get('hold')}", "fmt": "pov_meme", "clip": clip, "t": float(b["hold"]), "words": b.get("text", ""), "who": b.get("who", ""), "only": False}, who[:-5]); worth += w
            b["region"] = box; continue
        if who == "find":                                                   # code finds the line on screen (engine/find.py): no model, no pixels guessed
            import find as F
            r = F.cut(clip, f"{b.get('who', '')} {b.get('text', '')}".strip(), float(b["hold"]), "card", alt=b.get("text"))
            if r: b["region"], b["hold"], b["seen"] = r["crop"], r["hold"], r["text"]
            else: b["region"], b["seen"] = [330, 602, 850, 732], "not found"
            continue
        pic, (W, H) = grid(clip, float(b["hold"])); a, w = ask(f"{what} {who}", who, "You find things on screenshots precisely.", AIM + f"\n\nTHE MESSAGE: [{b.get('who', '?')}] \"{b.get('text', '')}\"", [pic]); worth += w
        try: d = parse(a); bx = d.get("box")
        except ValueError: d, bx = {}, None
        b["region"] = [max(0, int(bx[0])), max(0, int(bx[1])), min(W, int(bx[2])), min(H, int(bx[3]))] if bx and len(bx) == 4 and bx[2] > bx[0] + 20 and bx[3] > bx[1] + 20 else [330, 602, 850, 732]
        b["seen"] = d.get("seen", "") if bx else "not found"
    return beats, worth

# ---------- scores by code (replay) ----------
def iou(a, b):
    x0, y0, x1, y1 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3]); i = max(0, x1 - x0) * max(0, y1 - y0)
    return i / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i or 1)
def aim_score(ref, got):
    """the regions of the same cards against the accepted ones: mean overlap (0-1), as 0-10"""
    R = [b for b in ref["beats"] if b["kind"] == "card"]; G = [b for b in got["beats"] if b["kind"] == "card"]
    return round(10 * sum(iou(r["region"], g["region"]) for r, g in zip(R, G)) / max(1, len(R)), 2)
def beats_score(ref, got):
    """shape of the beat list against the accepted one: length, number of cards and reactions, the ending in order -> 0-10"""
    def kinds(e): return [b["kind"] for b in e["beats"]]
    tot = sum(float(b.get("dur") or 0) for b in got["beats"]); K, R = kinds(got), kinds(ref)
    s = 2.5 * (1 if 25 <= tot <= 45 else max(0, 1 - min(abs(tot - 25), abs(tot - 45)) / 10))
    s += 2.5 * max(0, 1 - abs(K.count("card") - R.count("card")) / max(3, R.count("card")))
    s += 1.5 * max(0, 1 - abs(K.count("react") - R.count("react")) / 3)
    end = [k for k in K if k in ("votes", "eject", "victory")]; s += 2.0 * (end == [k for k in R if k in ("votes", "eject", "victory")])
    s += 1.5 * (K[-1] == "card"); return round(s, 2)

# ---------- examples ----------
def example(n, proj, inp, media):
    logs = os.path.join(os.path.dirname(os.path.dirname(proj.rstrip("/\\"))), "logs")
    formats.create(FMT, "test: POV meme Shorts in the YASB style", "A YASB-style POV meme Short (25-45 s) from a meeting of the owner's game: game band on black, POV bubble, one chat card at a time with reactions, ejection, Victory and a punchline card.")
    d = formats.add_example(FMT, n, proj, logs, inp, media); p = json.load(open(os.path.join(proj, "project.json"), encoding="utf-8"))
    formats.write(FMT, f"examples/{n}/beats.json", edl_of(p)); c = formats.read(FMT, f"examples/{n}/cost.json"); book(f"flagship example {n} ({FMT})", c["flagship"], model="opus", kind="flagship"); print(d, c); return d

# ---------- the replay test of one job ----------
def replay(job, cands, dry=False):
    E = formats.examples(FMT); rows = (formats.read(FMT, f"replay/{job}.json") or {}).get("rows", [])
    if dry: print(f"{job}: {len(E)} examples x {len(cands)} candidates = {len(E) * len(cands)} runs"); return
    for n in E:
        ref = formats.read(FMT, f"examples/{n}/beats.json"); media = formats.read(FMT, f"examples/{n}/media.json"); clip = next(f for f in media if f.endswith(".mp4") and not rid(f).startswith("react_"))
        other = formats.read(FMT, f"examples/{[x for x in E if x != n][0]}/beats.json") if len(E) > 1 else None; inp = formats.read(FMT, f"examples/{n}/input.md")
        for c in cands:
            who, lv = (c.split(":") + ["L2"])[:2]; t0 = time.time()
            if job == "aim":
                got = json.loads(json.dumps(ref)); got, w = aim(got, clip, who, f"replay aim {n}"); sc = aim_score(ref, got)
            else:
                if who == "code": continue
                a, w = ask(f"replay beats {n} {who}:{lv}", who, beats_prompt(lv, other), "THE MOMENT\n" + inp, [clip_sheet(clip)]); got = json_in(a); sc = beats_score(ref, got)
            formats.write(FMT, f"replay/{job}_{n}_{who}_{lv}.json", got)
            rows.append({"job": job, "example": n, "who": who, "level": lv, "price": round(w, 4), "score": sc, "seconds": round(time.time() - t0)}); print(rows[-1])
            formats.write(FMT, f"replay/{job}.json", {"rows": rows})
    return rows

# ---------- a run: beats -> aim -> calls -> the app; then eyes ----------
CHECK = ("You check a finished POV meme Short against its edit list. You see it at {fps} frames a second (sheets, each frame with its second). For each CHAT CARD beat: is the right line shown, whole, "
         "big enough to read on a phone, without a neighbour line cut in at the top or bottom? Also: anything empty, broken or off-screen. Answer with JSON only: "
         "{{\"faults\": [{{\"beat\": <beat number from 1>, \"at\": s, \"what\": \"...\", \"fix\": \"box too tight|box too wide|wrong line|other\"}}], \"ok\": true|false}}")
def run(inp, clip, title, beats=None, eyes=None, media=None, who_beats="opus", level="L2"):
    eyes = eyes or (formats.read(FMT, "workflow.json") or {}).get("eyes") or {}; rid_ = time.strftime("%m%d_%H%M%S"); out = f"runs/{rid_}"; cost = {}
    media = media or sorted(glob.glob(os.path.join(os.path.dirname(clip), "*.wav")) + glob.glob(os.path.join(os.path.dirname(clip), "react_*.mp4")) + glob.glob(os.path.join(os.path.dirname(clip), "*.mp3")))
    media = [clip] + [m for m in media if os.path.abspath(m) != os.path.abspath(clip)]; text = open(inp, encoding="utf-8").read()
    if beats is None:
        E = formats.examples(FMT); ex = formats.read(FMT, f"examples/{E[-1]}/beats.json") if E else None
        a, cost["beats"] = ask(f"run {FMT}: beats", who_beats, beats_prompt(level, ex), "THE MOMENT\n" + text, [clip_sheet(clip)]); beats = json_in(a)
    beats, cost["aim"] = aim(beats, clip, eyes.get("aim", "haiku"), f"run {rid_} aim"); formats.write(FMT, f"{out}/beats.json", beats)
    folder = re.search(r"lie in (.+?)\s*$", tool("videos", {"new": title, "shape": "short"}))[1]; plan_now()
    ans = edit(calls(beats, media)); ok = not ans.startswith("Refused")
    if not ok: formats.write(FMT, f"{out}/refused.txt", ans); raise SystemExit("refused: " + ans[:600])
    for rnd in range(int(bool(eyes.get("check")))):                         # the checker sees the result and sends wrong cards back to the aimer once
        sk = sheets_of(folder, 2.0); a, w = ask(f"run {rid_} check", eyes["check"], "You check video edits strictly.", CHECK.format(fps=2) + "\n\nTHE EDIT LIST\n" + json.dumps([{"n": k + 1, **{x: b.get(x) for x in ("kind", "who", "text", "dur")}} for k, b in enumerate(beats["beats"])], ensure_ascii=False), sk); cost["check"] = cost.get("check", 0) + w
        try: F = [f for f in parse(a).get("faults", []) if isinstance(f, dict) and isinstance(f.get("beat"), int) and 0 < f["beat"] <= len(beats["beats"]) and beats["beats"][f["beat"] - 1]["kind"] == "card"]
        except ValueError: F = []
        formats.write(FMT, f"{out}/check_{rnd + 1}.json", {"answer": a[:3000], "faults": F})
        if not F: break
        redo = {"beats": [beats["beats"][f["beat"] - 1] for f in F]}
        for b, f in zip(redo["beats"], F): b["text"] = f"{b.get('text', '')} (last time: {f.get('what', '')})"
        _, w = aim(redo, clip, eyes.get("reaim", eyes["check"]), f"run {rid_} re-aim"); cost["reaim"] = cost.get("reaim", 0) + w
        regions = {f"c{k + 1:02d}": [int(x) for x in b["region"]] for k, b in enumerate(beats["beats"]) if b["kind"] == "card"}; edit([{"do": "set", "items": "rec", "regions": regions}])
    res = {"id": rid_, "title": title, "workflow": (formats.read(FMT, "workflow.json") or {}).get("version"), "eyes": eyes, "worth": round(sum(cost.values()), 4), "costs": {k: round(v, 4) for k, v in cost.items()}, "video": folder}
    try: res["file"] = render(folder, formats.home(FMT, out, "video.mp4")).replace("\\", "/")
    except Exception as e: res["render_error"] = str(e)[:300]
    formats.write(FMT, f"{out}/run.json", res); print(json.dumps(res, ensure_ascii=False)); return res
def sheets_of(folder, fps):
    """the open video at fps frames a second through the app's look (12 a call), as sheets"""
    total = plan_now()["total"]; T = [round((k + 0.5) / fps, 2) for k in range(int(total * fps))]; out = []
    for k in range(0, len(T), 12): out.append(look_frames(T[k:k + 12]))
    return out

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(); ap.add_argument("what"); ap.add_argument("args", nargs="*"); ap.add_argument("--cands", default="code,haiku:L2,sonnet:L2,opus:L2"); ap.add_argument("--dry", action="store_true")
    ap.add_argument("--title", default="pov crew"); ap.add_argument("--beats"); ap.add_argument("--eyes"); ap.add_argument("--who", default="opus"); ap.add_argument("--level", default="L2"); g = ap.parse_args()
    if g.what == "example": example(g.args[0], g.args[1], g.args[2], g.args[3:])
    elif g.what == "replay": replay(g.args[0], g.cands.split(","), g.dry)
    elif g.what == "run": run(g.args[0], g.args[1], g.title, json.load(open(g.beats, encoding="utf-8")) if g.beats else None, json.loads(g.eyes) if g.eyes else None, None, g.who, g.level)
    elif g.what == "edl": print(json.dumps(edl_of(json.load(open(os.path.join(g.args[0], "project.json"), encoding="utf-8"))), ensure_ascii=False, indent=1))
