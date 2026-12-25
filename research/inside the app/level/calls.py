# The app's own log of the maker, call by call: which tool, what it asked (seconds, files), what it changed (line by line, from the kept versions), and the tokens of the message that made the call.
#   python "research/inside the app/level/calls.py"  -> cache/level test/<video>/call by call.jsonl, changes.txt, and a table by tool. Free. (It holds the words of the film: it stays in cache/.)
import collections, difflib, glob, json, os, re, sys
sys.path.insert(0, "engine"); sys.stdout.reconfigure(encoding="utf-8"); import bench as B
d = B.home(open(os.path.join("cache", "level test", "video.txt"), encoding="utf-8").read().strip()); C, M = B.lines(d, "calls.jsonl"), B.lines(d, "messages.jsonl"); K = sorted(glob.glob(os.path.join(glob.escape(d), "kept", "*"))); was, out, diffs, T = {}, [], [], collections.defaultdict(collections.Counter); C2 = [dict(x) for x in C]; k = 0; prev = {}; last = None
for m in M:                                                                    # the count before a message is written holds what was used up to it: the difference belongs to the message before
    o = was.get(m["talk"]); D = {q: m[q] - (o[q] if o else 0) for q in ("new", "read", "out", "worth")}; was[m["talk"]] = m
    m["used"] = D
W = [c for c in C2 if c["tool"] in ("write", "change") and "refused" not in c]
print("writes and changes in the log:", len(W), "| versions kept:", len(K))
for c, f in zip(W, K):
    n = re.sub(r"^\d+ ", "", os.path.basename(f)).replace("~", "/"); t = open(f, encoding="utf-8").read().splitlines(); L = [l for l in difflib.unified_diff(prev.get(n, []), t, lineterm="", n=0) if not l.startswith(("---", "+++"))]; c["version"], c["file_ok"], c["lines_out"], c["lines_in"] = os.path.basename(f), n == c["asked"]["file"], sum(l[0] == "-" for l in L), sum(l[0] == "+" for l in L)
    if n in prev: diffs.append(f"##### {c['at']} {n} ({c['version']})\n" + "\n".join(l[:400] for l in L))
    prev[n] = t
calls = iter(C2); wants = [(m, x) for m in M for x in m["does"] if x in B.NAMES]; print("calls the messages asked for:", len(wants), "| calls in the log:", len(C2))
i = 0
for m, x in wants:                                                             # the same order, tool by tool; a call broken off by a stop is not in the calls
    if i < len(C2) and C2[i]["tool"] == x: C2[i]["message"] = m["at"]; C2[i]["talk"] = m["talk"]; i += 1
    else: print("  not in the calls (broken off):", m["at"], x)
G = []                                                                         # one message of the model comes in pieces (thinking, then each call): the pieces after the first bring no new input
for m in M:
    if not G or m["talk"] != G[-1]["talk"] or m["used"]["new"] or m["used"]["read"]: G.append({"talk": m["talk"], "at": m["at"], "does": [], "used": collections.Counter()})
    G[-1]["does"] += m["does"]; G[-1]["used"].update(m["used"])
for g in G: T[" + ".join(sorted(set(g["does"]))) or "answers, no call"].update({**g["used"], "messages": 1, "calls": len(g["does"])})
B.safe.write_text(os.path.join(d, "messages with tokens.jsonl"), "\n".join(json.dumps(g, ensure_ascii=False) for g in G))
B.safe.write_text(os.path.join(d, "call by call.jsonl"), "\n".join(json.dumps(c, ensure_ascii=False) for c in C2)); B.safe.write_text(os.path.join(d, "changes.txt"), "\n\n".join(diffs))
print("every kept file fits its call:", all(c.get("file_ok") for c in W), "| calls joined to their message:", sum("message" in c for c in C2), "of", len(C2))
print("| The message calls | Messages | Calls | New | Read again | Out | Credits |\n|---|---|---|---|---|---|---|"); [print(f"| {k} | {c['messages']} | {c['calls']} | {c['new']:,} | {c['read']:,} | {c['out']:,} | {c['worth'] * 1000:,.0f} |") for k, c in sorted(T.items(), key=lambda x: -x[1]["worth"])]
