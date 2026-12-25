# What one talk cost in the three forms, as markdown. Free: it only reads files. Run from the app's folder.
#   python "research/inside the app/structure/prices.py" <A|B> [form 3 video folder] [--skill <file.flow>]
# Without a folder it takes the newest video of "Talk Short (form 3)" made from the same recording; without one there, the third column stays empty.
# Where the numbers come from: form 1 = breakdown/opus.json (Opus's own messages, parted by work); form 2 and 3 = projects/<v>/flow.json (each agent's step);
# inside form 3's boxes = flow/ledger.jsonl (a line a call) and flow/assigned.json (who was chosen); who exists = the skill file.
import collections, glob, json, os, statistics, sys
HERE = os.path.dirname(os.path.abspath(__file__)); N3 = "Talk Short (form 3)"; FORM2 = {"A": "two_astronauts_again", "B": "one_person_again"}
# a line of the table: its name, the words in an agent's id, work or name that put it there, the works of Opus it took over
WORKS = [("Choose and plan", ("edit", "orchestr", "plan"), ("Choose the passages, plan the rows",)), ("Things", ("thing",), ("Things",)), ("Running words", ("word",), ()), ("Scenes", ("scene", "anim", "movement"), ("Rows (with words and passages)",)), ("Look and find faults", ("eye", "look", "review"), ("Look at it and correct",))]
OTHER = ("Stage", "Look at the footage, measure, cut-outs", "Read the store and the style", "Last words, list of works", "The user's note")
def read(f, d=None):
    try:
        with open(f, encoding="utf-8-sig") as h: return json.load(h)
    except (OSError, ValueError): return d
def lines(f):
    out = []
    try:
        with open(f, encoding="utf-8", errors="replace") as h: L = h.read().splitlines()
    except OSError: return out
    for l in L:
        try: x = json.loads(l)
        except ValueError: continue                                            # half written
        if isinstance(x, dict) and x.get("worker") and x.get("for") != "learning": out.append(x)      # learning is not the video's
    return out
num = lambda c: f"{c:,.0f}" if c >= 10 or not c else f"{c:.1f}"
share = lambda c, t: f"{100 * c / t:.0f}%" if t else "-"
def steps(v):
    """{agent: {credits, minutes}} out of the video's run"""
    out = collections.defaultdict(lambda: {"credits": 0.0, "minutes": 0.0})
    for k, s in ((read(os.path.join(v, "flow.json"), {}) or {}).get("run") or {}).get("steps", {}).items(): x = out[k.split(".")[0].split("~")[0]]; x["credits"] += s.get("credits") or 0; x["minutes"] += (s.get("seconds") or 0) / 60
    return dict(out)
def agents(skill):
    """{id: {name, work, model, steps: {id: {title, role, model}}}}; steps only for an agent that is a team"""
    out = {}
    for a in (read(skill, {}) or {}).get("agents", []):
        B = [s["block"] for s in a.get("steps") or [] if s.get("block")]; out[a["id"]] = {"name": a.get("name") or a["id"], "work": a.get("work") or "", "model": a.get("model"), "steps": {s["id"]: {"title": s.get("title") or s["id"], "role": s.get("role") or "worker", "model": s.get("model") or "haiku"} for b in B for s in b["steps"] if not s.get("code")}}
    return out
def place(i, a):
    """the line of the table an agent belongs to; one that no word fits gets a line of its own work"""
    for text in (i, a.get("work", ""), a.get("name", "")):
        if (w := next((n for n, K, _ in WORKS if any(k in text.lower() for k in K)), None)): return w
    return a.get("work") or a.get("name") or i
def usual(what, others, brothers, box=()):
    """what somebody who was not called usually costs -> (credits, where that comes from)"""
    for L, why in ((others, f"{what} in other videos of the project"), (brothers, "its brothers of the same work"), (box, "the workers called in the same box")):
        if L: return statistics.median(L), f"{why} ({len(L)})"
    return None, "nothing to go by"
def main(k, v3=None, skill=None):
    root = os.path.dirname(os.path.abspath(v3)) if v3 and os.path.isdir(v3) else "projects"; skill = skill or os.path.join("skills", N3 + ".flow"); O = read(os.path.join(HERE, "..", "breakdown", "opus.json"))[k]
    if v3 and not os.path.isdir(v3): v3 = os.path.join("projects", v3)
    v2 = os.path.join("projects", FORM2[k]); talk = lambda v: {m.get("name") for m in (read(os.path.join(v, "flow.json"), {}) or {}).get("materials") or [] if isinstance(m, dict)}
    mine = [os.path.dirname(f) for f in glob.glob(os.path.join(glob.escape(root), "*", "flow.json")) if (read(f, {}) or {}).get("skill") == N3]
    if not v3: v3 = max((v for v in mine if talk(v) & talk(v2)), key=lambda v: os.path.getctime(os.path.join(v, "flow.json")), default=None)
    if v3 and not os.path.isfile(os.path.join(v3, "flow.json")): raise SystemExit(f"no run in {v3}")
    others = [v for v in mine if not v3 or os.path.abspath(v) != os.path.abspath(v3)]
    # ---------- form 1, 2, 3 beside each other ----------
    one, two, three = collections.Counter(), collections.defaultdict(list), collections.defaultdict(list)
    for g in ("editor", "maker"):
        for T in O[g]["works"].values():
            for n, c in T.items(): one[n] += c["credits"]
    A2, A3 = agents(os.path.join("skills", "Talk Short.flow")), agents(skill); S2, S3 = steps(v2), steps(v3) if v3 else {}
    if v3 and not A3: print(f"(the skill file {skill} was not found: roles are guessed from the names, and who exists is not known)\n")
    for S, A, to in ((S2, A2, two), (S3, A3, three)):
        for i, s in S.items(): a = A.get(i, {}); code = not s["credits"] and not a.get("model") and not a.get("steps"); to["Code (hear, cut out, stills, film)" if code else place(i, a)].append((a.get("name") or i, s))
    cell = lambda L: "-" if not L else f"{num(sum(s['credits'] for _, s in L))} ({sum(s['minutes'] for _, s in L):.0f} min)"; tot = lambda S: sum(s["credits"] for s in S.values()); whole = O["editor"]["step_credits"] + O["maker"]["step_credits"]
    notes = lambda v: len(((read(os.path.join(v, "flow.json"), {}) or {}).get("run") or {}).get("notes") or []); cm = sum(O.get("code", {}).values())
    out = [f"## Talk {k}: the price in credits (1000 = 1 dollar)", "", f"Form 2: `{os.path.basename(v2)}`, {notes(v2)} notes. " + (f"Form 3: `{os.path.basename(v3)}`, {notes(v3)} notes, {((read(os.path.join(v3, 'flow.json')) or {}).get('run') or {}).get('state', '?')}." if v3 else "Form 3: no video of this talk yet."), "", "| Work | Form 1: one Opus | Form 2: each agent one Sonnet | Form 3: Opus on top, teams |", "|---|---|---|---|"]
    known = [n for n, _, _ in WORKS]; rest = [n for n in dict.fromkeys([*two, *three]) if n not in known and not n.startswith("Code")]
    for n in [*known, *rest]:
        took = next((t for m, _, t in WORKS if m == n), None); c1 = "inside Scenes" if took == () else num(sum(one[t] for t in took)) if took else "-"; out.append(f"| {n} | {c1} | {cell(two[n])} | {cell(three[n])} |")
    left = whole - sum(one[t] for _, _, T in WORKS for t in T) - sum(one[t] for t in OTHER)
    out += [f"| {n} | {num(one[n])} | no model does it | no model does it |" for n in OTHER[:-1]] + [f"| The user's note | {num(one[OTHER[-1]])} | inside the agents | inside the agents |", f"| Not parted | {num(left)} | - | - |"]
    code = next(n for n in ["Code (hear, cut out, stills, film)"]); out += [f"| {code} | 0 ({cm:.0f} min) | {cell(two[code])} | {cell(three[code])} |", f"| **All** | **{num(whole)}** ({O['editor']['step_minutes'] + O['maker']['step_minutes'] + cm:.0f} min) | **{num(tot(S2))}** ({sum(s['minutes'] for s in S2.values()):.0f} min) | " + (f"**{num(tot(S3))}** ({sum(s['minutes'] for s in S3.values()):.0f} min) |" if v3 else "- |"), "", "Minutes are each agent's own, added up, waiting in line for the computer included; agents work side by side, so the clock shows less. How form 1 is parted by work is rough, its sum is exact."]
    if not v3: return "\n".join(out)
    # ---------- inside the boxes of form 3 ----------
    L = lines(os.path.join(v3, "flow", "ledger.jsonl")); chosen = read(os.path.join(v3, "flow", "assigned.json")); guess = lambda w: {"manage": "manager", "review": "reviewer", "decide": "reviewer", "seat": "seat"}.get(w)
    def role(i, w): return "seat" if w == "seat" else (A3.get(i, {}).get("steps", {}).get(w) or {}).get("role") or guess(w) or "worker"
    def paid(v):
        """{agent: {worker: credits}} out of a video's ledger"""
        out = collections.defaultdict(collections.Counter)
        for x in lines(os.path.join(v, "flow", "ledger.jsonl")): out[x["agent"]][x["worker"].split("/")[0]] += x.get("credits") or 0
        return out
    P3 = paid(v3); PO = [(v, paid(v), steps(v)) for v in others]
    out += ["", "## Form 3, box by box", "", "| Agent | Credits | Above Haiku | Manager | Reviewer | Rescue | Haiku workers | Haiku calls | Sent back | Minutes |", "|---|---|---|---|---|---|---|---|---|---|"]; sums = collections.Counter(); all_w = set()
    for i, s in S3.items():
        X = [x for x in L if x.get("agent") == i]; a = A3.get(i, {})
        if not X and not s["credits"]: continue                                # code, or a box nobody called
        c = collections.Counter(); W = set(); calls = back = 0
        for x in X:
            w = x["worker"].split("/")[0]; r = role(i, w); m = x.get("model"); y = x.get("credits") or 0; back += x.get("why") == "sent back"
            if m == "haiku":
                calls += 1
                if r == "worker": W.add(w)
            else: c["above"] += y; c[r if r in ("manager", "reviewer") else "rescue" if x.get("why") == "rescue" or w == "whole" else "other"] += y
        if not X and not a.get("steps") and (a.get("model") or "") in ("opus", "sonnet"): c["above"] = s["credits"]; alone = True
        else: alone = False
        t = s["credits"]; p = lambda n: f"{num(c[n])} ({share(c[n], t)})" if c[n] else "-"
        log = sum(x.get("credits") or 0 for x in X); gap = f" ({num(log)} in the log of calls)" if X and abs(log - t) > max(2, .02 * t) else ""
        out.append(f"| {a.get('name') or i} | {num(t)}{gap} | {p('above')}{' one ' + a['model'].capitalize() + ' alone' if alone else ''} | {p('manager')} | {p('reviewer')} | {p('rescue')} | {len(W) or '-'} | {calls or '-'} | {back or '-'} | {s['minutes']:.0f} |"); sums.update({**c, "all": t, "calls": calls, "back": back, "min": s["minutes"]}); all_w |= {(i, w) for w in W}
    p = lambda n: f"{num(sums[n])} ({share(sums[n], sums['all'])})"; out += [f"| **All** | **{num(sums['all'])}** | {p('above')} | {p('manager')} | {p('reviewer')} | {p('rescue')} | {len(all_w)} | {sums['calls']} | {sums['back']} | {sums['min']:.0f} |", "", "Above Haiku = Sonnet and Opus. Rescue = the stronger model did a worker's piece after code refused it twice. Sent back = pieces the reviewer returned to their worker." + (f" {num(sums['other'])} credits above Haiku are none of the three." if sums["other"] else "")]
    # ---------- who was chosen ----------
    out += ["", "## Form 3, who was assigned", ""]
    if not isinstance(chosen, dict): return "\n".join(out + ["`flow/assigned.json` is not there: who was assigned is not known."])
    boxes = {i: a for i, a in A3.items() if a["steps"]}; on = lambda i: bool((chosen.get(i) or {}).get("part") or (chosen.get(i) or {}).get("workers")); D = [i for i in boxes if on(i)]
    out += [f"**{len(D)} of {len(boxes)} agent boxes were assigned.**", "", "| Agent | Work | Its part | Workers assigned | Not called, and what they would have cost |", "|---|---|---|---|---|"]; more = 0; unknown = 0
    for i, a in boxes.items():
        W = [w for w, s in a["steps"].items() if s["role"] == "worker"]; bro = [j for j in boxes if j != i and a["work"] and boxes[j]["work"] == a["work"]]
        if not on(i):
            c, why = usual("the same agent", [S[i]["credits"] for _, _, S in PO if S.get(i, {}).get("credits")], [S[j]["credits"] for S in (S3, *(S for _, _, S in PO)) for j in bro if S.get(j, {}).get("credits")]); more += c or 0; unknown += c is None
            out.append(f"| {a['name']} | {a['work'] or '-'} | not assigned | 0 of {len(W)} | " + (f"the whole box: about {num(c)}, estimated from {why} |" if c is not None else f"the whole box: not known, {why} |")); continue
        got = [w for w in chosen[i].get("workers") or [] if w in W]; T = []
        for w in W:
            if w in got: continue
            c, why = usual("the same worker", [P[i][w] for _, P, _ in PO if P[i][w]], [P[j][w] for P in (P3, *(P for _, P, _ in PO)) for j in bro if P[j][w]], [P3[i][q] for q in W if P3[i][q]]); more += c or 0; unknown += c is None; T.append(f"{a['steps'][w]['title']} about {num(c)} ({why})" if c is not None else f"{a['steps'][w]['title']} not known")
        out.append(f"| {a['name']} | {a['work'] or '-'} | {chosen[i].get('part') or 'all'} | {len(got)} of {len(W)}: {', '.join(a['steps'][w]['title'] for w in got) or 'nobody'} | {'; '.join(T) or 'all were called'} |")
    odd = [i for i in chosen if i not in boxes]; out += ["", f"**If all had been called: about {num(tot(S3) + more)} instead of {num(tot(S3))} credits.** The difference ({num(more)}) is an estimate: the middle price of the ones named in brackets, with how many there were" + (f"; {unknown} have no price to go by and are left out" if unknown else "") + "."] + ([f"Assigned, but no box in the skill: {', '.join(odd)}."] if odd else [])
    return "\n".join(out)
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); a = sys.argv[1:]; sk = a.pop(a.index("--skill") + 1) if "--skill" in a else None; a = [x for x in a if x != "--skill"]
    if not a or a[0] not in FORM2: raise SystemExit("prices.py <A|B> [form 3 video folder] [--skill <file.flow>]")
    print(main(a[0], a[1] if len(a) > 1 else None, sk))
