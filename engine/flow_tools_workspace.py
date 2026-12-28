# The workspace for agents: a cheap model reads ONE list (the give "workspace_list": one line for each footage and material), writes the names
# of what it needs, and code fetches exactly those for the agent after it. Nobody reads the whole workspace.
import os, re
import places, footage, workspace, safe
from flow_tools import tool, content, made, Broke
TEXT = (".md", ".txt", ".csv", ".srt", ".json"); MOST = 60000                  # letters of one text file that go to an agent

def pick(line):
    """"Footage/<name>", "Footage/<name>/Analysis/<what>", "Materials/<file>" -> (its name, [files], text), or None. Only what lies in the workspace"""
    n = re.split(r"\s+\|\s", line.strip(" -*•`\t"))[0].strip(" `\"").replace("\\", "/"); first, _, rest = n.partition("/")
    if first not in ("Footage", "Materials") or not rest: return None
    p = os.path.join(places.SPACE, *n.split("/"))
    if not safe.inside(p, os.path.join(places.SPACE, first)) or not os.path.exists(p): return None
    parts = rest.split("/")
    if first == "Footage":
        c = footage.card(parts[0])
        if not c: return None
        if len(parts) == 1: return n, [footage.home(c["name"], c["file"]).replace("\\", "/")], f"{c.get('what') or 'not described yet'} ({workspace.clock(c.get('seconds'))})"
        r = safe.read_json(os.path.join(p, "result.json"))
        if isinstance(r, dict): return n, [], "\n\n".join(g["text"] for g in r.get("gives") or [] if g and g.get("text"))[:MOST]
    if os.path.isdir(p): return n, [], "\n".join(sorted(os.listdir(p))[:300])
    if p.lower().endswith(TEXT):
        with open(p, encoding="utf-8", errors="replace") as h: return n, [p.replace("\\", "/")], h.read(MOST)
    return n, [p.replace("\\", "/")], ""

@tool("workspace_take", "The names of footage and materials an agent wrote, one on a line -> those files, and what is known of them")
def workspace_take(job, maker):
    L, F, T, bad = [], [], [], []
    for x in job.used:
        for l in str(job.read(x).get("text") or "").splitlines():
            if re.match(r"\W*(Footage|Materials)/", l): L.append(l)
    for l in dict.fromkeys(L):
        g = pick(l)
        if not g: bad.append(l.strip(" -*")[:120]); continue
        F += [f for f in g[1] if f not in F]; T.append(f"## {g[0]}\n{g[2]}".rstrip())
    if bad: T.append("Not in the workspace:\n" + "\n".join(f"- {b}" for b in bad))
    return {**made(job, {"*": content("\n\n".join(T) or "Nothing was named.", F, none=not F and not T)}), "said": f"{len(F)} files taken from the workspace" + (f"; {len(bad)} names are not there" if bad else "")}

@tool("footage_describe", "What an agent says the footage is, in one or two sentences -> its card, so that the next agent finds it in the list")
def footage_describe(job, maker):
    got = footage.about(job)
    if not got: raise Broke("this step reads no footage of the workspace, or more than one", True)
    t = next((job.read(x)["text"] for x in job.used if x not in got[1] and (job.read(x).get("text") or "").strip()), "")
    if not t: raise Broke("nobody has said what the footage is: this step reads no text", True)
    t = " ".join(l.strip(" #*-") for l in t.splitlines() if l.strip()); footage.describe(got[0], t); workspace.write_list()
    return {**made(job, {"*": content(f"{got[0]}: {t[:400]}")}), "said": "written on its card"}
