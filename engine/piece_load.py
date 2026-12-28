# How much can ONE Haiku carry? (28 December 2026, research/inside the app/who tells whom). The jobs of a finished video of step 3 are given again: one job a Haiku, a whole agent's jobs to one Haiku, the whole film to one Haiku; each three times, one answer, no second try. Code compares with what the finished pieces show.
import concurrent.futures, json, os, re
import bench as B, piece_crew as C, piece_team as T, record, safe
from flow import content
def places(M):
    """{(layer, text or name): [seconds it is seen, middle of its places]}"""
    out = {}
    for t, L in M.items():
        for x in L: out.setdefault((x["layer"], (x["text"] or x["name"]).lower()), []).append((t, x["x0"], x["y0"], x["x1"], x["y1"]))
    return out
def run(S, name, src, times):
    p = T.W.stage_page(S["d"], name, src, S["z"], S["js"])
    try: F, said, M = T.seen(S, p, [1.0], name, times); return places(M), said
    except B.No as e: return {}, [str(e)[:200]]
def load(job, maker):
    S = T.setup(job); src = os.path.join(os.path.dirname(S["d"]), S["same"]); times = [round(k * .8 + .4, 2) for k in range(31)]; J = {}
    for i in S["of"]:
        f = os.path.join(src, "layers", i, "jobs.json")
        if os.path.isfile(f): o = safe.read_json(f); J[i] = [(j, o) for j in o["jobs"] if os.path.isfile(os.path.join(src, "layers", i, j["id"] + ".js"))]
    code = lambda i, j: T.text_of(os.path.join(src, "layers", i, j["id"] + ".js"))
    sets = [("one job", [(i, *x)]) for i in ("words", "things", "man", "places") for x in J.get(i, [])] + [("one agent", [(i, *x) for x in J[i]]) for i in ("words", "things") if i in J] + [("the whole film", [(i, *x) for i in J for x in J[i]])]; rows = []
    def one(a):
        n, (what, L), k = a; want, _ = run(S, f"load {n} want", {i: "\n".join(code(q, j) for q, j, _ in L if q == i) for i in {q for q, _, _ in L}}, times)
        ids = list(dict.fromkeys(i for i, _, _ in L)); sys_ = C.worker_system(S, ids[0]) if len(ids) == 1 else C.worker_system(S, "<id>") + "\n\nThis time you write several LAYER calls: for each order one, its first argument the id that stands over the order."
        text = "\n\n==========\n\n".join((f"ORDER {q} OF {len(L)}, layer id \"{i}\"\n" if len(L) > 1 else "") + C.order(S, i, j, o) for q, (i, j, o) in enumerate(L, 1)); w = maker.plain(job, "haiku", sys_, f"load.{n}", f"{what}, {len(L)} jobs, time {k}", "low")
        try: a = maker.talk(job, w, text + f"\n\nYOUR JOB NOW: write {'your piece' if len(L) == 1 else f'all {len(L)} pieces, each its own LAYER call'}. Answer with one ```js block.")
        finally: w.close()
        c = "\n".join(re.findall(r"```(?:js|javascript)\s*\n(.*?)```", a, re.S)); got, said = run(S, f"load {n} {k}", {"places": "", "all": c}, times) if c else ({}, ["no code"]); G = {}
        for (l, x), v in got.items(): G.setdefault(x, []).extend(v)
        miss, off = [], []
        for (l, x), v in want.items():
            g = {t: r for t, *r in G.get(x, [])}; both = [(r, g[t]) for t, *r in v if t in g]
            if len(both) < .7 * len(v): miss.append(x[:40])
            elif sum(max(abs(p - q) for p, q in zip(r, h)) > 40 for r, h in both) > .4 * len(both): off.append(x[:40])
        r = {"what": what, "jobs": len(L), "things": len(want), "time": k, "missing": miss, "elsewhere": off, "page": [s[:160] for s in said][:3], "letters": len(c)}; record.line(job.run.name, {"what": "review", "agent": "load", "worker": n, "faults": [r]}); return r
    work = [(f"{q}", s, k) for q, s in enumerate(sets) for k in (1, 2, 3)]
    with concurrent.futures.ThreadPoolExecutor(3) as X: rows = list(X.map(one, work))
    t = "| given | jobs | things | runs | missing | in another place | page broke |\n|---|---|---|---|---|---|---|\n"
    for what in ("one job", "one agent", "the whole film"):
        L = [r for r in rows if r["what"] == what]
        if L: t += f"| {what} | {sum(r['jobs'] for r in L) / len(L):.1f} | {sum(r['things'] for r in L) / len(L):.1f} | {len(L)} | {sum(len(r['missing']) for r in L)} of {sum(r['things'] for r in L)} | {sum(len(r['elsewhere']) for r in L)} | {sum(bool(r['page']) for r in L)} |\n"
    safe.write_json(os.path.join(S["d"], "load.json"), rows); return {job.gives[0]: content(t, [], {"rows": rows}), "said": "Measured"}
