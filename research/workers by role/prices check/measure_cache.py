# does a second worker read the shared sheet from cache? sheet in the system prompt vs. sheet at the top of the message
import sys
sys.path.insert(0, "tools")
from role_run import call, SYSTEM
base = "research/workers by role/prices check"
def sheet(tag): return f"SHARED SHEET {tag}\n" + "\n".join(f"Fact {i}: figure {i} stands at x={i*7%540}, y={i*13%960}, colour {i*31%255}, from second {i%20}." for i in range(80))
ask = lambda who: f"You keep the file of the {who}. Reply with the single word ok."
def go(folder, name, prompt, system):
    r = call(f"{base}/{folder}", name, "haiku", prompt, f"{base}/{folder}/{name}.txt", system=system, timeout=180, tries=1)
    print(name, r["ok"], r["error"], r["dollars"])
a = SYSTEM + "\n\n" + sheet("A")
go("one", "in-system-1", ask("map"), a)
go("one", "in-system-2", ask("camera"), a)
go("two", "in-system-other-folder", ask("words"), a)
b = sheet("B")
go("one", "in-message-1", b + "\n\n" + ask("map"), SYSTEM)
go("one", "in-message-2", b + "\n\n" + ask("camera"), SYSTEM)
import json
for f in ("one", "two"):
    for l in open(f"{base}/{f}/ledger.jsonl", encoding="utf-8"):
        x = json.loads(l); print(x["role"], "in", x["in"], "out", x["out"], "written", x["cache_written"], "read", x["cache_read"], round(x["dollars"], 7))
