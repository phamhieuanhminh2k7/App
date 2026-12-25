# The process of both agents, out of the app's own log: call by call, which looks came before which work, rounds, corrections, tokens by kind of work. Free.
#   python "research/inside the app/talk/capture.py"   -> for each video and agent, in research/inside the app/talk/capture/<video>/ : plan.md, <agent> record.md, <agent> works.md, <agent> kinds of work.md, <agent> steps.md
#   and in cache/talk short/<video>/<agent>/ : call by call.jsonl, changes.txt (every changed line)
import collections, difflib, glob, json, os, re, sys
sys.path.insert(0, "engine"); sys.stdout.reconfigure(encoding="utf-8"); import bench as B, bench_talk as K, bench_work as W, safe
HERE = os.path.join("research", "inside the app", "talk", "capture"); SEES = ("talk", "footage", "look", "words", "store", "shelf", "sounds", "read", "files", "film", "cutout", "draw", "cut")
def asked(c):
    a = c["asked"]
    if not isinstance(a, dict): return ""
    if c["tool"] in ("write", "change", "read"): return str(a.get("file"))
    if c["tool"] == "draw": return f"{a.get('page')} -> {a.get('to') or 'many'}"
    s = f"{a['from']}-{a['to']}" if a.get("from") is not None and a.get("to") is not None else ", ".join(map(str, a["at"])) if isinstance(a.get("at"), list) else str(a.get("read") or a.get("take") or a.get("passages") or "")
    return (s + (" part" if a.get("crop") else "") + (" beside" if a.get("beside") else ""))[:160]
def messages(d):
    """the tokens of every message of the model, with the calls it made: the count before a message holds what was used up to it"""
    M, was, G = B.lines(d, "messages.jsonl"), {}, []
    for m in M:
        o = was.get(m["talk"]); D = {q: m[q] - (o[q] if o else 0) for q in ("new", "read", "out", "worth")}; was[m["talk"]] = m
        if not G or m["talk"] != G[-1]["talk"] or D["new"] or D["read"]: G.append({"talk": m["talk"], "at": m["at"], "t": m["t"], "does": [], "says": "", "used": collections.Counter()})
        G[-1]["does"] += m["does"]; G[-1]["says"] += m.get("says") or ""; G[-1]["used"].update(D)
    return G
def one(video, agent, d, to):
    C, L, G = B.lines(d, "calls.jsonl"), B.lines(d, "log.jsonl"), messages(d); out = []; i = 0
    if not C: return None
    for g in G:
        for x in g["does"]:
            if i < len(C) and C[i]["tool"] == x: C[i]["message"] = g["at"]; i += 1
    kept = sorted(glob.glob(os.path.join(glob.escape(d), "kept", "*"))); prev, diffs, n = {}, [], 0
    for c in C:
        if c["tool"] not in ("write", "change") or "refused" in c or n >= len(kept): continue
        f = kept[n]; n += 1; name = re.sub(r"^\d+ ", "", os.path.basename(f)).replace("~", "/"); t = open(f, encoding="utf-8").read().splitlines(); D = [l for l in difflib.unified_diff(prev.get(name, []), t, lineterm="", n=0) if not l.startswith(("---", "+++"))]; c["lines_out"], c["lines_in"], c["first"] = sum(l[0] == "-" for l in D), sum(l[0] == "+" for l in D), name not in prev
        if name in prev: diffs.append(f"##### {c['at']} {name}\n" + "\n".join(l[:400] for l in D))
        prev[name] = t
    safe.write_text(os.path.join(d, "changes.txt"), "\n\n".join(diffs)); safe.write_text(os.path.join(d, "call by call.jsonl"), "\n".join(json.dumps(c, ensure_ascii=False) for c in C))
    # a piece of work = everything up to the record's entry that names it
    E = [x for x in L if x.get("kind")]; steps, rest = [], {"kind": "after the last entry", "t": 1e12}; ci = gi = 0; T = collections.OrderedDict()
    for e in E + [rest]:
        mine, msg = [], []
        while ci < len(C) and C[ci]["t"] <= e["t"]: mine.append(C[ci]); ci += 1
        while gi < len(G) and G[gi]["t"] <= e["t"] + .5: msg.append(G[gi]); gi += 1
        u = collections.Counter(); [u.update(m["used"]) for m in msg]; tools = [c["tool"] for c in mine if c["tool"] != "log"]; made = [k for k, x in enumerate(tools) if x in ("write", "change", "draw", "cut", "cutout")]; rounds = sum(1 for k in range(1, len(tools)) if tools[k] in ("change", "write", "draw", "cut") and tools[k - 1] in ("look", "film", "footage", "talk", "draw") and any(q in ("write", "change", "cut", "draw") for q in tools[:k]))
        if not mine and not msg: continue
        steps.append((e, mine, u, rounds)); k = T.setdefault(e["kind"].strip().lower(), collections.Counter()); k["entries"] += e is not rest; k["messages"] += len(msg); k["calls"] += len(tools); k["pictures"] += sum(c["pictures"] for c in mine); k["waited"] += sum(c["seconds"] for c in mine); k["rounds"] += rounds; k["refused"] += sum("refused" in c for c in mine); [k.update({q: u[q]}) for q in ("new", "read", "out", "worth")]; [k.update({"tool " + x: 1}) for x in tools]
    all_ = collections.Counter(); [all_.update(k) for k in T.values()]
    row = lambda n, k: f"| {n} | {k['entries']} | {k['messages']} | {k['calls']} | {k['pictures']} | {k['rounds']} | {k['new']:,.0f} | {k['read']:,.0f} | {k['out']:,.0f} | {k['worth'] * 1000:,.0f} | {k['waited'] / 60:.1f} | " + ", ".join(f"{q[5:]} {v}" for q, v in sorted(k.items(), key=lambda x: -x[1]) if q.startswith("tool ")) + " |"
    by = collections.defaultdict(collections.Counter)
    for g in G: by[" + ".join(sorted(set(g["does"]))) or "words, no call"].update({**g["used"], "messages": 1, "calls": len(g["does"])})
    safe.write_text(os.path.join(to, f"{agent} kinds of work.md"), f"# {video}, {agent}: the kinds of work\nA piece of work is everything up to the record's entry that names it; so the borders are the agent's own, not measured. A round = something was made or changed again right after a look.\n\n| Kind (its word) | Entries | Messages | Calls | Pictures seen | Rounds | Tokens in, new | Read again | Out | Credits | Minutes of waiting for tools | With |\n|---|---|---|---|---|---|---|---|---|---|---|---|\n" + "\n".join(row(n, k) for n, k in sorted(T.items(), key=lambda x: -x[1]["worth"])) + "\n" + row("All", all_)
        + "\n\n## By what the message called\n| Calls | Messages | Calls | New | Read again | Out | Credits |\n|---|---|---|---|---|---|---|\n" + "\n".join(f"| {k} | {c['messages']} | {c['calls']} | {c['new']:,} | {c['read']:,} | {c['out']:,} | {c['worth'] * 1000:,.0f} |" for k, c in sorted(by.items(), key=lambda x: -x[1]["worth"])) + "\n")
    lines = []
    for n, (e, mine, u, r) in enumerate(steps, 1):
        see = [f"{c['tool']} {asked(c)}".strip() for c in mine if c["tool"] in SEES]; do = [f"{c['tool']} {asked(c)}" + (f" (+{c['lines_in']} -{c['lines_out']})" if "lines_in" in c else "") for c in mine if c["tool"] in ("write", "change", "draw", "cut", "cutout")]
        lines.append(f"## {n}. {e.get('at', '')} {e['kind']}" + (f" | row {e['row']}" if e.get("row") else "") + (f" | {e['seconds']} s" if e.get("seconds") else "") + f"\n{len(mine)} calls, {r} rounds, {u['out']:,.0f} tokens out, {u['worth'] * 1000:,.0f} credits\n- before it, it saw: " + ("; ".join(see) or "nothing") + "\n- it made: " + ("; ".join(do) or "nothing in files") + "".join(f"\n- {k.replace('_', ' ')}: {e[k]}" for k in ("looked_at", "made", "checked", "changed") if e.get(k)))
    safe.write_text(os.path.join(to, f"{agent} steps.md"), f"# {video}, {agent}: piece of work by piece of work\n\n" + "\n\n".join(lines) + "\n"); safe.write_text(os.path.join(to, f"{agent} record.md"), B.log_text(d)); return all_, T
if __name__ == "__main__":
    for k, v in (safe.read_json(os.path.join("cache", "talk short", "videos.json")) or {}).items():
        name = os.path.basename(v); to = os.path.join(HERE, name); os.makedirs(to, exist_ok=True); F = os.path.join("projects", name, "flow")
        for rid, f in (("plan", "plan.md"), ("cut", "cut.md"), ("edit_works", "editor works.md"), ("make_works", "maker works.md")):
            for x in sorted(glob.glob(os.path.join(F, rid, "v*.json")), key=lambda p: int(re.findall(r"\d+", os.path.basename(p))[0])): safe.write_text(os.path.join(to, f.replace(".md", "" if len(glob.glob(os.path.join(F, rid, "v*.json"))) == 1 else " " + os.path.basename(x)[:-5]) + (".md" if not f.replace(".md", "").endswith(".md") else "")), safe.read_json(x)["text"])
        for g in ("editor", "maker"):
            r = one(name, g, os.path.join("cache", "talk short", name, g), to)
            if r: a = r[0]; print(f"{name} {g}: {a['messages']} messages, {a['calls']} calls, {a['pictures']} pictures seen, {a['rounds']} rounds, {a['new']:,.0f} new, {a['read']:,.0f} read again, {a['out']:,.0f} out, {a['worth'] * 1000:,.0f} credits, kinds: " + ", ".join(f"{n} {c['worth'] * 1000:.0f}" for n, c in sorted(r[1].items(), key=lambda x: -x[1]["worth"])))
