# All four talks in one table each, out of the app's own files (projects/<v>/flow.json, flow/ledger.jsonl, flow/assigned.json): four_talks.py  -> numbers.md. Free.
import collections, json, os, sys
sys.stdout.reconfigure(encoding="utf-8"); H = os.path.join("research", "inside the app", "structure")
V = {"A": ("two_astronauts", "two_astronauts_again", "two_astronauts_step_3"), "B": ("daniel_speaks", "one_person_again", "one_person_step_3"), "C": ("black_holes_are_not_a_funnel", None, "black_holes_step_3"), "D": ("xiaolu_guo", None, "the_writer_step_3")}
def read(f, d=None):
    try:
        with open(f, encoding="utf-8") as h: return json.load(h)
    except (OSError, ValueError): return d
def steps(o):
    if isinstance(o, dict):
        if isinstance(o.get("steps"), dict) and any("." in k for k in o["steps"]): return o["steps"]
        for x in o.values():
            if (r := steps(x)): return r
def run(v): S = steps(read(os.path.join("projects", v, "flow.json"), {})) or {}; return {k.split(".")[0]: (s.get("credits") or 0, (s.get("seconds") or 0) / 60) for k, s in S.items()}
def led(v):
    f = os.path.join("projects", v, "flow", "ledger.jsonl"); return [json.loads(l) for l in open(f, encoding="utf-8")] if os.path.isfile(f) else []
out = ["# The numbers of the four talks (made by `four_talks.py` out of the app's files; 1000 credits = 1 dollar)\n", "| Talk | Step 1: Opus alone | Step 2: one Sonnet an agent | Step 3: teams | of it the Opus at the top | of it Sonnet above (manager / reviewer / rescue) | of it Haiku | Haiku calls | tokens in / out below the top | models' minutes |", "|---|---|---|---|---|---|---|---|---|---|"]; box = []
for k, (a, b, c) in V.items():
    R, L = run(c), led(c); tot = lambda v: round(sum(x[0] for x in run(v).values())) if v else None; w = lambda m: m["worker"].split("/")[0]; S = [m for m in L if m["model"] == "sonnet"]; Hk = [m for m in L if m["model"] == "haiku"]; s_ = lambda M: round(sum(m["credits"] for m in M))
    mg, rv, rs = [m for m in S if w(m) == "manage"], [m for m in S if w(m) in ("review", "decide")], [m for m in S if w(m) not in ("manage", "review", "decide")]
    out.append(f"| {k} | {tot(a):,} | {f'{tot(b):,}' if b else 'not made'} | {tot(c):,} | {R['editor'][0]:,.0f} | {s_(mg)} / {s_(rv)} / {s_(rs)} | {s_(Hk)} | {len(Hk)} | {sum(m['in'] for m in L):,} / {sum(m['out'] for m in L):,} | {R['editor'][1] + sum(m['seconds'] for m in L) / 60:.0f} |")
    A = read(os.path.join("projects", c, "flow", "assigned.json"), {}); box.append(f"\n## {k}: which agents, which workers\n| Agent | Its part | Workers assigned | Credits | Sonnet above | Haiku calls | Haiku credits | Sent back by the reviewer |\n|---|---|---|---|---|---|---|---|")
    for g in [*A, "eye"]:
        if g == "eye" and g in A and box[-1].startswith("| eye"): continue
        M = [m for m in L if m["agent"] == g]; p = (A.get(g) or {}).get("part") or ("all moments" if g == "eye" else "")
        box.append(f"| {g} | {p or 'not assigned'} | {', '.join((A.get(g) or {}).get('workers') or []) or '-'} | {sum(m['credits'] for m in M):.0f} | {sum(m['credits'] for m in M if m['model'] != 'haiku'):.0f} | {sum(m['model'] == 'haiku' for m in M)} | {sum(m['credits'] for m in M if m['model'] == 'haiku'):.0f} | {len({(m['worker'], m['at']) for m in M if m['why'] == 'sent back'})} |")
with open(os.path.join(H, "numbers.md"), "w", encoding="utf-8", newline="\n") as h: h.write("\n".join(out + box) + "\n")
print("\n".join(out))
