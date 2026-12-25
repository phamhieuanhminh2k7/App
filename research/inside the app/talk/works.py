# Lays every token of both agents to a KIND of work, from the app's own log (not from the agents' records, whose entries are too coarse). Free.  -> prints JSON for works.md; used by capture_works.py
# Rules: what a message wrote (tokens out) goes to its calls by the letters they carried; what came in new goes to the calls whose answers brought it (a picture = 1,600, 3.5 letters = 1);
# what is read again at every message is a kind of its own: it is the price of ONE long talk. The three prices are found from the messages' own costs.
import collections, json, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = ["engine", HERE]; sys.stdout.reconfigure(encoding="utf-8"); import bench as B, bench_talk_work as W; from capture import messages
STAGE, THING, WORDS, ROWS = ("gl.js", "lib.js", "index.html", "main.js", "test.html"), ("geo.js", "map.js", "things.js"), ("text.js",), ("shots.js", "film.js")
def kind(agent, c, phase):
    t, a = c["tool"], c["asked"] if isinstance(c["asked"], dict) else {}; f = str(a.get("file") or a.get("page") or "")
    if agent == "editor": return {"store": "learn the style and the shelf", "sounds": "learn the style and the shelf", "words": "read words and seconds", "talk": "look at the footage", "cut": "choose and try the cut", "log": "keep the record"}[t]
    if t in ("store", "shelf"): return "learn the style and the shelf"
    if t in ("footage", "words", "files") or t == "read" and f == "talk.js": return "look at the footage"
    if t == "cutout": return "have the speaker cut out"
    if t == "read": return "read its own work again"
    if t in ("look", "film", "log"): return {"look": "look and judge", "film": "film the whole", "log": "keep the record"}[t]
    k = "draw the things" if t == "draw" or f in THING or "rt/" in f else "build the stage" if f in STAGE else "set the letters" if f in WORDS else "build the rows"
    return k if phase == "build" else f"correct: {dict([('draw the things', 'things'), ('build the stage', 'stage'), ('set the letters', 'letters'), ('build the rows', 'rows')])[k]}"
def letters(c):
    s = json.dumps(c["asked"], ensure_ascii=False); return len(s) + sum(int(n.replace(",", "")) for n in re.findall(r"\(([\d,]+) letters\)", s))
def split(video, agent):
    d = os.path.join("cache", "talk short", video, agent); C, G = B.lines(d, "calls.jsonl"), messages(d); i = 0; rows = []; first = G[0]["talk"]; looked = False
    X = np.array([[g["used"][k] for k in ("new", "read", "out")] for g in G], float); y = np.array([g["used"]["worth"] for g in G]) * 1000; P = np.linalg.lstsq(X, y, rcond=None)[0]
    K = collections.defaultdict(collections.Counter); prev = None; notes = {}
    for n, g in enumerate(G):
        L = []
        for x in g["does"]:
            if i < len(C) and C[i]["tool"] == x: L.append(C[i]); i += 1
        ks = []
        for c in L:
            phase = "correct" if looked and c["tool"] in ("write", "change", "draw") else "build"; k = kind(agent, c, phase); ks.append((k, c)); looked |= c["tool"] == "look"
        out, new, read = g["used"]["out"], g["used"]["new"], g["used"]["read"]
        if not ks: ks_ = [("write the plan" if agent == "editor" and "| 1 |" in g["says"] else "answer and list the works", None)]
        else: ks_ = ks
        w = [(k, (letters(c) if c else 1) + (150 if c else 0)) for k, c in ks_]; s = sum(q for _, q in w); mine = collections.Counter()
        for k, q in w: K[k]["out"] += out * q / s; K[k]["credits"] += out * q / s * P[2]; mine[k] += out * q / s
        src = collections.Counter(prev or {"read the order and the talk" if agent == "editor" else "read the order and the plan": 1}); s = sum(src.values()) or 1
        for k, q in src.items(): K[k]["new"] += new * q / s; K[k]["credits"] += new * q / s * P[0]
        K["carry the long talk along"]["read"] += read; K["carry the long talk along"]["credits"] += read * P[1]
        for k, c in ks: K[k]["calls"] += 1; K[k]["pictures"] += c["pictures"]; K[k]["minutes"] += c["seconds"] / 60; K[k]["refused"] += "refused" in c; K[k]["note"] += g["talk"] != first
        for k in {k for k, _ in ks_}: K[k]["messages"] += 1
        prev = collections.Counter(); [prev.update({k: c["pictures"] * 1600 + c["letters_back"] / 3.5 + 40}) for k, c in ks]; prev.update(mine)
        if len(G) > n + 1 and G[n + 1]["talk"] != g["talk"]: prev = collections.Counter({"read the user's note and begin again": 1})
        by = collections.Counter(); [by.update({k: q / sum(z for _, z in w)}) for k, q in w]; notes.setdefault("note" if g["talk"] != first else "first", collections.Counter()).update({"credits": g["used"]["worth"] * 1000, "out": out, "messages": 1})
    whole = sum(g["used"]["worth"] for g in G) * 1000; return {"kinds": K, "whole": whole, "prices per million": [round(float(p) * 1e3, 2) for p in P], "left over": whole - sum(k["credits"] for k in K.values()), "parts": notes, "waited": {t: round(sum(c["seconds"] for c in C if c["tool"] == t) / 60, 1) for t in {c["tool"] for c in C}}, "store": [c["asked"] for c in C if c["tool"] in ("store", "shelf")]}
if __name__ == "__main__":
    for v in ("two_astronauts", "daniel_speaks"):
        for a in ("editor", "maker"):
            r = split(v, a); print(f"\n== {v} {a}: {r['whole']:.0f} credits, dollars a million (new, again, out) {r['prices per million']}, left over {r['left over']:.0f}", {k: {q: round(x) for q, x in c.items()} for k, c in r["parts"].items()}, "waited", r["waited"])
            for k, c in sorted(r["kinds"].items(), key=lambda x: -x[1]["credits"]): print(f"  {k:42} {c['credits']:6.0f} cr {c['credits'] / r['whole']:5.0%} | calls {c['calls']:3} pics {c['pictures']:3} new {c['new']:9,.0f} again {c['read']:10,.0f} out {c['out']:8,.0f} | {c['minutes']:.1f} min | in the note {c['note']}")
            print("  store:", r["store"])
