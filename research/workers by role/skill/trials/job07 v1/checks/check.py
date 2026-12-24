# What must be TRUE: the standard start position; exactly 1.f3 e5 2.g4 Qh4; pieces slide, one at a time, path clear, target empty;
# white at the bottom, d8 black queen; every move named on screen with its own move; mate said; the line h4-e1 lights after the mate and holds;
# nothing doubled, everything inside, 20 s.
import json, sys, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from join import load, join
FI = "abcdefgh"
WANT = [("f2","f3"),("e7","e5"),("g2","g4"),("d8","h4")]
SAN = ["f3","e5","g4","Qh4"]

def start():
    s = {}
    back = ["rook","knight","bishop","queen","king","bishop","knight","rook"]
    for i, f in enumerate(FI):
        s[f+"1"] = ("white", back[i]); s[f+"2"] = ("white","pawn")
        s[f+"7"] = ("black","pawn");  s[f+"8"] = ("black", back[i])
    return s

def path(a, b):
    x, y = FI.index(a[0]), int(a[1]); dx, dy = FI.index(b[0])-x, int(b[1])-y; n = max(abs(dx), abs(dy))
    if not (dx == 0 or dy == 0 or abs(dx) == abs(dy)): return None
    sg = lambda v: (v > 0) - (v < 0)
    return [FI[x+sg(dx)*i] + str(y+sg(dy)*i) for i in range(1, n)]

def check(d, out):
    F = []
    data = {}
    for n, who in (("position","position"),("moves","moves"),("callouts","callouts")):
        try: data[n] = load(os.path.join(d, n+".json"))
        except Exception as e: F.append(f"[{who}] the file does not parse: {e}")
    if "position" in data:
        try:
            got = {}
            for p in data["position"]["pieces"]:
                if p["square"] in got: F.append(f"[position] two pieces on {p['square']}")
                got[p["square"]] = (p["side"], p["kind"])
            for q, v in start().items():
                if got.get(q) != v: F.append(f"[position] {q} must hold {v[0]} {v[1]}, has {got.get(q)}")
            for q in got:
                if q not in start(): F.append(f"[position] {q} must be empty")
        except Exception as e: F.append(f"[position] wrong form: {e!r}")
    ms = []
    if "moves" in data:
        try:
            ms = data["moves"]["moves"]
            if [(m["from"], m["to"]) for m in ms] != WANT: F.append(f"[moves] moves must be {WANT} in this order")
            board, prev = start(), None
            for i, m in enumerate(ms):
                a, b, s, e = m["from"], m["to"], float(m["start"]), float(m["end"])
                if not 0.4 <= e-s <= 1.6: F.append(f"[moves] move {i+1} at {s}s: slide lasts {e-s:.2f}s, must be 0.4 to 1.6")
                low = 1.5 if prev is None else prev + 1.0
                if s < low - 1e-9: F.append(f"[moves] move {i+1} starts at {s}s, must start at {low}s or later")
                prev = e
                pc = board.get(a)
                if not pc or pc[0] != ("white" if i % 2 == 0 else "black"): F.append(f"[moves] move {i+1}: wrong or no piece on {a}")
                if b in board: F.append(f"[moves] move {i+1}: {b} is taken")
                p = path(a, b)
                if p is None or any(q in board for q in p): F.append(f"[moves] move {i+1}: the way {a}-{b} is not free")
                if pc: board[b] = board.pop(a)
            if prev is not None and prev > 15: F.append(f"[moves] the last move ends at {prev}s, must end by 15s")
        except Exception as e: F.append(f"[moves] wrong form: {e!r}"); ms = []
    if "callouts" in data and len(ms) == 4:
        try:
            c = data["callouts"]; t = c["title"]; caps = c["captions"]; L = c["light"]
            for x in [t] + caps:
                if 0.58*90*len(x["text"]) > 1000: F.append(f"[callouts] text '{x['text']}' is {len(x['text'])} characters, at most 19")
                if not (0 <= x["from"] < x["to"] <= 20): F.append(f"[callouts] '{x['text']}': times {x['from']}-{x['to']} not inside 0-20 or reversed")
            if "fool" not in t["text"].lower(): F.append("[callouts] the title must name the fool's mate")
            if len(caps) != 4: F.append("[callouts] there must be exactly 4 captions")
            for i, k in enumerate(caps[:4]):
                m = ms[i]
                if SAN[i] not in k["text"]: F.append(f"[callouts] caption {i+1} must contain '{SAN[i]}', is '{k['text']}'")
                if not m["start"] <= k["from"] <= m["end"] + 0.3: F.append(f"[callouts] caption {i+1} appears at {k['from']}s, move {i+1} runs {m['start']}-{m['end']}s: it must appear from {m['start']} to {m['end']+0.3:.1f}")
                if k["to"] - k["from"] < 1.0: F.append(f"[callouts] caption {i+1} is on screen {k['to']-k['from']:.1f}s, at least 1.0")
                if i < 3 and i+1 < len(caps) and k["to"] > caps[i+1]["from"]: F.append(f"[callouts] at {caps[i+1]['from']}s captions {i+1} and {i+2} lie on each other")
            if caps and "mate" not in caps[-1]["text"].lower() and "#" not in caps[-1]["text"]: F.append("[callouts] the last caption must say mate")
            if (L["from"], L["to"]) != ("h4", "e1"): F.append(f"[callouts] the light must run from the queen h4 to the white king e1, is {L['from']}-{L['to']}")
            end = ms[3]["end"]
            if not end <= L["at"] <= end + 1.5: F.append(f"[callouts] the light starts at {L['at']}s, must be {end} to {end+1.5:.1f}")
            if L["until"] < 20 or L["until"] - L["at"] < 3: F.append(f"[callouts] the light must hold to 20s and at least 3s, is {L['at']}-{L['until']}")
        except Exception as e: F.append(f"[callouts] wrong form: {e!r}")
    if len(data) == 3:
        try:
            join(d, out)
            r = subprocess.run(["node", os.path.join(HERE, "step.js"), out + ".js"], capture_output=True, text=True, encoding="utf-8")
            if r.returncode: F.append("[code] the joined code threw: " + next((l for l in r.stderr.splitlines() if "Error" in l), "?"))
            F += [x for x in r.stdout.splitlines() if x]
        except Exception as e: F.append(f"[code] could not join: {e!r}")
    return F

if __name__ == "__main__":
    f = check(sys.argv[1], sys.argv[2])
    print("\n".join(f) if f else "NO FAULT"); print("faults:", len(f))
