"""Real counts from the transcripts: python count.py 07:20 07:55 [helper ids...] -> tokens, dollars, calls of mine between two clock times, and of each helper.
Prices: engine/diary.py (dollars a million tokens: new, kept, read again, written)."""
import datetime, glob, json, os, sys
D = glob.glob(os.path.expanduser("~/.claude/projects/*/39ebfdb1-05b1-491a-8d2a-2c021c91782e/subagents"))[0]
ME = "a1b5eef3d88632ef4"
P = {"opus": (4, 8, .2, 20), "sonnet": (2, 4, .1, 10), "haiku": (.1, .2, .01, .5)}
def count(who, a=None, b=None):
    seen = {}
    for l in open(os.path.join(D, f"agent-{who}.jsonl"), encoding="utf-8"):
        try: r = json.loads(l)
        except ValueError: continue
        m = r.get("message") or {}
        if r.get("type") != "assistant" or not m.get("usage"): continue
        t = datetime.datetime.fromisoformat(r["timestamp"].replace("Z", "+00:00")).astimezone()
        if "synthetic" in m.get("model", ""): continue
        if a and not a <= t.strftime("%H:%M") < b: continue
        seen[m["id"]] = (m["model"], m["usage"], t)
    s = [0] * 4; usd = 0; T = sorted(t for _, _, t in seen.values()); model = ""
    for model, u, _ in seen.values():
        k = [u["input_tokens"], u.get("cache_creation_input_tokens", 0), u.get("cache_read_input_tokens", 0), u["output_tokens"]]
        p = next(v for n, v in P.items() if n in model)
        s = [x + y for x, y in zip(s, k)]; usd += sum(x * y for x, y in zip(k, p)) / 1e6
    return dict(who=who, model=model, calls=len(seen), new=s[0], kept=s[1], reread=s[2], written=s[3], usd=round(usd, 3), minutes=round((T[-1] - T[0]).total_seconds() / 60, 1) if T else 0)
if __name__ == "__main__":
    a, b, *h = sys.argv[1:]
    rows = [count(ME, a, b)] + [count(x) for x in h]
    for r in rows: print(r)
    print("dollars in all", round(sum(r["usd"] for r in rows), 2))
