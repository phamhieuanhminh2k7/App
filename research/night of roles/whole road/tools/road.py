"""The runner of this test. It uses the floor as it is and adds only what the floor lacks:
  new N | lead N | plan N | call N | drawer N | facts N      (N = v1, v2, ...)
everything else (draw, build, check, stills, film, fix, sum) is floor.py's own."""
import os, sys, json, shutil, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROAD = os.path.dirname(HERE); NIGHT = os.path.dirname(ROAD); APP = os.path.abspath(os.path.join(NIGHT, "../.."))
sys.path.insert(0, os.path.join(NIGHT, "design to film", "floor")); import floor
def J(n): return floor.Job(os.path.join(ROAD, n))
def new(n, prev=None):
    d = os.path.join(ROAD, n)
    for s in ("design", "video"): os.makedirs(os.path.join(d, s), exist_ok=True)
    for f in ("CATALOGUE.txt", "LOOK.md", "SHEET.txt", "PIECES.md", "design.json"):
        shutil.copy(os.path.join(ROAD, "kind", f), os.path.join(d, "design", f))
    shutil.copy(os.path.join(ROAD, "subjects", n[:2] + ".txt"), os.path.join(d, "video", "script.txt"))
    if os.path.exists(os.path.join(ROAD, "kind", "pieces.js")): shutil.copy(os.path.join(ROAD, "kind", "pieces.js"), os.path.join(d, "pieces.js"))
def lead(n, model=None, short=False):
    job = J(n); floor.cut(job)
    skill = open(os.path.join(APP, ".claude/skills/orchestrator/SKILL.md"), encoding="utf-8").read()
    real = floor.model_call
    def wrapped(job, role, m, prompt, out, **kw):
        if role.startswith("leader"):
            if not short: kw["system"] = skill + "\n\nTHE LOOK OF THIS KIND:\n" + job.d("LOOK.md"); kw["think"] = True
            m = model or m
        return real(job, role, m, prompt, out, **kw)
    floor.model_call = wrapped
    floor.lead(job); facts(n); floor.plan(job); floor.model_call = real; facts(n)
def facts(n):
    job = J(n); head, calls, fs = floor.parse_plan(job)
    floor.write(f"{job.p}/video/facts.txt", "".join(" | ".join(f) + "\n" for f in fs)); print(len(fs), "facts")
def parsed(t):
    """every entry with "size" and "forms", wherever a slip of a brace put it (a drawer closed its outer object early: 2 of 16 kept)"""
    out = {}; dec = json.JSONDecoder()
    for m in re.finditer(r'"([\w-]+)"\s*:\s*(?=\{\s*"size")', t):
        try: out[m.group(1)] = dec.raw_decode(t, m.end())[0]
        except ValueError: pass
    return out
def drawer(n, note=None):
    job = J(n); head, calls, fs = floor.parse_plan(job); D = job.design
    lib = os.path.join(ROAD, "kind", "drawings.json"); old = json.load(open(lib, encoding="utf-8")) if os.path.exists(lib) else {}
    used = {x.strip() for c in calls for x in re.split(r"[,;]", c["target"])} | set(re.findall(r"place:\s*([\w-]+)", " ".join(c["settings_text"] for c in calls)))
    plan = floor.read(job.o("plan.txt"))
    p = f"""You are the DRAWER. You draw, as data, every being, thing and place of ONE short cartoon video. Code puts the faces and arms on, moves and places them; you only draw the shapes.
THE LOOK:
{job.d('LOOK.md')}
THE FORM OF YOUR ANSWER, one JSON object and nothing else:
{D['assets_note']}
Draw one entry for EVERY fact id below, with every form its fact names (the first form named is the usual one; a form is a whole drawing of its own, same size and same slots). Make each thing big in its box (it fills the box), recognisable by its silhouette, 6 to 22 parts, a darker shade part and a small light patch, rounded shapes, no text, no face in the parts.
THE PLAN OF THE VIDEO (so that you see what each thing does):
{plan}
Answer with only the JSON."""
    t = floor.model_call(job, "drawer" if not note else "drawer repair", "sonnet", p + (f"\n\nYOUR EARLIER DRAWINGS:\n{floor.read(job.p + '/video/drawings.json')}\nWHAT IS WRONG: {note}\nAnswer with ONLY the entries you change, whole." if note else ""), job.o("drawer answer.txt"), think=False, timeout=900)
    got = parsed(t)
    if note:
        all_ = json.load(open(job.p + "/video/drawings.json", encoding="utf-8"))["drawings"] if "drawings" in json.load(open(job.p + "/video/drawings.json", encoding="utf-8")) else json.load(open(job.p + "/video/drawings.json", encoding="utf-8"))
        all_.update(got); got = all_
    floor.write(job.p + "/video/drawings.json", got)
    print("drawn:", ", ".join(f"{k}({len(v.get('forms', {}))})" for k, v in got.items()))
    print("facts without a drawing:", [f[0] for f in fs if f[0] not in got and (len(f) < 3 or f[2] != "value")])
def more(n, names, note=None):
    """NOT in the floor: add pieces to a kind's file that already stands, without rewriting it"""
    job = J(n); old = floor.read(job.p + "/pieces.js"); cat = floor.catalogue(job)
    p = floor.draw_prompt(job, names) + f"""

THE FILE THAT ALREADY STANDS (it works; its shared helpers, KINDS and the pieces in it stay as they are):
{old}

{("WHAT IS WRONG WITH THESE PIECES (measured or seen; mend it in general, never for one subject): " + note) if note else ""}
Write ONLY the pieces {', '.join(names)}{" (they replace the ones of the same name above: a later PIECES[...] = wins)" if note else ""}: new JavaScript that will be APPENDED at the end of that file. Use its helpers. Do not repeat or redefine anything that is in it (no `const`, `let` or `function` with a name that exists; wrap your code in (function(){{ ... }})(); if the helpers are reachable that way). Answer with only the JavaScript."""
    t = floor.model_call(job, "pieces added" if not note else "pieces replaced", "sonnet", p, job.o("pieces added.js"), think=False, timeout=900)
    floor.write(job.p + "/pieces.js", old + "\n\n// ---- added later: " + ", ".join(names) + "\n" + floor.clean_js(t))
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); cmd, n, rest = sys.argv[1], sys.argv[2], sys.argv[3:]
    if cmd == "new": new(n)
    elif cmd == "lead": lead(n, *(rest[:1]), short="short" in rest)
    elif cmd == "plan": floor.plan(J(n))
    elif cmd == "call": floor.call(J(n))
    elif cmd == "drawer": drawer(n, rest[0] if rest else None)
    elif cmd == "facts": facts(n)
    elif cmd == "more": more(n, rest[0].split(","), floor.read(rest[1]) if len(rest) > 1 else None)
