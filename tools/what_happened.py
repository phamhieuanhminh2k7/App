# What happened in the app: reads the diary (logs/<day>.jsonl) and tells it request by request: who said what, how many steps,
# what it took of the 5-hour limit, and what went wrong.
# usage: python tools/what_happened.py [2026-12-18] [--video part of its name] [--all]      --all: every step too
import os, sys, json, time, glob, argparse
LOGS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs")
PRICE = {"fable": (8, 16, 0.2, 40), "opus": (4, 8, 0.2, 20), "sonnet": (2, 4, 0.1, 10), "haiku": (0.1, 0.2, 0.01, 0.5)}      # dollars for a million tokens: new, kept for an hour, read again, written (December 2026). Only to compare; a plan is not billed by it

def worth(models):
    """what the tokens would cost without a plan: the fairest way to compare two answers"""
    return sum(p[0] * u.get("inputTokens", 0) + p[1] * u.get("cacheCreationInputTokens", 0) + p[2] * u.get("cacheReadInputTokens", 0) + p[3] * u.get("outputTokens", 0) for m, u in (models or {}).items() for k, p in PRICE.items() if k in m) / 1e6
def short(x, n=150): x = " ".join(str(x).split()); return x if len(x) <= n else x[:n - 3] + "..."

def main():
    sys.stdout.reconfigure(encoding="utf-8"); a = argparse.ArgumentParser(); a.add_argument("day", nargs="?", default=time.strftime("%Y-%m-%d")); a.add_argument("--video", default=""); a.add_argument("--all", action="store_true"); g = a.parse_args()
    path = os.path.join(LOGS, g.day + ".jsonl")
    if not os.path.exists(path): raise SystemExit(f"Nothing was written down on {g.day}. There is: {', '.join(os.path.basename(f)[:-6] for f in sorted(glob.glob(os.path.join(LOGS, '*.jsonl')))) or 'nothing yet'}")
    steps, seen, total = 0, {}, 0.0
    for l in open(path, encoding="utf-8"):
        try: o = json.loads(l)
        except ValueError: continue
        w, at, v = o["what"], o["at"][11:16], o.get("video") or ""
        if g.video.lower() not in v.lower(): continue
        if w == "claude":
            for c in o.get("says") or []:
                if c["type"] == "tool_use":
                    steps += 1
                    if g.all: print(f"{at}      step: {c['name']} {short(json.dumps(c['input'], ensure_ascii=False), 200)}")
                elif not o.get("subagent"): print(f"{at}   Claude: {short(c['text'], 400 if g.all else 150)}")
        elif w == "owner": steps = 0; print(f"\n{at} OWNER ({v}): {short(o['text'], 400)}")
        elif w == "done":
            now, before = worth(o.get("models")), seen.get(o.get("session"), 0.0); part = now - before if now >= before else now; seen[o.get("session")] = now; total += part      # the program counts from its own start
            print(f"{at}   = {steps} steps, {o.get('seconds')} s, worth ${part:.2f}" + ("" if o.get("ok") else f"; it ended badly: {short(o.get('text'))}"))
        elif w == "cost": print(f"{at}   = 5-hour limit from {o['before']}% to {o['after']}%")
        elif w == "limit":
            if o.get("status") == "rejected": print(f"{at}   ! the limit was reached; resets at {time.strftime('%H:%M', time.localtime(o.get('resetsAt', 0)))}")
        elif w == "light memory": print(f"{at}   started from notes: {o['notes']:,} instead of {o['tokens']:,} tokens ({o['why']})")
        elif w == "compact_boundary": print(f"{at}   the chat was nearly full and was shortened")
        elif w in ("error", "note"): print(f"{at}   {'! ' if w == 'error' else ''}{short(o['text'], 300)}")
        elif w == "task_started": print(f"{at}   subagent starts: {o.get('description')}")
        elif w == "claude starts": print(f"{at}   Claude Code starts: {o.get('model')}, {o.get('effort')}, {'goes on' if o.get('goes_on') else 'new conversation'}")
        elif w in ("video", "export", "export done", "renamed", "moved to the recycle bin", "new chat", "app starts", "answer"): print(f"{at} {w}: " + short(", ".join(f"{k} {x}" for k, x in o.items() if k not in ("at", "what", "session") and x not in (None, "")), 220))
        elif g.all and w not in ("result", "init"): print(f"{at}   {w}: {short(json.dumps({k: x for k, x in o.items() if k not in ('at', 'what', 'session', 'video')}, ensure_ascii=False), 200)}")
    print(f"\nAll of it together: worth about ${total:.2f}. (For comparison: in December 2026 one whole 5-hour limit of the Max plan was worth about $50.)")

if __name__ == "__main__": main()
