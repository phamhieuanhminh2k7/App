# The places of the desktop's left bar: notifications, activity, usage, search, trash, a problem reported, a project as one file, the profile.
# The routes /desk/... (their shapes: engine/DESK ROUTES.md). Nothing is kept twice: everything is read from the runs (engine/flow.py), the
# diary (logs/<day>.jsonl) and the phone's inbox (engine/phone_app.py: the same code builds and answers it, so the PC and the phone always agree).
# Kept here only: the trash (the folder trash\, one folder per thing with its about.json) and, of what was emptied, what it had cost (gone.json).
import os, re, sys, json, glob, time, uuid, stat, shutil, socket, hashlib, platform, threading, contextlib, unicodedata, zipfile
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path.insert(0, HERE); import places
import check, credits as C, diary, library, safe, flow, standing, project_files, take_apart, flow_skill as FS, flow_tools, skills as OLD, skills_ui as SU
Refused = check.Refused; NO = (Refused, ValueError, OSError); ME = {"id": "desk"}
there = lambda i: places.at(f"projects/{i}")                                  # the folder of a video
STOPS = ("failed", "file_failed", "stuck", "stopped", "parked")                 # what "Stops and failures" shows
MOST, FOUND, RECENT = int(os.environ.get("DESK_MOST") or 200), 30, 12                                             # lines of activity, hits of a search, recent videos
PACK, BIG = "files", 2 << 30                                                  # the folder inside a project's file; the most one may hold
same = lambda p: os.path.normcase(os.path.abspath(p))
def ms(t): return int(t * 1000 + 0.01)                                        # a time given out and handed back is the same thousandth
def stamp(t): return datetime.fromtimestamp(ms(t) // 1000, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.") + f"{ms(t) % 1000:03d}Z"
def moment(x):
    """a time from the page (its own form, or seconds) -> seconds"""
    if x in (None, ""): return 0.0
    try: return float(x)
    except ValueError: pass
    try: return datetime.fromisoformat(str(x).replace("Z", "+00:00")).timestamp()
    except ValueError: raise Refused("since is a time, as the app gives it.")
def month(t): return time.strftime("%Y-%m", time.localtime(t))
def pretty(i): return str(i).replace("_", " ").strip().capitalize()            # an id whose name is gone with its project
def fold(t): return "".join(c for c in unicodedata.normalize("NFKD", str(t or "")) if not unicodedata.combining(c)).lower().replace("đ", "d")
def one_line(t, n=160): t = " ".join(str(t or "").split()); return t if len(t) <= n else t[:n - 3].rstrip() + "..."
def names(L, most=4): L = list(dict.fromkeys(L)); return ", ".join(L[:most]) + (f" and {len(L) - most} more" if len(L) > most else "")
def quoted(t): return f"\"{t}\""
def short_id(x): return os.path.basename(str(x or "").replace("\\", "/").rstrip("/"))

# ---------- errors in human words ----------
# every reason a step can stop with (flow.py, flow_work.py, flow_tools*.py, crew.py, voice.py) -> what stands after "<agent> stopped: ", the action, its button, where it opens
# do: go_on (the agent tries again), project (its drawing or its texts have to change), video (something in this video), voice (the settings)
WHY = [(re.compile(p, re.I | re.S), *x) for p, *x in (
    (r"ChatGPT plan is reached; it is free again at (?P<a>\d\d:\d\d(?: on \d+ \w+)?)", "the limit of your ChatGPT plan is reached. It is free again at {a}.", "go_on", "Go on"),
    (r"ChatGPT plan is reached", "the limit of your ChatGPT plan is reached.", "go_on", "Go on"),
    (r"Codex is not installed|Codex could not be started", "Codex is not installed on this PC.", "go_on", "Go on"),
    (r"Codex is not signed in", "Codex is not signed in with your ChatGPT plan on this PC. Sign in there first.", "go_on", "Go on"),
    (r"cannot see pictures, and this agent needs eyes", "its model cannot see pictures, and it needs eyes. Give it another model.", "project", "Open the project"),
    (r"the model (?P<a>\S+) is not in the list of GPT models", "its model {a} is not in the app's list.", "project", "Open the project"),
    (r"usage limit.*free again at (?P<a>[\d:]+)", "the limit of your Claude plan is reached. It is free again at {a}.", "go_on", "Go on"),
    (r"usage limit|hit your .{0,20}limit|limit reached.*reset|out of (extra )?usage", "the limit of your Claude plan is reached.", "go_on", "Go on"),
    (r"no space left|errno 28|winerror 112|disk .{0,60}full|out of memory or disk|not enough free space", "the disk is full. Make some room first.", "go_on", "Go on"),
    (r"/login|not logged in|invalid api key|oauth|authentication_error|\b401\b.*(unauthor|api)", "Claude Code is not signed in on this PC. Sign in there first.", "go_on", "Go on"),
    (r"credit balance", "the Claude account of this PC has no credit left.", "go_on", "Go on"),
    (r"prompt is too long|context (window|length)|too many tokens", "it was given more to read than it can hold at once.", "project", "Open the project"),
    (r"error_max_turns|max(imum)?.{0,12}turns", "it took more steps than it may take.", "go_on", "Try again"),
    (r"did not answer for ten minutes", "Claude gave no answer for ten minutes.", "go_on", "Try again"),
    (r"could not be started|winerror 2\b.*|no such file.*claude", "Claude Code could not be started on this PC.", "go_on", "Try again"),
    (r"voice service.{0,3}s daily limit|daily limit", "the voice service has reached its limit for today. The lines that are made are kept.", "go_on", "Go on"),
    (r"allowance for the voice", "the credits this project may use for its voice are used up.", "project", "Open the project"),
    (r"voice service has no key|key file cannot be opened|key file holds no key", "the voice service has no key yet.", "voice", "Open the voice settings"),
    (r"does not accept the key", "the voice service does not accept your key.", "voice", "Open the voice settings"),
    (r"voice service is busy", "the voice service is busy.", "go_on", "Try again"),
    (r"voice service refused", "the voice service did not take one of the lines.", "go_on", "Try again"),
    (r"voice service cannot be reached|waiting for the network|getaddrinfo|econn|enotfound|etimedout|fetch failed|unable to connect|connection (error|refused|reset)|network", "the internet could not be reached.", "go_on", "Try again"),
    (r"overloaded|api error:? 5\d\d|\b(500|502|503|529)\b.{0,40}(error|unavailable|overload)|internal server error", "Claude is too busy at this moment.", "go_on", "Try again"),
    (r"it did not give (?P<a>.+)", "it did not hand over {a}.", "go_on", "Try again"),
    (r"answer did not have the form", "its answer came three times in a form the app cannot read.", "go_on", "Try again"),
    (r"what it made could not be kept", "its work is done, but it could not be saved.", "go_on", "Try again"),
    (r"no recording was given|recording is not there: none", "it was given no recording.", "video", "Open the video"),
    (r"(recording|file) is not there( any more)?", "a file it needs is not where it was.", "video", "Open the video"),
    (r"recording or its notes are not there|notes of the game are not there", "the recording or its notes are not where they were.", "video", "Open the video"),
    (r"words of (this|the) recording are not", "the words of the recording are not written down yet.", "video", "Open the video"),
    (r"recording cannot be read", "the recording cannot be read.", "video", "Open the video"),
    (r"no tool is chosen", "no tool is chosen for it.", "project", "Open the project"),
    (r"the app (has no|does not have|cannot give)|cannot run here|has the hand 'edit'|analysis flow is missing", "it is set up with something this app cannot do.", "project", "Open the project"),
    (r"a sound is never made by a model", "it is set up to make a sound, and only the voice service makes sound.", "project", "Open the project"),
    (r"voice instruction has no lines|there is no line to say|there are no words to say", "there are no lines to speak in what it was given.", "video", "Open the video"),
    (r"voice is not complete|no voice file", "the voice is not complete.", "video", "Open the video"),
    (r"no video to cut yet", "there is no video to cut yet: the voice comes first.", "video", "Open the video"),
    (r"note could not be turned into", "your note could not be turned into a change of the voice.", "video", "Open the video"),
    (r"no list of passages|list of passages cannot be used", "the list of passages it was given cannot be used.", "video", "Open the video"),
    (r"no shot plan|no places to build|no filmed pictures", "what it works from is not there yet.", "video", "Open the video"),
    (r"no approved script|script .{0,30}not there", "there is no approved script.", "video", "Open the video"),
    (r"the game '.*' that films is not running", "the Minecraft that films is not running. Start it first.", "go_on", "Go on"),
    (r"the game did not (film|build)", "Minecraft did not finish a scene.", "go_on", "Try again"),
    (r"code of the shots could not be run", "the written shots have a mistake and cannot be filmed.", "video", "Open the video"),
    (r"pictures are missing", "some of the filmed pictures are missing.", "go_on", "Try again"),
    (r"took more than \d+ minutes", "it took too long.", "go_on", "Try again"),
    (r"it has cost more than", "it cost more than it may.", "go_on", "Go on"),
    (r"footage analysis", "the recording could not be read to its end.", "go_on", "Try again"),
    (r"video (file )?could not be (written|joined)", "the video file could not be written.", "go_on", "Try again"),
    (r"take of line .* was not understood", "one spoken line could not be understood.", "go_on", "Try again"),
    (r"placeholder .* is still there|cuts could not be laid|calls were refused|cannot be used|did not work", "its work did not fit into the video.", "go_on", "Try again"),
    (r"permission ?(error|denied)|winerror (5|32)\b|errno 13|held by another process|being used by another", "another program is using a file it needs.", "go_on", "Try again"),
    (r"video is not there any more", "the video is not there any more.", None, ""),
    (r"error_during_execution|\Ait stopped\Z|claude code stopped", "Claude ended in the middle of the work.", "go_on", "Try again"))]
def plain(why):
    """a raw reason -> (its plain words or "" when the app has none, do, label)"""
    for p, words, do, label in WHY:
        m = p.search(str(why or ""))
        if m: return words.format(**{k: one_line(v, 80).rstrip(".") for k, v in m.groupdict().items()}), do, label
    return "", "go_on", "Try again"

class Desk:
    def __init__(self, app, home): self.app, self.home, self.guard, self.days = app, home, threading.RLock(), {}; self.exported = set()      # the project files of this start, so a page can have them shown
    def told(self, what): self.app.tell({"type": "desk", "what": what})
    # ---------- the routes ----------
    def get(self, what, q):
        if what == "notifications": return self.notifications()
        if what == "activity": return self.activity(q.get("since"), q.get("video"), q.get("kind"), q.get("before"))
        if what == "usage": return self.usage(q.get("month"))
        if what == "search": return self.search(q.get("q"))
        if what == "recent": return self.recent()
        if what == "trash": return self.trash()
        if what == "profile": return self.profile()
        return None
    def post(self, what, a):
        try:
            if what == "notifications": return self.settle(a)
            if what == "trash":
                do = a.get("do")
                if do == "put" and a.get("what") in ("video", "project"): return {"ok": True, "id": self.put(a["what"], a.get("id"))}
                if do == "restore": return self.restore(a.get("id"))
                if do == "empty": return self.empty(a.get("id"))
                raise Refused("do is put (a video or a project), restore or empty")
            if what == "report": return self.report(a.get("text"))
            if what == "export": return self.export(a)
            if what == "import_look": return self.bring({**a, "look": True})
            if what == "import": return self.bring(a)
            if what == "trust_look": return self.would_run(a.get("project"))
            if what == "trust": n = FS.trust(str(a.get("project") or ""), a.get("sign")); import flow_maker; flow_maker.renew(n); diary.note("project file", do="trust", skill=n); self.app.flows.told(n); self.told("projects"); return {"ok": True, "project": n}
        except (FS.SkillError, TimeoutError) as e: raise Refused(str(e))
        return None
    # ---------- what there is ----------
    def videos(self):
        """every video: those of a project as the app lists them, and those made without one"""
        out, have = [], set()
        for v in self.app.flows.videos(): i = short_id(v["name"]); have.add(i); out.append({"id": i, "title": v["title"], "project": v["skill"], "state": v["state"]})
        for f in [os.path.join(d, "project.json") for d in places.videos()]:
            i = os.path.basename(os.path.dirname(f)); p = safe.read_json(f) if i not in have and library.NAME.match("projects/" + i) else None
            if isinstance(p, dict) and p.get("title") and not os.path.isfile(os.path.join(there(i), "flow.json")): out.append({"id": i, "title": str(p["title"]), "project": "", "state": ""})
        return out
    def run(self, i):
        """the run of a video, or None: made without a project"""
        try: return self.app.phone.run(i)
        except NO: return None
    def lines(self):
        """what the diary holds that is used here, oldest first -> [(seconds, exact, line)]. Read on from where it was read before"""
        want = ("flow", "flow video", "flow job", "video", "app starts", "export", "export done", "trash")
        with self.guard:
            for day in diary.days():
                f = os.path.join(diary.LOGS, day + ".jsonl"); x = self.days.setdefault(day, {"at": 0, "last": None, "L": []})
                try:
                    if os.path.getsize(f) <= x["at"]: continue
                    with open(f, "rb") as h: h.seek(x["at"]); b = h.read()
                except OSError: continue
                b = b[:b.rfind(b"\n") + 1]; x["at"] += len(b)
                for l in b.splitlines():
                    try: o = json.loads(l); w = o["what"]
                    except (ValueError, KeyError, TypeError): continue
                    exact = isinstance(o.get("at"), str)
                    if isinstance(o.get("t"), (int, float)): x["last"], exact = o["t"], True      # since 2026-12-23: to the thousandth, so what follows in one second keeps its order
                    elif exact:
                        try: x["last"] = time.mktime(time.strptime(o["at"], "%Y-%m-%d %H:%M:%S"))
                        except ValueError: exact = False
                    if w in want and x["last"]: x["L"].append((x["last"], exact, {k: o.get(k) for k in ("what", "video", "do", "on", "step", "model", "worth", "opened", "address", "copy", "ok", "why", "file", "name", "thing", "title", "project")}))      # an older line about a run has lost its own time: it is as old as the line before it
            return [l for day in sorted(self.days) for l in self.days[day]["L"]]
    def of_video(self, i, folder, L=None):
        """the diary's lines about this very video: not of one that had its name before"""
        try: born = os.path.getctime(folder) - 2
        except OSError: born = 0
        return [x for x in (self.lines() if L is None else L) if short_id(x[2].get("video")) == i and str(x[2]["video"]).startswith("projects/") and x[0] >= born]
    # ---------- 1. what waits for him ----------
    def waiting(self, items): return len(standing.waiting(items))
    def items(self):
        """the phone's inbox, by the phone's own code -> (items, what the ids are called)"""
        L, V, A = [], {}, {}
        for v in self.app.flows.videos():
            i = short_id(v["name"])
            try: x = self.app.lead.one(i)
            except NO: continue                                                # its project is gone: nothing in it can be asked
            for y in x["items"]:
                if y["kind"] == "give" and y["open"]: q = x["run"].Q[y["needs"]]["kind"]; y.update(needs_kind=q, file=q not in ("text", "list") and not y["_do"][2])      # file: words cannot answer it, a file has to come
            L += x["items"]; V[i] = {"title": x["title"], "project": x["project"], "name": v["name"], "state": x["state"]}; A.update({f"{i}/{a['id']}": a["name"] for a in x["agents"]})
        for x in L: x.pop("_do", None)
        return self.app.phone.sorted(L), V, A
    def notifications(self): L, V, A = self.items(); n = self.waiting(L); return {"waiting": n, "waits": n, "items": L, "videos": V, "agents": A}
    def settle(self, a):
        """through the phone's own hands: what is allowed, what it does and what stays readable are the same"""
        if a.get("do") not in ("approve", "answer", "not_yet"): raise Refused("do is approve, answer or not_yet")
        text = str(a.get("text") or "").strip()
        if a["do"] == "not_yet" and text:                                      # not yet, and what should change: the note to the agent that made it, as on the phone
            r, x = self.app.phone.item(str(a.get("id") or ""))
            if x["kind"] != "approve": raise Refused("Only something that waits for your approval can be changed by a note.")
            self.app.phone.act("note", {"video": x["video"], "agent": x["agent"], "text": text, "reach": "video"}, ME)
        else: self.app.phone.act(a["do"], {k: a.get(k) for k in ("id", "choice", "text")}, ME)
        self.told("notifications"); return {"ok": True, "waiting": self.waiting(self.items()[0])}
    # ---------- 2. what happened ----------
    def todo(self, do, label, i="", agent="", project="", place=""):
        """the one action that fits, with everything the button needs"""
        V = {"video": f"projects/{i}"}
        if do == "go_on": return {"do": "go_on", "label": label, "post": "flow/video/go_on", "body": {**V, **({"agent": agent} if agent else {})}}
        if do == "again": return {"do": "again", "label": label, "post": "flow/video/run", "body": V}
        if do == "voice": return {"do": "open", "label": label, "open": {"place": "settings", "id": "voice"}}
        if do in ("project", "video"): return {"do": "open", "label": label, "open": {"place": do, "id": project if do == "project" else i}}
        return None
    def happened(self, v, D):
        """one video: its run and the diary's lines about it -> [item]"""
        i, out = v["id"], []; t = f"\"{v['title']}\""; r = self.run(i); folder = there(i)
        try: born = os.path.getctime(folder)
        except OSError: return out
        def add(at, kind, text, agent="", who="", todo=None, detail="", key=""): at = max(at, born); out.append({"id": "a" + hashlib.sha1(f"{i}|{kind}|{key or round(at, 1)}|{agent}".encode()).hexdigest()[:12], "at": at, "video": i, "title": v["title"], "project": v["project"], "agent": agent, "agent_name": who, "kind": kind, "text": one_line(text, 300), "what_to_do": todo, "detail": str(detail or "")[:2000]})
        add(born, "made", f"{t} was made" + (f" in {v['project']}." if v["project"] else "."), key="made"); film = None
        for at, exact, o in D:
            if o["what"] == "export": film = o
            elif o["what"] == "export done" and film:
                if o["ok"]: add(at, "file", f"The file of {t} is ready: {os.path.basename(str(o['file'] or ''))}")
                else: say = plain(o["why"])[0]; add(at, "file_failed", f"The file of {t} could not be made" + (f": {say}" if say else ". The app does not know the reason."), detail=o["why"], todo=self.todo("video", "Open the video", i))
                film = None
        if not r: return out
        with r.lock: R = json.loads(json.dumps(r.r)); old = r.d.get("old"); A, Q, M = ({**getattr(r, k, {})} for k in ("A", "Q", "maker_of")); ends = [(g, n, r.content_file(g, n)) for g, x in r.R.items() for n in range(1, x["v"] + 1) if g in M or not Q and not x.get("given") and not x.get("words")]
        if old: return out
        S = R["steps"]; an = lambda a: A[a]["name"] if a in A else pretty(a); qn = lambda g: Q[g]["name"] if g in Q else pretty(g); ids = {a["name"]: k for k, a in A.items()}; now = {a for k, s in S.items() for a in [k.rsplit(".", 1)[0]] if s["state"] == "failed"}; close = lambda a, b, s=3: bool(b) and abs(a - b) < s
        halt = (R.get("halted") or {}) if R["state"] == "stopped" else {}; rests = R["parked"] if R["state"] == "parked" else None
        if R.get("began"): add(R["began"], "started", f"{t} started.", key="began")
        if halt: closed = "closed" in halt["why"]; add(halt["at"], "stopped", f"The app was closed while {t} was being made." if closed else f"You stopped {t}." if halt["why"] == "You stopped it." else f"{t} stopped.", todo=self.todo("again", "Go on", i), detail="" if halt["why"] == "You stopped it." else halt["why"])
        if rests: add(rests["at"], "parked", f"You let {t} rest.", todo=self.todo("again", "Go on", i), detail=rests["why"])
        # what the agents made: each version of a thing lies in its own file, and the file knows when
        done = {}
        for g, n, f in ends:
            try: at = os.path.getmtime(f)
            except OSError: continue
            k = "{}.{}".format(*M[g]) if g in M else ""; near = next((x for x in done.get(k, []) if close(x[0], at, 2) and all(g != y for y, _ in x[1])), None)
            if near: near[1].append((g, n))
            else: done.setdefault(k, []).append([at, [(g, n)]])
        for k, L in done.items():
            for at, G in L:
                a = k.rsplit(".", 1)[0]; what = names([qn(g) + (f", version {n}" if n > 1 else "") for g, n in G]); add(at, "finished", f"{an(a)} finished {what}." if a else f"Made: {what}.", a, an(a) if a else "", key=f"{G[0]}")
        # what was said in the run
        last = {x["ask"]["agent"]: x["id"] for x in R["says"] if x["ask"] and x["ask"]["kind"] == "go_on"}; cap = next((x["id"] for x in reversed(R["says"]) if x["ask"] and x["ask"]["kind"] == "ceiling"), "")
        for x in R["says"]:
            k, who, at, text = (x["ask"] or {}).get("kind"), x["who"], x["at"], x["text"]; a = x.get("to") or ids.get(who, ""); say = lambda kind, words, **m: add(at, kind, words, m.pop("agent", a), m.pop("name", an(a) if a else "" if who in ("you", "Video") else who), key=x["id"], **m); news = x.get("news")
            if who == "you": say("note" if x.get("note") or x.get("reach") else "answered", (f"You wrote to {an(a) if a else 'an agent'}: " if x.get("note") or x.get("reach") else f"You answered {an(a)}: " if a else "You answered: ") + one_line(text))
            elif k == "go_on":
                a = x["ask"]["agent"]; still = a in now and last.get(a) == x["id"]; s = next((s for z, s in S.items() if z.rsplit(".", 1)[0] == a and s["state"] == "failed"), {}); raw = s.get("error") if still and s.get("error") else re.sub(r"\AI stopped: ", "", text); words, do, label = plain(raw)
                say("failed", f"{an(a)} stopped" + (f": {words}" if words else f" in the middle of {t}. The app does not know the reason."), agent=a, name=an(a), detail=raw, todo=self.todo(do, label, i, a, v["project"]) if still else None)
            elif k == "ceiling": still = R["hold"] and x["id"] == cap; say("stopped", f"{t} stopped at its ceiling of credits.", detail=text, todo=self.todo("go_on", "Go on past the ceiling", i) if still else None)
            elif k == "approve": say("asked", f"{an(a) if a else who} waits for your approval of {qn(x['ask']['resource'])}.")
            elif k == "give": say("asked", (f"{who} needs {qn(x['ask']['resource'])} from you." if who != "Video" else f"{qn(x['ask']['resource'])} is needed from you."))
            elif k == "question": say("asked", f"{who} asks: {one_line(text.strip().splitlines()[0] if text.strip() else '')}")
            elif news == "finished": say("ready", f"{t} is finished." + (f" Left out, as you chose: {one_line(text.split('Left out: ', 1)[1])}" if "Left out: " in text else ""), agent="", name="")
            elif news == "stuck": say("stuck", f"{t} cannot go on: what is left waits for each other.", detail=text, todo=self.todo("project", "Open the project", i, "", v["project"]) if R["state"] == "stopped" and not halt else None)
            elif news == "credits": say("credits", f"{who} took more credits than usual. The work went on.", detail=text)
            elif news == "told": say("told", f"{who} left remarks for you.", detail=text)
            elif (m := re.search(r"\nI sent it back to (.+)\. Nothing for you to do\.\Z", text)): say("sent_back", f"{who} sent work back to {m[1]}.", detail=text[:m.start()])
        # what he did that the run does not keep with its time
        first = not R.get("began")                                             # an older run does not say when it began: then its first Run does
        for at, exact, o in D:
            if o["what"] != "flow": continue
            on, do, near = str(o["on"] or ""), o["do"], 3 if exact else 120; thing = qn(on) if on in R["resources"] else ""; who = an(on) if on in A or any(k.rsplit(".", 1)[0] == on for k in S) else ""
            if do == "approve" and thing: add(at, "approved", f"You approved {thing}.", *((M[on][0], an(M[on][0])) if on in M else ()), key=f"yes {on} {at}")
            elif do == "give" and thing: add(at, "gave", f"You gave {thing}.", key=f"gave {on} {at}")
            elif do == "run" and not close(at, R.get("began"), near) and at > (R.get("began") or 0): add(at, "started", f"{t} started." if first else f"{t} went on.", key=f"run {at}"); first = False
            elif do == "go_on": add(at, "started", f"You let {who or t} go on.", on if who else "", who, key=f"on {on} {at}")
            elif do == "again" and who: add(at, "started", f"You let {who} do its work once more.", on, who, key=f"again {on} {at}")
            elif do == "stop" and not close(at, halt.get("at"), near): add(at, "stopped", f"You stopped {t}.", key=f"stop {at}")
            elif do == "park" and not close(at, (rests or {}).get("at"), near): add(at, "parked", f"You let {t} rest.", key=f"park {at}")
            elif do == "leave": add(at, "left", f"You left out the rest of {t}.", key=f"leave {at}")
            elif do == "not yet" and thing: add(at, "not_yet", f"You said \"{standing.LATER}\" to {thing}.", key=f"not yet {on} {at}")
        return out
    def cannot(self, v, r):
        """why a video cannot run at all at this moment -> (sentence, what to do, detail) or None"""
        p, t = v["project"], f"\"{v['title']}\""
        if not r or not r.wrong or r.d.get("old") or r.r["state"] == "finished": return None
        if p not in FS.names():
            e = self.thrown(p)
            return f"{t} cannot run: its project {p} is " + ("in the trash." if e else "not here any more."), {"do": "open", "label": "Open the trash", "open": {"place": "trash", "id": e["id"]}} if e else None, r.wrong
        say = "was changed outside the app" if "outside the app" in r.wrong else "came from a file and is not trusted yet" if "not trusted yet" in r.wrong else "has a broken file"; return f"{t} cannot run: its project {p} {say}.", self.todo("project", "Open the project", project=p), r.wrong
    def activity(self, since=None, video=None, kind=None, before=None):
        """kind: one kind, several with a comma, or stops; before: the time of the oldest one he has, for the older ones"""
        t0, t1, only = moment(since), moment(before) if before else 0, short_id(video); want = {k for x in str(kind or "").split(",") for k in (STOPS if x == "stops" else (x,)) if k}; L, out, bad = self.lines(), [], []; by = {}
        for x in L: by.setdefault(short_id(x[2].get("video")), []).append(x)
        film = None
        for x in L:                                                            # the end of a file does not say whose it is: it is the last one begun
            if x[2]["what"] == "export": film = short_id(x[2]["video"])
            elif x[2]["what"] == "export done" and film: by[film].append(x)
        V = [v for v in self.videos() if not only or v["id"] == only]
        if only and not V: raise Refused("This video is not there any more.")
        for v in V:
            born = os.path.getctime(there(v["id"])) - 2 if os.path.isdir(there(v["id"])) else 0
            out += self.happened(v, sorted((x for x in by.get(v["id"], []) if x[0] >= born), key=lambda x: x[0])); r = self.run(v["id"]) if v["project"] else None; c = self.cannot(v, r)
            if c: bad.append({"id": "p" + v["id"], "video": v["id"], "title": v["title"], "project": v["project"], "agent": "", "agent_name": "", "kind": "stuck", "text": c[0], "what_to_do": c[1], "detail": c[2]})
        if not only:
            mine = places.COPY
            for n, (at, _, o) in enumerate(L):
                line = lambda kind, text, title="", project="": out.append({"id": f"d{int(at)}_{n}", "at": at, "video": "", "title": title, "project": project, "agent": "", "agent_name": "", "kind": kind, "text": text, "what_to_do": None, "detail": ""}); port = re.search(r":(\d+)$", str(o.get("address") or ""))
                if o["what"] == "app starts" and (o["copy"] if o["copy"] is not None else not (port and 8770 <= int(port[1]) < 8790)) == mine: line("app_started", "The app started.")      # the checks write into the same diary
                elif o["what"] == "trash" and bool(o["copy"]) == mine: p = o["thing"] == "project"; n_ = f"The project {o['title']}" if p else f"\"{o['title']}\""; line("restored" if o["do"] == "restore" else "trashed", n_ + {"put": " was moved to the trash.", "restore": " is back from the trash.", "empty": " was deleted for good."}[o["do"]], o["title"], o["project"] or "")
        out = sorted((x for x in out if ms(x["at"]) > ms(t0) and (not t1 or ms(x["at"]) < ms(t1)) and (not want or x["kind"] in want)), key=lambda x: x["at"], reverse=True); n = min(MOST, len(out))
        while 0 < n < len(out) and ms(out[n]["at"]) == ms(out[n - 1]["at"]): n += 1      # what happened in one moment is never cut in two: the next page begins before it
        more = len(out) > n
        return {"items": [{**x, "at": stamp(x["at"])} for x in out[:n]], "more": more, "problems": bad}
    # ---------- 3. credits ----------
    def drawing(self, project):
        """the names of a project's agents and what each step gives, also of one that lies in the trash -> ({agent: name}, {step: [resource]})"""
        d = None
        try: d = FS.read(project)
        except (FS.SkillError, OSError):
            e = self.thrown(project); d = safe.read_json(os.path.join(places.TRASH, e["id"], "0", places.WORKFLOW)) if e else None
        L = d["agents"] if isinstance(d, dict) and isinstance(d.get("agents"), list) else []; return {a["id"]: a["name"] for a in L}, {f"{a['id']}.{n}": s["gives"] for a in L for n, s in enumerate(a["steps"])}
    def cost(self, i, title, project, folder, run=None, trashed=False, L=None):
        """what one video has taken: each step's sum stands in its run; the diary dates what the models took of it -> a row, or None: nothing is known"""
        if run:
            with run.lock: S = {k: s.get("credits") or 0 for k, s in run.S.items()}; says = [x["at"] for x in run.r["says"]]
        else: d = safe.read_json(os.path.join(folder, "flow.json"), {}) or {}; r = d.get("run") or {}; S = {k: s.get("credits") or 0 for k, s in (r.get("steps") or {}).items()}; says = [x.get("at") or 0 for x in r.get("says") or []]
        N, G = self.drawing(project); dated, A, loose = {}, {}, 0.0
        for at, _, o in self.of_video(i, folder, L):
            if o["what"] == "flow job" and o["worth"] and o["step"]: m = dated.setdefault(o["step"], {}); m[month(at)] = m.get(month(at), 0) + C.credits(o["worth"], o["model"] or "default")
        if not S and not dated: return None
        try: end = max(says) if says and max(says) else os.path.getmtime(os.path.join(folder, "flow.json"))
        except OSError: end = time.time()
        E = {}
        if run and hasattr(run, "Q"):
            with run.lock: E = {k: x["credits"] for k, x in run.usually()[0].items() if x.get("credits") is not None}
        for k in {**S, **dated}:
            a = k.rsplit(".", 1)[0]; x = A.setdefault(a, {"name": N.get(a) or pretty(a), "months": {}, "expected": None}); M = x["months"]; rest = S.get(k, 0) - sum(dated.get(k, {}).values())
            for m, c in dated.get(k, {}).items(): M[m] = M.get(m, 0) + c
            if rest > 0.05:                                                    # a voice, a tool, or work from before the diary: the month its last thing was made
                T = [os.path.getmtime(f) for g in G.get(k, []) for f in glob.glob(os.path.join(glob.escape(folder), "Made", g, "v*.json"))]; m = month(max(T) if T else end); M[m] = M.get(m, 0) + rest; loose += rest
            if E.get(k) is not None: x["expected"] = (x["expected"] or 0) + E[k]
        return {"video": i, "title": title, "project": project, "trashed": trashed, "agents": A, "expected": sum(E.values()) if E else None, "loose": loose}
    def books(self):
        L, out, unknown = self.lines(), [], []
        for v in self.videos():
            r = self.run(v["id"]) if v["project"] else None; x = self.cost(v["id"], v["title"], v["project"], there(v["id"]), r, L=L) if r and not r.d.get("old") else None
            if x: out.append(x)
            elif not r or r.d.get("old"): unknown.append(v["title"])
        for e in self.entries(): out += self.cost_of(e, L)
        out = [x for x in out if any(sum(y["months"].values()) for y in x["agents"].values())]
        return out + [x for x in safe.read_json(os.path.join(places.TRASH, "gone.json"), []) or [] if isinstance(x, dict) and x.get("agents")], unknown
    def cost_of(self, e, L=None): return [x for m in e["moves"] if m.get("video") for x in [self.cost(m["video"], m["title"], m["project"], os.path.join(places.TRASH, e["id"], m["in"]), trashed=True, L=L)] if x]
    def usage(self, which=None):
        which = str(which or month(time.time()))
        if which != "all" and not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", which): raise Refused("month is a month like 2026-12, or all")
        B, unknown = self.books(); months, P, V, A = {}, {}, [], {}; of = lambda M: sum(M.values()) if which == "all" else M.get(which, 0)
        for b in B:
            c = whole = 0
            for a, x in b["agents"].items():
                for m, n in x["months"].items(): months[m] = months.get(m, 0) + n
                mine, all_ = of(x["months"]), sum(x["months"].values()); c += mine; whole += all_; y = A.setdefault((b["project"], a), {"project": b["project"], "agent": a, "name": x["name"], "credits": 0, "all_time": 0, "expected": None}); y["credits"] += mine; y["all_time"] += all_
                if x["expected"] is not None: y["expected"] = x["expected"]    # of one video: the same for all of a project
            P[b["project"]] = P.get(b["project"], 0) + c; V.append({"video": b["video"], "title": b["title"], "project": b["project"], "credits": round(c), "all_time": round(whole), "expected": round(b["expected"]) if b["expected"] is not None else None, "trashed": b["trashed"]})
        lacks = ["The talks with agents, the assistant, the tests of one agent and the learner are not in these numbers."]
        if (n := [quoted(b["title"]) for b in B if b["loose"] > 1]): lacks.append(f"Part of the credits of {names(n)} has no day of its own: it stands in the month of the agent's last work.")
        if unknown: lacks.append(f"What {names([quoted(x) for x in unknown])} took is not known: made without agents, or before the app kept it.")
        if (n := [quoted(b["title"]) for b in B if b["expected"] is None]): lacks.append(f"What is usual is not known for {names(n)}.")
        lacks.append("Videos deleted before the app had a trash are not counted."); top = lambda L: sorted(L, key=lambda x: (-x["credits"], -x.get("all_time", 0)))
        return {"month": which, "credits": round(sum(P.values())), "months": [{"month": m, "credits": round(c)} for m, c in sorted(months.items(), reverse=True)], "projects": top([{"project": p, "credits": round(c)} for p, c in P.items()]), "videos": top(V), "agents": top([{**x, "credits": round(x["credits"]), "all_time": round(x["all_time"]), "expected": round(x["expected"]) if x["expected"] is not None else None} for x in A.values()]), "missing": lacks}
    # ---------- 4. search and recent ----------
    def search(self, q):
        W = fold(q).split()[:8]
        if not W: return {"items": []}
        L, V = [], self.videos(); hit = lambda t: all(w in fold(t) for w in W)
        def add(kind, i, name, project="", video="", **more):
            if hit(name): L.append(({"project": 0, "video": 1, "agent": 2, "notification": 3}[kind], not fold(name).startswith(W[0]), {"kind": kind, "id": i, "name": name, "project": project, "video": video, **more}))
        for n in FS.names():
            add("project", n, n, n)
            try: A = FS.on(FS.read(n))["agents"]
            except (FS.SkillError, OSError): continue
            for a in A: add("agent", a["id"], a["name"], n)
        for v in V: add("video", v["id"], v["title"], v["project"], v["id"], state=v["state"])
        items, T, _ = self.items()
        for x in items: add("notification", x["id"], x["title"], T.get(x["video"], {}).get("project", ""), x["video"], open=x["open"])
        return {"items": [x for *_, x in sorted(L, key=lambda x: x[:2])][:FOUND]}
    def recent(self):
        opened = {}
        for at, _, o in self.lines():
            if o["what"] == "video" and o["opened"]: opened[short_id(o["opened"])] = at
        out = []
        for v in self.videos():
            d = there(v["id"]); T = [os.path.getmtime(f) for f in (os.path.join(d, "flow.json"), os.path.join(d, "project.json")) if os.path.isfile(f)]
            if not T: continue
            a = opened.get(v["id"], 0); a = a if a >= os.path.getctime(d) - 2 else 0; out.append({"video": v["id"], "name": v["title"], "project": v["project"], "state": v["state"], "at": max(a, *T), "why": "opened" if a > max(T) else "changed"})
        return {"items": [{**x, "at": stamp(x["at"])} for x in sorted(out, key=lambda x: -x["at"])[:RECENT]]}
    # ---------- 5. the trash ----------
    # Things are only ever RENAMED into the trash and back, on the same disk: whole or not at all, never copied, never over something that is there.
    @staticmethod
    def entries():
        out = []
        for d in os.listdir(places.TRASH) if os.path.isdir(places.TRASH) else []:
            e = safe.read_json(os.path.join(places.TRASH, d, "about.json")) if re.fullmatch(r"[0-9a-f]{12}", d) else None
            if isinstance(e, dict) and e.get("id") == d and any(os.path.exists(os.path.join(places.TRASH, d, m["in"])) for m in e["moves"]): out.append(e)
        return sorted(out, key=lambda e: -e["at"])
    def entry(self, i):
        e = next((e for e in self.entries() if e["id"] == str(i or "")), None)
        if not e: raise Refused("This is not in the trash.")
        return e
    def thrown(self, project):
        """the entry of a project that lies in the trash, or None"""
        return next((e for e in self.entries() if e["what"] == "project" and not e.get("old") and e["name"].lower() == str(project).lower()), None)
    def trash(self): return {"items": [{"id": e["id"], "what": e["what"], "name": e["title"], "project": e["project"], "at": stamp(e["at"]), "from": e["moves"][0]["from"], "size": e["size"], "videos": sum(bool(m.get("video")) for m in e["moves"])} for e in self.entries()]}
    @staticmethod
    def place(f): return places.at(f)                                 # a full path stays as it is
    @staticmethod
    def written(f):
        return places.name(f).replace("\\", "/")
    TRIES = 24
    @staticmethod
    def shift(a, b, tries):
        for k in range(tries):                                                    # Windows, OneDrive or a player may hold a file for a moment
            try: return os.rename(a, b)
            except FileExistsError: raise
            except PermissionError:
                if k == tries - 1: raise
                time.sleep(0.25)
    def shift_all(self, pairs):
        """all of them, or none"""
        done = []
        try:
            for a, b in pairs: os.makedirs(os.path.dirname(b), exist_ok=True); self.shift(a, b, self.TRIES); done.append((a, b))
        except OSError as e:
            print("trash:", repr(e), flush=True)
            stuck = 0
            for a, b in reversed(done):
                try: self.shift(b, a, 60)
                except OSError as x: print("trash: not back", repr(x), flush=True); stuck += 1
            if stuck: raise Refused("Another program is using its files, so only a part of it was moved. Nothing is lost: close what shows it, then bring it back from the trash.")      # its note stays, so the trash shows it
            raise Refused("Another program is using one of its files, so it was not moved. Nothing was changed. Close what shows it and try again.")
    def busy(self, i, r):
        """what is at work on this video -> a sentence, or "" """
        a, n = self.app, f"projects/{i}"; here = a.name() == n; now = a.phone.copies.now
        if r and r.at_work() or r and any(t.d.get("skill") == r.d.get("skill") for t in list(a.flows.tests.values())): return "is being made at this moment. Stop it first."
        if here and a.chat and (a.chat.at_work() or a.chat.waits_for_limit()) or a.crew and a.crew.running() and getattr(a.crew, "video", None) == n: return "is being worked on by Claude. Wait until it is done, or press Stop."
        if a.making and a.making["busy"] and a.making.get("project") == n: return "is being written to its file. Wait until that is done."
        if any(not u.d.get("done") and u.d["video"] == i and time.time() - u.d["at"] < 600 for u in list(a.phone.ups.values())): return "is getting a file from the phone. Wait until it has arrived."
        if now and now.get("r") is not None and same(now["r"].folder) == same(there(i)): return "is being copied for the phone. Try again in a moment."
        return ""
    def put(self, what, i):
        """moves a video, or a project with its videos, into the trash -> the id of what lies there"""
        i = str(i or "")
        with self.guard:
            fl = self.app.flows
            if what == "video":
                i = short_id(i)
                try: d = library.folder(APP, f"projects/{i}")
                except ValueError: raise Refused("This video is not there any more.")
                v = next((v for v in self.videos() if v["id"] == i), {"id": i, "title": i, "project": ""}); V, title, project, moves = [v], v["title"], v["project"], []
            elif what in ("project", "old skill"):
                f = FS.path(i) if what == "project" else OLD.path(i)
                if not os.path.isfile(f) or what == "project" and i not in FS.names(): raise Refused("This project is not there any more.")
                V, title, project, moves = [v for v in self.videos() if v["project"] == i] if what == "project" else [], i, i, [{"from": self.written(os.path.dirname(f) if what == "project" or not os.path.isfile(FS.path(i)) else f), "in": "0"}]; l = fl.learners.get(i)
                if what == "project": fl.aparts.let_go(i)
                if what == "project" and (l and l.works or any(t.d.get("skill") == i for t in list(fl.tests.values())) or any(k[0] == i and c.at_work() for k, c in list(fl.chats.items()))): raise Refused(f"An agent of {i} is at work. Wait until it is done.")
            else: raise Refused("what is video or project")
            moves += [{"from": f"projects/{v['id']}", "in": f"0/{places.VIDEOS}/{os.path.basename(there(v['id']))}" if moves else "0", "video": v["id"], "title": v["title"], "project": v["project"], **({"inside": True} if moves else {})} for v in V]      # the videos of a project lie in its folder and go with it
            def look():
                for v in V:
                    why = self.busy(v["id"], fl.runs.get(same(there(v["id"]))))
                    if why: raise Refused(f"\"{v['title']}\" {why}")
            look()
            if self.app.name() in [f"projects/{v['id']}" for v in V]: self.app.shut()
            for v in V: self.run(v["id"])                                      # read now, so nobody else reads one between the look and the move
            with contextlib.ExitStack() as held:                               # no run of theirs can begin from here on
                L = {same(there(v["id"])): None for v in V}
                for k in sorted(L):
                    L[k] = fl.runs.get(k)
                    if L[k]: held.enter_context(L[k].lock)
                held.enter_context(fl.guard); look()
                if any(fl.runs.get(k) is not r for k, r in L.items()): raise Refused("It is being opened at this moment. Try again.")
                for r in L.values(): r and r.rest()                            # it is only let go, not stopped: what waited for him waits again when it is back
                if what == "project": held.enter_context(FS._locked(i))
                e = {"id": uuid.uuid4().hex[:12], "what": "video" if what == "video" else "project", "old": what == "old skill", "name": i, "title": title, "project": project, "at": round(time.time(), 2), "moves": moves, "size": sum(os.path.getsize(p) if os.path.isfile(p) else library.size(p) for p in (self.place(m["from"]) for m in moves if not m.get("inside")))}; base = os.path.join(places.TRASH, e["id"])
                safe.write_json(os.path.join(base, "about.json"), e)           # first the note, then the thing: whatever happens between, it can be found and put back
                try: self.shift_all([(self.place(m["from"]), os.path.join(base, m["in"])) for m in moves if not m.get("inside")])
                except Refused: self.rid(base); raise
                for k in L: fl.runs.pop(k, None)
            if what == "project":
                fl.drop_chats(i); l = fl.learners.pop(i, None); l and l.close()
            self.after("put", e); return e["id"]
    def put_file(self, project, what, i):
        """one thing that lies in a project goes to the trash: a recording, a material, a finished video a workflow was made from -> the id of what lies there"""
        import footage; fl = self.app.flows
        with self.guard:
            if what == "recording":
                c = next((c for c in footage.cards(project) if c["name"] == i), None)
                if not c or not footage.there(c): raise Refused("This recording is not there any more.")
                if c.get("at"): raise Refused("This recording lies outside the project. The app does not touch it there.")
                p = footage.path(c)
                for d in footage.used(project).get(i, []):
                    if (r := fl.runs.get(same(d))) and r.at_work(): raise Refused(f"\"{flow_tools.title_of(r)}\" is being made with this recording at this moment.")
            elif what == "material":
                top = places.project(project, places.FIXED); p = os.path.join(top, *i.split("/"))
                if not i or not safe.inside(p, top) or not os.path.isfile(p): raise Refused("This is not there any more.")
            else: raise Refused("this cannot go to the trash")
            e = {"id": uuid.uuid4().hex[:12], "what": what, "old": False, "name": i, "title": os.path.basename(p), "project": project, "at": round(time.time(), 2), "moves": [{"from": self.written(p), "in": "0"}], "size": os.path.getsize(p) if os.path.isfile(p) else library.size(p)}; base = os.path.join(places.TRASH, e["id"])
            safe.write_json(os.path.join(base, "about.json"), e)
            try: self.shift_all([(p, os.path.join(base, "0"))])
            except Refused: self.rid(base); raise
            if what == "recording": c["cleared"] = footage.now(); footage.write(c)
            self.after("put", e); return e["id"]
    @staticmethod
    def rid(base):
        """an entry that holds nothing any more. Never with something in it"""
        if set(os.listdir(base)) <= {"about.json"}:
            with contextlib.suppress(OSError): os.remove(os.path.join(base, "about.json")); os.rmdir(base)
    def after(self, do, e):
        diary.note("trash", do=do, thing=e["what"], title=e["title"], project=e["project"], copy=places.COPY); self.app.tell({"type": "flow_skill", "name": e["project"]}); self.told("trash")
    def restore(self, i):
        with self.guard:
            e = self.entry(i); base = os.path.join(places.TRASH, e["id"]); home = self.home_of(e)
            if e["what"] in THINGS:
                if home not in FS.names(): raise Refused(f"Its project {e['project']} is not there. Bring that back first." if self.thrown(e["project"]) else f"Its project {e['project']} is not there any more.")
                e["moves"][0]["from"] = f"workspace/Projects/{home}/" + e["moves"][0]["from"].split("/", 3)[3]      # it may have got another name meanwhile
            P = [(os.path.join(base, m["in"]), places.new_video(e["name"], home) if m.get("video") else self.place(m["from"])) for m in e["moves"] if not m.get("inside")]; P = [(a, b) for a, b in P if os.path.exists(a)]
            if e["what"] == "project" and any(os.path.exists(b) for a, b in P): raise Refused(f"There is another project named {e['name']} now. Rename that one first.")
            if any(os.path.exists(b) for _, b in P) or e["what"] == "video" and places.video(e["name"]): raise Refused("Another file lies in its place now. Give that one another name first." if e["what"] in THINGS else "Another video lies in its place now. Move that one to the trash first.")
            if e["what"] == "video" and e["project"] and e["project"] not in FS.names() and self.thrown(e["project"]): raise Refused(f"Its project {e['project']} is in the trash too. Bring that back first.")
            with self.app.flows.guard:
                self.shift_all(P)
                for _, b in P: self.app.flows.runs.pop(same(b), None)
            self.rid(base); places._seen.clear(); e["what"] == "video" and self.follow(e, home); e["what"] in ("project", "reference") and take_apart.bring(home if e["what"] == "reference" else e["name"]); self.after("restore", e)
            return {"ok": True, "what": e["what"], **({"video": e["name"]} if e["what"] == "video" else {"project": home if e["what"] in THINGS else e["name"]})}
    @staticmethod
    def home_of(e):
        """the project a thing of the trash goes back to: it may have got another name meanwhile"""
        n, seen = e["project"], set()
        while n and n not in FS.names() and n not in seen:
            seen.add(n); n = next((x for x in FS.names() if any(h.get("did") == f"renamed from {n}" for h in FS.read(x).get("history") or [])), "")
        return n
    def follow(self, e, n):
        if not n or n == e["project"]: return
        import workspace; to = there(e["name"]); workspace.follow(to, places.new_video(e["name"], e["project"]), to); f = os.path.join(to, "flow.json"); d = safe.read_json(f)
        if isinstance(d, dict): safe.write_json(f, {**d, "skill": n})
    def empty(self, i):
        """gone for good: this one, and nothing else"""
        with self.guard:
            e = self.entry(i); base = os.path.join(places.TRASH, e["id"])
            if not re.fullmatch(r"[0-9a-f]{12}", e["id"]) or same(os.path.dirname(os.path.realpath(base))) != same(os.path.realpath(places.TRASH)): raise Refused("This is not in the trash.")
            f = os.path.join(places.TRASH, "gone.json"); have = safe.read_json(f, []) or []; had = {(x["video"], x.get("entry")) for x in have}; new = [{**x, "entry": e["id"]} for x in self.cost_of(e) if (x["video"], e["id"]) not in had]; new and safe.write_json(f, have + new)      # what it cost stays in the sums, nothing else of it
            def force(fn, p, err):
                with contextlib.suppress(OSError): os.chmod(p, stat.S_IWRITE | stat.S_IREAD); fn(p)
            for m in e["moves"]:
                if m.get("inside"): continue
                p = os.path.join(base, os.path.basename(m["in"]))
                for _ in range(12):
                    if os.path.isdir(p): shutil.rmtree(p, onexc=force)
                    elif os.path.exists(p): force(os.remove, p, None)
                    if not os.path.exists(p): break
                    time.sleep(0.25)
            self.rid(base); [shutil.rmtree(places.cache(places.new_video(m["video"], m["project"])), ignore_errors=True) for m in e["moves"] if m.get("video") and not places.video(m["video"])]
            if os.path.exists(os.path.join(base, "about.json")) and any(os.path.exists(os.path.join(base, m["in"])) for m in e["moves"]): raise Refused("Not all of it could be deleted: another program is using one of its files. Try again.")
            self.after("empty", e); return {"ok": True}
    # ---------- 6. a problem reported ----------
    KEEP = ("at", "what", "do", "event", "video", "skill", "branch", "step", "mode", "model", "worth", "seconds", "ok", "how", "state", "run", "job", "flow", "port", "reach", "on", "thing", "size", "letters", "did", "copy")      # of a diary line: never a text, an answer, a call or a path
    HOLDS = ["your sentence", "the app's version, this PC's Windows and free disk", "the last three days of the diary: when what happened to which video, without any text", "the app's own log since it started: no texts, files only by name", "every video's title and project, and the state, credits and error of each step", "the settings, without your name, folders and the voice key's place"]
    def scrub(self, t, most=300):
        """a line for the report: files only by their names, nothing that looks like a key, no long quoted text"""
        t = str(t); L = [self.app.key, *(v for v in getattr(self.app.phone.link, "d", {}).values() if isinstance(v, str) and len(v) > 7)]
        for s in L: t = t.replace(s, "<hidden>")
        t = re.sub(r"AIza[\w\-]{10,}", "<hidden>", t); t = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "<address>", t)
        t = re.sub(r"(?:\b[A-Za-z]:[\\/]|\\\\)[^\n\"'<>|*?]*", lambda m: re.split(r"[\\/]+", m[0].rstrip("\\/"))[-1], t); t = t.replace(os.path.basename(SU.key_state()["path"]), "<hidden>")
        t = re.sub(r"[A-Za-z0-9_\-]{20,}", lambda m: "<hidden>" if re.search(r"\d", m[0]) and re.search(r"[A-Z]", m[0]) and re.search(r"[a-z]", m[0]) or re.fullmatch(r"[0-9a-f]{32,}", m[0]) else m[0], t)
        t = re.sub(r"\"[^\"\n]{40,}\"|'[^'\n]{40,}'", "\"<text>\"", t); return t if len(t) <= most else t[:most] + "..."
    def report(self, text):
        text = str(text or "").strip()[:8000]
        if not text: raise Refused("Write what went wrong first.")
        D = []
        for day in reversed(diary.days()[:3]):
            with open(os.path.join(diary.LOGS, day + ".jsonl"), encoding="utf-8", errors="replace") as f:
                for l in f:
                    try: o = json.loads(l)
                    except ValueError: continue
                    if isinstance(o, dict): D.append(json.dumps({k: self.scrub(o[k], 80) if isinstance(o[k], str) else o[k] for k in self.KEEP if o.get(k) is not None and isinstance(o[k], (str, int, float))}, ensure_ascii=False))
        try:
            with open(os.path.join(self.home, "app.log"), encoding="utf-8", errors="replace") as f: log = [self.scrub(l.rstrip("\n")) for l in f.readlines()[-600:]]
        except OSError: log = ["(this app was started without a log)"]
        runs = []
        for v in self.videos():
            r = self.run(v["id"]) if v["project"] else None; x = {"video": v["id"], "title": v["title"], "project": v["project"], "state": v["state"]}
            if r:
                with r.lock: x.update(wrong=self.scrub(r.wrong), hold=bool(r.r["hold"]), parked=bool(r.r["parked"]), stopped=(r.r.get("halted") or {}).get("why", ""), materials=len(r.d["materials"]), notes=len(r.r["notes"]), questions=[q["state"] for q in r.r["questions"]], requests=[q["state"] for q in r.r["requests"]], steps={k: {"state": s["state"], "mode": s.get("mode", ""), "credits": round(s["credits"]), "seconds": round(s["seconds"]), **({"error": plain(s["error"])[0], "raw": self.scrub(s["error"], 200)} if s.get("error") else {})} for k, s in r.S.items()}, resources={k: {"state": s["state"], "version": s["v"]} for k, s in r.R.items()})
            runs.append(x)
        S = {k: v for k, v in self.app.settings.d.items() if library.Settings.RULES[k][1] not in (str, "name")}; js = lambda o: json.dumps(o, ensure_ascii=False, indent=1); head = [text, "", f"Written {time.strftime('%Y-%m-%d %H:%M:%S')}", f"App {self.version()}, Python {platform.python_version()}, {platform.platform()}", f"Free disk: {round((safe.free_bytes(places.SPACE) or 0) / 1e9)} GB", "", "What is in this file:", *(f"- {x}" for x in self.HOLDS)]
        os.makedirs(diary.LOGS, exist_ok=True); name = f"report {time.strftime('%Y-%m-%d %H%M%S')}.zip"; f = os.path.join(diary.LOGS, name)
        with zipfile.ZipFile(f, "x", zipfile.ZIP_DEFLATED) as z:
            for n, t in (("report.txt", "\n".join(head)), ("diary.jsonl", "\n".join(D[-6000:])), ("app.log", "\n".join(log)), ("runs.json", js(runs)), ("settings.json", js(S))): z.writestr(n, t)
        diary.note("report", name=name); return {"ok": True, "file": f.replace("\\", "/"), "name": name, "holds": self.HOLDS}
    # ---------- 7. a project as one file ----------
    @staticmethod
    def carriers(d):
        """every agent, as main has it and as each branch changes it: what may name files -> [the dict that holds fixed and examples]"""
        L = list(d["agents"])
        for b in d["branches"].values():
            for v in ((b.get("changes") or {}).get("agents") or {}).values():
                if v: L.append(v["new"] if isinstance(v.get("new"), dict) else v)
        return [a for a in L if isinstance(a, dict)]
    def export(self, a):
        n = str(a.get("project") or "")
        if n not in FS.names(): raise Refused("This project is not there any more.")
        d = FS.read(n)
        if not d["trusted"]: raise Refused(f"The project {n} is not trusted yet: it cannot be given on." if d.get("outside") else f"The project {n} was changed outside the app: it cannot be given on.")
        if a.get("pick"):
            got = self.app.pick("into", places.SPACE)
            if not got: return {"ok": False}
            to = got[0]
        else: to = self.app.may(a["folder"], True) if a.get("folder") else places.SPACE
        d = {**{k: json.loads(json.dumps(d[k])) for k in ("resources", "agents", "branches", "numbers", "shape") if k in d}, "kind": "flow", "format": 2, "name": n, "version": 1, "history": []}; F, lack = {}, []; never = {same(SU.key_state()["path"]), same(OLD.KEYF)}; roots = {}      # F: {path in the file: path here}
        own = places.project(n, places.FIXED); mats = f"{PACK}/0/{places.FIXED}"; mine = lambda f: f"{mats}/{os.path.relpath(f, own)}".replace("\\", "/")
        for f in project_files.usable(n): F[mine(f)] = f                        # all its materials go with it
        if F: roots["materials"] = mats
        def take(f):
            if same(f) in never or not os.path.exists(f): return None
            if safe.inside(f, own) and self.inside(mine(f), F): return mine(f)
            if same(f) not in roots:
                k = f"{PACK}/{len(roots)}"; lib = os.path.isfile(f) and os.path.basename(f) == "index.json"; top = os.path.dirname(f) if lib else f      # a library: its list, and everything beside it that the list names
                if os.path.isfile(f) and not lib: F[f"{k}/{os.path.basename(f)}"] = f
                else:
                    import hands; code_ = same(f) == same(places.project(n, places.CODE)); code_ and lack.extend(f"in the workshops: {x}" for x in hands.packing(n)[1])
                    for L in [hands.packed(n)] if code_ else ([os.path.join(p, x) for x in L] for p, _, L in os.walk(top)):
                        for q in L:
                            if same(q) not in never: F[f"{k}/{os.path.relpath(q, os.path.dirname(top) if not lib else top)}".replace("\\", "/")] = q
                roots[same(f)] = f"{k}/{os.path.basename(f)}"
            return roots[same(f)]
        for g in self.carriers(d):
            for x in g.get("fixed") or []:
                if x.get("files"): x["files"] = [q for f in FS.files_of(x) if (q := take(f))]; x["files"] or lack.append(x["name"])
                if "files" in x and not x["files"]: del x["files"]
            for x in g.get("examples") or []:
                if x.get("file"):
                    q = take(x["file"] if os.path.isabs(x["file"]) else places.at(x["file"]))
                    if q: x["file"] = q
                    else: del x["file"]; lack.append(x["name"])
        shelf = {k: q for k, f in self.shelves(n).items() if (not os.path.isdir(f) or os.listdir(f)) and (q := take(f))}      # what its videos built and its own code go with it; its videos do not
        total = sum(os.path.getsize(f) for f in F.values()); d["sig"] = FS._sig(d); os.makedirs(to, exist_ok=True)
        if total > BIG: raise Refused(f"The files of {n} are together larger than {BIG >> 30} GB: too much for one file.")
        if total > (safe.free_bytes(to) or 0) - 5e8: raise Refused("There is not enough free space on the disk for this file.")
        f = self.free(os.path.join(to, f"{n}.project.zip")); tmp = f"{f}.{uuid.uuid4().hex[:6]}.part"; H = {}
        try:
            with zipfile.ZipFile(tmp, "x", zipfile.ZIP_DEFLATED, compresslevel=4) as z:
                for q, src in F.items():
                    h = hashlib.sha256()
                    with open(src, "rb") as r, z.open(q, "w", force_zip64=True) as w:
                        while b := r.read(1 << 20): h.update(b); w.write(b)
                    H[q] = h.hexdigest()
                s = json.dumps(d, ensure_ascii=False, indent=1); z.writestr("skill.flow", s); z.writestr("project.json", json.dumps({"kind": "project file", "format": 1, "name": n, "app": self.version(), "skill": hashlib.sha256(s.encode()).hexdigest(), "files": H, **({"shelf": shelf} if shelf else {}), **({"materials": mats} if "materials" in roots else {})}, ensure_ascii=False, indent=1))
            os.rename(tmp, f)
        finally:
            with contextlib.suppress(OSError): os.remove(tmp)
        diary.note("project file", do="export", skill=n); self.exported.add(f.replace("\\", "/")); return {"ok": True, "file": f.replace("\\", "/"), "name": os.path.basename(f), "holds": [f"{len(d['agents'])} agents, their instructions and rules", *([f"{len(F)} files of its materials and code"] if F else []), *(["the things its videos built"] if shelf else [])], "left_out": list(dict.fromkeys(lack))}
    @staticmethod
    def shelves(n):
        """where a project keeps what its videos built: one file of things as code (engine/shot_shelf.py), one folder of drawn ones"""
        import shot_shelf; return {"code": shot_shelf.file(n), "things": places.project(n, places.SHELF, "drawn"), "own code": places.project(n, places.CODE)}
    def lay_shelf(self, n, S, H, home):
        """the shelf out of a project's file, laid where the project of this name looks for it -> [what was laid]. S: {code | things: its path in the file}. Checked like all of the file: only what a shelf can hold"""
        import flow_tools_mc; laid = []; there = self.shelves(n)
        if not isinstance(S, dict) or not set(S) <= set(there) or not all(self.inside(q, H) for q in S.values()): raise ValueError("the shelf in the file is broken")
        if "code" in S:
            D = json.load(open(os.path.join(home, *S["code"].split("/")[1:]), encoding="utf-8")); word = lambda v: isinstance(v, str)
            if not isinstance(D, dict) or not all(re.fullmatch(r"[a-z][a-z0-9_]*", k) and isinstance(x, dict) and all(word(x.get(q)) for q in ("code", "sig", "from")) and isinstance(x.get("size"), list) and len(x["size"]) == 3 and all(type(v) in (int, float) for v in x["size"]) and isinstance(x.get("blocks"), list) and all(map(word, x["blocks"])) for k, x in D.items()): raise ValueError("the shelf in the file is broken")
            for x in D.values():
                try: flow_tools_mc.guard(x["code"])
                except flow_tools_mc.Bad as e: raise ValueError(f"the shelf in the file is broken: {e}")
        for k, q in S.items():
            to, src = there[k], os.path.join(home, *q.split("/")[1:])
            if os.path.exists(to): os.rename(to, f"{to} before {time.strftime('%Y-%m-%d %H%M%S')}")      # left by a project of this name that is gone: kept, never mixed in
            laid.append(to)
            if k == "code": safe.write_json(to, {x: {y: v[y] for y in ("code", "sig", "size", "blocks", "from")} for x, v in D.items()})
            else:
                if k == "own code" and not self.only_code(src): raise ValueError("the code in the file is broken")
                os.makedirs(os.path.dirname(to), exist_ok=True); shutil.move(src, to)
        return laid
    @staticmethod
    def only_code(src):
        """what may lie in a project's own code: tools (.py), and kits: kit/<date>/ with kit.json, its pieces (.js) and their pictures (.jpg), and the workshops of agents with hands (engine/hands.py): <agent>/ with what it put there. Nothing of it runs before his yes"""
        import re; F = [os.path.relpath(os.path.join(t, f), src).replace("\\", "/") for t, _, L in os.walk(src) for f in L]
        return bool(F) and all(re.fullmatch(r"[^/]+\.py|kit/[\w .-]+/(kit\.json|[a-z][a-z0-9_]*\.(js|jpg))|(?!kit/)[a-z][a-z0-9_]*/.+", f, re.I) for f in F)
    @staticmethod
    def free(f):
        stem, ext = f[:-len(".project.zip")], ".project.zip"; n = 2
        while os.path.exists(f): f = f"{stem} {n}{ext}"; n += 1
        return f
    def would_run(self, name):
        """what his yes to a project from a file sets free, in plain words, and the sign that yes holds for"""
        d = FS.read(str(name or ""))
        if d["trusted"]: raise Refused(f"The project {d['name']} is trusted already.")
        if not d.get("outside"): raise Refused(FS.not_run(d))
        A = {}
        for o in [FS.on(d, b) for b in FS.branches(d)]:
            for g in o["agents"]: A.setdefault(g["id"], []).append(g)
        G = [g for L in A.values() for g in L]; own = lambda t: quoted(one_line(str(t).replace("\"", "'"), 40)); T = list(dict.fromkeys(t for g in G for t in [g.get("tool"), *(s.get("tool") for s in g["steps"])] if t in flow_tools.TOOLS)); H = [h for g in G for s in g["steps"] for h in [*(s.get("before") or []), *self.listed(s.get("check"))]]; mine = FS.code_files(d["name"])
        models = [own(L[0]["name"]) for L in A.values() if any(g["kind"] != "tool" for g in L)]; top = FS.numbers(d)["video"]; code = bool(mine) or any(flow_tools.runs_code(x) for x in [*T, *H]) or any(g.get("hands") for g in G)      # an agent with all its tools runs programs of its own
        say = [f"It came from a file. With your yes this can run on this PC: {names(models, 8)}, with the instructions that stand in the file" if models else "It came from a file. With your yes it can run on this PC", *([f"these tools of the app: {', '.join(pretty(t) for t in T)}"] if T else []), *([f"{len(P)} finished pieces that came with it (they are code, run on a page of their own)"] if (P := [f for f in FS.kit_files(d["name"]) if f.endswith(".js")]) else []), *([f"the program code that came with it ({names([own(os.path.basename(f)) for f in mine], 6)})"] if mine else []), f"up to {round(top):,} credits for a video" if top else "with no ceiling of credits for a video"]
        text = "; ".join(say) + "." + ((" It brings program code, and this PC runs it." if mine else " Its agents write program code, and this PC runs it.") + " Such code can do everything you can do here: read, change and delete your files, and send them away. Say yes only if you know who made this project." if code else "")
        return {"ok": True, "project": d["name"], "sign": FS.seal(d), "agents": len(A), "tools": T, "code": code, "say": text}
    @staticmethod
    def listed(x): return [x] if isinstance(x, str) else list(x or [])
    @staticmethod
    def rebuilt(d):
        """a project out of a file, made anew from the fields the app knows, for main and for every branch as it is when it is laid over main: nothing of the file's own text is kept beside them.
        -> (resources, agents) of main, {branch: the same}"""
        texts = lambda v: isinstance(v, list) and all(isinstance(x, str) for x in v); no = lambda x, why: (_ for _ in ()).throw(FS.SkillError(f"{one_line(x.get('name'), 60)}: {why}"))
        def one(o, main=None):
            M = {x["id"]: x for x in (main or {}).get("agents") or []}; out = {"resources": [], "agents": []}
            for r in o["resources"]:
                FS.known(r, "resource"); r = {"id": r["id"], **FS.resource(r)}; r.get("view") in (None, *flow_tools.VIEWS) or no(r, "the app does not know this way to show it"); out["resources"].append(r)
            for g in o["agents"]:
                FS.known(g, "agent"); x = {"id": g["id"], **FS.agent(g)}
                if M.get(g["id"], {}).get("fresh") and "fresh" in g: x["fresh"] = bool(g["fresh"])      # taken back on a branch
                x["effort"] in (*OLD.EFFORTS, "xhigh", "max") or no(x, "the app does not know this effort"); x["tools"] is None or texts(x["tools"]) or no(x, "its tools are broken"); x["tool"] is None or isinstance(x["tool"], str) or no(x, "its tool is broken")
                isinstance(x["gets"], list) and all(isinstance(q, dict) and isinstance(q.get("give"), str) and re.fullmatch(r"[a-z][a-z_]*", q["give"]) for q in x["gets"]) or no(x, "what it gets is broken")
                for s in x["steps"]: (s.get("tool") is None or isinstance(s["tool"], str)) and texts(s.get("before") or []) and texts(Desk.listed(s.get("check"))) or no(x, "a step is broken")
                out["agents"].append(x)
            return FS.numbered(FS.no_circle(FS.check(FS.tidy(out))))
        main = one(FS.on(d)); B = {}
        for b in d["branches"]:
            if FS.clean_branch(b) != b: raise FS.SkillError("the name of a branch is broken")
            B[b] = one(FS.on(d, b), main)
        return main, B
    def bring(self, a):
        """a project from a file. It is somebody's text until it is checked: only what a skill can hold comes in, and only files that lie in this very file.
        It is kept without this PC's signature: it can be looked at, and nothing of it runs until he trusts it (would_run, trust)"""
        if a.get("pick"):
            got = self.app.pick("pack")
            if not got: return {"ok": False}
            f = got[0]
        else: f = self.app.may(a.get("file"))
        broken = Refused("This is not a project file of this app, or it is broken. Nothing was taken in.")
        try:
            with zipfile.ZipFile(f) as z:
                I = {x.filename: x for x in z.infolist()}
                if len(I) != len(z.infolist()) or len(I) > 20000 or not {"project.json", "skill.flow"} <= set(I) or any(I[x].file_size > FS.MAX for x in ("project.json", "skill.flow")): raise broken
                m, s = json.loads(z.read("project.json")), z.read("skill.flow"); H = m["files"] if m.get("kind") == "project file" and m.get("format") == 1 else None
                if not isinstance(H, dict) or set(I) != set(H) | {"project.json", "skill.flow"} or hashlib.sha256(s).hexdigest() != m.get("skill"): raise broken
                ok = lambda q: q.isprintable() and re.fullmatch(rf"{PACK}/\d+/[^\\:*?\"<>|]+", q) and all(p.strip(" .") and p == p.rstrip(" .") and not safe.device(p) for p in q.split("/"))
                if not all(ok(q) for q in H) or len({q.lower() for q in H}) != len(H): raise broken
                size = sum(I[q].file_size for q in H)
                if size > BIG: raise Refused("This project file is too large.")
                raw = FS.validate(json.loads(s), "this file"); d, B = self.rebuilt(raw)
                if raw.get("numbers"): FS.set_numbers(d, raw["numbers"])
                if raw.get("shape"): FS.set_shape(d, raw["shape"])
                name = FS.clean_name(a.get("as") or m.get("name"))
                if a.get("look"): return {"ok": True, "file": str(f).replace("\\", "/"), "project": name, "agents": len(d["agents"])}      # only a look: nothing is taken in
                if name.lower() in [x.lower() for x in FS.names()]:
                    base, k = re.sub(r" \d+$", "", name)[:56], 2
                    while f"{base} {k}".lower() in [x.lower() for x in FS.names()]: k += 1
                    return {"ok": False, "why": f"There is a project named {name} already.", "exists": name, "as": f"{base} {k}", "file": str(f).replace("\\", "/")}
                if self.thrown(name): raise Refused(f"A project named {name} lies in the trash. Choose another name.")
                home = places.project(name, places.FIXED, f"from a file {uuid.uuid4().hex[:6]}"); mats = m.get("materials"); own_things = lambda q: isinstance(mats, str) and q.startswith(mats + "/")
                if mats is not None and (mats != f"{PACK}/0/{places.FIXED}" or not all(project_files.kind(q) for q in H if own_things(q))): raise broken
                lie = lambda q: places.project(name, places.FIXED, *q[len(mats) + 1:].split("/")) if own_things(q) else os.path.join(home, *q.split("/")[1:]); lack = []; whose = m.get("shelf") or {}; own_ = isinstance(whose, dict) and "own code" in whose      # its own tools are only known once he trusts it
                for g in [g for o in (d, *B.values()) for g in o["agents"]]:
                    for x in [*g["fixed"], *g["examples"]]:                     # either may name files in either way (flow_skill.named, flow_work.own_things): only what lies in this very file is kept
                        had = [*(x.pop("files", None) or []), *([x["file"]] if "file" in x else [])]; one = "file" in x; x.pop("file", None); F = [self.written(lie(q)) for q in had if self.inside(q, H)]
                        if len(F) < len(had): lack.append(x["name"])
                        if F: x.update({"file": F[0]} if one and len(had) == 1 else {"files": F})
                    lack += [f"the tool {t}" for t in [g.get("tool"), *(s.get("tool") for s in g.get("steps") or [])] if t and t not in flow_tools.TOOLS and not own_] + [f"the code {t}" for k, there in (("before", flow_tools.BEFORE), ("check", flow_tools.CHECKS)) for s in g.get("steps") or [] for t in self.listed(s.get(k)) if t not in there and not own_]
                d["branches"] = {b: {"made": FS.now(), "changes": FS.diff({k: d[k] for k in ("resources", "agents")}, o)} for b, o in B.items()}
                if size > (safe.free_bytes(places.SPACE) or 0) - 2e9: raise Refused("There is not enough free space on the disk for this project.")
                laid = []
                try:
                    for q, h in H.items():
                        to = lie(q); own_things(q) and laid.append(to); os.makedirs(os.path.dirname(to), exist_ok=True); x = hashlib.sha256()
                        with z.open(q) as r, open(to, "xb") as w:
                            while b := r.read(1 << 20): x.update(b); w.write(b)
                        if x.hexdigest() != h: raise broken
                    laid += self.lay_shelf(name, m.get("shelf") or {}, H, home)
                    n = FS.new(name, d, outside={"at": FS.now(), "file": os.path.basename(str(f))[:120]})
                except BaseException:
                    shutil.rmtree(home, ignore_errors=True)
                    for p in laid: shutil.rmtree(p, ignore_errors=True) if os.path.isdir(p) else os.path.exists(p) and os.remove(p)
                    for p in (os.path.dirname(home), places.project(name, places.SHELF), places.project(name)):
                        with contextlib.suppress(OSError): os.rmdir(p)          # empty now, when it was made for this one
                    raise
        except (zipfile.BadZipFile, KeyError, TypeError, AttributeError, UnicodeDecodeError, json.JSONDecodeError, NotImplementedError, RuntimeError, RecursionError, EOFError, OverflowError) as e: print("import:", repr(e), flush=True); raise broken
        except FS.SkillError as e: raise Refused(f"This project cannot be taken in: {e}.".replace("..", "."))
        except ValueError as e:
            if isinstance(e, Refused): raise
            print("import:", repr(e), flush=True); raise broken
        except OSError as e: print("import:", repr(e), flush=True); raise Refused("This file could not be read or written. Nothing was taken in.")
        diary.note("project file", do="import", skill=n); self.app.tell({"type": "flow_skill", "name": n}); self.told("projects"); return {"ok": True, "project": n, "lacks": list(dict.fromkeys(lack))}
    @staticmethod
    def inside(q, H): return isinstance(q, str) and (q in H or any(x.startswith(q.rstrip("/") + "/") for x in H) and bool(re.match(rf"{PACK}/\d+/.", q)))
    # ---------- 8. the profile ----------
    def version(self): return datetime.fromtimestamp(self.app.version / 1e9).strftime("%Y.%m.%d")
    def profile(self):
        p = self.app.phone.view(); return {"name": self.app.settings.d.get("user_name") or "", **account(), "pc": socket.gethostname(), "version": self.version(), "phone": {"on": p["on"], "paired": len(p["phones"]), "phones": p["phones"]}}

THINGS = ("recording", "material", "reference")                                  # what lies in a project and can go to the trash alone (put_file)
def holds(name):
    """a new video never takes the folder's name of one that lies in the trash: it could not come back"""
    return any(m["from"].lower() == f"projects/{name}".lower() for e in Desk.entries() for m in e["moves"])
def account():
    """THE SEAM FOR REAL ACCOUNTS: whoever builds them replaces this one function and keeps its form. Nobody is signed in and nothing is asked anywhere today"""
    return {"signed": False, "email": "", "plan": {"value": "", "state": "not connected"}, "credits": {"value": "", "state": "not connected"}}
