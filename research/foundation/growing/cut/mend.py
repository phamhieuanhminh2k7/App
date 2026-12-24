"""'Mr. Haddad' was split into two sentences: the dot after a title goes, the numbers are given again"""
import sys; sys.path.insert(0, "research/foundation/growing/cut"); from material import *
for g in G:
    f = f"{D}/talks/{g[0]}.json"; t = load(f)
    if not t or t.get("mended"): continue
    ch = [[] for _ in t["plan"]]; p = None
    for s in t["sentences"]:
        c = ch[s["chunk"]]
        if c and p == s["who"]: c[-1] += " " + s["text"]
        else: c.append(f"{s['who'].upper()}: {s['text']}")
        p = s["who"]
    ch = [[re.sub(r"\b(Mr|Mrs|Ms|Dr|St|Jr|No|Rd|Ave)\.(?=\s+[A-Z0-9])", r"\1", l) for l in c] for c in ch]
    a = len(t["sentences"]); t["sentences"] = number(ch, t["plan"]); t["seconds"] = t["sentences"][-1]["to"]; t["mended"] = True; save(f, t); print(g[0], a, "->", len(t["sentences"]))
