# three notes of the user, in dollars and seconds. A router (one Haiku) says which kind; code applies; stills prove it.
#   python fixes.py redraw|round|stay
import json, os, re, shutil, sys, time
from common import *
import drawer as D, video as V, ways
RUN = os.path.join(H, "runs", "fixes"); os.makedirs(RUN, exist_ok=True)
def js(t): return json.JSONDecoder().raw_decode(t[t.index("{"):])[0]
def route(tag, note, name):
    P = json.load(open(os.path.join(H, "plans", name + ".json"), encoding="utf-8")); W = times(name)["words"]
    shots = json.load(open(os.path.join(H, "videos", name, "stage.json"), encoding="utf-8"))["shots"]
    text = " ".join(f"{i}:{w['w']}" for i, w in enumerate(W))
    listing = "\n".join(f"shot {n + 1}: drawing {s['name']} from {s['from'] / 30:.1f} to {s['to'] / 30:.1f} s" for n, s in enumerate(shots))
    p = f"""A user watches a short video (narrator's words on screen, small drawings that act them) and writes a note. Turn it into ONE change.
THE WORDS (number:word): {text}
THE SHOTS:
{listing}
NOTE: "{note}"
Answer with only one JSON object, one of:
{{"kind": "redraw", "drawing": "name", "wish": "what the user wants instead, in their words"}}   (they dislike a drawing)
{{"kind": "style", "round": 0 to 1 (how round corners and shapes are; usual 0), "thick": 0.6 to 2 (how thick lines are; usual 1)}}   (a look for ALL drawings)
{{"kind": "stay", "drawing": "name", "until": last word number it must still be on screen}}   (a drawing should stay longer; a phrase ends at . , : ! ?)"""
    t = ask(RUN, "router " + tag, "haiku", p, os.path.join(RUN, tag + " route.txt"), effort="low"); return js(t)
def led(tag):
    rows = [r for r in ledger(RUN) if tag in r["role"]]; return f"${sum(r['dollars'] for r in rows):.5f}, {sum(r['seconds'] for r in rows):.1f} s of model, {len(rows)} calls"
def redraw():
    note = "I don't like the snowball drawing, draw it another way"; c = route("redraw", note, "loan"); print("router:", c)
    P = json.load(open(os.path.join(H, "plans", "loan.json"), encoding="utf-8")); d = next(x for x in P["drawings"] if x["name"] == c["drawing"])
    paths = json.load(open(os.path.join(H, "videos", "loan", "drawings.json"), encoding="utf-8")); old = open(os.path.join(H, paths[d["name"]]), encoding="utf-8").read()
    p = ways.FORM + "\n\n" + ways.idea(d) + f"\n\nTHE FILE AS IT IS NOW:\n{old}\n\nThe user says: \"{note}\". Draw the same states another way: a clearly different picture of the same idea (another view, another build), not a repaint. Answer with only the Python file."
    row = ways.checked(RUN, d, "redraw", "sonnet", p)
    print("faults:", row["faults"], "| the old file is kept:", paths[d["name"]])
    import sheet as S
    S.sheet([("old " + d["name"], os.path.join(H, paths[d["name"]]), len(d["states"]), d["label"], P["palette"]), ("new " + d["name"], row["path"], len(d["states"]), d["label"], P["palette"])], os.path.join(H, "stills", "fix redraw.png"), px=200)
    V.build("loan", drawings={**paths, d["name"]: os.path.relpath(row["path"], H).replace("\\", "/")}, tag="loan fix redraw")
    print("price:", led("redraw"))
def round_():
    c = route("round", "make the drawings rounder and friendlier everywhere", "bees"); print("router:", c)
    style = {"round": max(0, min(1, float(c.get("round", .7)))), "thick": max(.6, min(2, float(c.get("thick", 1.2))))}
    paths = json.load(open(os.path.join(H, "videos", "bees", "drawings.json"), encoding="utf-8"))
    V.build("bees", tag="bees fix round", style=style)
    from safe import heavy
    from PIL import Image
    P = json.load(open(os.path.join(H, "plans", "bees.json"), encoding="utf-8")); P2 = json.load(open(os.path.join(H, "plans", "loan.json"), encoding="utf-8")); lp = json.load(open(os.path.join(H, "videos", "loan", "drawings.json"), encoding="utf-8"))
    items = [(paths[x["name"]], x, P["palette"]) for x in P["drawings"]] + [(lp[x["name"]], x, P2["palette"]) for x in P2["drawings"]]
    with heavy("the drawer style stills"):
        im = Image.new("RGB", (len(items) * 204, 404), (40, 40, 40))
        for i, (path, x, pal) in enumerate(items):
            fn = D.load_drawing(os.path.join(H, path))
            for r, st in enumerate((None, style)): im.paste(Image.fromarray(D.picture(fn, len(x["states"]) - 1 if x["name"] != "snowball" else 2, .4, D.colours(pal, x["label"]), 200, st)), (i * 204, r * 204))
        im.save(os.path.join(H, "stills", "fix round.png"))
    print("style sheet:", style, "| price:", led("round"))
def stay():
    note = "the flowers drawing should stay on screen through the next two phrases"; c = route("stay", note, "bees"); print("router:", c)
    P = json.load(open(os.path.join(H, "plans", "bees.json"), encoding="utf-8")); W = times("bees")["words"]
    d = next(x for x in P["drawings"] if x["name"] == c["drawing"]); last = max(b for a, b, pl in d["at"])
    ends = [i for i in range(len(W)) if re.search(r"[.!?:,]$", W[i]["w"]) and i > last]; until = ends[min(1, len(ends) - 1)]      # code counts the two phrases; a model's number is not trusted
    print("the model said word", c.get("until"), "; code counted word", until)
    for x in P["drawings"]:
        new = []
        for a, b, pl in x["at"]:
            if x is d and b == last: b = until
            elif x is not d and last < b and a <= until and a > last: a = until + 1
            if a <= b: new.append([a, b, pl])
        x["at"] = new
    json.dump(P, open(os.path.join(H, "plans", "bees-stay.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    V.build("bees", plan_tag="bees-stay", tag="bees fix stay")
    st = json.load(open(os.path.join(H, "videos", "bees fix stay", "stage.json"), encoding="utf-8")); print([(s["name"], round(s["from"] / 30, 1), round(s["to"] / 30, 1)) for s in st["shots"]])
    print("price:", led("stay"))
{"redraw": redraw, "round": round_, "stay": stay}[sys.argv[1]]()
