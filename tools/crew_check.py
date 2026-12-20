# Checks the crew as it is written down (crew/agents/*.md, crew/flows/*.json) before anything runs, in plain sentences.
#   python tools/crew_check.py              every agent and every flow
#   python tools/crew_check.py <flow id>    that flow and its agents
#   python tools/crew_check.py --draw <flow id>   the flow as a small text picture: who waits for whom
#   python tools/crew_check.py --plan <plan.json>  a plan made on the fly (crew-director): does it fit, who does what
# It also checks the parts of plans made on the fly: crew/kinds.json, crew/capability.json, crew/library/*.md.
# Exit code 1 when something is wrong. Nothing is changed and nothing is paid.
import os, re, sys, json, glob
APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(APP, "engine"))
import crew

AGENT_KEYS = {"title", "about", "model", "effort", "tools", "made_by"}
STEP_KEYS = {"id", "title", "about", "agent", "code", "needs", "each", "gives", "back_to", "rounds", "task", "skip_if", "hears", "makes", "file", "what", "tell", "model_file", "only"}
FLOW_KEYS = {"name", "about", "needs_from_you", "steps", "video", "made_by"}
EFFORTS = ("low", "medium", "high"); TOOLS = ("edit", "look")

def check_agent_file(f):
    i, out = os.path.basename(f)[:-3], []
    s = open(f, encoding="utf-8").read().replace("\r\n", "\n"); m = re.match(r"---\n(.*?)\n---\n(.*)", s, re.S)
    if not m: return [f"agent '{i}': the file does not start with the lines between --- (title, about, model, effort, tools), so the app does not see it"]
    head = {}
    for l in m[1].splitlines():
        if not l.strip(): continue
        k, colon, v = l.partition(":")
        if not colon: out.append(f"agent '{i}': the line \"{l}\" at the top has no ':'"); continue
        head[k.strip()] = v.strip()
    out += [f"agent '{i}': '{k}' at the top means nothing to the app (known: {', '.join(sorted(AGENT_KEYS))})" for k in head if k not in AGENT_KEYS]
    out += [f"agent '{i}': it has no {k}" for k in ("title", "about") if not head.get(k)]
    if "model" not in head: out.append(f"agent '{i}': no model is written, so it would be Sonnet; write it")
    elif head["model"] not in crew.MODELS: out.append(f"agent '{i}': there is no model '{head['model']}' (there are: {', '.join(crew.MODELS)})")
    if head.get("effort", "low") not in EFFORTS: out.append(f"agent '{i}': there is no effort '{head['effort']}' (there are: {', '.join(EFFORTS)})")
    out += [f"agent '{i}': there is no tool '{t}' for an agent (there are: {', '.join(TOOLS)})" for t in (x.strip() for x in head.get("tools", "").split(",")) if t and t not in TOOLS]
    p = m[2].strip()
    if not p: out.append(f"agent '{i}': it is told nothing (the text under the --- is empty)")
    elif len(p) < 120: out.append(f"agent '{i}': what it is told is very short ({len(p)} letters): say its job, how to do it in few steps, and what to answer")
    return out

def ancestors(steps, i, seen=None):
    seen = set() if seen is None else seen
    for n in next((s["needs"] for s in steps if s["id"] == i), []):
        if n not in seen: seen.add(n); ancestors(steps, n, seen)
    return seen

def check_flow(flow, people, raw):
    fid, steps, out = flow["id"], flow["steps"], []
    out += [f"flow '{fid}': '{k}' means nothing to the app" for k in raw if k not in FLOW_KEYS]
    if not raw.get("name"): out.append(f"flow '{fid}': it has no name")
    out += [f"flow '{fid}': {x}" for x in crew.wrong(flow, list(people))]
    ids = [s["id"] for s in steps]
    out += [f"flow '{fid}': two steps are called '{i}'" for i in sorted({i for i in ids if ids.count(i) > 1})]
    makers = {s["id"] for s in steps if s["code"] and s["code_name"] in ("setup", "setup_short", "notes", "prepare")}      # these cut the video (or the recording) into parts
    for s, r in zip(steps, raw.get("steps", [])):
        w = f"flow '{fid}', step '{s['id']}'"
        out += [f"{w}: '{k}' means nothing to the app" for k in r if k not in STEP_KEYS]
        if not s.get("title"): out.append(f"{w}: it has no title for the Crew page")
        if r.get("agent") and r.get("code"): out.append(f"{w}: it has an agent and code; a step is one or the other")
        if s["code"]:
            if not hasattr(crew.Run, "code_" + s["code_name"]): out.append(f"{w}: the app has no code '{s['code_name']}' yet (code_{s['code_name']} in engine/crew.py)")
            if s["gives"]: out.append(f"{w}: code is given nothing; 'gives' is for agents")
        else:
            if not str(s.get("task") or "").strip(): out.append(f"{w}: it has no task (the last sentence its agent reads: what to do now)")
            if not s["gives"] and not s["needs"]: out.append(f"{w}: its agent is given nothing to work on")
            a = people.get(s["agent"])
            if a and s["back_to"] and "json" not in a["prompt"].lower(): out.append(f"{w}: it sends work back, so its agent '{a['id']}' must answer with JSON issues, and its text does not say so")
        if s["back_to"] and not s["rounds"]: out.append(f"{w}: it sends back to '{s['back_to']}' but 'rounds' is 0, so it never does; write \"rounds\": 1")
        if s["rounds"] and not s["back_to"]: out.append(f"{w}: it has rounds but no 'back_to': whom should it send the work back to?")
        if s["rounds"] and s["rounds"] > 2: out.append(f"{w}: {s['rounds']} rounds back is a lot; each round costs as much as the work again. 1 or 2")
        if s["back_to"] and s["back_to"] in ids and s["back_to"] not in ancestors(steps, s["id"]): out.append(f"{w}: it sends back to '{s['back_to']}', which it does not wait for, so that work may not be done yet")
        if s["each"]:
            if s["each"] != "parts": out.append(f"{w}: each \"{s['each']}\" is not known; only \"parts\" (the parts of the story)")
            elif not (ancestors(steps, s["id"]) & makers): out.append(f"{w}: it is done once for each part, but nothing before it cuts the video into parts (the code steps setup, notes and prepare do)")
    needed = {n for s in steps for n in s["needs"]} | {s["back_to"] for s in steps if s["back_to"]}
    ends = [s["id"] for s in steps if s["id"] not in needed]
    if len(ends) > 1: out.append(f"flow '{fid}': nobody waits for {', '.join(repr(e) for e in ends)}; a flow should end in one step (the final review or showing the result). Is a 'needs' forgotten?")
    return out

def draw(flow, people):
    """levels: everything on one level can work at the same time"""
    steps, level = flow["steps"], {}
    while len(level) < len(steps):
        moved = False
        for s in steps:
            if s["id"] not in level and all(n in level for n in s["needs"] if any(x["id"] == n for x in steps)): level[s["id"]] = 1 + max([level[n] for n in s["needs"] if n in level] or [0]); moved = True
        if not moved: break
    L = [f"{flow.get('name', flow['id'])} ({flow['id']})", ""]; worst = {"haiku": 0, "sonnet": 1, "opus": 2, "fable": 3}
    for k in sorted(set(level.values())):
        row = [s for s in steps if level.get(s["id"]) == k]
        for n, s in enumerate(row):
            a = people.get(s["agent"]) if s["agent"] else None
            who = "code, no Claude" if s["code"] else f"{a['title'] if a else s['agent']}, {a['model'] if a else '?'}"
            more = []
            if s["each"]: more.append("one for each part, at the same time")
            if s["needs"]: more.append("after " + ", ".join(s["needs"]))
            if s["back_to"]: more.append(f"sends back to {s['back_to']} up to {s['rounds']}x")
            if s.get("skip_if"): more.append(f"skipped if there is a {s['skip_if']}")
            L.append(f"{'%2d' % k if n == 0 else '  '} {'|' if len(row) > 1 else ' '} {s['id']}: {s['title']} ({who})" + (f"  [{'; '.join(more)}]" if more else ""))
        if k < max(level.values()): L.append("    v")
    L += ["", "Steps on the same number work at the same time."]
    left = [s["id"] for s in steps if s["id"] not in level]
    if left: L.append("Never starts (they wait for each other): " + ", ".join(left))
    return "\n".join(L)

def check_plans():
    """the kinds, branches, library cards and capability table that plans made on the fly are built from"""
    out, K, cap = [], crew.kinds(), crew.capability()
    if not K.get("kinds"): return ["crew/kinds.json is missing or not valid JSON: plans made on the fly cannot work"]
    for k, v in K["kinds"].items():
        for c in v.get("cards", []):
            d = crew.card(c)
            if not d: out.append(f"kind '{k}': its card '{c}' is not in crew/library")
            elif not d.get("L1"): out.append(f"card '{c}': it has no '## L1' part (the least every model gets)")
        out += [f"kind '{k}': there is no tool '{t}'" for t in v.get("tools", []) if t not in TOOLS]
        if v.get("code") and not hasattr(crew.PlanRun, "code_" + v["code"]): out.append(f"kind '{k}': the app has no code '{v['code']}'")
        if v.get("tools"):
            m, l, why = crew.who(k, cap)
            if m not in crew.MODELS or l not in crew.LEVELS: out.append(f"kind '{k}': the capability table gives '{m} {l}', which the app does not know")
    for b, v in K.get("branches", {}).items():
        for j in v.get("jobs", []):
            if j["kind"] not in K["kinds"]: out.append(f"branch '{b}': there is no kind '{j['kind']}'")
            out += [f"branch '{b}': '{j['kind']}' needs '{n}', which comes neither before it nor is 'layout'" for n in j.get("needs", []) if n != "layout" and n not in [x["kind"] for x in v["jobs"]]]
        if v.get("flow") and v["flow"] not in [f["id"] for f in crew.flows()]: out.append(f"branch '{b}': there is no flow '{v['flow']}'")
    for n, row in cap.get("kinds", {}).items():
        for m, cells in row.get("cells", {}).items():
            if m not in crew.MODELS: out.append(f"capability '{n}': there is no model '{m}'")
            out += [f"capability '{n}', {m}: there is no level '{l}' (there are {', '.join(crew.LEVELS)})" for l in cells if l not in crew.LEVELS]
    out += [f"capability: '{k}' uses the row '{v}', which is not there" for k, v in cap.get("uses", {}).items() if v not in cap.get("kinds", {})]
    try: crew.expand({"title": "test", "parts": [{"id": "p1", "a": 0, "b": 5, "branch": b, "beats": [[0, "test"]]} for b in K["branches"] if K["branches"][b].get("jobs")][:1] + [{"id": "p2", "a": 5, "b": 9, "branch": "footage", "beats": [[5, "x"]]}, {"id": "p3", "a": 9, "b": 12, "branch": "footage", "beats": [[9, "y"]]}], "sound": True})
    except (ValueError, KeyError) as e: out.append(f"a small test plan does not expand: {e}")
    return out

def main(args):
    sys.stdout.reconfigure(encoding="utf-8")
    people = {a["id"]: a for a in crew.agents()}; raws = {}
    for f in sorted(glob.glob(os.path.join(crew.HOME, "flows", "*.json"))):
        try: raws[os.path.basename(f)[:-5]] = json.load(open(f, encoding="utf-8"))
        except ValueError as e: raws[os.path.basename(f)[:-5]] = e
    flows = {f["id"]: f for f in crew.flows()}
    if args[:1] == ["--draw"]:
        if len(args) < 2 or args[1] not in flows: print(f"Which flow? There are: {', '.join(flows)}"); return 1
        print(draw(flows[args[1]], people)); return 0
    if args[:1] == ["--plan"]:
        try: parts, jobs = crew.expand(json.load(open(args[1], encoding="utf-8")))
        except (ValueError, OSError, IndexError) as e: print(f"The plan does not fit: {e}"); return 1
        print(crew.drawn_plan(parts, jobs)); print(f"Likely cost: about ${crew.likely(jobs):.2f}"); return 0
    want = args[0] if args else None
    if want and want not in raws: print(f"There is no flow '{want}'. There are: {', '.join(raws)}"); return 1
    out, used = [], set()
    for fid, raw in raws.items():
        if want and fid != want: continue
        if isinstance(raw, Exception): out.append(f"flow '{fid}': the file is not valid JSON ({raw})"); continue
        if not isinstance(raw.get("steps"), list) or not raw["steps"]: out.append(f"flow '{fid}': it has no steps"); continue
        try: out += check_flow(flows[fid], people, raw)
        except (KeyError, TypeError) as e: out.append(f"flow '{fid}': a step lacks something the app needs ({e})")
        used |= {s.get("agent") for s in raw["steps"] if s.get("agent")}
    for f in sorted(glob.glob(os.path.join(crew.HOME, "agents", "*.md"))):
        if not want or os.path.basename(f)[:-3] in used: out += check_agent_file(f)
    if not want: out += check_plans()
    print(f"Checked {'the flow ' + want if want else f'{len(raws)} flows'} and {len(used) if want else len(people)} agents" + ("" if want else f", {len(crew.kinds().get('kinds', {}))} kinds of job and the library") + ".")
    if not want:
        idle = [i for i in people if i not in used]
        if idle: print("Not in any flow (they can still be given a task alone): " + ", ".join(idle))
    if not out: print("Everything fits."); return 0
    print(f"{len(out)} things are wrong:"); [print("- " + x) for x in out]; return 1

if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
