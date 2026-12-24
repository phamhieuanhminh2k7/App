# Did a helper open what its way forbids? python obey.py <agent id> <way>: prints every tool call that names a forbidden place, for a look by eye.
import re, sys; sys.path.insert(0, __file__.rsplit("obey.py", 1)[0] or "."); sys.stdout.reconfigure(encoding="utf-8")
import count
bad = {"1": r"\.claude.skills|research|Claude.App|kinds-work|mc-film|raw-work/(?!new kind)", "2": r"\.claude.skills|flow_tools_|kinds-work|mc-film|three kinds|raw to short|CLAUDE\.md|research/kinds by skill/(?!SKILL-BUILDING)", "3": r"way 1|way 2|new kind/(?:HOW|BRIEF)"}[sys.argv[2]]
d = count.one(sys.argv[1]); print(d["calls"], "calls,", sum(n == "Skill" for n, _ in d["paths"]), "Skill")
for n, p in d["paths"]:
    for m in list(re.finditer(bad, p))[:2]: print(n, "|", p[max(0, m.start() - 60):m.end() + 60].replace("\\n", " "))
