# Ask for an object by settings. No model, no drawing by the asker.
#   python ask.py list
#   python ask.py army-in-rows rows=5 cols=8 [view=left] [size=1024] [out=picture.png]
#   python ask.py office-tower floors=20 | man view=left | phone picture=some.png | name-badge name=Sam role=Founder
# -> prints one line of JSON: {"file": ..., "W", "H", "stands": [x,y], "object": [box], "marks": {screen: 4 corners}, "seconds"}
# Code checks every setting and says what is wrong. The same ask a second time is answered from the folder, without drawing.
import os, sys, json, hashlib, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
VIEWS = {"front": 6, "turned": -34, "left": -72, "right": 72, "other": 32, "back": 180}
PITCH = {"army-in-rows": 24, "crowd": 22, "infinity-of-people": 40, "pile-of-paper": 26, "coins": 20, "desk-with-computer": 19, "office-tower": 11, "books": 16, "magnifying-glass": 8, "house": 14, "brain": 14, "globe": 10}
POSES = {"man": ["stand", "point", "wave"], "woman": ["stand", "point"], "man-casual": ["stand", "hips"], "woman-casual": ["stand", "wave"], "man-older": ["stand"]}
def num(lo, hi): return ("whole number", lo, hi)
THINGS = {   # name: (what it is, {setting: rule})
 "man": ("a man in a suit, full figure", {"pose": POSES["man"]}), "woman": ("a woman in a suit", {"pose": POSES["woman"]}),
 "man-casual": ("a man in casual clothes", {"pose": POSES["man-casual"]}), "woman-casual": ("a woman in casual clothes", {"pose": POSES["woman-casual"]}), "man-older": ("an older man in work clothes", {"pose": POSES["man-older"]}),
 "group-of-three": ("three people together", {}), "crowd": ("a loose crowd", {"count": num(5, 120), "seed": num(0, 999)}), "army-in-rows": ("equal people in rows", {"rows": num(1, 14), "cols": num(1, 16)}),
 "infinity-of-people": ("an infinity sign of people", {"count": num(20, 90)}), "office-tower": ("a tall office tower", {"floors": num(3, 40)}), "house": ("a house", {}), "door": ("a door that stands open", {"open": num(0, 110)}),
 "pile-of-paper": ("a pile of paper", {"sheets": num(4, 160)}), "desk-with-computer": ("a desk with a computer", {"picture": "picture"}), "phone": ("a phone", {"picture": "picture"}),
 "name-badge": ("a name badge on a strap", {"name": "text", "role": "text"}), "coins": ("stacks of coins", {"stacks": "list"}), "light-bulb": ("a light bulb", {"rays": ("yes/no",)}),
 "rocket": ("a rocket taking off", {}), "trophy": ("a cup with a star", {}), "brain": ("a brain", {}), "globe": ("a globe on a stand", {"lon": num(-180, 180), "lat": num(-40, 40)}),
 "magnifying-glass": ("a magnifying glass", {}), "megaphone": ("a megaphone", {}), "alarm-clock": ("an alarm clock", {}), "ladder": ("a ladder", {}), "books": ("a row of books", {}),
}
class Wrong(Exception): pass
def check(thing, given):
    """-> (settings for the object, view yaw, pitch, size) or Wrong with a plain sentence"""
    if thing not in THINGS: raise Wrong(f"there is no object '{thing}'. There are: {', '.join(THINGS)}")
    rules = THINGS[thing][1]; S = {}; view = "turned"; size = 1024; pitch = PITCH.get(thing, 12)
    for k, v in given.items():
        if k == "view":
            if v in VIEWS: view = v
            else:
                try: view = float(v); assert -180 <= view <= 180
                except (ValueError, AssertionError): raise Wrong(f"view is one of {', '.join(VIEWS)} or degrees -180..180, not '{v}'")
        elif k in ("size", "pitch"):
            lo, hi = (200, 2048) if k == "size" else (0, 75)
            try: n = int(v); assert lo <= n <= hi
            except (ValueError, AssertionError): raise Wrong(f"{k} is a whole number {lo}..{hi}, not '{v}'")
            if k == "size": size = n
            else: pitch = n
        elif k not in rules: raise Wrong(f"{thing} has no setting '{k}'" + (f". It has: {', '.join(rules)}" if rules else ". It has only view, pitch and size"))
        else:
            r = rules[k]
            if isinstance(r, list):
                if v not in r: raise Wrong(f"{k} of {thing} is one of {', '.join(r)}, not '{v}'")
                S[k] = v
            elif r == "text":
                if len(str(v)) > 24: raise Wrong(f"{k} is at most 24 letters")
                S[k] = str(v)
            elif r == "picture":
                if not os.path.isfile(str(v)) or not str(v).lower().endswith((".png", ".jpg", ".jpeg")): raise Wrong(f"picture: there is no picture file '{v}'")
                S[k] = os.path.abspath(str(v))
            elif r == "list":
                try: a = [int(x) for x in str(v).split(",")]; assert 1 <= len(a) <= 6 and all(1 <= x <= 24 for x in a)
                except (ValueError, AssertionError): raise Wrong(f"{k} is 1 to 6 numbers 1..24 with commas, like 3,7,5, not '{v}'")
                S[k] = a
            elif r[0] == "yes/no":
                if str(v).lower() not in ("yes", "no"): raise Wrong(f"{k} is yes or no")
                S[k] = str(v).lower() == "yes"
            else:
                _, lo, hi = r
                try: n = int(v); assert lo <= n <= hi
                except (ValueError, AssertionError): raise Wrong(f"{k} is a whole number {lo}..{hi}, not '{v}'")
                S[k] = n
    return S, VIEWS.get(view, view), pitch, size
def job(thing, given, out):
    S, yaw, pitch, size = check(thing, given)
    return {"thing": thing, "settings": S, "yaw": yaw, "pitch": pitch, "size": size, "out": os.path.abspath(out)}
def key(j):
    h = hashlib.sha1()
    for f in ("studio.py", "kit.py", "things.py"): h.update(open(os.path.join(HERE, f), "rb").read())
    if j["settings"].get("picture"): h.update(open(j["settings"]["picture"], "rb").read())
    h.update(json.dumps({k: v for k, v in j.items() if k != "out"}, sort_keys=True).encode()); return h.hexdigest()[:12]
def draw(jobs, per_turn=4):
    """draws the jobs, a few at a time, so others get the PC in between"""
    import run
    tmp = os.path.join(HERE, "jobs"); os.makedirs(tmp, exist_ok=True)
    for i in range(0, len(jobs), per_turn):
        part = jobs[i:i + per_turn]
        for j in part: os.makedirs(os.path.dirname(j["out"]), exist_ok=True)
        f = os.path.join(tmp, f"turn-{os.getpid()}.json")
        with open(f, "w", encoding="utf-8") as h: json.dump(part, h)
        r = run.blender("studio.py", [f], 600); os.remove(f)
        print("\n".join(l for l in r.stdout.splitlines() if l.startswith("DONE")), file=sys.stderr, flush=True)
        if r.returncode: raise RuntimeError("drawing failed:\n" + r.stdout[-2500:])
def main(argv):
    if not argv or argv[0] == "list":
        for n, (what, rules) in THINGS.items():
            s = ", ".join(f"{k}=" + ("|".join(v) if isinstance(v, list) else v if isinstance(v, str) else "yes|no" if v[0] == "yes/no" else f"{v[1]}..{v[2]}") for k, v in rules.items())
            print(f"{n}: {what}" + (f"  [{s}]" if s else ""))
        print(f"every one also: view={'|'.join(VIEWS)} or degrees, pitch=0..75, size=200..2048, out=file.png"); return 0
    try:
        given = dict(a.split("=", 1) for a in argv[1:]); out = given.pop("out", None)
        j = job(argv[0], given, "x.png")
    except (Wrong, ValueError) as e:
        print(json.dumps({"wrong": str(e) if isinstance(e, Wrong) else "settings are written name=value"})); return 2
    kept = os.path.join(HERE, "asked", f"{argv[0]}-{key(j)}.png"); j["out"] = kept
    if not os.path.isfile(kept[:-4] + ".json"): draw([j])
    with open(kept[:-4] + ".json", encoding="utf-8") as h: info = json.load(h)
    if out:
        shutil.copyfile(kept, out); kept = os.path.abspath(out)
    print(json.dumps({"file": kept, **info})); return 0
if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
