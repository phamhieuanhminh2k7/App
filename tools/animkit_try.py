# Try-out of the animator with and without the kit: 8 real briefs, one model per setup; the model answers with the edit calls
# (code sends them: a refusal goes back once; then one look at the middle of the slot and one round of corrections, as the agent's own
# prompt says). Then code scores each, and each setup's 8 slots are joined into one video for the pair judge.
#   python tools/animkit_try.py run <setup> [brief ids]      setups: kit_haiku kit_sonnet kit_opus old_sonnet
#   python tools/animkit_try.py score                         -> scores.json, table
#   python tools/animkit_try.py join <setup>                  -> <setup>.mp4 (all 8 slots, heavy)
import os, sys, json, re, subprocess, shutil, time
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path[:0] = [os.path.join(APP, "engine"), HERE]
OUT = os.environ.get("ANIMKIT_TRY") or os.path.join(APP, "cache", "short", "animkit", "try")
os.environ.setdefault("FORMAT_SPEND", os.path.join(OUT, "spend.jsonl"))
if not os.environ.get("FORMAT_APP"):                       # the agents get no tools here: no app is asked (never the owner's)
    os.makedirs(OUT, exist_ok=True); f = os.path.join(OUT, "noapp.json"); json.dump({"address": "http://127.0.0.1:9", "key": "none"}, open(f, "w")); os.environ["FORMAT_APP"] = f
from edit import Edit
import animkit as A

REC = r"D:/Claude/Among us (2)/analyzed footage/2026-12-17/Recording 2026-12-17 205822.mp4"
PLAYERS = "Rose = Salami (the owner, a crewmate). Yellow = the last Impostor (a Viper: its kills melt). Lime pressed the button. Pink was killed in the hall Storage-Shields. White, Gray, Orange, Banana, Brown, Coral, Black are crewmates or gone."
BRIEFS = [   # id, seconds, note (the allocator's own, or the owner's examples), the words said over it, the colours that must be seen
    ("last_impostor_body", 2.97, "Salami (Rose) between Yellow and Pink's melting body in the hall Storage-Shields", "I had the last Impostor. I had the body. I only had to report it.", ["rose", "yellow", "pink"]),
    ("other_side_ship", 2.94, "The Skeld map: Salami at Shields (bottom right), Lime at the Cafeteria button (top), far apart", "And at that exact moment, on the other side of the ship, Lime pressed the emergency button.", ["rose", "lime"]),
    ("bodies_vanish", 2.65, "Pink's melting body fades away from the hall floor as the meeting starts", "And when a meeting starts, every body disappears.", ["pink"]),
    ("viper_hunts_alone", 2.37, "The Skeld map: every crewmate runs to O2, Yellow alone going the other way", "Everyone runs to the alarm, and the Viper hunts alone.", ["yellow"]),
    ("except_yellow", 2.0, "The Skeld map: White at the button, Gray in Weapons, Orange and Lime in Admin, Yellow nowhere (a question mark)", "White stayed at the button. Gray was in Weapons. Orange and Lime, in Admin. Everyone had a place. Except Yellow.", ["white", "gray", "orange", "lime", "yellow"]),
    ("lime_follows", 3.0, "Salami (Rose) walks from Cafeteria to Electrical, Lime follows him the whole way", "I went to Electrical, and Lime followed me the whole way.", ["rose", "lime"]),
    ("brown_killed", 3.2, "In Electrical: crewmates walking around, Brown walks out, Yellow one step behind kills Brown", "Brown walked out. Yellow was one step behind. One second later, an alarm.", ["brown", "yellow"]),
    ("coral_shifts", 2.6, "Coral, a Shapeshifter, turns into Lime in the Cafeteria while Rose watches", "Coral changed into Lime, right in front of me.", ["coral", "lime", "rose"]),
]
SETUPS = {"kit_haiku": ("haiku", "kit"), "kit_sonnet": ("sonnet", "kit"), "kit_opus": ("opus", "kit"), "old_sonnet": ("sonnet", "old")}
OLD_PROMPT = subprocess.run(["git", "-C", APP, "show", "55070c9:crew/agents/slot_animator.md"], capture_output=True, text=True, encoding="utf-8").stdout

def prompt_of(kind):
    t = OLD_PROMPT if kind == "old" else open(os.path.join(APP, "crew", "agents", "slot_animator.md"), encoding="utf-8").read()
    return t.split("---", 2)[2].strip() + "\n\nHERE you have no tools: instead of the tool edit, answer with the JSON list of calls only (one list, nothing else). Instead of look, you will be shown the picture."
def project(folder, b, kind):
    for f in ("project.json", "measured.json"):
        if os.path.exists(os.path.join(folder, f)): os.remove(os.path.join(folder, f))
    os.makedirs(folder, exist_ok=True); pj = os.path.join(folder, "project.json")
    calls = [{"do": "new", "title": b[0], "zones": {"band": [0, 388, 1080, 1137]}, "picture_zone": "band", "outside": {"fill": "color", "color": [10, 10, 14]}},
             {"do": "bring_in", "id": "recording", "file": REC, "type": "footage"},
             {"do": "style", "name": "heading", "font": "Arial Bold", "size": 60, "color": [255, 255, 255], "outline": True}, {"do": "end", "at": b[1]},
             {"do": "style", "name": "made_up", "enter": {"how": "dissolve", "length": 0.09}},
             {"do": "add", "to": "picture", "kind": "scene", "id": "todo_" + b[0], "start": 0, "background": {"color": [0, 0, 0]}, "parts": [{"id": f"todo_{b[0]}_n", "kind": "text", "style": "heading", "size": 40, "text": "(animation)", "place": {"x": 540, "y": 560}}]}]
    if kind == "old":                                        # the first attempt's pictures, with every colour
        F = A.files(); calls += [{"do": "bring_in", "id": "crewmate", "file": F["animkit_sheet"], "type": "image", "piece_at": [80, 100], "anchor": [89.7, 192.1], "tall": 170, "recolor": A.COLORS},
                                 {"do": "bring_in", "id": "crewmate_body", "file": F["animkit_sheet"], "type": "image", "piece_at": [535, 860], "anchor": [536, 888.5], "same_colors_as": "crewmate"},
                                 {"do": "bring_in", "id": "crewmate_ejected", "file": F["animkit_ejected"], "type": "image", "same_colors_as": "crewmate"}]
    ok, said = Edit(pj).run(calls, "try");
    if not ok: raise SystemExit(said)
    return pj
def task(b, kind):
    pics = "Pictures: crewmate, crewmate_body, crewmate_ejected (all colours)." if kind == "old" else "Recordings: recording."
    return (f"PLAYERS: {PLAYERS}\nTHE WORDS OVER YOUR SLOT: \"{b[3]}\"\nTHE SLOTS (id | seconds | kind | what must be seen)\n"
            f"todo_{b[0]} | starts at 0, ends at {b[1]} s | animation | {b[2]}\n(The slot's id for you is {b[0]}.) {pics}")
def calls_in(a):
    m = re.search(r"\[.*\]", a, re.S)
    if not m: return None
    try: x = json.loads(m[0]); return x if isinstance(x, list) else None
    except ValueError: return None

def run(setup, only=()):
    from format_lib import ask
    model, kind = SETUPS[setup]; P = prompt_of(kind); log = []
    for b in BRIEFS:
        if only and b[0] not in only: continue
        folder = os.path.join(OUT, setup, b[0]); pj = project(folder, b, kind); cost = 0.0; text = task(b, kind); said = ""; rounds = 0
        for rounds in (1, 2):                                       # the calls; a refusal goes back once
            a, w = ask(f"animkit {setup} {b[0]}", model, P, text); cost += w or 0; cs = calls_in(a)
            ok, said = Edit(pj).run(cs, setup) if cs else (False, "no JSON list of calls in the answer")
            if ok: break
            text = f"{task(b, kind)}\n\nYOUR CALLS WERE REFUSED, nothing happened:\n{said[:1500]}\nCorrect and send all again (the JSON list only)."
        if ok:                                                      # one look, one round of corrections
            look = os.path.join(folder, "look.jpg"); subprocess.run([sys.executable, os.path.join(APP, "engine", "render.py"), pj, "--at", f"{b[1] * 0.25:.2f},{b[1] * 0.75:.2f}", "--out", look], capture_output=True)
            a, w = ask(f"animkit {setup} {b[0]} look", model, P, f"{task(b, kind)}\n\nWHAT YOU SENT WAS DONE. The picture shows your slot at a quarter and three quarters of its time. If something is wrong, answer the JSON list of correcting calls; if all is right, answer []." , [open(look, "rb").read()]); cost += w or 0
            cs = calls_in(a) or []
            if cs:
                ok2, s2 = Edit(pj).run(cs, setup); said += "\nLOOK: " + ("done " if ok2 else "refused ") + s2[:300]
        log.append({"brief": b[0], "setup": setup, "ok": ok, "rounds": rounds, "cost": round(cost, 4), "said": said[-600:]})
        print(json.dumps(log[-1], ensure_ascii=False)[:400], flush=True)
        with open(os.path.join(OUT, "runs.jsonl"), "a", encoding="utf-8") as h: h.write(json.dumps(log[-1], ensure_ascii=False) + "\n")

def score_one(pj, b):
    """by code: it was built, the slot is filled, something moves, nothing off the picture, the colours the note names"""
    from draw import Drawer
    try: dr = Drawer(pj)
    except SystemExit as e: return {"built": False, "why": str(e)[:200]}
    shots = dr.p["tracks"][0]["items"]; mine = [s for s in shots if not s["id"].startswith("todo_")]
    if not mine: return {"built": False, "why": "the slot is still blank"}
    parts = [c for s in mine for c in s.get("parts", [])] + [i for t in dr.p["tracks"][1:3] for i in t["items"]]
    imgs = [c for c in parts if c["kind"] == "image"]
    moves = any(c.get("changes") or c.get("enter") or dr.p["resources"].get(c.get("resource"), {}).get("type") == "animation" for c in parts) or any(len((s.get("background") or {}).get("view", [])) > 1 for s in mine)
    fills = min(dr.span(s["id"])[0] for s in mine) < 0.05 and max(dr.span(s["id"])[1] for s in mine) > b[1] - 0.05
    off = 0; seen = 0
    for t in (b[1] * 0.3, b[1] * 0.7):
        for c in imgs:
            if not dr.on(c["id"], t): continue
            x, y = dr.where(c["id"], t); seen += 1
            if not (20 <= x <= 1060 and 60 <= y <= 1137 + 40): off += 1
    cols = {c.get("recolor") for c in imgs if c.get("recolor")}; want = set(b[4])
    return {"built": True, "moves": moves, "fills": fills, "off_picture": off, "seen": seen, "colours_right": len(want & cols) / len(want), "extra_colours": sorted(cols - want - {"rose", "white", "gray", "orange", "lime", "banana"} if b[0] != "lime_follows" else cols - want),
            "kit": any(c.get("resource", "").startswith("kit_") for c in parts) or any("picture" in (s.get("background") or {}) for s in mine)}
def score():
    out = {}
    for setup in SETUPS:
        for b in BRIEFS:
            pj = os.path.join(OUT, setup, b[0], "project.json")
            if os.path.exists(pj): out[f"{setup}/{b[0]}"] = score_one(pj, b)
    json.dump(out, open(os.path.join(OUT, "scores.json"), "w"), indent=1)
    runs = [json.loads(l) for l in open(os.path.join(OUT, "runs.jsonl"), encoding="utf-8")] if os.path.exists(os.path.join(OUT, "runs.jsonl")) else []
    for setup in SETUPS:
        S = [v for k, v in out.items() if k.startswith(setup + "/")]
        if not S: continue
        R = {}
        for r in runs:
            if r["setup"] == setup: R[r["brief"]] = r
        good = [s for s in S if s.get("built") and s.get("moves") and s.get("fills") and not s.get("off_picture") and s.get("colours_right", 0) == 1]
        print(f"{setup:11s} built {sum(s.get('built', False) for s in S)}/{len(S)}  moves {sum(bool(s.get('moves')) for s in S)}  fills {sum(bool(s.get('fills')) for s in S)}  "
              f"nothing off {sum(s.get('built', False) and not s.get('off_picture') for s in S)}  colours all {sum(s.get('colours_right', 0) == 1 for s in S)}  ALL CHECKS {len(good)}/{len(S)}  "
              f"first try {sum(r['rounds'] == 1 and r['ok'] for r in R.values())}  ${sum(r['cost'] for r in R.values()):.3f}")
def join(setup):
    import safe
    parts = []
    with safe.heavy("animkit try"):
        for b in BRIEFS:
            pj = os.path.join(OUT, setup, b[0], "project.json"); v = os.path.join(OUT, setup, b[0], "video.mp4")
            if not os.path.exists(v): subprocess.run([sys.executable, os.path.join(APP, "engine", "render.py"), pj, "--out", v], capture_output=True)
            parts.append(v)
    L = os.path.join(OUT, setup + "_list.txt"); open(L, "w").write("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", L, "-an", "-c:v", "libx264", "-crf", "20", os.path.join(OUT, setup + ".mp4")], check=True)

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); c = sys.argv[1]
    if c == "run": run(sys.argv[2], sys.argv[3:])
    elif c == "score": score()
    elif c == "join": join(sys.argv[2])
