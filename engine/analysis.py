# Reads the analysis of a recording (the "state" file the game-timeline skill writes) into moments that can be searched.
import re, os

KINDS = ("CHAT", "VOTE", "ROLEUSE", "ROSTER", "MEETING", "KILL", "KILLTRY", "DEATH", "VENT", "VANISH", "OUT", "RESUME", "END", "SABOTAGE", "ROLE", "FIXED", "BODY", "SHIFT", "LEFT", "INTERROGATE")
sec = lambda s: sum(int(p) * 60 ** i for i, p in enumerate(reversed(s.split(":"))))
bare = lambda d: {k: v for k, v in d.items() if k not in ("from", "to")}

def read(path, length):
    """-> moments (one for every stretch in which nothing changes), marks (the second each meeting starts)"""
    rows, marks, inside = [], {}, False
    for line in open(path, encoding="utf-8"):
        m = re.match(r"### (\d+(?::\d\d)+) Meeting (\d+) starts", line)
        if m: marks[f"meeting_{m[2]}"] = sec(m[1])
        if line.startswith("## "): inside = line.startswith("## Second by second"); continue
        c = [x.strip() for x in line.strip().strip("|").split("|")] if inside else []
        if len(c) < 8 or not re.fullmatch(r"\d+:\d\d(:\d\d)?", c[0]): continue
        t, phase, place, doing, who, alive, sabotage = c[:7]; events = " | ".join(c[7:]).strip(); s = sec(t)
        if s >= length: continue
        e = {"from": s, "to": min(s + 1, length), "what": events or doing or phase}; people = sorted(p.strip() for p in who.split(",") if p.strip() not in ("", "-")); tags = sorted({w.lower() for part in events.split(" / ") for w in re.findall(r"^([A-Z0-9]{3,})\b", part.strip()) if w in KINDS})
        if place and place != phase: e["place"] = place
        if people: e["who"] = people
        if tags: e["tags"] = tags
        e["facts"] = {"phase": phase, **({"alive": int(alive)} if alive.isdigit() else {}), **({"sabotage": sabotage} if sabotage else {}), **({"doing": doing} if events and doing and doing != "meeting" else {})}
        if "checked by Claude" in events: e["checked"] = True
        if rows and not events and bare(rows[-1]) == bare(e) and rows[-1]["to"] == s: rows[-1]["to"] = e["to"]
        else: rows.append(e)
    return rows, marks
