"""NOTHING FITS: real videos of kinds the app cannot make, known only from earlier written studies (research/breakdown, research/three kinds) -> the same form -> the chooser. No picture was looked at again."""
import concurrent.futures as F, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import agents as A
R = os.path.join(A.APP, "research"); W = A.WORK + "/breakdowns"; L = {"p1": ("breakdown", "documentary"), "p2": ("breakdown", "generated product ad"), "p3": ("three kinds", "gameplay highlights"), "p4": ("three kinds", "faceless stock short"), "p5": ("breakdown", "complex animation")}
def one(k):
    p = os.path.join(R, *L[k], "BREAKDOWN.md"); d, c, s, _ = A.ask("form", "sonnet", "You put a written study of ONE real finished video into a fixed form. Only what the study says about that one video as it is seen and heard; nothing about how it could be made or what an app lacks. Answer with the JSON alone.\n\n" + A.FORM, A.read(p)[:30000]); json.dump({"credits": c, "seconds": s, "from": p, "breakdown": d}, open(f"{W}/{k}.json", "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1); return f"{k} {L[k][1]}: {d['main_picture']['made_of']} | {d['speaks']['who']} | {d['one_line']}"
with F.ThreadPoolExecutor(5) as P: [print(x) for x in P.map(one, L)]
