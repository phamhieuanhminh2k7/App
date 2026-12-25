# WHO CAN TELL, WITHOUT KNOWING THE USER'S TASTE, WHETHER HE WOULD ACCEPT A WORK? Every work of variants.py has his verdict already; judges that know only the store say theirs. PAID.
#   python "research/inside the app/cheaper/judges.py" <road> <works a step> <at once>     -> runs/judges <road>.jsonl and a table
import sys, os, json, random, re, threading
ROAD, MANY, ATONCE_ = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); ONLY = sys.argv[4].split(";") if len(sys.argv) > 4 else None; sys.argv = ["variants.py", ROAD, "sonnet", "0", "4"]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import variants as V
G, FW = V.G, V.FW; FW.ROOM = threading.Semaphore(ATONCE_); LOG2 = os.path.join(V.HERE, "runs", f"judges {ROAD}.jsonl")
NOTES = "You stand in for the owner of a video project and look at one part of a new video. You know him only from his rules and from his last approved videos, both below. He is a busy man: he writes a note only about something that would spoil the video for him, seen at once; when a thing is right in most places, one slip passes. Go through his rules one by one, hold the work against them and against his last videos (length, pace, what happens), then answer with one JSON object and nothing else: {\"notes\": [\"what he would write, one sentence\", ...]}. Nothing spoils it: {\"notes\": []}"
PAIR = "Two versions of one part of the same video. The owner has approved the first. Would he have let the second one pass just as well, had he got it instead? It may be quite different; different is not worse. He would not when one of his rules is clearly broken in it, the point is missed, or it is plainly weaker than what he is used to. Answer with one JSON object and nothing else: {\"pass\": true, \"why\": \"at most 12 words\"}"
def store(b): return "HIS RULES\n" + "\n".join(f"- {r['text']}" for r in b["rules"]) + "\n\nHIS LAST APPROVED VIDEOS\n" + "\n\n".join(G.listed(w["out"])[:3000] for w in b["works"][-2:])
def judge(name, model, form, effort, x):
    run = V.opened(x["video"]); m = FW.Maker(V.F); k = x["step"]; b, d = V.book(x["video"], k); g = V.GIVES[k]; j = G.quiet(G.base(run, k, threading.Event()), True); j.key = f"{k}~judge"; read = "\n\n".join(FW.told(run.Q[y], j.read(y)) for y in j.reads)[:4000]
    H = G.out_of_habit(G.habits(b["works"]), {g: x["out"]}) + G.by_rules(b["rules"], {g: x["out"]}); base = f"{store(b)}\n\nIT WAS MADE FROM\n{read}"
    if form == "notes": a = G.ask(j, m, model, NOTES, base + f"\n\nCOUNTED BY CODE: {'; '.join(H) or 'nothing is out of the usual'}\n\nTHE WORK\n{x['out']}", name, "notes", effort=effort); p = G.parsed(a); n = p[0].get("notes") if p and isinstance(p[0], dict) else None; s = None if not isinstance(n, list) else -len(n)
    else: a = G.ask(j, m, model, PAIR, base + f"\n\nTHE APPROVED ONE\n{run.load_content(g, run.R[g]['v'])['text']}\n\nCOUNTED BY CODE IN THE SECOND: {'; '.join(H) or 'nothing is out of the usual'}\n\nTHE SECOND\n{x['out']}", name, "pair", effort=effort); p = G.parsed(a); s = float(bool(p[0].get("pass"))) if p and isinstance(p[0], dict) and "pass" in p[0] else None
    return {"judge": name, "step": k, "video": x["video"], "variant": x["variant"], "run": x["run"], "user": x["accept"], "says": s, "words": a[:600], "credits": round(sum(G.C.credits(v, y) for y, v in j.paid_by.items()), 2)}
J = {"sonnet, notes": ("sonnet", "notes", "still"), "sonnet thinks, notes": ("sonnet", "notes", "low"), "haiku, notes": ("haiku", "notes", None), "opus, notes": ("opus", "notes", "low"), "sonnet, pair": ("sonnet", "pair", "still"), "sonnet thinks, pair": ("sonnet", "pair", "low"), "haiku, pair": ("haiku", "pair", None)}
if ONLY: J = {k: v for k, v in J.items() if k in ONLY}
L = [json.loads(l) for l in open(V.LOG, encoding="utf-8")]; random.seed(7); T = []
FINAL = os.environ.get("VARIANTS", "").split(";") if os.environ.get("VARIANTS") else None      # all works of these variants instead of a sample
if FINAL: T = [x for x in L if x["variant"] in FINAL]
for k in V.GIVES if not FINAL else ():
    for ok in (True, False): P = [x for x in L if x["step"] == k and x["accept"] is ok]; T += random.sample(P, min(len(P), MANY // 2))
have = {(x["judge"], x["step"], x["video"], x["variant"], x["run"]) for x in map(json.loads, open(LOG2, encoding="utf-8"))} if os.path.isfile(LOG2) else set()
Q = [(n, *a, x) for x in T for n, a in J.items() if (n, x["step"], x["video"], x["variant"], x["run"]) not in have]; print(len(Q), "calls", flush=True); lock = threading.Lock()
def go():
    while True:
        with lock:
            if not Q: return
            a = Q.pop(0)
        V.K.room(76)
        try: y = judge(*a)
        except Exception as e: print("broke", a[0], repr(e)[:150], flush=True); continue
        with lock, open(LOG2, "a", encoding="utf-8", newline="\n") as h: h.write(json.dumps(y, ensure_ascii=False) + "\n")
W = [threading.Thread(target=go, daemon=True) for _ in range(ATONCE_)]; [t.start() for t in W]; [t.join() for t in W]
R = [json.loads(l) for l in open(LOG2, encoding="utf-8")]; print("judge | step | right | lets pass what he refuses | refuses what he accepts | credits")
for n in dict.fromkeys(r["judge"] for r in R):
    for k in [*V.GIVES, None]:
        X = [r for r in R if r["judge"] == n and (k is None or r["step"] == k) and r["says"] is not None]; yes = lambda r: r["says"] == 1.0 if "pair" in n else r["says"] == 0
        if X: P, N = [r for r in X if r["user"]], [r for r in X if not r["user"]]; print(n, "|", k or "ALL", "|", f"{sum(yes(r) == r['user'] for r in X)}/{len(X)}", "|", f"{sum(map(yes, N))}/{len(N)}", "|", f"{sum(not yes(r) for r in P)}/{len(P)}", "|", G.mean([r["credits"] for r in X]))
