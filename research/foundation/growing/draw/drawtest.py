"""may drawing ever turn: the same approved pieces ordered again from Haiku (0, 2, 3 of the client's pieces as examples) and from Sonnet.  python .../drawtest.py WORKS(4,5,..)"""
from parts import *
def strip(i, c, code, tag="A"):
    s = spec(i, c); n = len(s["states"]); return {"key": i, "ground": COL["ground"], "pieces": {i: code}, "film": [[{"piece": i, "a": 1, "props": {**s[tag if q < n else "B"], "x": 540, "y": 1000, "w": 920, "h": 1000, "s": min(q, n - 1), "t": 1, "col": COL}}] for q in range(n + 1)]}
def pic(shots, states):
    from PIL import ImageDraw; im = Image.new("RGB", (len(shots) * 218, 300), (236, 236, 236)); g = ImageDraw.Draw(im)
    for q, s in enumerate(shots):
        x = Image.open(io.BytesIO(base64.b64decode(s))).convert("RGB").crop((0, 110, 270, 400)); im.paste(x.resize((212, 228)), (q * 218 + 3, 3)); g.text((q * 218 + 6, 236), (f"{q} {states[q][0]}" if q < len(states) else "last state, other inputs")[:30], font=FONT(13, True), fill=(0, 0, 0))
    return im
def go(ws):
    run = H + "/runs/drawtest"; P = []
    for w in ws:
        st = upto(min(int(w) - 1, 99)); W = work(w); P += [(w, p["id"], p["card"], read(f"{H}/{p['file']}"), st) for p in W["pieces"] if p["new"]]
    print(len(P), "pieces", [p[1] for p in P], flush=True); OUT = {}
    for who, ex, runs in (("haiku", 0, 2), ("haiku", 2, 2), ("haiku", 3, 2), ("sonnet", 2, 1)):
        by = {}
        for w, i, c, code, st in P: by.setdefault(w, (st, []))[1].extend([(f"{w}|{i}|{n}", i, c) for n in range(runs)])
        for w, (st, T) in by.items():
            for key, d in draw_many(run, T, who, st, ex).items(): OUT[(who, ex, key)] = d
        print(who, ex, "done", flush=True)
    jobs = [strip(i, c, code) | {"key": f"A|{w}|{i}"} for w, i, c, code, st in P]; card_ = {(w, i): c for w, i, c, _, _ in P}
    for (who, ex, key), d in OUT.items(): w, i, n = key.split("|"); jobs.append(strip(i, card_[(w, i)], d["code"]) | {"key": f"{who}|{ex}|{key}"})
    pics = {}
    for a in range(0, len(jobs), 40):
        for j, R in zip(jobs[a:a + 40], chrome(jobs[a:a + 40])): i = list(j["pieces"])[0]; w = j["key"].split("|")[-2 if j["key"].startswith("A|") else -3]; pics[j["key"]] = pic(R["shots"], card_[(w, i)]["states"]) if R["shots"] else None
    os.makedirs(run + "/pics", exist_ok=True); [p.save(f"{run}/pics/{k.replace('|', ' ')}.png") for k, p in pics.items() if p]
    likes = "\n".join(l for l in TASTE.splitlines() if re.match(r"(9|10|5)\.", l))
    def judge(x):
        (who, ex, key), d = x; w, i, n = key.split("|"); a, b = pics.get(f"{who}|{ex}|{key}"), pics[f"A|{w}|{i}"]; c = card_[(w, i)]
        if not a or any(f[0] in ("LOAD", "CRASH") for f in d["faults"]): return {"verdict": "worse", "approve": False, "why": "does not run", "dollars": 0}
        return judge_pair(run, "judge", a, b, f"draw ONE thing for a client's videos, seen in all its states, the last still with another video's words. The thing: {c['what']}. States: {c['states']}. Moves: {c.get('moves')}", likes, seed=key + who + str(ex))
    for ((who, ex, key), d), j in zip(OUT.items(), many([lambda x=x: judge(x) for x in OUT.items()])):
        w, i, n = key.split("|"); line("draws.jsonl", {"work": w, "piece": i, "run": n, "who": who, "examples": ex, "code_first": not d["first"], "code_after": not d["faults"], "kinds": sorted({f[0] for f in d["first"]}), "dollars": d["dollars"], "seconds": d["seconds"], "verdict": j.get("verdict"), "approve": j.get("approve"), "why": j.get("why"), "broken": j.get("broken"), "judge_dollars": j.get("dollars")})
def table():
    A = [json.loads(l) for l in open(H + "/draws.jsonl", encoding="utf-8")]
    for who, ex in (("haiku", 0), ("haiku", 2), ("haiku", 3), ("sonnet", 2)):
        X = [a for a in A if a["who"] == who and a["examples"] == ex]; n = max(1, len(X)); J = [a for a in X if a["verdict"]]
        print(who, ex, "n", len(X), "code first", sum(a["code_first"] for a in X), "after", sum(a["code_after"] for a in X), "not worse", sum(a["verdict"] != "worse" for a in J), "approve", sum(bool(a["approve"]) for a in J), "of", len(J), "both ok", sum(a["code_after"] and bool(a["approve"]) for a in J), f"${sum(a['dollars'] for a in X) / n:.4f} {sum(a['seconds'] for a in X) / n:.0f} s")
if __name__ == "__main__": go(sys.argv[1].split(",")); table()
