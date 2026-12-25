# A WORKFLOW FOR A TALKING VIDEO OF WHICH NOBODY IS FILMED (25 December 2026, the owner: "No human, but the screen in the back being left in black or in green like there are actually
# human"; "the same style of animation, and the ability to replicate that style in new videos, with new script"). engine/build_from_reference.py calls it for a reference in which
# one person talks and things are drawn, when he answers that nobody will be filmed.
#   measured  CODE: the style of the reference as numbers (grounds, the one colour, letters, rhythm, how things settle, where the speaker's head is). They are kept in the project once, in its
#             agent Style keeper, and every video reads them: that is what makes video 2 look like video 1.
#   PARTS     who judges what. The order follows from who reads whom; whoever puts something on the picture gives a change log that code measures (engine/flow_tools_studio.py).
#   The agents' orders lie in engine/kinds/studio/*.md. How THIS reference does it is written behind them by the strong model, once.
import glob, json, os
import numpy as np
import build_split as BS
from build_split import one, code, shelf, yes
HERE = os.path.dirname(os.path.abspath(__file__)); KIND = os.path.join(HERE, "kinds", "studio")
EMPTY = "Nobody is filmed: a voice of the app speaks, and the speaker's place stays empty"
def order(i):
    with open(os.path.join(KIND, i + ".md"), encoding="utf-8") as h: return h.read().strip()
RES = {
    "wish": ("What it is about", "text", "the subject of this video, in a sentence or two"), "script": ("Script", "text", "only the spoken words, one sentence on each line"),
    "voice_order": ("Voice order", "text", "how the voice service shall speak it"), "voice": ("Voice", "sound", "the narrator"), "seconds": ("Seconds of the words", "text", "on which picture every word begins"),
    "style": ("The style", "text", "kept by the project: colours, letters, sizes, movement, and its shelf of clay things"), "ref_pics": ("Pictures of the reference", "list", "one a second, only for comparing"),
    "plan": ("Plan of moments", "text", "for every moment what the viewer sees, and which word it acts out"), "speaker_log": ("Speaker's place", "text", "where he stands, from which picture to which"),
    "objects": ("Forms of the new things", "text", "each new clay thing as simple forms"), "object_pics": ("Pictures of the new things", "list", "drawn in the project's clay and kept on its shelf"), "object_check": ("Remarks on the things", "list", "what nobody would recognise"),
    "shots": ("Animation", "text", "for every moment its pieces and what they do on which word"), "anim_log": ("Animator's change log", "text", "what is where on the picture, from which picture to which"),
    "words": ("Words on screen", "text", "for every moment the rows and their place"), "words_log": ("Words' change log", "text", "where every row stands, and from when"), "effects": ("Effects", "text", "flashes, hits and sounds, one JSON object on each line"), "fx_log": ("Effects' change log", "text", "what was added, where and when"),
    "music": ("Music", "text", "the chosen piece, as JSON"), "stills": ("Stills of the moments", "list", "five pictures of every moment"), "still_check": ("Remarks on the stills", "list", "faults seen before anything is filmed"),
    "video": ("The video", "video", "with a green place for the speaker, and the same with a black one"), "sheet": ("Sheet of the video", "list", "two pictures a second"), "measures": ("Measures", "text", "what code measured, also against the earlier videos"),
    "look_orders": ("Moments to look at", "list", "the moments the reviewer wants watched, each with a question"), "moments": ("Strips of the moments", "list", "twelve pictures of each moment"), "seen": ("What the watchers saw", "text", "their answers"), "verdict": ("Verdict of the reviewer", "text", "is it the reference's style, and the faults")}
def PARTS():
    voice = {"id": "speaker", "name": "Voice", "kind": "one", "model": "haiku", "effort": "low", "steps": [{"works": ["order the voice for this script"], "gives": ["voice_order"], "reads": ["script"]}, {"works": ["speak it and time every word"], "gives": ["voice", "seconds"], "reads": ["script", "voice_order"], "tool": "ms_voice"}]}
    rev = ["script", "plan", "anim_log", "words_log", "fx_log", "measures", "sheet", "ref_pics", "video"]
    return [
        code("style_keeper", "Style keeper", "st_style", ["script"], ["style", "ref_pics"], "hands out the look this project keeps, and its shelf of clay things"),
        one("writer", "Writer", "haiku", ["wish"], ["script"], "write the words", check="ms_script", effort="medium"), voice,
        one("planner", "Planner of moments", "haiku", ["script", "seconds", "style"], ["plan"], "decide for every moment what acts out its words", check="st_plan", effort="medium"),
        code("place", "Speaker's place", "st_speaker", ["plan", "seconds"], ["speaker_log"], "keeps the place free where the reference shows a person"),
        one("object_maker", "Object maker", "sonnet", ["plan"], ["objects"], "build the clay things that are not on the shelf", check="st_objects", effort="medium"),
        code("draws_things", "Draws the things", "st_things", ["objects"], ["object_pics"], "draws them in the project's clay and puts them on its shelf"),
        one("object_checker", "Object checker", "haiku", ["object_pics", "plan"], ["object_check"], "say what a stranger would see in them", sees=["object_pics"], finds="send_back", back=["object_maker"], effort="low"),
        one("animator", "Animator", "haiku", ["plan", "seconds", "style", "speaker_log", "object_pics", "object_check"], ["shots", "anim_log"], "make every moment act out its words", check="st_anim", effort="medium"),
        one("word_setter", "Words on screen", "haiku", ["plan", "seconds", "speaker_log", "anim_log"], ["words", "words_log"], "set the spoken words where nothing stands", check="st_words", effort="medium"),
        one("fx_maker", "Effects", "haiku", ["plan", "anim_log", "words_log"], ["effects", "fx_log"], "add the few hits and sounds", check="st_fx", effort="low"),
        one("music_chooser", "Music chooser", "haiku", ["script"], ["music"], "choose the piece under the voice from the app's shelf", check="ms_music", effort="low"),
        code("still", "Pictures the stills", "st_stills", ["plan", "seconds", "shots", "words", "effects"], ["stills"], "five pictures of every moment that changed"),
        one("checker", "Stills checker", "haiku", ["stills", "plan"], ["still_check"], "look at every strip before the film is made", sees=["stills"], finds="send_back", back=["animator", "word_setter", "planner"], effort="medium"),
        code("cutter", "Films and cuts", "st_cut", ["plan", "seconds", "voice", "shots", "words", "effects", "music", "still_check"], ["video", "sheet", "measures"], "films the page, lays voice, music and sounds under it, and measures it"),
        {"id": "reviewer", "name": "Final reviewer", "kind": "one", "model": "opus", "effort": "medium", "finds": "send_back", "sees": ["sheet", "ref_pics"], "steps": [{"works": ["JOB 1: name the moments your watchers shall look at"], "gives": ["look_orders"], "reads": rev, "check": "st_orders"}, {"works": ["JOB 2: hold the style against the reference and say what is whose fault"], "gives": ["verdict"], "reads": [*rev, "seen"]}]},
        code("strips", "Strips of the moments", "st_moments", ["look_orders", "video"], ["moments"], "lays each moment the reviewer named on a strip"),
        {"id": "watchers", "name": "Watchers", "kind": "crew", "model": "haiku", "effort": "low", "crew": {"rule": "one subagent per given picture", "size": "", "jobs": []}, "steps": [{"works": ["answer the reviewer's question about your moment"], "gives": ["seen"], "reads": ["moments"]}]}]
LEARNS = ("writer", "speaker", "planner", "animator", "word_setter", "fx_maker", "music_chooser", "reviewer")      # who is told how THIS reference does it
NAMES = {"speaker": "voice", "fx_maker": "effects", "music_chooser": "music", "word_setter": "words", "watchers": "watcher"}

# ---------- the style of the reference, measured ----------
def skin(F):
    """where a face or hands may be -> bool [n, h, w]"""
    r, g, b = (F[..., i].astype(np.int16) for i in range(3)); return (r > 70) & (g > 35) & (b > 20) & (r - g > 14) & (r > b) & (r - np.minimum(g, b) > 22)
def measured(folder, f, A, long):
    import safe, watch_reference as W, flow_tools_studio as S
    from PIL import Image
    c = safe.read_json(os.path.join(folder, "code.json")); K = {**S.STYLE, "reference": os.path.abspath(folder).replace("\\", "/")}; R = c["stretches"]; light = [r for r in R if r["light"] > .5]; dark = [r for r in R if r["light"] <= .35]; hexa = lambda v: "#%02X%02X%02X" % tuple(int(max(0, min(255, x))) for x in v)
    K["seconds"] = min(45, max(30, long)); K["pace"] = max(150, min(195, f.get("pace") or K["pace"])); told = []
    span = lambda L: sum(r["to"] - r["from"] for r in L); K["page_share"] = round(span(light) / max(1, span(R)), 2); K["moment"] = round(min(2.4, max(1.2, float(np.median([r["to"] - r["from"] for r in R])))), 1)
    st = lambda r: [np.asarray(W.still(folder, t).resize((320, 180))) for t in W.moments(r, 3)]
    if light:
        P = np.stack([x for r in light for x in st(r)]); flat = P.reshape(-1, 3).astype(np.float32); s = flat.max(1) - flat.min(1); grey = flat[(s < 14) & (flat.mean(1) > 150)]; q = grey[np.argsort(grey.mean(1))]; K["page"] = [hexa(q[int(.9 * len(q))]), hexa(q[int(.12 * len(q))])]
        col = flat[(s > 70) & (flat.mean(1) < 215)]
        if len(col) > 200:                                                     # the one colour, from its dark end to its light end
            h = np.argmax(np.bincount(col.argmax(1), minlength=3)); own = col[col.argmax(1) == h]; own = own[np.argsort(own.mean(1))]; own = own[(own.max(1) - own.min(1)) > 90] if ((own.max(1) - own.min(1)) > 90).sum() > 200 else own; K["accent"] = [hexa(np.median(own[: max(1, len(own) // 4)], 0)), hexa(np.median(own[-max(1, len(own) // 3):], 0))]; told.append("one colour")
    if dark:
        P = np.stack([x for r in dark for x in st(r)]).reshape(-1, 3); K["studio"] = hexa(np.percentile(P, 12, 0)); s = P.max(1).astype(int) - P.min(1); red = P[(s > 110) & (P[:, 0] > 150) & (P[:, 1] < 90)]
        if len(red) > 60: K["warn"] = hexa(np.median(red, 0))
        V = []
        for r in dark:                                                         # the head: the skin in the upper part of the picture
            for x in st(r):
                m = skin(x[None])[0][:112]; cols = m.sum(0)
                if m.sum() < 60: continue
                k = np.convolve(cols, np.ones(41), "same"); cx = int(np.argmax(k)); a, b = max(0, cx - 26), min(320, cx + 26); ys, xs = np.nonzero(m[:, a:b])
                if len(ys) > 40: V.append((float(np.median(xs)) + a, float(np.median(ys)), float(np.percentile(ys, 95) - np.percentile(ys, 5))))
        V = [(x / 3.2, y / 1.8, min(60, max(12, h / 1.8 * 1.5))) for x, y, h in V]; new = {}
        for n, t in (("left", lambda v: v[0] < 46 and v[2] >= 24), ("right", lambda v: v[0] > 54 and v[2] >= 24), ("centre", lambda v: 46 <= v[0] <= 54 and v[2] >= 24), ("wide", lambda v: v[2] < 24)):
            L = [v for v in V if t(v)]
            if len(L) >= 2: new[n] = [round(float(np.median([v[k] for v in L]))) for k in range(3)]
        lim = {"left": (27, 41), "right": (58, 72), "centre": (48, 52), "wide": (45, 55)}; K["views"] = {**K["views"], **{n: [min(lim[n][1], max(lim[n][0], v[0])), min(60 if n == "wide" else 40, max(33, v[1])), v[2] if n == "wide" else min(48, max(38, v[2]))] for n, v in new.items()}}; told.append("views " + ", ".join(new))
    H_ = [w["h"] for w in c.get("writing") or [] if len(w["text"]) > 3]; small, big = [h for h in H_ if .05 <= h <= .1], [h for h in H_ if .11 < h < .32]
    if len(small) > 4: K["run"] = round(min(.075, max(.045, float(np.median(small)) * .96)), 3)
    if len(big) > 2: K["key"] = round(min(.23, max(.14, float(np.percentile(big, 85)))), 3)
    try:                                                                       # how long a page needs to come out of its blur: when is it nearly as sharp as half a second later
        F = W.small_frames(c["video"], c["info"], 25, 320).astype(np.float32).mean(3); sharp = np.abs(np.diff(F, axis=1)).mean((1, 2)); L = []
        for p, r in zip(R, R[1:]):
            if p["light"] < .4 and r["light"] > .5: a = int(r["from"] * 25) + 1; e = sharp[a + 13:a + 18].mean(); hit = [k for k in range(0, 14) if a + k < len(sharp) and sharp[a + k] > .8 * e]; L.append(hit[0] if hit else 14)
        if L: K["settle"] = int(min(12, max(6, round(float(np.median(L)) * 30 / 25)))); told.append(f"settles in {K['settle']}")
    except Exception as e: print("build: the settling could not be measured", repr(e), flush=True)
    z = [r["camera"]["speed"] * (r["to"] - r["from"]) for r in light if r["camera"]["move"] in ("closer", "wider") and r["camera"]["speed"] < .08]; K["drift"] = round(min(.06, max(.025, float(np.median(z)))), 3) if z else K["drift"]
    return K, told
def shape(f, A, texts, long, folder=None):
    P = PARTS(); made = {g for p in P for s in p["steps"] for g in s["gives"]}; have = made | {"wish"}; R, G = [], []; rank = {"wish": 0}; at = {}; K = measured(folder, f, A, long)[0] if folder else {"seconds": min(45, max(30, long))}
    n = round(K["seconds"] * K.get("pace", 175) / 60); fixed = {"writer": [("THE LENGTH", f"{n} spoken words in all ({round(n * .92)} to {round(n * 1.08)}), 9 to 13 sentences: that is {K['seconds']} seconds in this voice. Count before you answer. Where the rules from the reference name a number of words or seconds for its own length, this one counts.")], "style_keeper": [("The numbers of this kind", json.dumps(K))], "speaker": [("THE NARRATOR", f"Voice: {K.get('voice', 'Puck')}\nCharacter: a young, dry, quick talker at a podcast table who takes his own nonsense completely seriously; close to the microphone, small pauses only before a turn\nPace: {K.get('pace', 175)}")],
             "fx_maker": [("THE SOUNDS OF THE APP", shelf("sounds"))], "music_chooser": [("THE MUSIC OF THE APP", shelf("music"))], "reviewer": [("THE REFERENCE, as watchers saw it", texts.get("_reference") or "(not given)")]}
    for p in P:
        p["reads"] = list(dict.fromkeys(x for s in p["steps"] for x in s["reads"] if x not in {g for q in p["steps"] for g in q["gives"]})); p["breaks"] = "retry_once"; p["fixed"] = [{"name": n, "text": t} for n, t in fixed.get(p["id"], [])]
        if p["kind"] != "tool": p["instructions"] = order(NAMES.get(p["id"], p["id"])) + (f"\n\n## HOW VIDEOS OF THIS KIND DO IT (from the reference)\n{texts[p['id']]}" if texts.get(p["id"]) else ""); p["tools"] = []
    ids = [p["id"] for p in P]; next(p for p in P if p["id"] == "reviewer")["back"] = [i for i in (*LEARNS, "object_maker") if i in ids and i != "reviewer"]
    while len(at) < sum(len(p["steps"]) for p in P):                           # the order follows from who reads whom
        for p in P:
            for n, s in enumerate(p["steps"]):
                if (p["id"], n) in at or (n and (p["id"], n - 1) not in at) or not all(x in rank for x in s["reads"]): continue
                at[(p["id"], n)] = k = max([rank[x] for x in s["reads"]] + [0]) + 1; rank.update({g: k for g in s["gives"]})
    rows = {}
    for i in sorted(rank, key=lambda x: rank[x]): k = rank[i]; y = rows[k] = rows.get(k, -1) + 1; name, kind, about = RES[i]; R.append({"id": i, "name": name, "type": "variable" if i == "wish" else "made", "kind": kind, "gate": i == "script", "about": about, "x": 520 * k, "y": 60 + 170 * y})
    rows = {}
    for p in P: k = at[(p["id"], 0)]; y = rows[k] = rows.get(k, -1) + 1; G.append({**p, "x": 520 * k - 260, "y": 60 + 170 * y})
    return {"resources": R, "agents": G, "shape": f["shape"]}, {"words": "script", "drawn": "shots", "captions": "words", "music": "music", "frame": "video", "effects": "effects", "footage": "speaker_log"}
