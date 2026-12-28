# The records of a video as plain files beside the report:  logs.py <video name> [<video name> ...]  ->  logs/<video>/ : calls.md (every call: who, model, credits, seconds, passed or not, what came back), told/ (the full text each got), why.md, plan.md, reviews
import json, os, shutil, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, *[".."] * 4)); OUT = os.path.join(HERE, "..", "logs"); sys.stdout.reconfigure(encoding="utf-8")
import hashlib
def once(d, s):
    n = hashlib.sha1(s.encode()).hexdigest()[:10] + ".md"; p = os.path.join(d, "system", n); os.makedirs(os.path.dirname(p), exist_ok=True)
    if not os.path.isfile(p): open(p, "w", encoding="utf-8", newline="\n").write(s)
    return n
for v in sys.argv[1:]:
    src = os.path.join(APP, "cache", "record", v); R = [json.loads(l) for l in open(os.path.join(src, "record.jsonl"), encoding="utf-8")]; d = os.path.join(OUT, v); shutil.rmtree(d, ignore_errors=True); os.makedirs(os.path.join(d, "told")); w = lambda n, t: open(os.path.join(d, n), "w", encoding="utf-8", newline="\n").write(t)
    C, Y, M = ["# Every call of " + v, "| nr | at | who | why | model | credits | seconds | in | out | text it got |", "|---|---|---|---|---|---|---|---|---|---|"], ["# Why, in the models' own words: " + v], collections.Counter(); more, n = [], 0
    for x in R:
        who = x.get("agent", "") + ("/" + x["worker"] if x.get("worker") else "")
        if x["what"] == "call":
            n += 1; sys_ = os.path.join(src, "told", x["system"]); s = open(sys_, encoding="utf-8").read() if os.path.isfile(sys_) else ""; f = f"told/{n:03d} {who.replace('/', ' ')}.md"; w(f, f"# {who}, {x['model']}, {x['why']}\n\n## SYSTEM PART: the same text for several calls, kept once in [{once(d, s)}](<../system/{once(d, s)}>)\n\n## WHAT IT GOT ({len(x['pictures'])} pictures: {', '.join(x['pictures'])})\n{x['got']}\n\n## WHAT IT GAVE BACK\n{x['gave']}\n\n{x['error']}\n"); M[x["model"]] += x["credits"]
            C.append(f"| {n} | {x['at']} | {who} | {x['why']} | {x['model']} | {x['credits']:.1f} | {x['seconds']:.0f} | {x['tokens']['new'] + x['tokens']['read']} | {x['tokens']['out']} | [{f[5:]}](<{f}>) |")
        elif x["what"] == "check": C.append(f"| | {x['at']} | code looks at {who} | {x['why']} | | | | | | {'passed' if x['passed'] else 'NOT PASSED: ' + ' // '.join(x['faults']).replace('|', '/').replace(chr(10), ' ')[:900]} |")
        elif x["what"] in ("review", "left"): C.append(f"| | {x['at']} | {x['what']} {who} | {x.get('round', '')} | | | | | | {json.dumps(x.get('faults'), ensure_ascii=False).replace('|', '/')[:2500]} |")
        elif x["what"] == "why": Y.append(f"\n**{x['at']} {x['agent']} ({x['by']}): {x['about']}**\n- chose: {x['chose']}\n- instead of: {x.get('instead_of', '')}\n- because: {x.get('because', '')}\n- assumed: {x.get('assumed', '')}")
        elif x["what"] == "assumes": Y.append(f"\n**{x['at']} {x['agent']} assumes before it begins:** {x['text']}")
        elif x["what"] == "tool" and x["tool"] == "decide": a = x["asked"]; Y.append(f"\n**{x['at']} {who}: {a.get('work')} ({a.get('seconds', '')})**\n- chose: {a.get('chose')}\n- instead of: {a.get('instead_of')}\n- because: {a.get('because')}\n- assumed: {a.get('assumed')}")
    C.append("\nCredits (estimates): " + ", ".join(f"{k} {c:.0f}" for k, c in M.items()) + f"; together {sum(M.values()):.0f}"); w("calls.md", "\n".join(C)); w("why.md", "\n".join(Y)); L = os.path.join(APP, "cache", "level test", v)
    for f in ("plan.md", "answers.md", "review 1.json", "review 2.json"): os.path.isfile(os.path.join(L, f)) and shutil.copy(os.path.join(L, f), d)
    print(v, n, "calls", dict(M))
