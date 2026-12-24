# What a helper's own work cost: its transcript of the harness -> tokens and dollars at the published price (platform.claude.com/docs/en/about-claude/pricing, read 24 December 2026), and minutes.
#   python count.py <agent id> [<agent id> ...]
import glob, json, os, sys, datetime as D
P = {"sonnet": (2, 2.5, 4, .10, 10), "opus": (4, 5, 8, .20, 20), "haiku": (.1, .125, .2, .01, .5)}      # input, 5-minute write, 1-hour write, read, output; dollars a million
def one(i):
    f = glob.glob(os.path.join(os.path.expanduser("~"), ".claude", "projects", "*", "*", "subagents", f"agent-{i}.jsonl"))[0]; U, T, paths = {}, [], []
    for l in open(f, encoding="utf-8"):
        try: d = json.loads(l)
        except ValueError: continue
        if d.get("timestamp"): T.append(d["timestamp"])
        m = d.get("message") or {}
        if m.get("role") == "assistant" and m.get("usage"): U[m.get("id")] = (m.get("model"), m["usage"])
        for c in m.get("content") or [] if isinstance(m.get("content"), list) else []:
            if c.get("type") == "tool_use": paths.append((c["name"], json.dumps(c["input"], ensure_ascii=False)))
    s = dict(input=0, w5=0, w1=0, read=0, out=0); models = set(); dollars = 0
    for m, u in U.values():
        models.add(m); c = u.get("cache_creation") or {}; w1 = c.get("ephemeral_1h_input_tokens", 0); w5 = (u.get("cache_creation_input_tokens") or 0) - w1; v = (u.get("input_tokens") or 0, w5, w1, u.get("cache_read_input_tokens") or 0, u.get("output_tokens") or 0)
        for k, x in zip(s, v): s[k] += x
        p = next((P[k] for k in P if k in (m or "")), None); dollars += sum(a * b for a, b in zip(v, p)) / 1e6 if p else 0
    t = [D.datetime.fromisoformat(x.replace("Z", "+00:00")) for x in (T[0], T[-1])]
    return {"agent": i, "models": sorted(map(str, models)), **s, "dollars": round(dollars, 3), "minutes": round((t[1] - t[0]).total_seconds() / 60, 1), "calls": len(paths), "paths": paths}
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for i in sys.argv[1:]: d = one(i); d.pop("paths"); print(json.dumps(d))
