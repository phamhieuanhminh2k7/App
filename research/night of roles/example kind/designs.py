# The designs of who plans what (e, f, g, g2, h, h2), on the four scripts. The cheap plan c (Sonnet + sheet) is the base.
#   python designs.py run     then     python designs.py count
import json, os, sys, re, copy
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "../../../tools"))
sys.stdout.reconfigure(encoding="utf-8")
import experiment as E
from judged import verdicts
from catalogue import AGENTS
import pipeline as P
QUIET = E.QUIET
ABIL = open(os.path.join(H, "abilities.md"), encoding="utf-8").read()
SHEET = open(P.SHEET, encoding="utf-8").read()
def ask(run, role, model, prompt, tag, system):
    return P.parse(P.ask(run, role, model, prompt, tag, system=system))
def lines(n):
    W, M = E.script(n)
    return W, M, "\n".join(f"moment {m['m']}: " + " ".join(f"{i}:{W[i]['w']}" for i in range(m["from"], m["to"] + 1)) for m in M)
def short(n, plan):
    W, M, _ = lines(n)
    out = []
    for m in M:
        r = plan[m["m"]]; q = r["a"] in QUIET
        out.append(f"{m['m']} | " + " ".join(f"{i}:{W[i]['w']}" for i in range(m["from"], m["to"] + 1)) + " | " + ("speaker" if q else r["a"] + (f" [{r['obj']}]" if r.get("obj") else "") + (f" huge={r['big']}" if r.get("big") is not None else "") + ("" if r.get("in", "cut") == "cut" else f" in={r['in']}")) + (f" slant={r['slant']}" if r.get("slant") is not None else ""))
    return "\n".join(out)
BASE = lambda n: f"{P.catalogue_text()}\n\n{P.LOOK}\n\n"
ANSWER = """Answer with ONLY JSON, no prose, only what you were asked, as short as possible:
{"moment number": {"a": "agent", "obj": "object or null", "big": word number or null, "slant": word number or null, "in": "cut|flash|blur|whip"}, ...}
Give in each moment ONLY the keys you decide. "talk" means it stays on the speaker."""
KINDS = ("picture", "slant", "big", "in")
def decide(run, n, asked, plan):
    """Opus gets ONLY the asked decisions, with the short plan round them"""
    if not asked: return {}, 0
    want = "\n".join(f"moment {m}: decide " + ", ".join({"picture": "picture or speaker (a, obj)", "slant": "the slanted word (slant)", "big": "the huge word (big)", "in": "the way in (in)"}[k] for k in ks) for m, ks in sorted(asked.items()))
    p = BASE(n) + "A cheaper planner planned this video and hands you some decisions. THE PLAN SO FAR (moment | number:word | what it has)\n" + short(n, plan) + "\n\nDECIDE ONLY THESE:\n" + want + "\n\n" + ANSWER
    return ask(run, "opus, asked decisions", "opus", p, "decide", P.SYS + "\n\nTHE SHEET OF THIS KIND\n" + SHEET), sum(len(v) for v in asked.values())
def apply(n, plan, ans, asked=None):
    W, M, _ = lines(n); out = copy.deepcopy(plan)
    for k, v in (ans or {}).items():
        if not str(k).isdigit() or int(k) not in out or not isinstance(v, dict): continue
        m = int(k); r = out[m]; mm = M[m - 1]
        for key, val in v.items():
            kind = {"a": "picture", "obj": "picture", "big": "big", "slant": "slant", "in": "in"}.get(key)
            if not kind or (asked is not None and kind not in asked.get(m, [])): continue
            if key in ("big", "slant"):
                val = P.coerce("counting_card", {"on": val})["on"] if isinstance(val, str) else val
                if val is not None and not (isinstance(val, int) and mm["from"] <= val <= mm["to"]): continue
            if key == "a" and val not in AGENTS: continue
            r[key] = val
            if key == "a": r.pop("cont", None)
    return out
def base(n): return E.expand(E.load(E.SCRIPTS[n][1]))

def e_review(n, run, cheap):
    W, M, _ = lines(n)
    p = BASE(n) + "A cheaper planner planned this video. THE SHORT PLAN (moment | number:word | what it has; 'speaker' = no picture)\n" + short(n, cheap) + """

Check every moment: is the picture right, is a named thing left without one, is the slanted and the huge word the one that carries the point? Say nothing about a moment you keep. Rewrite only the ones you would change.
""" + ANSWER
    ans = ask(run, "opus, reviews the short plan", "opus", p, "review", P.SYS + "\n\nTHE SHEET OF THIS KIND\n" + SHEET)
    return apply(n, cheap, ans), {"changed": len(ans), "up": 4 * len(M)}
def f_first(n, run):
    W, M, text = lines(n)
    p = BASE(n) + "THE ABILITIES SHEET of the cheaper planner who plans after you\n" + ABIL + "\n\nTHE SCRIPT\n" + text + """

Take ONLY the kinds of decision the abilities sheet says the cheaper planner is worse at; leave every other decision to it. Answer with ONLY JSON:
{"slant": {"moment number": word number, ...only the sentences of kind 1}, "picture": [moment numbers that MUST get a picture and not stay on the speaker, only the ones it would likely leave silent]}"""
    a = ask(run, "opus, takes its kinds first", "opus", p, "take", P.SYS)
    slants = {int(k): v for k, v in a.get("slant", {}).items()}; pics = [int(x) for x in a.get("picture", [])]
    must = "\n".join([f"moment {m}: the slanted word is {v} (decided, keep it)" for m, v in slants.items()] + [f"moment {m}: MUST have a picture, not talk or punch_in" for m in pics])
    prompt = f"{P.catalogue_text()}\n\n{P.LOOK}\n\n{P.FORM}\n\nDECIDED ABOVE YOU, keep these\n{must}\n\nTHE SCRIPT (number:word), already cut into moments\n{P.script_text(M)}"
    plan = ask(run, "sonnet, plans the rest", "sonnet", prompt, "plan", P.SYS + "\n\nTHE SHEET OF THIS KIND\n" + SHEET)
    rows, _ = P.mend(plan["rows"], M); out = E.expand({r["m"]: r for r in rows})
    out = apply(n, out, {str(m): {"slant": v} for m, v in slants.items()})
    return out, {"up": len(slants) + len(pics)}
def g_router(n, run, sheet):
    W, M, text = lines(n)
    p = BASE(n) + ("THE ABILITIES SHEET of the planner\n" + ABIL + "\n\n" if sheet else "") + "THE SCRIPT\n" + text + f"""

You assign the planning BEFORE anyone plans. A Sonnet planner does everything you do not pass up to Opus (which costs much more per decision). Each moment has four decisions: picture (a picture or stay on the speaker, and which), slant (the slanted word), big (the huge word), in (the way in).
Pass up only {"the kinds the abilities sheet says Sonnet is worse at" if sheet else "what you judge a Sonnet would do clearly worse than Opus"}. Answer with ONLY JSON: {{"picture": [moment numbers], "slant": [...], "big": [...], "in": [...]}} (empty lists are fine)."""
    a = ask(run, "sonnet router", "sonnet", p, "router", P.SYS)
    asked = {}
    for k in KINDS:
        for m in a.get(k, []):
            if isinstance(m, int) and 1 <= m <= len(M): asked.setdefault(m, []).append(k)
    plan = base(n); ans, count = decide(run, n, asked, plan)
    return apply(n, plan, ans, asked), {"up": count, "asked": asked}
def h_through(n, run, sheet):
    W, M, text = lines(n)
    how = ("THE ABILITIES SHEET: what you do well and what you do worse than Opus\n" + ABIL + "\n" if sheet else "")
    p = f"""{P.catalogue_text()}\n\n{P.LOOK}\n\n{how}
{P.FORM}

You plan straight through. When you come to ONE decision that {"is of a kind the abilities sheet says you are worse at" if sheet else "you cannot do well enough yourself"}, do not decide it: add to that row "up": ["picture"|"slant"|"big"|"in"] and Opus will decide just that. Pass up only what needs it.

THE SCRIPT (number:word), already cut into moments\n{P.script_text(M)}"""
    plan = ask(run, "sonnet, straight through", "sonnet", p, "plan", P.SYS + "\n\nTHE SHEET OF THIS KIND\n" + SHEET)
    asked = {r["m"]: [k for k in r.get("up", []) if k in KINDS] for r in plan["rows"] if isinstance(r.get("up"), list) and isinstance(r.get("m"), int)}
    asked = {m: k for m, k in asked.items() if k and 1 <= m <= len(M)}
    rows, _ = P.mend(plan["rows"], M); own = E.expand({r["m"]: r for r in rows})
    ans, count = decide(run, n, asked, own)
    return apply(n, own, ans, asked), {"up": count, "asked": asked, "own": own}

DESIGNS = {
 "e": lambda n, r: e_review(n, r, base(n)), "f": f_first, "g": lambda n, r: g_router(n, r, True), "g2": lambda n, r: g_router(n, r, False),
 "h": lambda n, r: h_through(n, r, True), "h2": lambda n, r: h_through(n, r, False)}
def one(job):
    d, n = job; run = os.path.join(H, "runs", f"x_{d}_{n}")
    try:
        plan, info = DESIGNS[d](n, run)
        info.pop("own", None) if d not in ("h", "h2") else None
        json.dump({"plan": plan, "info": info}, open(os.path.join(run, "result.json"), "w", encoding="utf-8"), ensure_ascii=False)
        print("done", d, n, flush=True)
    except Exception as ex: print("FAILED", d, n, repr(ex)[:300], flush=True)
def ledger(run):
    p = os.path.join(H, "runs", run, "ledger.jsonl")
    return [json.loads(l) for l in open(p, encoding="utf-8")] if os.path.isfile(p) else []
def count():
    V = [i for i in verdicts() if i["better"] in ("opus", "sonnet") and i["kind"] != "way in"]
    def val(r, kind):
        q = r["a"] in QUIET
        return q if kind == "picture or nothing" else (q, None if q else r["a"], None if q else r.get("obj")) if kind == "idea" else r.get("slant") if kind == "slanted word" else r.get("big")
    res = {}
    for d in ["a (Opus alone)", "c (Sonnet alone)"] + list(DESIGNS):
        row = {"got": 0, "lost": 0, "opus_n": 0, "sonnet_n": 0, "dollars": 0, "opus_dollars": 0, "seconds": 0, "up": 0}
        for n, (o, s) in E.SCRIPTS.items():
            O, S = E.expand(E.load(o)), E.expand(E.load(s))
            if d.startswith("a"): F, led = O, ledger(o)
            elif d.startswith("c"): F, led = S, ledger(s)
            else:
                j = json.load(open(os.path.join(H, "runs", f"x_{d}_{n}", "result.json"), encoding="utf-8")); F = {int(k): v for k, v in j["plan"].items()}
                led = ledger(f"x_{d}_{n}") + (ledger(s) if d in ("e", "g", "g2") else []); row["up"] += j["info"]["up"]
            for i in V:
                if i["script"] != n: continue
                m = i["m"]; k = i["kind"]
                if i["better"] == "opus": row["opus_n"] += 1; row["got"] += val(F[m], k) == val(O[m], k)
                else: row["sonnet_n"] += 1; row["lost"] += val(F[m], k) != val(S[m], k)
            row["dollars"] += sum(x["dollars"] for x in led); row["opus_dollars"] += sum(x["dollars"] for x in led if x["model"] == "opus"); row["seconds"] += sum(x["seconds"] for x in led)
        res[d] = row
    print("design | $ a plan | of it Opus | model seconds a plan | decisions sent to Opus a video | Opus's better ones recovered | Sonnet's better ones lost")
    for d, r in res.items():
        print(f"{d} | {r['dollars'] / 4:.3f} | {r['opus_dollars'] / 4:.3f} | {r['seconds'] / 4:.0f} | {r['up'] / 4:.1f} | {r['got']}/{r['opus_n']} | {r['lost']}/{r['sonnet_n']}")
    json.dump(res, open(os.path.join(H, "runs", "designs.json"), "w"), indent=1)
if __name__ == "__main__":
    if sys.argv[1] == "run":
        jobs = [(d, n) for d in (sys.argv[2:] or DESIGNS) for n in E.SCRIPTS]
        with ThreadPoolExecutor(6) as ex: list(ex.map(one, jobs))
    else: count()
