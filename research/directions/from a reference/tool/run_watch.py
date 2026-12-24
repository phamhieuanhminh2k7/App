"""python run_watch.py <refs folder> <out folder> <model> r1 r2 ...     breakdowns side by side"""
import concurrent.futures as F, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import agents as A
sys.stdout.reconfigure(encoding="utf-8"); refs, out, model, *L = sys.argv[1:]; os.makedirs(out, exist_ok=True)
def one(r):
    try: d, c, s, a = A.watch(f"{refs}/{r}", model); json.dump({"credits": c, "seconds": s, "model": model, "breakdown": d}, open(f"{out}/{r}.json", "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1); return f"{r}: {c} credits, {s} s: {d['main_picture']['made_of']} | {d['speaks']['who']} | {d['story_in']} | {[x['kind'] for x in d['layers']]}"
    except Exception as e: return f"{r}: FAILED {e!r}"
with F.ThreadPoolExecutor(4) as P: [print(x, flush=True) for x in P.map(one, L)]
