"""STEP 4: the chooser against the known answers. Also the same choice made by plain code (no model), from the fixed words of the breakdown and the cards alone.
  python score.py <breakdowns> <choices> -> table on screen, and scores.json beside the choices"""
import collections, glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.dirname(HERE); sys.stdout.reconfigure(encoding="utf-8")
C = json.load(open(D + "/catalogue.json", encoding="utf-8")); K = json.load(open(HERE + "/known answers.json"))
def by_code(b):
    """no thinking: how many of the fixed words of the breakdown stand on the card"""
    L = {x["kind"] for x in b["layers"]}; S = []
    for w in C["workflows"]:
        s = 10 * (b["main_picture"]["made_of"] in w["made_of"]) + 4 * (b["speaks"]["who"] == w["speaks"]) + 4 * (b["story_in"] == w["story_in"]) + 6 * len(L & set(w["layers"])) / max(1, len(L | set(w["layers"]))); S.append((round(s, 1), w["id"]))
    S.sort(key=lambda x: -x[0]); w = next(w for w in C["workflows"] if w["id"] == S[0][1]); more = L - set(w["layers"]); P = [p["id"] for p in C["parts"] if set(p["layers"]) & more and w["id"] in p["fits"]]
    if "words as picture" in L and w["id"] in ("data", "explainer", "map") and "words_part" not in P: P.append("words_part")
    return {"base": S[0][1], "parts": [{"id": p} for p in P], "second": {"id": S[1][1]}, "margin": round(S[0][0] - S[1][0], 1)}
if __name__ == "__main__":
    bd, ch = sys.argv[1:3]; rows = []; T = collections.defaultdict(lambda: [0, 0, 0, 0, 0, 0])
    for k, t in K.items():
        if not os.path.isfile(f"{bd}/{k}.json"): continue
        b = json.load(open(f"{bd}/{k}.json", encoding="utf-8"))["breakdown"]; A = [("code", 1, {"choice": by_code(b), "credits": 0, "seconds": 0})] + [(*os.path.basename(f)[:-5].split(" ")[1:3], json.load(open(f, encoding="utf-8"))) for f in sorted(glob.glob(f"{ch}/{k} *.json"))]
        for m, n, d in A:
            c = d["choice"]; P = {p["id"] for p in c.get("parts") or []}; right = c["base"] == t["base"]; part = ("words_part" in P) == (t["part"] == "words"); x = T[m]; x[0] += 1; x[1] += right; x[2] += right and part; x[3] += d["credits"]; x[4] += d["seconds"]; x[5] += (c.get("second") or {}).get("id") == t["base"]
            rows.append({"video": k, "from": t["base"], "part": t["part"], "file": t["video"], "model": m, "try": n, "said": c["base"], "fit": c.get("fit"), "parts": sorted(P), "right": right, "part right": part, "second": (c.get("second") or {}).get("id"), "why": c.get("why"), "say": c.get("say")})
    for r in rows:
        if not r["right"] or not r["part right"] or r["model"] == "code": print(("ok   " if r["right"] and r["part right"] else "WRONG"), r["video"], r["from"], "+" + r["part"] if r["part"] else "", "|", r["model"], r["try"], "->", r["said"], r["parts"], "| second", r["second"], "|", (r["why"] or "")[:230])
    for m, x in T.items(): print(f"{m:7} tries {x[0]}: base right {x[1]}, base and added part right {x[2]}, the right one was at least second {x[1] + x[5]}; {x[3] / x[0]:.0f} credits and {x[4] / x[0]:.0f} s each")
    json.dump({"rows": rows, "sum": {m: dict(zip(("tries", "base right", "all right", "credits", "seconds", "second"), x)) for m, x in T.items()}}, open(ch + "/scores.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
