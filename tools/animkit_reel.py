# The sample reel of the animation kit: every piece once, its name written above it, no sound.
#   python tools/animkit_reel.py [folder]          -> folder/project.json (default cache/short/animkit/reel), reel.jpg (a sheet), and with --video reel.mp4 + reel_phone.mp4
import os, sys, json, subprocess, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path[:0] = [os.path.join(APP, "engine"), HERE]
from edit import Edit

REC = r"D:/Claude/Among us (2)/analyzed footage/2026-12-17/Recording 2026-12-17 205822.mp4"
REEL = [   # (seconds, title, the call)
    (2.4, "go back (to the beginning)", {"piece": "go_back", "recording": "recording", "from": 44, "to": 12}),
    (3.4, "walk (Rose to Electrical, Lime behind)", {"piece": "walk", "who": "rose", "from": "Cafeteria", "to": "Electrical", "with": ["lime"]}),
    (3.0, "room (crewmates walking about)", {"piece": "room", "place": "Admin", "crew": ["white", "gray", "orange", "lime"], "moving": True}),
    (3.0, "kill (Yellow kills Brown)", {"piece": "kill", "place": "Electrical", "killer": "yellow", "victim": "brown", "others": ["rose"], "then": "walks_away"}),
    (2.8, "report (Yellow finds Pink)", {"piece": "report", "place": "hall Storage-Shields", "who": "yellow", "body": "pink"}),
    (2.6, "room with a body that vanishes", {"piece": "room", "place": "hall Storage-Shields", "crew": ["rose"], "bodies": ["pink"], "vanish": 1.4}),
    (2.6, "shapeshift (Lime into White)", {"piece": "shapeshift", "place": "MedBay", "who": "lime", "into": "white", "others": ["rose"]}),
    (3.0, "vent (Security to Electrical)", {"piece": "vent", "who": "red", "vent": "Security", "way": "through", "to": "Electrical"}),
    (3.0, "ejected", {"piece": "ejected", "who": "yellow", "text": "Yellow was An Impostor."}),
    (3.2, "map (everyone placed, except Yellow)", {"piece": "map", "at": [{"who": "white", "place": "Cafeteria"}, {"who": "gray", "place": "Weapons"}, {"who": "orange", "place": "Admin"}, {"who": "lime", "place": "Admin"}, {"who": "rose", "place": "O2"}, {"who": "banana", "place": "O2"}], "missing": ["yellow"]}),
    (2.6, "map (all run to O2, Yellow away)", {"piece": "map", "go": [{"who": "white", "from": "Cafeteria", "to": "O2"}, {"who": "lime", "from": "Admin", "to": "O2"}, {"who": "rose", "from": "Storage", "to": "O2"}, {"who": "yellow", "from": "hall right", "to": "Shields"}]}),
]

def build(folder):
    os.makedirs(folder, exist_ok=True); pj = os.path.join(folder, "project.json")
    for f in ("project.json", "measured.json"):
        if os.path.exists(os.path.join(folder, f)): os.remove(os.path.join(folder, f))
    total = sum(x[0] for x in REEL)
    calls = [{"do": "new", "title": "animation kit reel", "zones": {"band": [0, 388, 1080, 1137]}, "picture_zone": "band", "outside": {"fill": "color", "color": [12, 12, 16]}},
             {"do": "bring_in", "id": "recording", "file": REC, "type": "footage"},
             {"do": "style", "name": "reel_title", "font": "Arial Bold", "size": 50, "color": [255, 255, 255]},
             {"do": "end", "at": total}]
    t = 0.0
    for n, (d, title, c) in enumerate(REEL):         # the blank slots first, as the allocator leaves them
        calls.append({"do": "add", "to": "picture", "kind": "scene", "id": f"todo_p{n + 1:02d}", "start": round(t, 3), "background": {"color": [0, 0, 0]},
                      "parts": [{"id": f"todo_p{n + 1:02d}_note", "kind": "text", "style": "reel_title", "size": 40, "text": title, "place": {"x": 540, "y": 560}}]}); t += d
    t = 0.0
    for n, (d, title, c) in enumerate(REEL):
        sid = f"p{n + 1:02d}"; calls.append({"do": "animate", "id": sid, "start": round(t, 3), **c})
        calls.append({"do": "add", "to": "over_frame", "kind": "text", "id": f"{sid}_title", "style": "reel_title", "size": 50, "text": title, "start": round(t, 3), "length": d, "place": {"x": 540, "y": 230}})
        t += d
    ok, said = Edit(pj).run(calls, "animkit reel"); print(said[-1500:])
    if not ok: sys.exit(1)
    return pj, [round(sum(x[0] for x in REEL[:k]) + x[0] * f, 2) for k, x in enumerate(REEL) for f in (0.15, 0.55, 0.9)]

def main():
    sys.stdout.reconfigure(encoding="utf-8")
    folder = next((a for a in sys.argv[1:] if not a.startswith("--")), os.path.join(APP, "cache", "short", "animkit", "reel"))
    pj, times = build(folder); import safe
    with safe.heavy("animkit reel"):
        r = subprocess.run([sys.executable, os.path.join(APP, "engine", "render.py"), pj, "--at", ",".join(map(str, times)), "--out", os.path.join(folder, "reel.jpg")], capture_output=True, text=True); print(r.stdout[-300:], r.stderr[-1500:])
        if "--video" in sys.argv:
            out = os.path.join(folder, "reel.mp4"); r = subprocess.run([sys.executable, os.path.join(APP, "engine", "render.py"), pj, "--out", out], capture_output=True, text=True); print(r.stdout[-400:], r.stderr[-1500:])
            silent = out[:-4] + "_silent.mp4"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-an", "-c:v", "copy", silent], check=True); os.replace(silent, out)       # no sound at all
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-an", "-vf", "scale=720:-2", "-c:v", "libx264", "-crf", "26", "-preset", "medium", out[:-4] + "_phone.mp4"], check=True)

if __name__ == "__main__": main()
