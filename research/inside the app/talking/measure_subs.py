# The subtitles of run.py, measured by code:   python "research/inside the app/talking/measure_subs.py" [--faults]
# faults: what engine/flow_block_subs.py finds in the finished subtitles (words missing or wrong, not on their picture, a number parted from its noun, a label or face covered ...)
import os, re, sys, json, glob, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", "..")); os.environ.setdefault("APP_NOTE", os.path.join(APP, "cache", "talking", "x", "app.json")); sys.path[:0] = [os.path.join(APP, "engine")]; sys.stdout.reconfigure(encoding="utf-8")
import flow_block as B, flow_block_subs as S
V = os.path.join(APP, "cache", "talking", "videos"); CTX = {r: open(os.path.join(HERE, "given", r + ".md"), encoding="utf-8").read() for r in ("words", "change_log")}; LOG = S.log_of(CTX)
def look(v):
    L = [json.loads(l) for l in open(os.path.join(V, v, "flow", "ledger.jsonl"), encoding="utf-8")]; F = sorted(glob.glob(os.path.join(glob.escape(os.path.join(V, v, "flow", "subtitles")), "v*.json")), key=lambda f: int(re.findall(r"\d+", f)[-1]))
    T = [json.loads(l) for l in open(os.path.join(V, v, "flow", "talk.jsonl"), encoding="utf-8")]; R = B.read(json.load(open(F[-1], encoding="utf-8"))["text"])[0].get("subtitles", []) if F else []; bad = [f if isinstance(f, str) else f["text"] for f in S.c_all({"subtitles": R}, CTX, {})]
    cover = [min(100, sum(q for w, k, _, q in S.covered(str(r.get("words", "")), B.num(r.get("y")) or 65, B.num(r.get("from")) or 0, B.num(r.get("to")) or 0, LOG) if "main" in w or "second" in w)) for r in R]; Y = [B.num(r.get("y")) or 0 for r in R]
    return {"video": v, "way": re.sub(r"^subtitles_|(_\d+)+$", "", v), "credits": sum(x["credits"] for x in L), "strong": sum(x["credits"] for x in L if x["model"] != "haiku"), "wall": max(x["at"] for x in L) - min(x["at"] - x["seconds"] for x in L), "calls": len(L), "faults": bad, "n": len(R), "cover": st.mean(cover) if cover else 100, "moves": sum(abs(a - b) > 1 for a, b in zip(Y, Y[1:])), "stress": sum(bool(r.get("stress")) for r in R), "clashes": sum("over" in x for x in T), "faces": sum("covers" in b for b in bad)}
if __name__ == "__main__":
    W = {}
    for v in sorted(os.listdir(V)):
        f = os.path.join(V, v, "flow.json")
        if v.startswith("subtitles") and os.path.isfile(f):
            d = json.load(open(f, encoding="utf-8"))
            if (d.get("run") or {}).get("state") == "finished": r = look(v); W.setdefault(r["way"], []).append(r)
    m = lambda L, k: st.mean(x[k] for x in L); print(f"{'way':<13}{'n':>3}{'faults':>8}{'clean':>7}{'on face/label':>15}{'on things %':>13}{'heights':>9}{'coloured':>10}{'credits':>9}{'strong%':>9}{'seconds':>9}{'calls':>7}   faults of each run")
    for w, L in sorted(W.items(), key=lambda q: (st.mean(len(x["faults"]) for x in q[1]), m(q[1], "credits"))):
        N = [len(x["faults"]) for x in L]; print(f"{w:<13}{len(L):>3}{st.mean(N):>8.1f}{sum(not n for n in N):>5}/{len(L)}{m(L, 'faces'):>15.1f}{m(L, 'cover'):>13.0f}{m(L, 'moves'):>9.1f}{m(L, 'stress'):>10.1f}{m(L, 'credits'):>9.1f}{100 * m(L, 'strong') / m(L, 'credits'):>9.0f}{m(L, 'wall'):>9.0f}{m(L, 'calls'):>7.1f}   {N}")
        if "--faults" in sys.argv: [print("     ", x["video"], " | ".join(x["faults"])[:600]) for x in L if x["faults"]]
