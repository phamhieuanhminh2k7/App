# What an agent of a skill of format 2 really does in a run (engine/flow.py): what it is told, in which form it answers, and the two kinds
# that are models: one good model (one small Claude Code, engine/crew.py Worker), and a crew (the same small job given out by a rule: one
# subagent per given file, or per part). The third kind, a tool, is code: engine/flow_tools.py, where also the code around an agent lives
# (what it is given, what runs before it, what looks at its answer).
# An agent with named_in (engine/flow.py plan_rows) works like a crew whose pieces are the moments the leader's plan names it for.
# A call that answers once with text and has no tools may be the STRIPPED one (lean, as tools/role_run.py does it: engine/crew.py Worker).
# An agent that gives a "change" works on the video itself with the tools edit and look; its log is written by code from what it did.
# An agent that was stopped or broke in the middle of its edits is told what of them is in the video when it starts again. (Taking them back would throw
# paid work away, and is not safe: several agents and the owner change the same video at the same time, and may have hung their things on these.)
# FLOW_STAND_IN (a JSON file, free checks only): no model is called, the answers come from the file or are made up from the names.
import os, re, sys, io, json, glob, time, types, difflib, threading, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path.insert(0, HERE)
import safe, diary, supplier, hands, flow_skill as FS
from flow import Broke, Stopped, Paused, content, clock, own_words, plan_rows, moments_for
ROOM = threading.Semaphore(int(os.environ.get("FLOW_AT_ONCE") or 4))                                                 # models at the same time on this PC (each takes about 300 MB)
SHARED_PAYS = (2000, 3)                                                     # a shared part is kept for the others only when it is this many letters (about 512 tokens, the least Haiku keeps) and this many calls read it: writing it costs double, reading a tenth
BY_CODE = ("change", "log", "video", "sound")                                 # kinds an agent never writes as text
MARK = re.compile(r"^\s*=== ?([a-z][a-z0-9_]*)( ?: ?change)? ?===\s*$", re.M)
FRAME = ("\n\n---\nYou are the agent \"{name}\" of the workflow \"{skill}\", one step of making a video. The text above is your own skill: it was written with the owner and is your instructions. "
         "You get what the agents before you made; what you answer goes to the agents after you. Where the text above names a phase or an answer form, the job in the message says which one is wanted now.")

# ---------- what it is told ----------
def reach_of(x): return x.get("reach") or "always"
def options(a, but=()): return [x for x in a["rules"] if reach_of(x) == "option" and x.get("note") not in but]
def taught(a, but=()):
    """what the owner taught it, by how far it reaches: what is for always, what is only for some videos, and what it may do. but: the notes of this very video, which it has as notes"""
    R = [x for x in a["rules"] if not x.get("note") or x["note"] not in but]; why = lambda x: f" (because {x['reason'].rstrip('.')})" if x.get("reason") else ""; out = []
    if (L := [x for x in R if reach_of(x) == "always"]): out.append("Always:\n" + "\n".join(f"- {x['text']}{why(x)}" for x in L))
    if (L := [x for x in R if reach_of(x) == "when"]): out.append("Only in the case that is named, and in no other video:\n" + "\n".join(f"- Only when this is so: {x['when']}. Then: {x['text']}{why(x)}" for x in L))
    if (L := options(a, but)): out.append("You may, where it fits; never force these. Most videos need few of them or none, and leaving them out is never a fault:\n" + "\n".join(f"{k}. {x['text']}{why(x)}" for k, x in enumerate(L, 1)))
    return "\n\n".join(out)
def notes_here(run): return {x["id"] for x in run.r["notes"]}
def system(a, skill, but=()):
    t = a["instructions"].strip() or "(Your skill text is still empty: the owner will write it with you. Do your work as well as you can.)"
    if (rules := taught(a, but)): t += "\n\n## What the owner taught you (these come first)\n" + rules
    if a["checks"]: t += "\n\n## Check yourself before you answer\n" + "\n".join(f"- {c}" for c in a["checks"])
    if hands.of(a): return t                                                   # its frame is another one (hands.frame)
    return t + FRAME.format(name=a["name"], skill=skill)
def small(f): return f.lower().endswith((".md", ".txt", ".json", ".csv", ".srt")) and os.path.getsize(f) < 60_000
def own_things(a, skip=()):
    """its fixed resources and its examples: texts are given whole, other files by name and place"""
    out = []
    for what, L in (("YOUR OWN RESOURCE", a["fixed"]), ("AN EXAMPLE THE OWNER LIKES", a["examples"])):
        for x in L:
            if "fixed:" + x["name"] in skip: continue
            t = [x["text"]] if x.get("text") else []; F = FS.files_of({"files": [x["file"]]} if x.get("file") else x)
            t += [open(f, encoding="utf-8", errors="replace").read().strip() for f in F if small(f)]; far = [f for f in F if not small(f)]
            if far: t.append("Files: " + ", ".join(far[:80]))
            if t: out.append(f"{what}: {x['name']}\n" + "\n\n-----\n\n".join(t))
    return out
def told(q, c):
    if c.get("unused"): return f"{q['name'].upper()}\n(not needed in this video)"
    if c.get("none"): return f"{q['name'].upper()}\n(none: the owner said to go without it, or nothing was asked for)"
    t = c["text"].strip(); F = c.get("files") or []
    return f"{q['name'].upper()}" + (f" ({q['about']})" if q.get("about") else "") + "\n" + (t or "(no words)") + (("\nFiles: " + ", ".join(F)) if F and (q["kind"] in ("video", "sound") or (c.get("data") or {}).get("hands")) else "")
def diff(old, new):
    """what changed between two versions, line by line; '' when nearly all of it is new"""
    a, b = old.splitlines(), new.splitlines(); out = [l for l in difflib.unified_diff(a, b, lineterm="", n=0) if not l.startswith(("---", "+++", "@@"))]; t = "\n".join(("was: " if l[0] == "-" else "now: ") + l[1:] for l in out)
    return t if len(t) < 0.8 * (len(old) + len(new)) else ""
def texts_of(job): return [g for g in job.gives if job.run.Q[g]["kind"] not in BY_CODE or hands.of(job.agent)]      # an agent with hands names its files in its answer (engine/hands.py)
REFUSED = 12                                                                  # refused edits kept of one step: the last ones, and how many there were
def doing(calls):
    """what an edit wanted, in a few words"""
    one = lambda c: " ".join(str(x) for x in (c.get("do"), next((c[k] for k in ("id", "item", "items", "name", "what") if c.get(k)), "")) if x) if isinstance(c, dict) else str(c); L = [one(c) for c in calls]; return (", ".join(L[:4]) + (f" and {len(L) - 4} more" if len(L) > 4 else ""))[:200]
def closing(run, rid):
    """what the maker of a change said at the end, and which of its edits were refused, for the owner's eyes; '' when there is nothing. What an agent writes as text has its words in it already"""
    if rid not in run.maker_of or run.Q[rid]["kind"] not in BY_CODE: return ""
    a, n = run.maker_of[rid]; s = run.S.get(f"{a}.{n}") or {}; name = run.A[a]["name"]; R = s.get("refused") or []; k = s.get("refusals", len(R))
    return "\n\n".join([f"{name} said at the end: {s.get('said')}"] * bool(s.get("said") and run.Q[rid]["kind"] != "log") + [f"Refused edits of {name}: {k}" + (f", the last {len(R)}" if k > len(R) else "") + "\n" + "\n".join(f"- {x['do']}: {x['why']}" for x in R)] * bool(R))
def judging(job): return bool(job.agent["finds"]) and (job.passes or job.mode not in ("note", "request"))      # it looks for faults now; on a note about its own work it is an agent like any other
def work_of(job): return [g for g in texts_of(job) if not job.agent["finds"] or job.mode == "request" or (own_words(job.run.Q[g]) and not job.passes)]      # what it writes itself; a review is put together from the faults it found
FOUND = "what_i_found"
def form(job, back=()): return the_form(job, back) + more_forms(job)
def more_forms(job):
    """what it may write besides: asking back, a question to the owner, its answer to who asked, which options it took. Nothing of it has to be used"""
    Q, out = job.run.Q, []; R, q = job.asks_left, job.questions_left
    if job.requests: out.append("To the agent that asked, beside what you change, or alone when you cannot help:\n=== answer to the request ===\none or two sentences")
    if R and job.may_ask:
        out.append(f"ONLY WHEN YOU CANNOT DO WITHOUT IT, you may stop and ask instead of answering ({R} time{'s' if R > 1 else ''} at most). Then give only this, and none of your work; you are asked again with the answer:\n=== need more: <id> ===\none more thing that is missing in it (nothing in it is wrong), in one or two sentences\nor, when a piece of it cannot be done as it is given:\n=== cannot do: <id> ===\nwhich piece, and why\nI offer: what you can do instead\nThe id is one of: "
                   + ", ".join(f"{x} ({Q[x]['name']})" for x in job.may_ask))
    out += [f"The owner has gone without {z['name']}, or it was not needed, for many videos: ask for it in {Q[z['asked_by']]['name']} only when the video cannot be made without it." for i, z in Q.items() if i in job.run.r["off"] and z.get("asked_by") in job.gives]
    if q:
        kinds = job.agent.get("questions") or []; late = [k["name"] for k in kinds if f"{job.agent['id']}?{k['name']}" in job.run.r["off"]]
        out.append("Something that only the owner can decide you may ask him, seldom:\n=== question for the owner ===\nthe question\n- a choice\n- another choice\nMy guess: the choice you would take\n(2 to 4 choices; one may be \"Not now\", which lets the video rest.) With your guess, give it beside your finished work: you go on, and he may answer later. Without a guess, give it alone: you wait for him."
                   + ("\nHe expects these kinds of question from you; name the kind in the marker, like === question for the owner: " + kinds[0]["name"] + " ===\n" + "\n".join(f"- {k['name']}" + (f": {k['about']}" if k.get("about") else "") + (" (not needed for many videos: only when it really matters)" if k["name"] in late else "") for k in kinds) if kinds else ""))
    if (L := options(job.agent, notes_here(job.run))) and not job.passes and job.mode in ("", "adjust"): out.append("At the very end, which of the numbered things you may do (\"You may, where it fits\") are in your work now; none is a good answer:\n=== options used ===\n" + ("their numbers" if len(L) > 1 else "1") + ", or none")
    return "".join("\n\n" + x for x in out)
DOOR = re.compile(r"^[ \t]*=== ?(need more|cannot do|question for the owner|answer to the request|options used)[ \t]*(?::[ \t]*(.*?))?[ \t]*===[ \t]*$", re.M | re.I)
WORK = re.compile(r"^[ \t]*=== ?[a-z][a-z0-9_]*(?: ?: ?change)? ?===[ \t]*$|^\s*(?:```\w*\s*)?\{\s*\"(?:issues|feedback)\"", re.M)
plain = lambda t: re.sub(r"[^a-z0-9]", "", str(t or "").lower())
def doors(job, answer):
    """what it wrote besides its work -> (the rest of the answer, what it asks, its answer to who asked, {rule: was it used})"""
    M = list(DOOR.finditer(answer))
    if not M: return answer, [], "", {}
    ends = sorted([m.start() for m in M] + [m.start() for m in WORK.finditer(answer)] + [len(answer)]); rest, at, asks, reply, used = "", 0, [], "", {}; Q = job.run.Q
    for m in M:
        end = next(e for e in ends if e >= m.end()); rest += answer[at:m.start()]; at = end; t = bare(answer[m.end():end]); what, name = m[1].lower(), (m[2] or "").strip()
        if what == "answer to the request": reply = t; continue
        if what == "options used":
            L = options(job.agent, notes_here(job.run)); N = {int(x) for x in re.findall(r"\d+", t)}
            if N or re.search(r"\bnone\b", t, re.I): used = {x["text"]: k in N for k, x in enumerate(L, 1)}
            continue
        if what == "question for the owner":
            if not job.questions_left: raise BadAnswer("you cannot ask the owner again now: decide it yourself and give your work")
            g = re.search(r"^[ \t*]*My guess:?[ \t*]*(.*)$", t, re.M | re.I); body = t[:g.start()] + t[g.end():] if g else t; C = [c.strip() for c in re.findall(r"^[ \t]*(?:[-*\u2022]|\d+[.)])[ \t]+(.+)$", body, re.M)]; q = "\n".join(l for l in body.splitlines() if not re.match(r"[ \t]*(?:[-*\u2022]|\d+[.)])[ \t]+", l)).strip()
            if not q or not 2 <= len(C) <= 4: raise BadAnswer("a question to the owner needs its words and 2 to 4 choices, each on a line that starts with -")
            guess = g[1].strip() if g else ""; k = plain(guess); guess = next((c for c in C if k and plain(c) == k), None) or next((c for c in C if len(k) > 3 and (plain(c).startswith(k) or k.startswith(plain(c)))), None) or (C[int(guess) - 1] if guess.isdigit() and 0 < int(guess) <= len(C) else guess)
            if re.match(r"(not now|none|no guess)\b", guess, re.I): guess = ""
            asks.append({"what": "question", "text": q, "choices": C, "guess": guess, "name": next((x["name"] for x in job.agent.get("questions") or [] if plain(x["name"]) == plain(name)), "")}); continue
        if not job.asks_left: raise BadAnswer("you cannot ask for more now: do it with what you have, and give your work")
        on = next((i for i in job.may_ask if plain(name) in (plain(i), plain(Q[i]["name"]))), None)
        if not on: raise BadAnswer(f"\"{name}\" is not something you can ask about; you can ask about: {', '.join(job.may_ask) or 'nothing'}")
        o = re.search(r"^[ \t*]*I offer:?[ \t*]*", t, re.M | re.I)
        if not t: raise BadAnswer("say what is missing or what cannot be done")
        asks.append({"what": "more" if what == "need more" else "change", "on": on, "text": (t[:o.start()] if o else t).strip(), "offer": t[o.end():].strip() if o else ""})
    return rest + answer[at:], asks, reply, used
def stops(asks): return any(x["what"] != "question" or not x["guess"] for x in asks)
def the_form(job, back=()):
    Q, T = job.run.Q, work_of(job); first = not job.mode or anew(job); name = lambda g: f"=== {g} ===   ({Q[g]['name']}{': ' + Q[g]['about'] if Q[g].get('about') else ''}{'. ' + hands.names_file(Q[g]) if hands.of(job.agent) else ''})"
    if judging(job):
        A = job.run.A; many = [i for i in back if len(A[i]["steps"]) > 1 or len(G := A[i]["steps"][0]["gives"]) > 1 and any((job.run.R.get(g) or {}).get("stands") for g in G)]; things = lambda i: "; its things: " + ", ".join(g for s in A[i]["steps"] for g in s["gives"]) if i in many else ""
        who = "; the agent is one of: " + ", ".join(f"{i} ({A[i]['name']}{things(i)})" for i in back) if back else ""
        crews = crews_in(job.run, back); who += pieces_told(job.run, crews) if crews else ""
        js = "{\"issues\": [{" + ("\"agent\": \"<id>\", " if back else "") + ("\"pieces\": [\"<a piece of a crew's work that must be done again>\"], " if crews else "") + ("\"thing\": \"<which of its things is wrong, or null>\", " if many else "") + "\"item\": \"<the thing in the video, if you know it>\", \"at\": <second of the video or null>, \"problem\": \"one sentence\", \"fix\": \"exactly what to change\"}], \"feedback\": \"a few plain sentences for the owner\"}" + who + ". No problem: an empty list."
        if not T: return "Answer with JSON only: " + js
        L = "\n".join(name(g) for g in T); again = all(job.earlier(g) for g in T) and not anew(job)
        return (f"Answer in two parts. First your own work, {'only what has to change of it' if again else 'each thing whole'}, under its marker line:\n{L}\n" + ("What you do not name stays as it is.\n" if again else "")
                + f"Then what you found, as JSON in this form and nothing after it:\n=== {FOUND} ===\n{js}" + ("\nIf you send work back and cannot do your own work before it is corrected, leave your own work out: you are asked again when it has come back." if back and not again else ""))
    if not T: return "When you are done, answer in at most 5 short lines: what you did, and what you are unsure about."
    if first: return f"Answer with exactly {'these, each whole and each under its own marker line' if len(T) > 1 else 'this, whole, under its marker line'}, and nothing else:\n" + "\n".join(name(g) for g in T)
    return ("Keep your work: give only what has to change, and nothing else. For each one that changes, either the whole of it under its marker line:\n" + "\n".join(name(g) for g in T)
            + f"\nor, when only a few places change, only those places:\n=== {T[0]}: change ===\n<<<<\nthe words as they are now, copied exactly, enough of them to be there only once\n====\nthe words as they shall be\n>>>>\n(as many blocks as there are places)\nWhat you do not name stays word for word as it is. If nothing has to change, answer: === nothing ===")
def anew(job):
    """an agent with fresh eyes (its skill says fresh) looks as if for the first time, also when it looks again; what is asked of its own work (a note, a fault sent back, a request) it does like any other"""
    return bool(job.agent.get("fresh")) and job.mode in ("", "adjust") and not any(getattr(job, k, None) for k in ("problems", "decided", "follow", "requests"))
def whom(job): return job.run.may_get_back(job.agent) if job.agent["finds"] == "send_back" and judging(job) or job.passes else ()
def message(job, seen, tools):
    """-> (text, pictures). seen: {resource id: version} this very agent knows already from its open conversation; None = a new one"""
    import flow_tools as T
    run, a, Q = job.run, job.agent, job.run.Q; text, pics = [], []; skip = {g["instead"] for g in a["gets"] if g.get("instead")} | set(x for g in a["gets"] for x in g.get("instead_of") or []); fresh = seen is None; seen = seen or {}
    if fresh: text += own_things(a, skip) + T.shelf_told(job) + (hands.told(job) if hands.of(a) else []); import flow_grow; text += flow_grow.told(job)      # what the finished videos of the project taught for this job
    mine = [g for s in a["steps"][:job.n] for g in s["gives"]]; few = T.trimmed(job) or {}; cut = lambda x, c: {**c, "text": few[x]} if x in few else c
    for x in job.used:
        c = job.read(x); new = seen.get(x) != job.used[x]
        if x in skip or not (new or x == job.step["after"]): continue
        if job.answers and new and seen.get(x) and not a.get("fresh") and (d := diff((run.load_content(x, seen[x]) or {"text": ""})["text"], c["text"])): text.append(f"WHAT CHANGED IN {Q[x]['name'].upper()} SINCE YOU READ IT\n{d}"); continue      # it goes on in the middle of its work: the rest it knows
        text.append(("YOU MADE THIS IN AN EARLIER STEP\n" if x in mine else "") + told(Q[x], cut(x, c)) if x != job.step["after"] else "THE OWNER APPROVED THIS. NOT ONE WORD OF IT MAY CHANGE\n" + told(Q[x], c))
    if L := [Q[x]["name"] for x in run.needs(job.key) if x in (a.get("later") or ()) and x not in job.used]: text.append("NOT THERE YET: " + ", ".join(L) + ". It is being made at this moment, and you do not wait for it. Begin now with what you have, the plan and its seconds, and do all of your work that can be done without it, as far as it goes. What it will decide, set by the plan and say in your log that it is set by the plan. When it is there, you get it in this same talk and fit your work to it.")
    for g in a["gets"]:                                                        # what code puts together for it; "live": the video as it is now, told anew each time
        if g.get("step") not in (None, job.n) or not (fresh or g.get("live") or any(x in job.used and seen.get(x) != job.used[x] for x in [g.get("instead"), *(g.get("instead_of") or [])])): continue
        v = T.get(g["give"], job)
        if isinstance(v, tuple): text.append(v[0]); pics += v[1]
        elif isinstance(v, list): pics += v
        elif v: text.append(v)
    t, p = seen_by(job, seen); text += t; pics += p
    text += decided(job, seen) + standing(job)
    before = T.before(job)
    if before: text.append("WHAT CODE DID AND FOUND BEFORE YOU\n" + before)
    if (job.mode or job.again) and not anew(job):
        for g in job.gives:
            c = job.earlier(g)
            if c and c["text"].strip() and (Q[g]["kind"] != "change" or "log" not in [Q[x]["kind"] for x in job.gives]): text.append(f"YOUR EARLIER WORK: {Q[g]['name']} (as it is now)\n" + T.earlier(job, g, cut(g, c)) + ("\nFiles: " + ", ".join(c["files"]) if c.get("files") and hands.of(a) else ""))
    if job.mode and not a.get("fresh"):
        for x in job.used:
            o = job.was(x)
            if o: d = diff(o["text"], job.read(x)["text"]); text.append(f"WHAT CHANGED IN {Q[x]['name'].upper()}\n" + (d or "Nearly all of it is new: read it as it is now."))
    if fresh and (h := run.maker.half_told(job)): text.append(h)
    if getattr(job, "goes_on", False) and not job.mode and not job.again and not job.answers: text.append("YOU WERE BROKEN OFF IN THE MIDDLE OF THIS JOB (the app was closed, or it was stopped). This talk and your folder hold what you did until then. Go on from there; do nothing twice. Programs you had started are not running any more.")
    if job.missing: text.append("NEW: you are asked for this too now: " + ", ".join(Q[g]["name"] for g in job.missing if g in Q))
    if job.problems: text.append("A REVIEWER SENT YOUR WORK BACK. CORRECT EXACTLY THESE\n" + "\n".join("- " + (f"at {p['at']} s: " if p.get("at") is not None else "") + (f"{p['item']}: " if p.get("item") else "") + str(p["problem"]) + (f" What to do: {p['fix']}" if p.get("fix") else "") + (" (It may be about another step of your work, which is asked too: then change nothing here.)" if p.get("shared") else "") for p in job.problems))
    if job.left and not anew(job): text.append(unmended(job))
    text += asked_of_it(job)
    if job.notes: text.append("THE OWNER'S NOTE (for this video)\n" + "\n".join(f"- on {Q[x['on']]['name']}" + (f", at {clock(x['at'])} ({x['at']} s of the video)" if x.get("at") is not None else "") + f": {x['text']}" for x in job.notes))
    todo = f"YOUR JOB NOW: {'; '.join(job.step['works']) or 'your step'}."
    if job.passes: todo = "YOUR JOB NOW: the owner wrote a note on what you looked at. You change nothing yourself. Say whose work each note is about: one issue for each, with that agent, the second, the owner's wish in \"problem\" and exactly what to change in \"fix\"."
    elif job.mode == "note": todo += " Your work is done already. Change only what the owner's note touches."
    elif job.mode == "request": todo += " Your work is done already. Keep it word for word, and change only what the request above needs."
    elif job.mode == "adjust" and not anew(job): todo += " Your work is done already. Keep it, and change only what follows from " + ("what was sent back" if job.problems else "the owner's decision" if job.decided else "what changed above") + "."
    elif job.again: todo += " The owner wants this done once more from the start; your earlier work is above" + (" and its things are still in the video: take out what you replace." if "edit" in tools else ".")
    if "edit" in tools: todo += " You work on the video itself, with the tool edit. Touch only what is yours: the voice, the timing and other agents' things stay as they are."
    if job.answers: text += [f"WHAT YOU HAD WHEN YOU STOPPED TO ASK\n{job.draft}"] * bool(job.draft and fresh) + ["WHAT YOU ASKED, AND THE ANSWER\n" + answers(job, seen)]; todo += " You had stopped to ask; the answer is above. Go on with it now."
    if job.step["after"] and not job.mode and job.step["after"] in run.r["off"]: todo += f" {Q[job.step['after']]['name']} stands as it is: now comes only what follows it."
    elif job.step["after"] and not job.mode: todo += f" The owner has approved {Q[job.step['after']]['name']}: now comes only what follows it."
    if few.get("?say"): todo += " " + few["?say"]
    return "\n\n".join(text + [todo + "\n" + form(job, whom(job))]), pics

def seen_by(job, seen):
    """what an agent reads and shall SEE (its skill: sees): the pictures of these resources; when it looks again, only those that are new -> (words, pictures)"""
    import flow_tools as T
    text, pics = [], []
    for x in job.agent.get("sees") or []:
        if x not in job.used or seen.get(x) == job.used[x] or job.run.maker.spec is not None or job.mode and not job.agent.get("fresh") and job.before.get(x) == job.used[x]: continue      # asked again, and these are the same pictures as the time before: not looked at and not paid again
        o = None if job.agent.get("fresh") else job.was(x); F = [f for f in job.read(x).get("files") or [] if not o or f not in (o.get("files") or [])]
        if not F: continue
        P = [T.pictures([f], job) for f in F]; text.append(f"PICTURES OF {job.run.Q[x]['name'].upper()}, {'only the new ones, ' if o else ''}in this order: " + ", ".join(os.path.basename(f) + (f" ({len(p)} pictures)" if len(p) > 1 else "") for f, p in zip(F, P))); pics += [y for p in P for y in p]
    return text, pics
def answers(job, seen=None):
    L = job.answers[(seen or {}).get("?answers", 0):] or job.answers; Q = job.run.Q; name = lambda x: Q[x["on"]]["name"] if x["on"] in Q else x["on"]
    return "\n".join(f"- You asked the owner: {x['text']}\n  He decided: {x['answer']}" if x["what"] == "question" else f"- About {name(x)}: {x['text']}\n  " + (f"It was done: {x['answer']}. {name(x)} is new, read what changed in it." if x["ok"] else f"It was not done: {x['answer']}. Do your work with what there is.") for x in L)
def decided(job, seen=None):
    """the decisions of this video, for everybody who works after them; and to who judges, the guesses nobody has confirmed"""
    D = [x for x in job.run.r["questions"] if x["state"] == "answered"]; G = [x for x in job.run.r["questions"] if x["state"] == "guess"] if job.agent["finds"] else []; k = (len(D), len(G)); out = []
    if seen is not None and seen.get("?decided") == k: return []
    if D: out.append("DECISIONS OF THIS VIDEO. The owner decided this. Keep to it. No reviewer may ask for the opposite\n" + "\n".join(f"- {x['text']} -> {x['answer']}" for x in D))
    if G: out.append("OPEN GUESSES: agents went on with these, and the owner has not answered yet. Name them in your feedback; a guess is not a fault\n" + "\n".join(f"- {job.run.split(x['step'])[0]['name']}: {x['text']} -> guessed: {x['guess']}" for x in G))
    return out
def standing(job):
    """his notes of this video that he has approved the work of: they go on counting for who made it and for who judges it. Fresh eyes are not told: a note says what was there before"""
    if job.agent.get("fresh"): return []
    Q, me = job.run.Q, job.agent["finds"]; N = [x for x in job.run.r["notes"] if x.get("yes") and x["on"] in Q and (me or x["on"] in job.gives)]
    if not N: return []
    return [("THE OWNER'S NOTES THAT ARE DONE AND APPROVED. What came of them stands, whoever asks for the opposite" + (". Never ask for the opposite of what he wrote. Any other fault you still see: name it; it goes back, and he is asked again before what changed goes on" if me else "; only his own newer note goes before them")) + "\n" + "\n".join(f"- on {Q[x['on']]['name']}: {x['text']}" for x in N)]
def asked_of_it(job):
    Q, out = job.run.Q, []; R = [x for x in job.run.r["requests"] if x["id"] in job.requests]; who = lambda x: job.run.split(x["step"])[0]["name"]; of = lambda x: Q[x["src"]]["name"] + (f" (it reads {Q[x['on']]['name']}, which code makes from it)" if x["src"] != x["on"] else "")
    if (L := [x for x in R if x["kind"] == "more"]): out.append("ANOTHER AGENT NEEDS ONE MORE THING. Nothing you made is wrong. Add it where it belongs and leave every line that is there as it is, word for word. When you cannot give it, say so\n" + "\n".join(f"- {who(x)}, of {of(x)}: {x['text']}" for x in L))
    if (L := [x for x in R if x["kind"] == "change"]): out.append("ANOTHER AGENT CANNOT DO A PIECE AS YOU GAVE IT. Take what it offers, or give that piece another way; change nothing else\n" + "\n".join(f"- {who(x)}, about {of(x)}: {x['text']}" + (f" It offers: {x['offer']}" if x["offer"] else "") for x in L))
    if job.decided: out.append("THE OWNER DECIDED OTHERWISE THAN YOU GUESSED. Change only what his answer touches\n" + "\n".join(f"- {x['question']}\n  You guessed: {x['guess']}. He decided: {x['answer']}" for x in job.decided))
    return out
def unmended(job): return "YOU SENT THIS BACK AND IT CAME BACK UNCHANGED. Name again what must still be corrected, and let go what you accept\n" + "\n".join(f"- {x['who']}: {x['problem']}" + (f" It said: {x['said']}" if x.get("said") else "") for x in job.left)

# ---------- what it answers ----------
class BadAnswer(ValueError): pass
class BadAddress(BadAnswer): """a fault for a crew that names none of its pieces, or one that is not there"""
def bare(t): return re.sub(r"^\s*```\w*\s*\n|\n\s*```\s*$", "", t.strip()).strip()
def patched(old, block):
    P = re.findall(r"^<<<<[^\n]*\n(.*?)\n====[^\n]*\n(.*?)\n?>>>>", block, re.M | re.S)
    if not P: raise BadAnswer("a change needs its blocks: <<<<, the words as they are, ====, the new words, >>>>")
    for a, b in P:
        n = old.count(a)
        if n != 1: raise BadAnswer(f"these words are there {n} times, not once: \"{a[:120]}\"")
        old = old.replace(a, b)
    return old
def parse(job, answer):
    """-> {resource id: text} of what it gave"""
    T, out = work_of(job), {}; M = list(MARK.finditer(answer))
    if not T: return out
    if any(m[1] == "nothing" for m in M) or (job.mode and not anew(job) and re.match(r"\W*nothing\b.{0,40}$", bare(answer), re.I | re.S)): return out
    if not M:
        if len(T) == 1 and (not job.mode or anew(job)) and bare(answer) and "<<<<" not in answer: return {T[0]: bare(answer)}
        raise BadAnswer("no marker line was found (=== <name> ===)")
    out = blocks(job, answer, T, M); lack = lacks(job, out)
    if lack: raise BadAnswer("missing: " + ", ".join(lack))
    return {g: t for g, t in out.items() if t.strip()}
def lacks(job, out): return [g for g in work_of(job) if not out.get(g, "").strip() and not (job.earlier(g) or {}).get("text")]
def blocks(job, answer, T, M):
    out = {}
    for m, n in zip(M, M[1:] + [None]):
        t = answer[m.end():n.start() if n else len(answer)]
        if m[1] not in T: continue
        if m[2]:
            c = {"text": out[m[1]]} if m[1] in out else job.earlier(m[1])
            if not c: raise BadAnswer(f"{m[1]} is not there yet, so it is needed whole")
            out[m[1]] = patched(c["text"], t)
        else: out[m[1]] = bare(t)
    return out
def read(job, answer, strict=False):
    """-> ({resource id: text}, the faults it found, its words for the owner). strict: a fault that does not say which pieces of a crew's work it is for goes back to the reviewer"""
    if not judging(job): return parse(job, answer), [], ""
    T, W = texts_of(job), work_of(job); mine = {}
    if W:                                                                      # its own work, then the faults
        at = next((m for m in MARK.finditer(answer) if m[1] == FOUND), None) or re.search(r'(?:```\w*\s*)?\{\s*"(?:issues|feedback)"', answer); words, answer = (answer[:at.start()], answer[at.start():]) if at else (answer, ""); M = list(MARK.finditer(words))
        mine = blocks(job, words, W, M) if M else {W[0]: bare(words)} if len(W) == 1 and bare(words) and (anew(job) or not job.earlier(W[0])) else {}; mine = {g: t for g, t in mine.items() if t.strip()}
    issues, said = issues_of(answer) if not W or "{" in answer or not mine else ([], ""); addressed(job, issues, strict); lack = lacks(job, mine)
    if lack and not job.run.sends(job.agent, issues): raise BadAnswer(f"missing: {', '.join(lack)}. Nothing goes back to anybody now, so your own work is needed whole")
    return {**{g: readable(issues, said) for g in T if g not in W and not own_words(job.run.Q[g])}, **mine}, issues, said
def issues_of(text):
    m = re.search(r"\{.*\}", text or "", re.S)
    try: d = json.loads(m[0]) if m else None
    except ValueError: d = None
    if not isinstance(d, dict) or not isinstance(d.get("issues"), list): raise BadAnswer("the answer is not the JSON that was asked for")
    return [x for x in d["issues"] if isinstance(x, dict) and x.get("problem")], str(d.get("feedback") or "")

# ---------- which pieces of a crew's work a remark is for: a field of the remark, never a word in its text ----------
def plain_name(t): return " ".join(str(int(x)) if x.isdecimal() else x for x in re.findall(r"[^\W\d_]+|\d+", str(t).lower()))
def short(h): m = re.match(r"[^\W\d]+(?: [^\W\d]+)?[ ]?\d+(?![^\W_]|\.\d)", h); return [m[0]] if m else []
def names_of(U):
    """the pieces of a crew's work -> [{"ids": the names a remark may use, "also": other ways to say it, "hint": its first words, when it has no name}]"""
    P, count = [], {}
    for k, (name, text, files) in enumerate(U, 1):
        if files: L = [[os.path.basename(files[0])]]; also = {f"part {k}", name.split(" = ")[0], os.path.splitext(L[0][0])[0]}
        else:
            H = re.findall(r"^(#+)[ \t]+(.+?)[ \t]*$", text, re.M); L = [[*short(h), h] for lev, h in H if lev == H[0][0]]; also = {f"part {k}", *(h for x in L for h in x)}      # "Shot 7 | 3:thousands" is called Shot 7
        P.append((k, L, also, re.sub(r"\s+", " ", re.sub(r"\APART \d+ OF \d+\n", "", text)).strip()[:50]))
        for x in {plain_name(h) for h in sum(L, [])}: count[x] = count.get(x, 0) + 1
    out = []
    for k, L, also, hint in P:
        ids = [i for i in (next((h for h in x if plain_name(h) and count[plain_name(h)] == 1), None) for x in L) if i]; own = f"part {k}" if f"part {k}" not in count else f"piece {k}"
        n = {m[1] for x in L for h in x[:1] if (m := re.search(r"(\d+)$", plain_name(os.path.splitext(h)[0])))}; out.append({"ids": ids or [own], "also": {plain_name(x) for x in also} | {str(k)} | n, "hint": "" if ids else hint})
    return out
def find_pieces(P, refs):
    """-> ({number of the piece from 0: its name}, what names no piece, or more than one)"""
    hit, bad = {}, []; own = {plain_name(i): (k, i) for k, p in enumerate(P) for i in p["ids"]}
    for x in refs:
        n = plain_name(x); L = [own[n]] if n in own and not n.isdecimal() else [(k, p["ids"][0]) for k, p in enumerate(P) if n in p["also"]]
        if n and len(L) == 1: hit[L[0][0]] = L[0][1]
        else: bad.append(str(x))
    return hit, bad
def refs_of(v):
    """the field as it was written -> "all", or a list of names"""
    L = [str(x).strip() for x in (v if isinstance(v, list) else [v]) if isinstance(x, (str, int)) and not isinstance(x, bool) and str(x).strip()]; return "all" if len(L) == 1 and L[0].lower() == "all" else L
def address(S, v):
    """S: the pieces of each step a remark can go to -> ("all" or the names of the pieces, what is no piece)"""
    refs = refs_of(v)
    if refs == "all": return "all", []
    if len(refs) == 1 and re.search(r"[,;]", refs[0]) and all(find_pieces(P, refs)[1] for P in S): refs = [x.strip() for x in re.split(r"[,;]", refs[0]) if x.strip()]
    F = [find_pieces(P, refs) for P in S]; return list(dict.fromkeys(i for hit, _ in F for i in hit.values())), [x for x in refs if all(x in bad for _, bad in F)]
def crews_in(run, among):
    """of these agents, the crews whose work is in more than one piece -> {agent id: [the pieces of each of its steps]}"""
    out = {}
    for i in among:
        S = [run.pieces(f"{i}.{n}") for n in range(len(run.A[i]["steps"]))]
        if any(len(P) > 1 for P in S): out[i] = [P for P in S if P]
    return out
def list_of(S): return ", ".join(dict.fromkeys(i + (f" ({p['hint']}...)" if p["hint"] else "") for P in S for p in P for i in p["ids"]))
def pieces_told(run, crews):
    return "".join(f". The work of {i} is in pieces, each made by a helper of its own: {list_of(S)}" for i, S in crews.items()) + ". A problem of such work must name in \"pieces\" exactly the pieces that must be done again, by these names (\"pieces\": \"all\" only when truly every one must be done again); only this field decides who works again, never the words of the problem"
def addressed(job, issues, strict):
    """puts the field "pieces" of each fault right: "all", or the names of pieces that are there; none when it says none. strict: then the reviewer is asked, once"""
    run, back, wrong = job.run, whom(job), []; crews = crews_in(run, back) if back and issues else {}
    for x in issues:
        with run.lock: i = run.who(x.get("agent"), back); K = run.steps_for(i, x) if i in crews else []; goes = K and (job.passes or any(run.routes(job.agent, [{**x, "pieces": "all"}])[0]))
        S = [P for P in map(run.pieces, K) if P]; v = x.pop("pieces", None); x.pop("astray", None)
        if not any(len(P) > 1 for P in S): continue
        to, bad = address(S, v)
        if to: x["pieces"] = to
        if bad: x["astray"] = bad
        if goes and (bad or not to): wrong.append(f"the problem \"{str(x['problem'])[:80]}\" " + (f"names {', '.join(bad)} in \"pieces\", which is no single piece of the work of {i}" if bad else f"does not say in \"pieces\" which pieces of the work of {i} must be done again") + f". Its pieces are: {list_of(S)}")
    if strict and wrong: raise BadAddress("; ".join(wrong))

# ---------- free checks: an agent without a model ----------
class StandIn:
    """answers from the file of FLOW_STAND_IN: {"<agent>.<n>[:note|:adjust|:again]" or "<agent>": answer or [answers one after the other]}; an answer is a text, or
    {"text", "edit": [calls], "fail": why, "cost": dollars it takes beside the cent every answer takes}. What the file does not name is made up from the names of the things it gives"""
    used = {}
    made = []                                                                  # every conversation a free check opened: (step, what it would have been started with)
    def __init__(self, job, spec, piece=""): self.job, self.spec, self.worth, self.use, self.piece = job, spec, 0.0, {}, piece
    def ask(self, text, pics=()):
        job = self.job; t0 = time.time(); self.worth += 0.01; stop = float(os.environ.get("FLOW_STAND_IN_WAIT") or 0)
        while time.time() - t0 < stop: job.check(); job.tell("Works", (time.time() - t0) / stop); time.sleep(0.05)
        a = self.of(job, self.spec, getattr(self, "names", None))
        if isinstance(a, dict):
            self.worth += float(a.get("cost") or 0)
            if a.get("fail"): raise RuntimeError(a["fail"])
            if a.get("edit"):
                ok, s = job.run.maker.edit(job.run, job.agent["id"], a["edit"], self.piece)
                if not ok: raise RuntimeError(f"stand-in edit: {s[:300]}")
            a = a.get("text")
        if a is not None: return a if isinstance(a, str) else json.dumps(a)
        if job.mode == "request": S = {x["src"] for x in job.run.r["requests"] if x["id"] in job.requests}; return "\n".join(f"=== {g} ===\n{(job.earlier(g) or {}).get('text', '')}\n(stand-in) one more line {uuid_()}" for g in work_of(job) if g in S) + "\n=== answer to the request ===\nIt is there now."
        T = [g for g in work_of(job) if job.mode != "note" or g in job.targets]; mine = "\n".join(f"=== {g} ===\n(stand-in) {job.run.Q[g]['name']}, {job.mode or 'first'} {uuid_()}" for g in T)
        if judging(job): return (mine + f"\n=== {FOUND} ===\n" if mine else "") + json.dumps({"issues": [], "feedback": "stand-in: nothing found"})
        return mine or "stand-in: done"
    @classmethod
    def of(cls, job, spec, names=None):
        pre = "test/" if job.run.d.get("testing") else job.run.title() + "/"      # an answer for one video only ("Count 3/writer.0"), or for a test of an agent ("test/writer.0"), comes before the one for every video
        for k in [p + k for k in names or (f"{job.key}:again" if job.again else "", f"{job.key}:{job.mode}", job.key if job.mode in ("", "adjust") else "", job.agent["id"] if not job.mode else "") if k for p in (pre, "")]:
            if k in spec:
                a = spec[k]
                if isinstance(a, list): n = cls.used[(id(job.run), k)] = cls.used.get((id(job.run), k), -1) + 1; a = a[min(n, len(a) - 1)]
                return a
    def close(self): pass
def uuid_(): import uuid; return uuid.uuid4().hex[:6]
def stand_in():
    f = os.environ.get("FLOW_STAND_IN")
    return json.load(open(f, encoding="utf-8")) if f else None

# ---------- the makers ----------
class Maker:
    """does the steps of one video's run. host: the app (worker(who, agent, heard), show(run), edit(run, calls, who), look)"""
    def __init__(self, host): self.host, self.open, self.guard, self.spec, self.bench = host, {}, threading.RLock(), stand_in(), None; self.parts = {}      # open: an agent's conversation that goes on {agent id: {"w", "seen"}}
    def __call__(self, job):
        import flow_tools as T, footage
        i = None if job.step.get("block") else job.step.get("tool") or (job.agent["tool"] if job.agent["kind"] != "one" else None); return footage.once(job, lambda: self.made(job), i, T.found("TOOLS", i, job.run) if i else None)      # what is known of a footage already is not worked out again
    def made(self, job):
        import flow_tools as T
        a = job.agent
        if job.step.get("block"): import flow_block; return flow_block.run(job, self)      # a subagent workflow inside this agent: cheap workers, code between them (engine/flow_block.py)
        tool = job.step.get("tool") or (a["tool"] if a["kind"] != "one" else None)
        if tool or a["kind"] == "tool":
            if self.spec is not None and tool not in self.spec.get("real", []): return self.fake(job)
            if not tool: raise Broke("no tool is chosen for this box; there are: " + ", ".join(T.TOOLS), True)
            if not T.found("TOOLS", tool, job.run): raise Broke(f"the app has no tool '{tool}'; there are: " + ", ".join(T.TOOLS), True)
            t = T.found("TOOLS", tool, job.run); T.unknown(job, True)
            if (job.notes or job.problems or job.requests or job.decided) and not (t.get("notes") and job.notes):
                if a["kind"] == "crew" and a["model"] and texts_of(job): return self.one(job)          # a crew's text that code put together: its model changes what the words touch
                if job.notes: return {"unread": "this is made by code, which cannot read a note. Write it on " + " or ".join(job.run.Q[x]["name"] for x in job.used)}
            return t["fn"](job, self)
        T.unknown(job)
        if not hands.of(a) and any(job.run.Q[g]["kind"] == "sound" for g in job.gives if g in job.run.Q): raise Broke("a sound is never made by a model: let the Voice maker give it, or a resource of the skill", True)
        if a["kind"] == "crew" or a.get("named_in") in job.used: return self.crew(job)      # named in a plan: once for each moment, like a crew
        import flow_grow; return T.then(job, flow_grow.work(job, self), self)      # one model: as always, or by small workers once the project has learnt the job (engine/flow_grow.py); then code finishes it, when the step says so
    def hears(self, a, n, Q, faults=False):
        """can words change what this step gives? faults: a reviewer's words, which only a tool reads that says so"""
        import flow_tools as T
        s = a["steps"][n]; tool = s.get("tool") or (a["tool"] if a["kind"] != "one" else None)
        if not tool and a["kind"] != "tool" or a["kind"] == "crew" and a["model"] and any(Q[g]["kind"] not in BY_CODE for g in s["gives"] if g in Q): return True
        return bool((T.found("TOOLS", tool, getattr(self, "project", str)()) or {}).get("faults" if faults else "notes"))
    def pieces(self, run, k):
        """the pieces a crew's step gave out, as they were when it worked; [] when it is no crew, or code put its work together"""
        a, n = run.split(k); s = run.S.get(k) or {}
        if a["kind"] != "crew" and not a.get("named_in") or a["steps"][n].get("tool") or a["tool"]: return []
        used = s.get("used") or {x: run.R[x]["v"] for x in run.needs(k)}; mark = json.dumps([used, a["crew"], a["reads"], a.get("named_in")], sort_keys=True, default=str); had = self.parts.get((run.folder, k))
        if not had or had[0] != mark: j = types.SimpleNamespace(run=run, agent=a, used=used, reads=FS.reads_of(a, n), read=lambda x: run.load_content(x, used.get(x) or 0) or content(none=True)); had = self.parts[(run.folder, k)] = (mark, names_of(self.units(j)))
        return had[1]
    def fake(self, job):
        """a tool in a free check"""
        a = StandIn(job, self.spec); t = a.ask(""); job.spend(a.worth); d = {}
        for m, n in zip(M := list(MARK.finditer(t)), M[1:] + [None]): d[m[1]] = bare(t[m.end():n.start() if n else len(t)])
        return {g: content(d.get(g) or f"(stand-in) {job.run.Q[g]['name']} {uuid_()}") for g in job.gives if job.mode != "note" or g in job.targets}
    # ---------- the video ----------
    def tools_of(self, job):
        """what it may use: the video itself when it gives a change (or makes the video), the eyes when it looks at one"""
        a, Q = job.agent, job.run.Q; K = [Q[g]["kind"] for g in job.gives]
        if hands.of(a): return list(hands.OWN)
        if "change" in K or ("video" in K and not a["finds"]): return ["edit", "look"]
        if a["tools"] is not None: return [t for t in a["tools"] if t == "look"]
        return ["look"] if "video" in K or any(Q[x]["kind"] in ("video", "change") and self.has_picture(job.run) for x in job.reads) else []
    def has_picture(self, run): s = self.host.show(run); return bool(s and s.plan)
    def edit(self, run, aid, calls, piece=""):
        """an agent changes the video (its tool edit): only while it works and only when its step gives a change. What it did goes into its log. piece: which one of a crew"""
        with run.lock:
            j = next((j for j in run.jobs.values() if j.agent["id"] == aid and not j.halt.is_set()), None)
            if not j: raise PermissionError("this agent is not at work now")
            if "edit" not in self.tools_of(j): raise PermissionError("this agent does not change the video")
            name = j.agent["name"]
        calls, there = self.not_twice(run, j, piece, calls)
        if there and not calls: return True, there
        ok, s, items = self.host.edit(run, calls, name)
        if ok and items: self.keep(run, aid, items); self.keep_half(run, j, piece, calls, items)
        if there: s = f"{there}\n{s}"
        if not ok:                                                             # kept with the step, short: he and the learner can see where it struggled
            with run.lock:
                st = run.S.get(j.key)
                if st is not None: st["refused"] = (st.get("refused") or [])[1 - REFUSED:] + [{"do": doing(calls), "why": " ".join(str(s).split())[:300], "at": round(time.time(), 2)}]; st["refusals"] = st.get("refusals", 0) + 1
        if self.bench: self.bench.logged(f"Crew: {name}", calls, ok)
        return ok, s
    def keep(self, run, aid, items):
        """items: {id: added | changed | removed, ...} of one edit -> what this agent has done to the video, over all its rounds"""
        with run.lock:
            t = run.d.setdefault("touched", {}).setdefault(aid, {}); new = run.d.setdefault("edits", {}); new[aid] = new.get(aid, 0) + 1
            for i, did in items.items():
                if did == "removed" and t.get(i) == "added": t.pop(i)
                elif did == "removed" or i not in t or t[i] == "removed": t[i] = did
    # ---------- the edits of a job that has not ended ----------
    def keep_half(self, run, j, piece, calls, items):
        """what the job at work has done to the video so far, in the file at once: when it is stopped, breaks or the app dies, the next one is told"""
        with run.lock:
            s = run.S.get(j.key)
            if s is None: return
            h = s.setdefault("half", {}).setdefault(piece, {"items": {}, "adds": []}); new = [i for i, did in items.items() if did == "added"]
            for i, did in items.items():
                if did == "removed" and h["items"].get(i) == "added": h["items"].pop(i)
                elif did == "removed" or h["items"].get(i) in (None, "removed"): h["items"][i] = did
            h["adds"] = [x for x in h["adds"] if any(i in h["items"] for i in x["ids"])] + [{"call": c, "ids": [c["id"]] if c.get("id") else new, "by": f"{j.id}.{j.attempt}"} for c in calls if isinstance(c, dict) and c.get("do") == "add" and new]
            run.save_soon(True)
    def half_done(self, run, key, piece=""):
        """-> {thing: added | changed | removed} of the unfinished job, as far as it is in the video now"""
        h = ((run.S.get(key) or {}).get("half") or {}).get(piece) or {}; s = self.host.show(run); have = s.dr.proj.items if s and s.plan else None
        return {i: did for i, did in (h.get("items") or {}).items() if have is None or (i in have) == (did != "removed")}
    def not_twice(self, run, j, piece, calls):
        """the same thing laid by the job before it was broken off is not laid again, whatever the agent makes of being told -> (the calls that are left, what it is answered)"""
        h = ((run.S.get(j.key) or {}).get("half") or {}).get(piece); by = f"{j.id}.{j.attempt}"
        if not h or not any(x["by"] != by for x in h["adds"]): return calls, ""
        there = self.half_done(run, j.key, piece); left, had = [], []
        with run.lock:
            for c in calls:
                x = next((x for x in h["adds"] if x["by"] != by and x["call"] == c and x["ids"] and all(i in there for i in x["ids"])), None)
                if x: x["by"] = by; had += x["ids"]
                else: left.append(c)
        return left, f"In the video already, from before you were broken off, so not laid again: {', '.join(dict.fromkeys(had))}." if had else ""
    def half_told(self, job, piece=""):
        t = self.half_done(job.run, job.key, piece)
        return "YOU WERE BROKEN OFF IN THE MIDDLE OF THIS JOB. What you had done to the video until then is still in it, as part of your work now; nothing was taken back:\n" + self.log(job.run, job.agent["id"], t) + "\nLay none of it again. Go on with what is missing, and change or take out only what is wrong." if t else ""
    def log(self, run, aid, t=None):
        """the log of an agent's changes, by code: every thing it added, changed or took out, with its seconds. t: only these"""
        t = (run.d.get("touched") or {}).get(aid) or {} if t is None else t; s = self.host.show(run); rows = []
        if s and s.plan:
            pr = s.dr.proj
            for i, did in t.items():
                if did == "removed": rows.append((1e9, f"- took out {i}")); continue
                if i not in pr.items: continue
                a, b = pr.span(i); it = pr.items[i]; on = pr.parent.get(i) or pr.track.get(i) or ""
                on = on["id"] if isinstance(on, dict) else on; what = it.get("text") or it.get("resource") or it.get("style") or ""; rows.append((a, f"- {a:.2f}-{b:.2f} s: {did} {i} ({it['kind']}{', ' + str(what)[:60] if what else ''}{', on ' + str(on) if on else ''})"))
            many = {}                                                          # a hundred captions are one line
            for i, did in t.items():
                if did != "removed" and i in pr.items: many.setdefault((did, pr.items[i]["kind"], re.match(r"[a-z]+_?", i)[0] if re.match(r"[a-z]+_?", i) else i), []).append(i)
            for (did, kind, first), I in many.items():
                if len(I) > 15: gone = tuple(f"- {pr.span(i)[0]:.2f}-{pr.span(i)[1]:.2f} s: {did} {i} (" for i in I); rows = [r for r in rows if not r[1].startswith(gone)] + [(min(pr.span(i)[0] for i in I), f"- {min(pr.span(i)[0] for i in I):.2f}-{max(pr.span(i)[1] for i in I):.2f} s: {did} {len(I)} things of the kind {kind}, by their names:\n{by_name_and_time(I, pr.span)}")]
        else: rows = [(0, f"- {did} {i}") for i, did in t.items()]
        return "\n".join(l for _, l in sorted(rows)) or "- nothing changed"
    def by_code(self, job, said=""):
        """the change, the log and the video an agent gives: what the project is now"""
        if hands.of(job.agent): return {}
        run, out = job.run, {}; aid = job.agent["id"]; show = self.host.show(run); at = None
        for g in job.gives:
            k = run.Q[g]["kind"]
            if k in ("change", "video", "log"):
                t = self.log(run, aid) if k != "video" or not job.agent["finds"] else ""
                if show and at is None:
                    from changes import History
                    h = History(show.dir); at = h.steps[h.at]["p"] if h.at >= 0 else ""
                n = (run.d.get("edits") or {}).get(aid, 0); out[g] = content(t + (f"\n{job.agent['name']}: {said.strip()}" if said.strip() and k != "video" else "") if k == "log" else t or said, [], {"edits": n, "project": at} if k == "video" else {"edits": n})
                old = job.earlier(g)
                if job.mode and old and k != "video" and (old.get("data") or {}).get("edits") == n: out.pop(g)      # it changed nothing this time
        return out
    # ---------- one model ----------
    def lean(self, a, tools):
        """is this agent's call the stripped one? Never with tools. answers_once says it; not said: a member of a crew (or a named moment) on Haiku"""
        v = a.get("answers_once")
        return not tools and (bool(v) if v is not None else a["model"] == "haiku" and (a["kind"] == "crew" or bool(a.get("named_in"))))
    def worker(self, job, tools, turns=None, prompt=None, who=None, piece="", model=None, cache=False):
        """-> a conversation with a model; the run can end it at once"""
        a = job.agent; job.check(); at = {"job": job, "w": None}                # it may go on in the agent's next step: then that one is told, and pays
        def heard(o):
            job = at["job"]
            if at["w"] is not None: self.settle(job, at["w"])                  # paid message by message: what it had used is counted also when it is stopped, and is in the file when the app dies
            if o.get("type") == "system" and o.get("subtype") == "init" and hands.of(a) and o.get("session_id") and not getattr(job, "learns", False):      # its talk is known by the app, so it can go on in it
                with job.run.lock: job.run.d.setdefault("talks", {})[a["id"]] = o["session_id"]; job.run.save_soon()
            if o.get("type") != "assistant" or job.halt.is_set(): return
            from chat import in_words
            for c in o["message"].get("content", []):
                if c.get("type") == "tool_use":
                    try: job.tell(in_words(c["name"], c.get("input") or {}) or "Works")
                    except Stopped: return
        d = {"id": a["id"], "title": a["name"], "model": model or a["model"] or "sonnet", "effort": a.get("effort") or "high", "tools": tools, "turns": turns or (60 if "edit" in tools else 12), "few": not tools, "prompt": prompt or system(a, job.run.d.get("skill"), notes_here(job.run))}
        if self.lean(a, tools): d.update(lean=True, bare=True, cache=cache, effort="low" if d["model"] == "haiku" else d["effort"])
        if hands.of(a): d["hands"] = {"project": job.run.d.get("skill"), "video": job.run.name, "folder": hands.folder(job.run, a["id"]), "talk": getattr(job, "goes_on", None), "helpers": hands.other(a)}
        if self.spec is not None: s = StandIn(job, self.spec, piece); s.d = d; StandIn.made.append((job.key, d)); return s
        w = at["w"] = self.host.worker(who or f"Flow {json.dumps([job.run.name, a['id'], *([piece] if piece else [])], ensure_ascii=False)}", d, heard); w.at = at; w.by = d["model"]; return w
    def plain(self, job, model, prompt, who, why, effort=None, cache=False):
        """a small worker of a block (engine/flow_block.py): the stripped call, on a model of its own, one question and no tools. In a free check the answers are those of "<agent>.<n>/<who>[:<why>]" """
        job.check()
        if self.spec is not None: w = StandIn(job, self.spec); w.names = [f"{job.key}/{who}:{why}", f"{job.key}/{who}"]
        else: w = self.host.worker(f"Block {json.dumps([job.run.name, job.agent['id'], who, why], ensure_ascii=False)}", {"id": job.agent["id"], "title": job.agent["name"], "model": model, "effort": "low" if effort == "still" else effort or ("low" if model == "haiku" else "medium"), "tools": [], "turns": 1, "prompt": prompt, "lean": True, "still": effort == "still", "cache": cache}, lambda o: None)      # cache: several calls share this long system part word for word, or the talk goes on for several questions
        w.by = model; return w
    def settle(self, job, w):
        """what it used since it was last asked goes to the step"""
        d = w.worth - getattr(w, "paid", 0.0); w.paid = w.worth
        if d: job.spend(d, getattr(w, "by", None))
        if hands.other(job.agent) and hasattr(w, "split"):
            was = getattr(w, "shown", {}); by = {}
            for m, x in w.split.items(): k = next((n for n in ("opus", "sonnet", "haiku") if n in m), m); by[k] = by.get(k, 0) + x - was.get(m, 0)
            w.shown = dict(w.split); job.split(by)
        supplier.noted(job, w)
    def talk(self, job, w, text, pics=()):
        """one question -> the answer; paid at once, kept beside the run"""
        if hasattr(w, "at"): w.at["job"] = job
        kill = w.close; job.procs.append(kill); d = os.path.join(job.run.folder, "Made", "asked"); os.makedirs(d, exist_ok=True)
        with self.guard:
            k = len(glob.glob(os.path.join(glob.escape(d), job.key + " *.txt"))) + 1
            try:
                with open(os.path.join(d, f"{job.key} {k:03d}{' ' + job.mode if job.mode else ''}.txt"), "w", encoding="utf-8") as h: h.write(text + (f"\n\n[{len(pics)} pictures]" if pics else ""))
            except OSError: pass
        before = w.worth
        try:
            while not ROOM.acquire(timeout=0.5): job.check()
            try: job.check(); return w.ask(text, pics)
            finally: ROOM.release()
        except RuntimeError as e:
            job.check()
            if isinstance(e, safe.LimitReached): raise                         # the other supplier's: it knows whose plan it is
            lim = safe.limit_in(str(e)) if safe.LIMIT.search(str(e)) else None
            if lim: raise lim
            raise
        finally:
            self.settle(job, w); job.procs.remove(kill)
            if hands.of(job.agent): hands.pays(job, hands.folder(job.run, job.agent["id"])); hands.asked(job.run, job.agent["id"])
            if self.spec is None: diary.note("flow job", video=job.run.name, skill=job.run.d.get("skill"), branch=job.run.d.get("branch"), step=job.key, mode=job.mode, model=getattr(w, "by", None) or job.agent["model"], worth=round(w.worth - before, 6), tokens=w.use)
    def shut(self, aid=None):
        with self.guard:
            for i in [aid] if aid else list(self.open):
                x = self.open.pop(i, None)
                if x: x["w"].close()
    def one(self, job):
        if not hands.of(job.agent) or self.spec is not None: return self.one_alone(job)
        with hands.alone(job): return self.one_alone(job)                      # two videos of a project never work in the same workshop at once
    def one_alone(self, job):
        import flow_tools as T
        run, a = job.run, job.agent; why = T.nothing(job)
        if why: return {**{g: content(why) for g in job.gives if not job.earlier(g)}, "said": why, **({"issues": []} if judging(job) else {})}
        prog = None
        if hands.of(a) and (not judging(job) or a.get("finds") == "tell_me"):     # what is always the same its own program does (a reviewer that only tells may have one too); does all fit, no model is called (engine/own_skill.py)
            import own_skill; r = own_skill.ran(job) if self.spec is None or os.environ.get("OWN_PROGRAMS") else None
            if r:
                got, prog = r
                if got is not None:
                    try:
                        out, found, told = read(job, got, True); no = hands.lacking(job, out)
                        if not no: return {**{g: hands.given(job, g, t) for g, t in out.items()}, "said": told or "Its own program did all of it.", "program": "did all of it", "by_program": True, **({"issues": found} if judging(job) else {})}
                    except (BadAnswer, Broke) as e: no = str(e)
                    prog += f"\nCode did not take its answer: {no}"
        tools = self.tools_of(job); mine = system(a, run.d.get("skill"), notes_here(run))
        with self.guard: s = self.open.get(a["id"])
        if s and (a.get("fresh") and not job.answers or not self.alive(s["w"]) or s["tools"] != tools or s["prompt"] != mine): self.shut(a["id"]); s = None
        if hands.of(a): mine += "\n\n" + hands.frame(job); job.goes_on = None if s or a.get("fresh") else hands.talk_of(run, a["id"])      # broken off, a note, an adjusting: it goes on in the talk it had
        text, pics = message(job, s["seen"] if s else None, tools)
        if prog: text = f"YOUR OWN PROGRAM WORKED BEFORE YOU, AND NOT ALL OF IT FITS. It wrote into {hands._p(os.path.join(hands.folder(run, a['id']), 'program'))} (answer.txt there, if it gave one). What it did, stands: do only what is missing, and give the whole answer.\nIt said:\n{prog}\n\n" + text
        long = 0 if hands.of(a) else len(mine)
        if not s:
            prompt = None
            if long > 24000: prompt = "Your instructions are the first part of the first message." + FRAME.format(name=a["name"], skill=run.d.get("skill")); text = "YOUR INSTRUCTIONS\n" + mine + "\n\n" + text      # Windows: a command line has an end
            small_ = self.mender(job); run.S[job.key]["by_mender"] = bool(small_); s = {"w": self.worker(job, tools, prompt=prompt, **({"model": small_} if small_ else {})), "seen": {}, "tools": tools, "prompt": mine}
            with self.guard: self.open[a["id"]] = s
        if isinstance(s["w"], StandIn): s["w"].job = job
        began = time.time()
        try:
            answer = self.talk(job, s["w"], text, pics); s["seen"].update({**job.used, "?answers": len(job.answers), "?decided": (sum(x["state"] == "answered" for x in run.r["questions"]), sum(x["state"] == "guess" for x in run.r["questions"]) if a["finds"] else 0)}); out, issues, said, besides = self.understood(job, s["w"], answer)
        except BaseException: self.shut(a["id"]); raise
        if stops(besides["asks"]): return besides                              # it waits for an answer, and its conversation with it
        if hands.of(a) and not isinstance(s["w"], StandIn) and (ask := hands.unlearned(job, began)):      # its notes for the next video: forgotten, they are asked for once; that they fail breaks nothing
            job.tell("Writes down what it learned")
            try: self.talk(job, s["w"], ask)
            except Broke as e: print("flow: no notes for the next video:", e, flush=True)
        rest = a["steps"][job.n + 1:]                                          # it stays open only while it will be asked again after the owner's yes
        if not rest or not rest[0]["after"]: self.shut(a["id"])
        res = {g: hands.given(job, g, t) if hands.of(a) else content(t, none=self.asks_nothing(run, g, t)) for g, t in out.items()}; res.update({g: content(readable(issues, said), data={"waiting": True}) for g in (lacks(job, out) if judging(job) else [])}); res.update(self.by_code(job, readable(issues, said) if judging(job) else "" if texts_of(job) else answer))
        res["said"] = said or ("" if texts_of(job) else answer)
        if judging(job): res["issues"] = issues
        if prog: res["program"] = prog[-600:]
        return {**res, **besides}
    def mender(self, job):
        """the cheaper model that may do this small correction, or None: the agent itself. Not when the last one was the cheaper model's and it came back"""
        import flow_tools as T
        m = job.agent.get("mender"); s = job.run.S.get(job.key) or {}; return m if m and (job.problems or job.notes) and not s.get("by_mender") and not self.tools_of(job) and T.trimmed(job) else None
    def alive(self, w): return isinstance(w, StandIn) or not hasattr(w, "p") or w.p.poll() is None
    def asks_nothing(self, run, g, t):
        from flow import is_none
        return any(q.get("asked_by") == g for q in run.Q.values()) and is_none(t)
    def understood(self, job, w, answer):
        """the answer in its parts; one that does not have the form, or that code finds wrong, goes back once"""
        import flow_tools as T
        asks, reply, used, strict = [], "", {}, True
        for k in (0, 1, 2):
            try:
                rest, asks, reply, used = doors(job, answer); bad = None
                if stops(asks): return {}, [], "", {"asks": asks, "draft": rest.strip()[:60000]}
                out, issues, said = ({}, [], "") if (reply or asks) and job.mode and not rest.strip() else read(job, rest, strict)
                if hands.of(job.agent) and (no := hands.lacking(job, out)): raise BadAnswer(no)
            except BadAddress as e: bad = str(e); strict = False               # asked once: after that it goes where it says, or nowhere, and he is told
            except BadAnswer as e: bad = str(e)
            if bad:
                if k == 2: raise Broke(f"its answer did not have the form that was asked for ({bad})")
                answer = self.talk(job, w, f"Your answer could not be read: {bad}. Give it again.\n" + form(job, whom(job))); continue
            out = T.merged(job, out)
            if out: import flow_grow; out = flow_grow.mended(job, out)          # what code can put right itself is not sent back to a model, which is paid for it
            wrong = T.check(job, out) if out and (k == 0 or k == 1 and not strict) else []
            if not wrong: break
            job.tell("Corrects what code found"); was = job.mode, job.earlier; full = dict(out); job.mode = job.mode or "adjust"; job.earlier = lambda g, o=was[1]: content(full[g]) if g in full else o(g)      # it changes what it has just written
            asked, new_ = job.problems, None
            try:
                job.problems = [{"problem": x} for x in wrong[:20]]
                if T.trimmed(job):                                             # only the pieces code found fault with, before a fresh pair of eyes: asked in the old talk, all of it is read and paid again
                    text, _ = message(job, None, []); new_ = self.worker(job, [], **({"model": job.agent["mender"]} if job.agent.get("mender") else {})); w = new_
                    if isinstance(w, StandIn): w.job = job
                    answer = self.talk(job, w, text)
                    if job.agent.get("mender"):                                # the cheaper model's try is looked at by code; what it leaves goes to the agent itself, once
                        try: now = {**full, **T.merged(job, read(job, doors(job, answer)[0])[0])}
                        except BadAnswer: now = full
                        rest_ = T.check(job, now)
                        if rest_ and len(rest_) > max(1, len(wrong) // 4):
                            full = now; job.earlier = lambda g, o=was[1]: content(full[g]) if g in full else o(g); job.problems = [{"problem": x} for x in rest_[:20]]; new_.close(); text, _ = message(job, None, []); w = new_ = self.worker(job, []); answer = self.talk(job, w, text)
                else: job.problems = asked; answer = self.talk(job, w, "Code looked at your answer. Correct exactly these:\n" + "\n".join(f"- {x}" for x in wrong[:20]) + "\n\n" + form(job, whom(job)))
                try: rest, _, r2, u2 = doors(job, answer); reply, used = r2 or reply, u2 or used; new, i2, s2 = read(job, rest); out = {**full, **new}; issues, said = (i2, s2) if i2 or s2 else (issues, said); out = {**full, **T.merged(job, new)}
                except BadAnswer as e: print("flow: the correction could not be read", e, flush=True); out = full
            finally:
                job.mode, job.earlier = was; job.problems = asked
                if new_: new_.close()
            break
        return T.finishing(job, out), issues, said, {"asks": asks, "reply": reply, "used": used}
    # ---------- a crew: the same small job given out ----------
    def units(self, job):
        """who gets what, by the crew's rule: one subagent per given file, per part, line or row of a text, or per whatever the rule names, when the headings of a text name it too
        -> [(name, text, files)]. job.shared: what everybody gets; job.why: what of the rule could not be followed, in plain words"""
        a, Q = job.agent, job.run.Q; p = a.get("named_in")
        if p in job.used:                                                      # one for each moment the leader's plan names it for, with that moment's lines only
            c = job.read(p); rows = [] if c.get("none") else plan_rows(c["text"])
            if rows is None: raise Broke(f"{Q[p]['name']} has no table of moment | agent | lines, so I cannot tell whether I am named", True)
            job.shared = "\n\n".join(told(Q[x], job.read(x)) for x in job.used if x != p and (job.read(x)["text"].strip() or job.read(x).get("files"))); job.why = ""
            return [(f"moment {m}", f"## Moment {m}\nTHE PLAN'S LINES FOR YOU AT THIS MOMENT\n" + "\n".join(f"- {l}" for l in L), []) for m, L in moments_for(rows, a).items()]
        crew = a["crew"] or {}; rule = f"{crew.get('rule', '')} {crew.get('size', '')}".lower(); C = [(x, job.read(x)) for x in job.used]; F = [(x, f) for x, c in C if x in job.reads for f in c.get("files") or []]; holds = {x for x, _ in F}; why = []
        W = [(x, c) for x, c in C if x not in holds and (c["text"].strip() or c.get("files"))]; cuts = [(x, c["text"].strip()) for x, c in W if x in job.reads and not c.get("none") and c["text"].strip()]; n, word = unit_of(rule); stem = word[:-1] if word.endswith("s") and len(word) > 3 else word
        def everybody(skip=(), files=False): return "\n\n".join(told(Q[x], c) for x, c in (C if files else W) if x not in skip and (c["text"].strip() or c.get("files")))
        job.shared, job.why = "", ""
        if F and not (stem in BY_SHAPE and cuts):                              # one subagent per given file
            if stem not in A_FILE and not any(stem and re.search(rf"(?<![a-z]){stem}", f"{Q[x]['name']} {x}", re.I) for x in holds): why.append(self.cannot(crew, stem, "so each file got one subagent"))
            job.shared = everybody(); job.why = " ".join(why); return [(f"{x}_{k} = {os.path.basename(f)}", f"{Q[x]['name']} {k} of {len(F)}: {os.path.basename(f)}", [f]) for k, (x, f) in enumerate(F, 1)]
        at, before, L = None, "", []
        if stem in BY_SHAPE:
            shape = in_lines if stem == "line" else in_rows if stem in BY_ROW else in_parts; tried = [(x, *shape(t)) for x, t in cuts]
            best = next((y for y in tried if len(y[2]) > 1 and stem != "line" and re.search(r"^##+ ", dict(cuts)[y[0]], re.M)), None) or next((y for y in tried if len(y[2]) > 1), None) or (tried[0] if tried else None)
            if best: at, before, L = best
            others = [y[0] for y in tried if y[0] != at and len(y[2]) > 1]
            if others: why.append(f"I read more than one text, so I gave out {Q[at]['name']} piece by piece; everybody got {', '.join(Q[x]['name'] for x in others)} whole.")
        elif stem:
            for x, t in cuts:
                before, L = by_name(t, stem)
                if L: at = x; break
            if not L:                                                          # no heading names it, but a whole list may be a list of them
                for x, t in cuts:
                    if re.search(rf"(?<![a-z]){stem}", f"{Q[x]['name']} {x}", re.I) and len(in_rows(t)[1]) > 1: at = x; before, L = in_rows(t); break
        if not L:
            whole = cuts[0][1] if len(W) == 1 and cuts else everybody(files=bool(F)); big = len(whole) > 60000; L = in_parts(whole)[1] if big else [whole]
            why.append(self.cannot(crew, stem, f"so it was cut by its length into {len(L)}" if big else "so one subagent did all of it"))
        else:
            job.shared = "\n\n".join(t for t in (everybody((at,), bool(F)), f"{Q[at]['name'].upper()}, WHAT STANDS BEFORE ITS PARTS\n{before}" if before else "") if t)
            if n > 1: L = ["\n\n".join(L[i:i + n]) for i in range(0, len(L), n)]
            m = re.search(rf"\b{re.escape(word)}\s+((?:with|that|which|whose|only|named)\b[^;.|]*)", rule) or re.search(r"\b(only rows[^;.|]*)", rule)
            if m: why.append(f"I cannot tell from {Q[at]['name']} which {many(stem)} the rule means by \"{m[1].strip()}\", so every one got a subagent; each was told the rule.")
        if len(L) > MOST:
            k = len(L)
            while len(L) > MOST: L = ["\n\n".join(L[i:i + 2]) for i in range(0, len(L), 2)]
            why.append(f"There are {k} pieces, more than the {MOST} subagents one step may have, so neighbours shared one.")
        job.why = " ".join(why); return [(f"part {k}", (f"PART {k} OF {len(L)}\n" if len(L) > 1 else "") + t, []) for k, t in enumerate(L, 1)]
    def cannot(self, crew, stem, then):
        r = str(crew.get("rule") or "").strip()
        if not r: return f"No rule says how my work is divided, {then}."
        return f"My rule says \"{r[:200]}\", but " + (f"I cannot find the {many(stem)} in what I read, {then}. They are found when each has a heading that names it, like \"## {stem.capitalize()} 1\"." if stem else f"I cannot read from it how to divide the work, {then}. It can say: one subagent per part.")
    def crew(self, job):
        import flow_tools as T
        a, run = job.agent, job.run
        if job.passes: return self.one(job)                                    # his note on a review: whose work is it about? One question, not one for each subagent
        U = self.units(job); J = (a["crew"] or {}).get("jobs") or [{"name": "", "text": ""}]; kept = run.d.setdefault("crews", {}).setdefault(job.key, {}); done, out, wrong = [0], {}, []; G = texts_of(job); edits = "edit" in self.tools_of(job); tools = ["edit", "look"] if edits else [t for t in a["tools"] or [] if t == "look"]
        todo = [(u, j) for u in U for j in J]; gone = [f for u in U for f in u[2] if not os.path.isfile(f)]; room = threading.Semaphore(8)
        if gone: raise Broke(f"the file is not there any more: {gone[0]}", True)
        code = T.before(job); more = [v if isinstance(v, tuple) else ("", v) if isinstance(v, list) else (v, []) for v in (T.get(g["give"], job) for g in a["gets"] if g.get("step") in (None, job.n))]; shared = "\n\n".join(t for t in (job.shared, *(m[0] for m in more), f"WHAT CODE DID AND FOUND BEFORE YOU\n{code}" if code else "") if t); eyes = [p for m in more for p in m[1]]
        same = "|" + safe_hash(job.shared) if job.shared else ""                # what everybody gets changed: every piece looks again
        marks = {id(u): (f"{u[2][0]}|{os.path.getmtime(u[2][0])}" if u[2] else safe_hash(re.sub(r"\APART \d+ OF \d+\n", "", u[1]))) + same for u in U}; key = lambda u, j: f"{j['name']}|{marks[id(u)]}"
        asked_here = [x for x in run.r["requests"] if x["id"] in job.requests and x["state"] == "open"]      # what another agent asks of this crew goes, like a note, to the subagents it names, else to all
        names, gone_ = names_of(U), []
        def meant(x, words=None):
            """who a remark is for, by its field; a note or a request without one, by the pieces it names. None: everybody"""
            if x.get("pieces") == "all" or len(U) < 2: return None
            if not x.get("pieces"): return set() if words is None else self.about(U, [words])
            hit, bad = find_pieces(names, x["pieces"]); gone_.extend(bad); return {id(U[k]) for k in hit}
        faults = [(p, meant(p)) for p in job.problems]; notes = [(x, meant(x, x["text"])) for x in job.notes]; L = [w for _, w in faults + notes] + [meant({}, f"{x['text']} {x['offer']}") for x in asked_here]; about = None if any(w is None for w in L) else set().union(*L)
        if gone_: job.why = (job.why + " " if job.why else "") + f"I was sent a remark on {', '.join(dict.fromkeys(gone_))}, which is not in my work any more."
        every = job.again or job.missing
        asked, stop, left = [], [], []; what = safe_hash(json.dumps([[x.get("id") or x for x in L] for L in (job.notes, job.problems, asked_here)] + [bool(job.again), job.missing, job.left, job.decided, job.follow], sort_keys=True, ensure_ascii=False, default=str))      # what this round was asked for
        with run.lock:                                                         # half: the pieces of this very round that are done, however it was broken off (a question, the ceiling, a break, Stop, a crash): never done and paid again
            H = run.d.setdefault("half", {}); old = H.get(job.key) or {}; old = {"keys": old} if isinstance(old, list) else old; half = set(old.get("keys") or []) if job.resume or old.get("what") == what else set(); H[job.key] = {"what": what, "keys": sorted(half)}; round_ = H[job.key]["keys"]
        full = lambda had: had is not None and all(g in had for g in G) and bool(G or had.get("_done"))
        besides = {"asks": [], "reply": "", "used": {}}
        common = "\n\n".join(own_things(a) + ([shared] if shared else []))      # the same for every one of the crew: it stands in the system part, so it is paid once
        prompt = system(a, run.d.get("skill"), notes_here(run)) + ("\n\n## What every one of this crew gets\n" + common if common else "")
        if common:
            d = os.path.join(run.folder, "Made", "asked"); os.makedirs(d, exist_ok=True)      # beside what each was asked, for his eyes
            with open(os.path.join(d, f"system {job.key}.txt"), "w", encoding="utf-8") as h: h.write(prompt)
        named = a.get("named_in") in job.used
        cache = self.lean(a, tools) and len(prompt) >= SHARED_PAYS[0] and len(todo) >= SHARED_PAYS[1]
        def do(u, j):
            k = key(u, j); had = kept.get(k)
            if full(had) and k in half: out[k] = had; done[0] += 1; return
            if full(had) and not every and not (job.left and had.get("_issues")) and (not (job.notes or job.problems or asked_here) or about is not None and id(u) not in about): out[k] = had; done[0] += 1; return      # this one did not change, and no word is about it: not done, not paid again
            if job.leave:                                                      # he left the rest: what was there before stays, what is not there is named
                if full(had): out[k] = had
                else: left.append((u, j))
                return
            w = None; piece = safe_hash(k)
            try:
                with room, safe.working_for(job):
                    if asked: return                                           # one of them asks: the others that have not begun wait with it
                    job.room(piece=(id(u), j["name"])); w = self.worker(job, tools, turns=None if edits else 8, piece=piece if edits else "", prompt=prompt, cache=cache); x = StepOf(job, None if anew(job) else had); pics = list(eyes) + (T.pictures(u[2], job) if u[2] and self.spec is None else []); mine = {g: t for g, t in (had or {}).items() if not g.startswith("_") and not anew(job)}
                    for_it = [p for p, w in faults if w is None or id(u) in w]; its_notes = [x for x, w in notes if not x.get("pieces") or w is None or id(u) in w]; loose = any(p.get("pieces") in (None, "all") for p in for_it)
                    body = "\n\n".join(decided(job) + standing(job) + [u[1]] + ([T.seen_words(u[2])] if u[2] and self.spec is None else [])
                        + ([f"YOUR EARLIER WORK\n" + "\n".join(f"=== {g} ===\n{t}" for g, t in mine.items())] if mine else []) + ([f"THE OWNER'S NOTE (it may not touch your part: then nothing changes)\n" + "\n".join("- " + n["text"] for n in its_notes)] if its_notes else [])
                        + [h for h in [self.half_told(job, piece)] if edits and h]
                        + (["A REVIEWER SENT YOUR WORK BACK" + (" (it may not be about your part: then nothing changes)" if loose else ". CORRECT EXACTLY THESE") + "\n" + "\n".join("- " + (f"at {p['at']} s: " if p.get("at") is not None else "") + str(p["problem"]) + " " + str(p.get("fix") or "") for p in for_it)] if for_it else []) + ([unmended(job)] if job.left and not anew(job) else []) + asked_of_it(job) + (["WHAT YOUR CREW ASKED, AND THE ANSWER\n" + answers(job)] if job.answers else [])
                        + [("YOU DO ONE MOMENT OF THE VIDEO, the one named above; the other moments are done beside you.\nYOUR JOB NOW: " if named else f"YOU ARE ONE OF A CREW. {(a['crew'] or {}).get('rule', '')}\nYOUR JOB NOW: ") + (f"{j['name']}: {j['text']}".strip(": ") or "; ".join(job.step["works"])) + "." + (" You work on the video itself, with the tool edit, at the same time as the others of your crew. Touch only what belongs to your own part." if edits else "") + "\n" + form(x, whom(job))])
                    ans = self.talk(job, w, body, pics)
                    def hear(ans, strict):
                        rest, asks, reply, used = doors(x, ans); return (({}, [], "") if stops(asks) or (reply or asks) and x.mode and not rest.strip() else read(x, rest, strict)), asks, reply, used
                    strict, again = True, True
                    while True:                                                # once for the form, once for the pieces a fault is for
                        try: (got, found, said), asks, reply, used = hear(ans, strict); break
                        except BadAddress as e: why, strict = e, False
                        except BadAnswer as e:
                            if not again: raise
                            why, again = e, False
                        ans = self.talk(job, w, f"Your answer could not be read: {why}. Give it again.\n" + form(x, whom(job)))
                    if stops(asks): asked.extend(asks); return
                    besides["asks"] += asks; besides["reply"] = " ".join(t for t in (besides["reply"], reply) if t); besides["used"] = {t: besides["used"].get(t) or yes for t, yes in {**besides["used"], **used}.items()}
                if not G and not judging(job) and not said: said = bare(DOOR.split(ans)[0])[:300]      # it works on the video: these are its closing words
                out[k] = {**(had or {}), **got, "_done": 1, "_issues": found, "_said": said}
                with run.lock: kept[k] = out[k]; done[0] += 1; round_.append(k); ((run.S.get(job.key) or {}).get("half") or {}).pop(piece, None); run.save_soon(True)
                job.tell(f"{done[0]} of {len(todo)} done", done[0] / len(todo))
            except Paused as e: stop.append(e)
            except Exception as e: wrong.append(e)
            finally: job.landed((id(u), j["name"])); w and w.close()
        first = next((x for x in todo if not full(kept.get(key(*x)))), None) if cache else None      # one goes first alone, so that the others find the shared part kept
        if first: t = threading.Thread(target=do, args=first, daemon=True); t.start(); t.join()
        TH = [threading.Thread(target=do, args=x, daemon=True) for x in todo if x is not first]; [t.start() for t in TH]
        for t in TH: t.join()
        job.check()
        if asked or stop or wrong:
            with run.lock: H[job.key] = {"what": what, "keys": list(out)}
        if wrong: raise next((e for e in wrong if isinstance(e, (Stopped, safe.LimitReached))), None) or RuntimeError(f"{len(wrong)} of {len(todo)} subagents did not get through: {wrong[0]}")
        if asked: return {"asks": together(asked), "draft": ""}
        if stop: job.tell(f"{len(out)} of {len(todo)} done"); raise stop[0]
        todo = [x for x in todo if key(*x) in out]; gone = ", ".join(u[0] + (f": {j['name']}" if j["name"] else "") for u, j in left)
        if gone: job.why = (job.why + " " if job.why else "") + f"You left the rest, so these were not done: {gone}."
        if not todo: return {**{g: content(f"(left out: {gone})", none=True) for g in G if not job.earlier(g)}, **self.by_code(job), "said": "", **({"issues": []} if judging(job) else {}), "tell": job.why}
        with run.lock: run.d["crews"][job.key] = {key(u, j): out[key(u, j)] for u, j in todo}; (run.d.get("half") or {}).pop(job.key, None)
        res = {}; O = [out[key(u, j)] for u, j in todo]; issues = [x for o in O for x in o.get("_issues") or []]; said = " ".join(o["_said"].strip() for o in O if o.get("_said")); tell = job.why
        for g in G:                                                            # code puts the pieces together, in the order of the units
            P = [(u, j, out[key(u, j)].get(g, "").strip()) for u, j in todo]; t = P[0][2] if len(P) == 1 else "\n\n".join(f"## {u[0]}{': ' + j['name'] if j['name'] and len(J) > 1 else ''}\n{t}" for u, j, t in P if t)
            if gone and t: t += f"\n\n(Left out: {gone})"
            late = judging(job) and own_words(run.Q[g]) and any(not t for _, _, t in P); res[g] = content(readable(issues, said) if late else t, data={"waiting": True} if late else None, none=not late and self.asks_nothing(run, g, t))
        bad = T.check(job, {g: c["text"] for g, c in res.items()}) if G else []
        if bad: tell = (tell + "\n" if tell else "") + "Code looked at what my crew made together and found this, which is still in it:\n" + "\n".join(f"- {x}" for x in bad[:12])
        return {**res, **self.by_code(job, readable(issues, said) if judging(job) else ""), "said": said[:400] if judging(job) or not G else "", **({"issues": issues} if judging(job) else {}), **({"tell": tell} if tell else {}), **besides}
    def about(self, U, words):
        """which subagents words are for: those whose file, heading or number they name; None: everybody (they name none of them, or speak of all)"""
        out = set()
        for t in words:
            hit = set()
            if re.search(r"\b(all|every|each|others?|whole|both|rest)\b", t, re.I): return None
            for k, u in enumerate(U, 1):
                h = "" if u[2] else re.sub(r"^#+\s*", "", next((l for l in u[1].splitlines() if l.startswith("#")), "")).strip(); m = re.match(r"[^\W\d]+(?: [^\W\d]+)? \d+", h); f = os.path.basename(u[2][0]) if u[2] else ""
                for name in {h, m[0] if m else "", f, os.path.splitext(f)[0], f"part {k}"}:
                    for x in re.finditer(rf"(?<!\w){re.escape(name)}(?!\w)", t, re.I) if len(name) > 2 else ():
                        if re.match(r"\s*(,|and|or|to|-|&|\u2013)\s*\d", t[x.end():], re.I): return None      # "scene 3 and 4": more than is named in full
                        hit.add(id(u))
            if not hit: return None
            out |= hit
        return out if words else None
MOST = 200                                                                    # subagents of one step
BY_ROW, BY_SHAPE, A_FILE = ("row", "item", "entry", "piece", "point"), ("row", "item", "entry", "piece", "point", "line", "part", "paragraph", "section"), ("file", "clip", "video", "recording", "picture", "photo", "image", "sound", "take")
def many(stem): return stem[:-1] + "ies" if stem.endswith("y") and stem[-2:-1] not in "aeiou" else stem + "s"
def unit_of(rule):
    """a crew's rule -> (how many at a time, the word for what one subagent gets, or "")"""
    m = re.search(r"\bper (?:(\d+) )?(?:given |single |new |whole )?([a-z]+)", rule) or re.search(r"\b(?:for )?(?:each|every) (?:(\d+) )?(?:given |single |new |whole )?([a-z]+)", rule) or re.search(r"\ba()? (part|paragraph|section)\b|\binto() (parts)\b", rule)
    g = [x for x in m.groups() if x] if m else []; return (int(g[0]) if len(g) > 1 else 1, g[-1]) if g else (1, "")
def in_parts(t):
    """-> (what stands before the first part, the parts): by headings, else by empty lines"""
    L = [p for p in re.split(r"\n(?=##+ )", t) if p.strip()]
    if len(L) > 1: return ("", L) if re.match(r"##+ ", L[0]) else (L[0], L[1:])
    return "", [p for p in re.split(r"\n\s*\n", t) if p.strip()]
def in_lines(t): return "", [l for l in t.splitlines() if l.strip()]
def in_rows(t):
    """a list: by headings, else by its points (with what is written under each), else line by line"""
    if len(re.findall(r"^##+ ", t, re.M)) > 1: return in_parts(t)
    L = re.split(r"\n(?=(?:[-*]|\d+[.)]) )", "\n" + t); L = [L[0].strip()] + [x for x in L[1:] if x.strip()]
    return (L[0], L[1:]) if len(L) > 2 else in_lines(t)
def by_name(t, stem):
    """by the headings that name it ("## Scene 1"); every other text under a heading as high, or before them, belongs to everybody"""
    H = [(m.start(), len(m[1]), bool(re.search(rf"(?<![a-z]){re.escape(stem)}(s|es)?(?![a-z])", m[2], re.I))) for m in re.finditer(r"^(#+) +(.*)$", t, re.M)]; own = [h[1] for h in H if h[2]]
    if not own: return "", []
    top = min(own); cut = [(p, yes and lev == top) for p, lev, yes in H if lev <= top]; ends = [p for p, _ in cut[1:]] + [len(t)]; first = t[:cut[0][0]].strip()
    return "\n\n".join(x for x in [first] + [t[p:e].strip() for (p, yes), e in zip(cut, ends) if not yes] if x), [t[p:e].strip() for (p, yes), e in zip(cut, ends) if yes]
def by_name_and_time(I, span):
    """many things in a few lines, none left out: running numbers are drawn together (cap_08 to cap_40 is every one between), what shows at the same seconds shares a line"""
    P = {i: re.fullmatch(r"(.*?)(\d+)", i) for i in I}; runs, lines, sec = [], {}, lambda t: f"{t:.2f}".rstrip("0").rstrip(".")
    for i in sorted(I, key=lambda i: (P[i][1], int(P[i][2]), i) if P[i] else (i, -1, i)):
        m, was = P[i], P[runs[-1][-1]] if runs else None
        if m and was and was[1] == m[1] and m[2] == str(int(was[2]) + 1).zfill(len(was[2])): runs[-1].append(i)
        else: runs.append([i])
    for R in runs:
        T = [span(i) for i in R]; name = R[0] if len(R) == 1 else f"{R[0]} to {R[-1]}"
        A, B = ([sec(x[k]) for x in T] for k in (0, 1)); own = len(set(A)) > 1 or len(set(B)) > 1      # one after the other: which is on at a second can be told
        if own: name += "".join(f", {how} at {', '.join(X)}" for how, X in (("beginning", A), ("ending", B)) if len(set(X)) > 1 and (X is A or len(set(A)) == 1))
        key = (round(min(a for a, _ in T), 2), round(max(b for _, b in T), 2), own and R[0]); lines.setdefault(key, []).append(name)
    return "\n".join(f"  {k[0]:.2f}-{k[1]:.2f} s: {', '.join(v)}" for k, v in sorted(lines.items(), key=lambda x: (x[0][0], x[0][1], str(x[0][2]))))
def safe_hash(t): import hashlib; return hashlib.sha1(t.encode("utf-8")).hexdigest()[:12]
def together(asks):
    """what several of a crew ask of the same thing is one request; the same question is asked once"""
    out = []
    for x in asks:
        y = next((y for y in out if y["what"] == x["what"] and (y["on"] == x["on"] if x["what"] != "question" else y["text"] == x["text"])), None)
        if not y: out.append(dict(x))
        elif x["what"] != "question":
            for k in ("text", "offer"):
                if x[k] and x[k] not in y[k]: y[k] = (y[k] + "\n" + x[k]).strip()
    return out
class StepOf:
    """a job as one subagent sees it: its earlier work is only its own piece"""
    passes = False
    def __init__(self, job, had):
        for k in ("requests", "may_ask", "asks_left", "questions_left"): setattr(self, k, getattr(job, k))
        self.run, self.agent, self.gives, self.mode, self.step, self.had = job.run, job.agent, job.gives, job.mode if had else "", job.step, had or {}
    def earlier(self, g): return content(self.had[g]) if g in self.had else None
def pieces_in(x): p = x.get("pieces"); return "" if not p else " (every piece)" if p == "all" else f" ({', '.join(p)})"
def readable(issues, said):
    """a review for the owner's eyes"""
    return "\n".join([said.strip()] * bool(said.strip()) + [f"- " + (f"{x['at']} s, " if x.get("at") not in (None, "") else "") + (f"{x['agent']}{pieces_in(x)}: " if x.get("agent") else "") + str(x["problem"]) + (f" -> {x['fix']}" if x.get("fix") else "") for x in issues]) or "Nothing found."
