# What a project (a skill of format 2) learns from its own finished videos. Kept in the skill's own signed file, under "learn":
#   from {thing: when its number was typed}, videos [one short record per finished video], proposals, read {video: how much of it was learnt from}, credits.
# Code counts here: the record of a video, what a step usually costs, what was not needed for how long (flow_skill.quiet). The learner is the only
# model: it reads what happened and writes proposals; code turns them into ops of the builder, holds them to the owner's rule ("a note is not a rule
# for every video") and writes one into the project only on his yes. It changes nothing by itself and never works while a video is being made.
import os, re, sys, json, glob, time, uuid, copy, threading, statistics
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import safe, credits as C, flow_skill as FS
KEEP, LAST, ALWAYS, WHEN = 40, 5, 3, 2                                        # records kept; videos the expected credits come from; videos a rule needs before it may be for always, or for a named case
ME = "_learner"                                                               # no agent of a skill can have this id
def of(d): return d.setdefault("learn", {})
def title(v): return v.get("title") or os.path.basename(v.get("video") or "")

# ---------- the record of one finished video ----------
def need(run):
    """what of the things that can switch themselves off was needed in this video -> {key: yes | without (asked, and he went without) | no}; what did not come up is not in it"""
    r, out = run.r, {}
    for i, q in run.Q.items():
        x = run.R[i]; by = q.get("asked_by")
        if not x["v"] or any(t in run.maker_of and run.S.get("{}.{}".format(*run.maker_of[t]), {}).get("unused") for t in (i, by)): continue      # nobody named its maker: that says nothing about the stop or the request
        if q.get("asked_by") and run.loose(i): c = run.load_content(i, x["v"]) or {}; out[i] = "yes" if not c.get("none") else "without" if x.get("asked") else "no"
        elif q["gate"]: out[i] = "yes" if any(n["on"] == i for n in r["notes"]) else "no"
    for a in run.skill["agents"]:
        if a["finds"] and a["id"] in r["looked"]: out[a["id"]] = "yes" if r["looked"][a["id"]] else "no"
        K = {f"{a['id']}.{n}" for n in range(len(a["steps"]))}
        if any(run.S[k].get("ran") for k in K if k in run.S):
            for q in a.get("questions") or []: out[f"{a['id']}?{q['name']}"] = "yes" if any(x["step"] in K and x["name"] == q["name"] for x in r["questions"]) else "no"
    return out
def steps_of(r): return {k: [round(s.get("credits") or 0, 1), round(s.get("seconds") or 0, 1)] for k, s in (r.get("steps") or {}).items() if s.get("state") == "done" and (s.get("ran") or s.get("credits") or s.get("seconds"))}
def told(run):
    """what happened in this video, for the learner's eyes"""
    r = run.r; who = lambda k: run.split(k)[0]["name"] if k in run.S else k; name = lambda i: run.Q[i]["name"] if i in run.Q else i; maker = lambda i: run.A[run.maker_of[i][0]]["name"] if i in run.maker_of else "the owner"; E = run.usually()[0]; L = []
    if r["word"]: L.append(f"His word on the video: {r['word']}")
    L += [f"His note on {name(n['on'])} (made by {maker(n['on'])}{', at ' + str(n['at']) + ' s' if n.get('at') is not None else ''}; he said it is for: {dict(video='this video only', when='videos like this one', fits='where it fits', always='always')[n.get('reach') or 'video']}{', ' + n['when'] if n.get('when') else ''}{', because ' + n['reason'] if n.get('reason') else ''}): {n['text'][:500]}" for n in r["notes"]]
    L += [f"{run.A[x['by']]['name'] if x['by'] in run.A else x['by']} sent work back to {run.A[x['to']]['name'] if x['to'] in run.A else x['to']}: " + "; ".join(x["problems"])[:500] for x in r["went_back"]]
    L += [f"{who(x['step'])} asked {'the owner' if x['to'] == 'you' else who(x['to'])} for {'one more thing' if x['kind'] == 'more' else 'another way'} ({name(x['on'])}): {x['text'][:300]} -> {x['state']}: {x['answer'][:300]}" for x in r["requests"]]
    L += [f"{who(x['step'])} asked the owner: {x['text'][:300]} (guess: {x['guess'] or 'none'}) -> {x['answer'][:300] if x['state'] == 'answered' else 'not answered'}" for x in r["questions"]]
    L += [f"{who(k)}, step {int(k.rsplit('.', 1)[1]) + 1}: {round(s['credits']):,} credits, {round(s['seconds'])} s" + (f" (usually {round(E[k]['credits']):,})" if E.get(k) else "") for k, s in run.S.items() if s["credits"] or s["seconds"]]
    from flow_work import closing
    L += [" ".join(t.split())[:900] for t in dict.fromkeys(closing(run, i) for i in run.Q) if t]      # where an agent that works on the video struggled
    for a in run.skill["agents"]:
        if a["finds"] == "tell_me":
            for x in [x for x in r["says"] if x["who"] == a["name"] and not x["ask"] and not x["text"].startswith("The video is finished")][-2:]: L.append(f"{a['name']} said: {x['text'][:1500]}")
    return "\n".join(f"- {x}" for x in L)[:9000]
def what_happened(run):
    """how much there is to learn from: 0 when the video went through without a word"""
    r = run.r; return len(r["notes"]) + len(r["went_back"]) + len(r["requests"]) + sum(x["state"] == "answered" for x in r["questions"]) + sum(bool(s.get("over")) for s in run.S.values()) + bool(r["word"])
def record(run):
    """a video is finished (or finished again after a note): what the project keeps of it, and one line in the history when something switched itself off or came back"""
    left = any(s["state"] == "left" for s in run.S.values()); t = round(time.time(), 2); who = lambda i: run.maker_of[i][0] if i in run.maker_of else ""
    new = {"video": run.name, "title": run.title(), "branch": run.d.get("branch") or FS.MAIN, "at": t, "steps": steps_of(run.r), "need": {} if left else need(run), "used": run.r["used"], "happened": what_happened(run), "told": told(run), **({"before": True} if run.r.get("before") else {}),
           "notes": [{"agent": who(n["on"]), "on": n["on"], "text": n["text"][:300], "reach": n.get("reach") or "video"} for n in run.r["notes"]]}
    def fn(d):
        L = of(d).setdefault("videos", []); old = next((x for x in L if x["video"] == run.name), None); b = new["branch"] if new["branch"] in d["branches"] else None; o = FS.on(d, b); N = FS.carried(o); was = {k: FS.quiet(d, k, n)[1] for k, n in N.items()}
        if old: new["at"] = t if any(v == "yes" and old["need"].get(k) != "yes" for k, v in new["need"].items()) else old["at"]; L.remove(old)      # a note that comes late counts from now
        L.append(new); L.sort(key=lambda x: x["at"]); del L[:-KEEP]
        for k, n in N.items():
            q, since, _ = FS.quiet(d, k, n)
            if bool(since) != bool(was[k]): FS.line(d, f"{called(o, k)} " + (f"switched itself off: not needed in {n} videos in a row ({title(new)})" if since else f"is back: it was needed in {title(new)}"))
    FS.change(run.d["skill"], fn)
def called(o, key):
    """a thing that carries a number, in words"""
    aid, _, kind = key.partition("?"); r = next((r for r in o["resources"] if r["id"] == key), None); a = next((a for a in o["agents"] if a["id"] == aid), None)
    if kind: return f"{a['name'] if a else aid}: the question \"{kind}\""
    return f"The stop at {r['name']}" if r and r["gate"] else f"The request for {r['name']}" if r else a["name"] if a else key

# ---------- what is usual ----------
SEEN, LOCK = {}, threading.Lock()
def beside(folder, skill, but=()):
    """the finished videos of this skill that lie beside this one and have no record (they were finished before the app kept records) -> records. Only read"""
    out = []
    for f in glob.glob(os.path.join(glob.escape(os.path.dirname(os.path.abspath(folder))), "*", "flow.json")):
        try: m = os.stat(f).st_mtime_ns
        except OSError: continue
        with LOCK: x = SEEN.get(f)
        if not x or x[0] != m:
            d = safe.read_json(f, {}) or {}; r = d.get("run") or {}; e = None
            if r.get("ended") or r.get("state") == "finished": e = {"video": "projects/" + os.path.basename(os.path.dirname(f)), "title": (safe.read_json(os.path.join(os.path.dirname(f), "project.json"), {}) or {}).get("title") or os.path.basename(os.path.dirname(f)), "at": max([x.get("at") or 0 for x in r.get("says") or []] or [m / 1e9]), "steps": steps_of(r), "skill": d.get("skill")}
            x = (m, e)
            with LOCK: SEEN[f] = x
        if x[1] and x[1]["skill"] == skill and x[1]["video"] not in but: out.append(x[1])
    return out
def videos(d, folder=None):
    """every finished video of the project, the oldest first"""
    L = list((d.get("learn") or {}).get("videos") or []); return sorted(L + (beside(folder, d["name"], {x["video"] for x in L}) if folder else []), key=lambda x: x["at"])
def expected(run):
    """-> ({step: {credits, seconds}}, {credits, seconds, unknown} of the whole video): the middle value of the last five finished videos. What cost nothing that time (nothing to do, or found from before) does not count"""
    if run.d.get("testing") or run.d.get("old"): return {}, {"credits": None, "seconds": None, "unknown": 0}
    V = [x for x in videos(FS.read(run.d["skill"]), run.folder) if x["video"] != run.name][-LAST:]; E = {}
    for k in run.S:
        L = [x["steps"][k] for x in V if k in x["steps"]]; paid = [x for x in L if x[0]] or L
        if L: E[k] = {"credits": round(statistics.median(x[0] for x in paid), 1), "seconds": round(statistics.median(x[1] for x in paid), 1)}
    import flow_grow; flow_grow.usual(FS.read(run.d["skill"]), E); memo = {}
    def ends(k):                                                              # the longest way to the end of this step: steps run beside each other
        if k in memo: return memo[k]
        memo[k] = 0; a, n = run.split(k); B = ["{}.{}".format(*run.maker_of[y]) for x in run.needs(k) for y in [x if x in run.maker_of else run.Q[x].get("asked_by")] if y in run.maker_of] + ([f"{a['id']}.{n - 1}"] if n else [])
        memo[k] = (E.get(k) or {}).get("seconds", 0) + max((ends(b) for b in B if b != k and b in run.S), default=0); return memo[k]
    return E, {"credits": round(sum(x["credits"] for x in E.values())) if E else None, "seconds": round(max(ends(k) for k in run.S)) if E else None, "unknown": sum(k not in E and not run.split(k)[0].get("helps") for k in run.S)}
def off_now(run):
    """what is switched off in a video that starts now. A reviewer that is off still looks at every Nth video"""
    if run.d.get("testing"): return []
    d = FS.read(run.d["skill"]); A = {a["id"] for a in run.skill["agents"]}; out = []
    for k, n in FS.carried(run.skill).items():
        _, since, over = FS.quiet(d, k, n)
        if since and not (k in A and over >= n - 1): out.append(k)
    return out

# ---------- proposals ----------
RANK = {"option": 0, "when": 1, "always": 2}
def words(r): return ("always: " if r.get("reach", "always") == "always" else f"only when {r.get('when')}: " if r["reach"] == "when" else "where it fits: ") + r["text"] + (f" (because {r['reason']})" if r.get("reason") else "")
def same_agent(d, branch, aid): return next((a for a in FS.on(d, branch)["agents"] if a["id"] == aid), None)
def allowed(o):
    """what the learner may propose as a change the app can write; everything else is words for the owner"""
    s = o.get("set") if isinstance(o.get("set"), dict) else {}
    return o.get("op") in ("rule.add", "rule.set", "rule.delete") or o.get("op") == "numbers" and bool(s) or o.get("op") == "agent.set" and bool(s) and set(s) <= {"model", "off_after", "questions"} or o.get("op") == "resource.set" and bool(s) and set(s) <= {"gate", "off_after"}
def held(d, branch, o, V, text):
    """a rule of the learner reaches no further than what it has seen allows: one video, an option; two, a named case; three with his note on that agent, always"""
    if o["op"] not in ("rule.add", "rule.set"): return o
    a = same_agent(d, branch, o.get("id")); o = copy.deepcopy(o); r = o if o["op"] == "rule.add" else o.get("set") or {}; old = {} if o["op"] == "rule.add" or not a else next((x for x in a["rules"] if x["text"] == o.get("was")), {}); want = r.get("reach") or ("option" if o["op"] == "rule.add" else None)
    if want is None: return o
    if want not in RANK: want = "option"
    noted = [x for x in V if any(n["agent"] == o.get("id") for n in x.get("notes") or [])]; may = 2 if len(noted) >= ALWAYS or any(n["agent"] == o.get("id") and n["reach"] == "always" for x in V for n in x.get("notes") or []) else 1 if len(V) >= WHEN else 0
    if want == "when" and not str(r.get("when") or old.get("when") or "").strip(): want = "option"
    if RANK[want] > may and RANK[want] > (RANK[old.get("reach") or "always"] if old else -1):
        want = "when" if may and str(r.get("when") or "").strip() else "option"
        if old: want = old.get("reach") or "always"
    r["reach"] = want
    if want == "option" and not (r.get("reason") or old.get("reason")): r["reason"] = " ".join(str(text).split())[:300]
    return o
def fixed_place(d, branch, o):
    """a rule is named by its words, not by its place in the list: the list may change before he answers"""
    if o["op"] in ("rule.set", "rule.delete") and o.get("was") is None:
        a = same_agent(d, branch, o.get("id")); n = o.get("index")
        if a and isinstance(n, int) and 0 <= n < len(a["rules"]): o = {k: v for k, v in o.items() if k != "index"}; o["was"] = a["rules"][n]["text"]
    return o
def tried(d, branch, ops):
    """the skill with these ops -> {resources, agents, numbers}. Raises when one does not fit"""
    own = copy.deepcopy(FS.on(d, branch)); n = {"numbers": copy.deepcopy(d.get("numbers") or {})}
    for o in ops: FS.set_numbers(n, o.get("set")) if o["op"] == "numbers" else FS.do_op(own, o)
    FS.numbered(FS.no_circle(FS.check(FS.tidy(own)))); return own, FS.numbers(n)
def rows(d, branch, ops):
    """was and now of every op, and the ops that take them back -> (rows, back)"""
    out, back = [], []; own = copy.deepcopy(FS.on(d, branch)); N = FS.numbers(d); say = lambda k, v: ("yes" if v else "no") if k == "gate" else (f"after {v} videos" if v else "never") if k == "off_after" else {"opus": "Opus 5.6", "sonnet": "Sonnet 5.6", "haiku": "Haiku 5.5"}.get(v, v) if k == "model" else "; ".join(q["name"] + (f" (off after {q['off_after']} videos)" if q.get("off_after") else "") for q in v or []) or "none" if k == "questions" else "none" if v is None else str(v)
    WHAT = {"model": "model", "off_after": "switches itself off", "questions": "questions it may ask you", "gate": "stops for your approval", "asks": "requests a step may make", "warn": "warning, times the expected credits", "stop": "ceiling, times the expected credits", "video": "sum for a whole video"}
    for o in ops:
        if o["op"] == "numbers":
            for k, v in o["set"].items(): out.append({"what": WHAT[k], "was": say(k, N[k]), "now": say(k, v)})
            back.append({"op": "numbers", "set": {k: N[k] for k in o["set"]}, "is": dict(o["set"])}); continue
        x = next(x for x in own["agents"] + own["resources"] if x["id"] == o["id"]); was = copy.deepcopy(x); FS.do_op(own, o)
        if o["op"].startswith("rule."):
            t = f"{x['name']}: a rule"
            if o["op"] == "rule.add": r = x["rules"][-1]; out.append({"what": t, "was": "", "now": words(r)}); back.append({"op": "rule.delete", "id": o["id"], "was": r["text"], "is": r})
            elif o["op"] == "rule.set": k = next(k for k, r in enumerate(was["rules"]) if r["text"] == o["was"]); r, q = was["rules"][k], x["rules"][k]; out.append({"what": t, "was": words(r), "now": words(q)}); back.append({"op": "rule.set", "id": o["id"], "was": q["text"], "is": q, "set": {"text": r["text"], "reach": r.get("reach") or "always", "when": r.get("when", ""), "reason": r.get("reason", "")}})
            else: r = next(r for r in was["rules"] if r["text"] == o["was"]); out.append({"what": t, "was": words(r), "now": ""}); back.append({"op": "rule.add", "id": o["id"], **r})
        else:
            for k in o["set"]: out.append({"what": f"{x['name']}: {WHAT[k]}", "was": say(k, was.get(k)), "now": say(k, x.get(k))})
            back.append({"op": o["op"], "id": o["id"], "set": {k: was.get(k) for k in o["set"]}, "is": {k: x.get(k) for k in o["set"]}})
    return out, back[::-1]
def taken_back(d, branch, back):
    """the ops that undo a yes, or a refusal when he has changed the same thing since"""
    own = FS.on(d, branch); out = []
    for o in back:
        o = dict(o); now = o.pop("is", None); x = next((x for x in own["agents"] + own["resources"] if x["id"] == o.get("id")), None); no = lambda n: FS.bad(f"{n} was changed since: change it by hand")
        if o["op"] == "numbers":
            if any(FS.numbers(d)[k] != v for k, v in now.items()): no("the number")
        elif not x: no("it")
        elif o["op"] in ("rule.delete", "rule.set"):
            if not any(r == now for r in x["rules"]): no(f"the rule of {x['name']}")
        elif o["op"] != "rule.add" and any(x.get(k) != v for k, v in now.items()): no(x["name"])
        out.append(o)
    return out
def one_agent(d, branch, ops):
    """the agent whose own step shows what a proposal does, when it is about one agent and a model works there -> its id"""
    L = {o.get("id") for o in ops if o["op"].startswith("rule.") or o["op"] == "agent.set" and "model" in o["set"]}; a = same_agent(d, branch, next(iter(L))) if len(L) == 1 and all(o.get("id") in L for o in ops) else None
    return a["id"] if a and a["kind"] != "tool" else None
def take_in(name, L, all_=()):
    """what the learner wrote -> the new proposals, in the project. all_: records of videos from before, when he asked about them"""
    made = []
    def fn(d):
        P = of(d).setdefault("proposals", []); V = list(of(d).get("videos") or []); V += [x for x in all_ if x["video"] not in {v["video"] for v in V}]
        for x in L if isinstance(L, list) else []:
            text = " ".join(str(x.get("text") or "").split())[:1000] if isinstance(x, dict) else ""
            if not text: continue
            N = {re.sub(r"\W+", "", str(v).lower()) for v in x.get("videos") or []}; mine = [v for v in V if re.sub(r"\W+", "", title(v).lower()) in N or re.sub(r"\W+", "", v["video"].lower()) in N]; b = next((v["branch"] for v in reversed(mine) if v.get("branch") in d["branches"]), FS.MAIN); ops = [o for o in x.get("ops") or [] if isinstance(o, dict)]
            try:
                if not ops or not all(allowed(o) for o in ops): raise FS.SkillError("only words")
                ops = [held(d, b, fixed_place(d, b, {**o, **({"video": ", ".join(title(v) for v in mine)[:200]} if o["op"] == "rule.add" else {})}), mine, text) for o in ops]; tried(d, b, ops); change = rows(d, b, ops)[0]
            except (FS.SkillError, KeyError, TypeError, AttributeError, StopIteration): ops, change = [], []
            core = lambda L: [{k: v for k, v in o.items() if k != "video"} for o in L]; same = lambda p: core(p["ops"]) == core(ops) if ops else p["text"].lower() == text.lower()
            if any(same(p) and p["state"] in ("new", "no", "yes") for p in P): continue      # what he has answered is not asked again
            if ops and all(r["was"] == r["now"] for r in change): continue
            o = FS.on(d, b); about = str(x.get("about") or ""); about = next((y["id"] for y in o["agents"] + o["resources"] if about and about.lower() in (y["id"], y["name"].lower())), next((q["id"] for q in ops if q.get("id")), ""))
            p = {"id": uuid.uuid4().hex[:8], "at": round(time.time(), 2), "branch": b, "about": about, "kind": str(x.get("kind") or "")[:60], "text": text, "videos": [{"name": v["video"], "title": title(v)} for v in mine], "ops": ops, "change": change, "state": "new", "trial": None}; P.append(p); made.append(p)
        del P[:-120]
    FS.change(name, fn); return made
def proposal(d, i): return next((p for p in (d.get("learn") or {}).get("proposals") or [] if p["id"] == i), None) or FS.bad("this proposal is not there any more")
def set_proposal(name, i, **more): FS.change(name, lambda d: proposal(d, i).update(more))
def project(name, works=False, trials=()):
    """PROJECT of the contract"""
    d = FS.read(name); L = d.get("learn") or {}; P = []
    for p in reversed(L.get("proposals") or []):
        t = p.get("trial"); b = p["branch"] if p["branch"] in d["branches"] else None
        if t and t["state"] == "working" and p["id"] not in trials: t = {**t, "state": "failed", "error": "the app was closed"}
        P.append({**{k: p[k] for k in ("id", "at", "branch", "about", "kind", "text", "videos", "change", "state")}, "can": {"yes": bool(p["ops"]), "try": bool(p["ops"] and one_agent(d, b, p["ops"]))}, "trial": t})
    return {"name": d["name"], "proposals": P, "history": [{"at": h["at"], "did": h["did"]} for h in reversed(d.get("history") or [])], "learner": {"state": "works" if works else "rests", "credits": round(L.get("credits") or 0)}}

# ---------- the learner ----------
PROMPT = """You are the learner of one project of the owner's video app. A project is a workflow of agents that makes one kind of video. You make no part of any video. You read what happened in its finished videos and propose small changes of the workflow, so that the owner has to correct less and the videos cost less. He answers each proposal himself; nothing is changed without his yes.
What he has seen go wrong before, and what you must never do: agents take his words too seriously. He once asked for a surprised word to keep viewers watching, and it was forced into every video; he asked for a view of the lobby for one kind of video, and every video got one. So:
- A note was for its own video. From one video you may propose at most an option ("where it fits"), with the reason why he wanted it. A rule for a named case needs the same thing in two videos. "Always" needs the same correction in three videos, or his own word "always".
- Look for the opposite fault too: an option that shows up in every video is being forced. Propose to narrow it to the case it is good for.
- Rules pile up and make every video dearer: propose to join or take out rules that say the same, or that nothing needed.
- Few and small. No proposal is a good answer. Nothing he refused before. Say only what the record shows; you do not know whether a video was good unless he said so, and nobody but him can hear.
The kinds seen so far are: a rule for one agent; a number after which something that is not needed switches itself off; a stop put in or taken out; a cheaper model for one step; the numbers of the expected credits. Other kinds are welcome: then leave ops empty and say plainly what he would do.
Write plainly and shortly: he is not a programmer."""
OPS = """An op is one of:
{"op": "rule.add", "id": "<agent>", "text": "...", "reach": "option" | "when" | "always", "when": "<the case, for when>", "reason": "<why he wanted it>"}
{"op": "rule.set", "id": "<agent>", "index": <number of the rule>, "set": {"text" | "reach" | "when" | "reason": "..."}}
{"op": "rule.delete", "id": "<agent>", "index": <number of the rule>}
{"op": "agent.set", "id": "<agent>", "set": {"model": "opus" | "sonnet" | "haiku"}}      or {"off_after": <videos>} for a reviewer
{"op": "resource.set", "id": "<resource>", "set": {"gate": true | false}}      or {"off_after": <videos>} for a stop or a request to the owner
{"op": "numbers", "set": {"asks" | "warn" | "stop" | "video": <number>}}"""
FORM = "Answer with JSON only:\n{\"proposals\": [{\"about\": \"<id of the agent or resource>\", \"kind\": \"<a few words>\", \"text\": \"<one or two sentences for the owner: what, and why>\", \"videos\": [\"<titles of the videos it comes from>\"], \"ops\": [<op>, ...]}]}\n" + OPS
def forced(d):
    """how often each agent took its options in the last videos: counted from what the agents said themselves -> [(agent id, rule, used, of)]"""
    out = []; V = ((d.get("learn") or {}).get("videos") or [])[-6:]
    for a in d["agents"]:
        for r in a["rules"]:
            if r.get("reach") == "option":
                L = [x["used"][a["id"]][r["text"]] for x in V if r["text"] in (x.get("used") or {}).get(a["id"], {})]
                if L: out.append((a["id"], r["text"], sum(L), len(L)))
    return out
def reading(name, new=(), more=()):
    """everything the learner is given. new: videos it has not learnt from yet; more: videos from before this app kept records, when he asks"""
    d = FS.read(name); L = d.get("learn") or {}; V = L.get("videos") or []; N = {r["id"]: r["name"] for r in d["resources"]}; names = lambda I: ", ".join(N.get(i, i) for i in I) or "nothing"; out = ["THE WORKFLOW NOW"]
    for a in d["agents"]:
        out.append(f"- {a['name']} (id {a['id']}; {a['kind']}{', ' + a['model'] if a['model'] else ''}{'; a reviewer' if a['finds'] else ''}{'; off after ' + str(a['off_after']) + ' videos' if a.get('off_after') else ''}): reads {names(FS.all_reads(a))}; gives {names([g for s in a['steps'] for g in s['gives']])}" + "".join(f"\n  rule {k}: {words(r)}" + (f" [{r['date']}, {r['video']}]" if r.get("video") else "") for k, r in enumerate(a["rules"])))
    G = [f"{r['name']} (id {r['id']})" + (f", off after {r['off_after']} videos" if r.get("off_after") else "") for r in d["resources"] if r["gate"]]; Q = [f"{r['name']} (id {r['id']})" + (f", off after {r['off_after']} videos" if r.get("off_after") else "") for r in d["resources"] if r["asked_by"]]
    out += [f"Stops for his approval: {'; '.join(G) or 'none'}", f"Asked of him in the middle: {'; '.join(Q) or 'none'}", "The numbers: " + json.dumps(FS.numbers(d))]
    C_ = [f"- {called(d, k)}: not needed in the last {q} videos" for k in [r["id"] for r in d["resources"] if r["gate"] or r["asked_by"]] + [a["id"] for a in d["agents"] if a["finds"]] if (q := FS.quiet(d, k, None)[0]) > 1] + [f"- {next(a['name'] for a in d['agents'] if a['id'] == i)} used its option \"{t}\" in {u} of its last {n} videos" for i, t, u, n in forced(d)]
    if C_: out.append("COUNTED BY CODE\n" + "\n".join(C_))
    out += [f"VIDEO \"{title(v)}\"{' (new to you)' if v['video'] in new else ''}\n{v.get('told') or '(no notes were kept)'}" for v in list(more) + V if v["video"] in new or v in more]
    rest = [f"- {title(v)}: " + "; ".join(f"note on {N.get(n['on'], n['on'])}: {n['text']}" for n in v["notes"]) for v in V if v["video"] not in new and v.get("notes")]
    if rest: out.append("HIS NOTES IN EARLIER VIDEOS\n" + "\n".join(rest[-30:]))
    P = L.get("proposals") or []
    if P: out.append("WHAT YOU PROPOSED BEFORE\n" + "\n".join(f"- {p['text']} -> " + {"yes": "he said yes", "no": "he said no: do not propose it again", "back": "he said yes, then took it back", "new": "not answered yet"}[p["state"]] for p in P[-40:]))
    return "\n\n".join(out)
def unread(d):
    """the videos there is something new to learn from. One that was finished before this app could learn is not among them"""
    L = d.get("learn") or {}; R = L.get("read") or {}; out = [v["video"] for v in L.get("videos") or [] if not v.get("before") and v.get("happened", 0) > R.get(v["video"], 0)]
    if not out and (V := [v for v in L.get("videos") or [] if not v.get("before")]):      # an option in every one of the last three videos: said once for each rule
        said = R.get("?forced") or []
        if any(u == n and n >= 3 and f"{i}: {t}" not in said for i, t, u, n in forced(d)): out = [V[-1]["video"]]
    return out
def learn(name, ask):
    """the learner's own round after a video. ask(text) -> (answer, dollars). -> the new proposals"""
    d = FS.read(name); new = unread(d)
    if not d["trusted"] or not new: return []
    answer, paid = ask(reading(name, new) + "\n\nYOUR JOB NOW: propose what the new videos teach, or nothing. " + FORM); m = re.search(r"\{.*\}", answer or "", re.S)
    try: L = json.loads(m[0]).get("proposals") if m else []
    except (ValueError, AttributeError): L = []
    made = take_in(name, L or [])
    def fn(x):
        l = of(x); l["credits"] = round((l.get("credits") or 0) + C.credits(paid, "opus"), 1); R = l.setdefault("read", {})
        for v in d["learn"]["videos"]:
            if v["video"] in new: R[v["video"]] = v.get("happened", 0)
        R["?forced"] = [f"{i}: {t}" for i, t, u, n in forced(x) if u == n and n >= 3]
    FS.change(name, fn); return made
def before(folder, name):
    """the finished videos without a record, with what happened in them as far as their run says: only for the learner's chat, when he asks"""
    import flow
    d = FS.read(name); out = []
    for v in beside(folder, d["name"], {x["video"] for x in (d.get("learn") or {}).get("videos") or []}):
        f = os.path.join(os.path.dirname(os.path.abspath(folder)), os.path.basename(v["video"]))
        try: r = flow.FlowRun(f, None, start={**safe.read_json(os.path.join(f, "flow.json")), "old": True}); out.append({**v, "told": told(r), "notes": [{"agent": r.maker_of[n["on"]][0] if n["on"] in r.maker_of else "", "on": n["on"], "text": n["text"][:300], "reach": n.get("reach") or "video"} for n in r.r["notes"]], "branch": r.d.get("branch") or FS.MAIN})
        except Exception as e: print("learn: an earlier video", repr(e), flush=True)
    return out
