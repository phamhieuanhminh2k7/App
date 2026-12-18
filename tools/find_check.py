# Checks `find` (engine/find.py) and the aim job with it, on the accepted cut-outs of pov_meme and meme_short (the truth: the flagship's
# box, its hold second and the words of the card). Each way of aiming gives a box; code scores it:
#   right = the card's words are whole inside the box and no line of another message is half inside; overlap = with the flagship's box.
#   python tools/find_check.py truth                              the targets
#   python tools/find_check.py aim code,find,haiku,sonnet,opus [--only pov1,meme2] [--dry]
# Ways: code (the format's fixed slot), find (find + the format's card rule, no model), haiku / sonnet (they choose a numbered candidate
# on a marked picture; code shapes the box by the same rule), opus (looks at a gridded frame, gives a box, sees its cut-out, may correct 3 times).
import os, sys, json, time, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE)
os.environ.setdefault("FORMAT_SPEND", os.path.join(APP, "cache", "formats-test", "spend3.jsonl"))
from format_lib import formats, ask, json_in, book
sys.path.insert(0, os.path.join(APP, "engine")); import find as F
import crew, claude_info, chat
crew.environment = lambda: {**claude_info.environment(), "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"}     # test agents never write memory
OUT = os.path.join(APP, "cache", "formats-test", "find")

# ---------- the truth ----------
MEME = {1: ["I will vote coral", "If not coral lime", "Coral was with me lime is liar", "it's lime", "is growing", "remember was An Impostor.", "I will vote coral"],
        2: [None, "I was in elec the last two rounds", "I was defend cause I lit saw coral", "I lit saw coral", "Terminal was An Impostor.", "I lit saw coral"]}
WORDS_ONLY = {(2, 3), (2, 5)}                                                  # meme 2: only the words 'I lit saw coral' (the flagship's choice)
def truth():
    T = []
    for n in formats.examples("pov_meme"):
        clip = next(f for f in formats.read("pov_meme", f"examples/{n}/media.json") if os.path.basename(f).startswith("e"))
        for k, b in enumerate(x for x in formats.read("pov_meme", f"examples/{n}/beats.json")["beats"] if x["kind"] == "card"):
            T.append({"id": f"pov{n}.{k + 1}", "fmt": "pov_meme", "clip": os.path.join(APP, clip), "t": float(b["hold"]), "ref": b["region"], "words": (b.get("text") or b.get("who") or "").strip(), "who": b.get("who", ""), "only": False})
    for n in (1, 2):
        p = formats.read("meme_short", f"examples/{n}/project.json"); clip = os.path.join(APP, formats.read("meme_short", f"examples/{n}/media.json")[0]); k = 0
        for t in p["tracks"]:
            for i in t["items"]:
                for x in [i] + i.get("parts", []):
                    if x.get("kind") != "cutout": continue
                    w = MEME[n][k] if k < len(MEME[n]) else None
                    if w is None:                                             # the words of the flagship's own crop, read by OCR
                        im = F.frame(clip, x["source"]["hold"]).crop(tuple(x["crop"])); w = " ".join(L["text"] for L in F.ocr(im))
                    T.append({"id": f"meme{n}.{k + 1}", "fmt": "meme_short", "clip": clip, "t": float(x["source"]["hold"]), "ref": x["crop"], "words": w, "who": "", "only": (n, k) in WORDS_ONLY})
                    k += 1
    return T

# ---------- the format's card rule (code): a found candidate -> the box the flagship would cut ----------
def shape(fmt, c, wb, only, size, cands=()): return F.card(c, wb, "words" if only else "card" if fmt == "pov_meme" else "strip", size, cands)
CODE = {"pov_meme": [330, 602, 850, 732], "meme_short": [340, 610, 1340, 722]}

# ---------- the score (code) ----------
def inside(b, box): i = F._area([max(b[0], box[0]), max(b[1], box[1]), min(b[2], box[2]), min(b[3], box[3])]); return i / (F._area(b) or 1)
def judge(tg, box):
    """right / cut / wrong for a box on the hold frame, and the overlap with the flagship's"""
    fr = F.at(tg["clip"], tg["t"]); c, s, wb = F.lookup(tg["words"], fr["cands"], 0.6)
    if not c: return {"verdict": "unknown", "iou": round(F.iou(box, tg["ref"]), 2)}
    own = [L["box"] for L in c["lines"] if F.match(tg["words"], {"text": L["text"], "box": L["box"], "lines": [L]})[0] > 0.5]
    target = wb if tg["only"] or not own else F._union(own)
    whole = inside(target, box) >= 0.95
    hh = max(L["h"] for L in c["lines"])                                       # the small colour label under an avatar is not another message
    others = [L for o in fr["cands"] for L in o["lines"] if o is not c and inside(L["box"], box) >= 0.5 and len(L["text"]) > 2 and L["h"] >= 0.75 * hh]
    if tg["only"]: others += [{"text": w["text"]} for L in c["lines"] for w in L["words"] if inside(w["box"], box) >= 0.5 and inside(w["box"], wb) < 0.5]
    v = "right" if whole and not others else "cut" if not whole and inside(target, box) > 0.3 else "wrong" if not whole else "extra"
    return {"verdict": v, "iou": round(F.iou(box, tg["ref"]), 2), "others": [o["text"] for o in others][:3]}

# ---------- the ways of aiming ----------
CHOOSE = ("You choose the cut-out for a card of a meme Short. The picture is one frame of a game recording with every text block found by code boxed and NUMBERED; "
          "the list gives each number's words. Pick the block that holds the message named below (the message as a whole, its speaker's name may be in the block too). "
          "If the target is only SOME words of a line, say part: \"words\". Answer with JSON only: {\"n\": number or null, \"part\": \"block\" | \"words\"}")
def by_find(tg, who):
    fr = F.at(tg["clip"], tg["t"]); size = fr["size"]
    if who == "find":
        c, s, wb = F.lookup(tg["words"], fr["cands"])
        if not c:                                                              # not on this frame: look 2 s around it
            r = F.find(tg["clip"], tg["words"], max(0, tg["t"] - 2), tg["t"] + 2)
            if not r["found"]: return CODE[tg["fmt"]], 0.0, "not found"
            c = {"kind": r["kind"], "box": r["box"], "tight": r["tight"]}; wb = r["words_box"]
        return shape(tg["fmt"], c, wb, tg["only"], size, fr["cands"]), 0.0, c["text"] if "text" in c else ""
    pic = F.marked(tg["clip"], tg["t"], fr["cands"]); target = f"[{tg['who']}] \"{tg['words']}\"" if tg["who"] else f"\"{tg['words']}\""
    a, w = ask(f"find check {tg['id']} {who}", who, "You choose among numbered options on screenshots.", CHOOSE + f"\n\nTHE MESSAGE: {target}" + ("\n(the card shows ONLY these words)" if tg["only"] else "") + "\n\nTHE BLOCKS\n" + F.listing(fr["cands"]), [pic])
    try: d = json_in(a); c = next(x for x in fr["cands"] if x["n"] == int(d["n"]))
    except Exception: return CODE[tg["fmt"]], w, "no choice"
    s, wb = F.match(tg["words"], c)[:2]; only = tg["only"] or d.get("part") == "words"
    return shape(tg["fmt"], c, wb if only else None, only, size, fr["cands"]), w, c["text"]
LOOK = ("You aim the cut-out for a card of a meme Short. The picture is one frame of a game recording with a grid in the recording's own pixels. Give the box around the message named below: "
        "for a chat message from just left of the speaker's avatar to just right of the last letter, from the top of its strip to the bottom, a few px to spare; for words alone, only those words. "
        "Answer with JSON only: {\"box\": [x0, y0, x1, y1]}")
AGAIN = "This is your cut-out (the box you gave, cut from the frame). If it shows the whole message and nothing of another message, answer {\"ok\": true}. Otherwise answer a corrected box in the frame's pixels: {\"box\": [x0, y0, x1, y1]}. JSON only."
def by_opus(tg, who="opus", rounds=3):
    import io
    from format_pov import grid
    pic, (W, H) = grid(tg["clip"], tg["t"]); target = f"[{tg['who']}] \"{tg['words']}\"" if tg["who"] else f"\"{tg['words']}\""
    wk = crew.Worker(f"find check {tg['id']} {who} look", {"model": who, "effort": "low", "tools": [], "prompt": "You find things on screenshots precisely."}, (None, None), chat.program(), lambda o: None)
    box, looks = CODE[tg["fmt"]], 0
    try:
        a = wk.ask(LOOK + f"\n\nTHE MESSAGE: {target}" + ("\n(the card shows ONLY these words)" if tg["only"] else ""), [pic])
        for r in range(rounds + 1):
            try: d = json_in(a)
            except ValueError: break
            if d.get("ok") or not d.get("box"): break
            b = [int(v) for v in d["box"]]; box = [max(0, b[0]), max(0, b[1]), min(W, b[2]), min(H, b[3])]
            if r == rounds or box[2] - box[0] < 10 or box[3] - box[1] < 10: break
            im = F.frame(tg["clip"], tg["t"]).crop(tuple(box)); o = io.BytesIO(); im.convert("RGB").save(o, "JPEG", quality=90); looks += 1
            a = wk.ask(AGAIN, [o.getvalue()])
    except RuntimeError: pass
    finally: wk.close(); book(f"find check {tg['id']} {who} look", wk.worth, model=who)
    return box, wk.worth, f"{looks} looks"
def aim_one(tg, who):
    if who == "code": return CODE[tg["fmt"]], 0.0, ""
    if who == "ref": return tg["ref"], 0.0, "the flagship's own box"
    if who in ("find", "haiku", "sonnet"): return by_find(tg, who)
    return by_opus(tg, who.replace("-look", ""))

def run(ways, only=None, dry=False):
    T = [t for t in truth() if not only or any(t["id"].startswith(o + ".") for o in only)]
    if dry: print(f"{len(T)} targets x {ways}: about ${sum({'haiku': 0.004, 'sonnet': 0.015, 'opus': 0.12}.get(w, 0) for w in ways) * len(T):.2f}"); return
    os.makedirs(OUT, exist_ok=True); f = os.path.join(OUT, "aim.json"); rows = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else []
    for w in ways:
        for tg in T:
            t0 = time.time(); box, worth, note = aim_one(tg, w); j = judge(tg, box)
            rows.append({"id": tg["id"], "way": w, "box": box, "price": round(worth, 4), "seconds": round(time.time() - t0, 1), "note": note[:80], **j}); print(json.dumps(rows[-1], ensure_ascii=False))
            json.dump(rows, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    summary(rows)
def summary(rows=None):
    rows = rows or json.load(open(os.path.join(OUT, "aim.json"), encoding="utf-8")); S = {}
    for r in rows: S.setdefault((r["way"], r["id"].split(".")[0][:3]), []).append(r)
    print("way | format | n | right | cut | wrong/extra | mean overlap | $ per card")
    for (w, fm), R in sorted(S.items()):
        n = len(R); print(f"{w} | {fm} | {n} | {sum(r['verdict'] == 'right' for r in R)} | {sum(r['verdict'] == 'cut' for r in R)} | {sum(r['verdict'] in ('wrong', 'extra') for r in R)} | {sum(r['iou'] for r in R) / n:.2f} | {sum(r['price'] for r in R) / n:.4f}")

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(); ap.add_argument("what"); ap.add_argument("ways", nargs="?", default="code,find"); ap.add_argument("--only"); ap.add_argument("--dry", action="store_true"); g = ap.parse_args()
    if g.what == "truth": [print(json.dumps({k: v for k, v in t.items() if k != "clip"}, ensure_ascii=False)) for t in truth()]
    elif g.what == "aim": run(g.ways.split(","), g.only.split(",") if g.only else None, g.dry)
    elif g.what == "summary": summary()
