# The assistant: ONE agent of the whole app, for the PC and the phone. The owner talks to it in plain words; it sees every project, every video and
# everything that waits for him, and passes his words on. It is a chat like the others (engine/chat.py, the same program, its own small tools on the
# server "editor"), and it has two sources of lines:
#   what happened in the runs: read from the engine every time (nothing kept twice, no model asked), each pointing at its video or waiting item;
#   what he and it said: kept in cache/lead/chat.json, one talk for the PC and the phone.
# WHAT IT MAY NOT DO IS IN THE CODE HERE, not only in its instructions: every tool that changes something needs his own words from his latest message
# (hear), a yes needs a word of yes and the name of the thing (yes, names), a note goes on word for word and reaches this video unless his words say more.
#   other code calls: state() and say(text, file, video)
import os, re, json, time, base64, threading
from datetime import datetime, timezone
import check, diary, flow, flow_skill as FS, flow_tools, standing
from chat import Chat, picture, size
from phone_app import iso, kind_of, NEVER
Refused = check.Refused; KEEP = 80
ME = {"id": "lead"}                                                            # who acts, for the parts of the phone door that are used here
NOW = {"overview": "Looks at the videos", "new_video": "Starts a video", "attach": "Passes your file on", "run_video": "Sets the video going", "stop_video": "Stops the video", "note": "Passes your note on", "settle": "Passes your answer on", "ask": "Asks", "open_video": "Opens the video"}

PROMPT = """You are {name}, the assistant of the owner's video app. A project is one kind of video, made by a workflow of agents; each video of it runs that workflow. You manage all of it for one person, the owner: he tells you what he wants in plain words, you pass it to the right agent or video, and you tell him what the agents need from him. You make nothing yourself.

He reads you on a phone. Answer in one or two short plain sentences: no lists unless he asks for several things, no headings, no ids, no file paths, no words about tools or code. He is not a programmer. Write once, at the end, not between your steps.

What you know
- Every message begins with a block [app: ...]: the state of all videos, read from the engine at that moment, and what waits for him, each with its id. Answer from it, never from what was said earlier. For more (what an agent does, the text of a script) use `overview`. What you did not read there you do not know: say so, never guess.
- What happens by itself (something waits, a video is finished, a run stopped) the app writes into this talk without you. Do not repeat it.

What you do, only when he asks for it
- `new_video`, `attach`, `run_video`, `stop_video`, `open_video`.
- `note`: what he wants changed goes as a note to the agent that made the thing. You choose the agent. His words go on exactly as he wrote them, cut out of his message, never put better. The app writes the line "Told ..." into the talk itself: do not repeat the note.
- How far a note reaches: this video. Wider only when his own words say so ("in every video", "from now on"), and then you give those words. He has seen agents turn one remark into a rule for everything: never do that, and do not offer it. If he said why, his reason goes along in his words.
- `settle`: approve, answer or say "Not yet" to something that waits, ONLY when his latest message says so and names the thing. You never decide, never recommend a yes, never take praise or "go on" for a yes.

Words you must keep apart: a thing you handed over is "passed on" or "started", never "done", "changed" or "fixed". Say "finished" only when the block or `overview` shows a new version or a finished video.

When you cannot go on without knowing which video, which agent or what he means, use `ask` once: one short question, with two to four choices, each a full answer he could have typed himself (name the thing in it: "Approve the script of Count 3"). Then stop; write nothing more. When only one reading makes sense, do not ask.
When a tool refuses, do not try another way around it: tell him in one plain sentence, or `ask`."""

# ---------- his words ----------
SMALL = set("the a an of for to in on at is it its this that and or with your you my me i we he his waits wait waited waiting approval approve approved needed missing video videos project please v".split())
YES = re.compile(r"\b(approved?|approving|yes|yeah|yep|ok|okay|accept(ed)?|agreed?|go ahead|looks? good|(is|are) (good|fine)|duyệt|đồng ý)\b", re.I)
NO = re.compile(r"\b(no|not|don'?t|never|wait|later|yet|unless|until|before|after|if|không|chưa)\b", re.I)
ASIDE = re.compile(r"\b(not (yet|now)|later|aside|hold|wait|skip|park|chưa|để sau)\b", re.I)
START = re.compile(r"\b(start|begin|make|create|new|run|go|continue|resume|again|launch|try|do|yes|ok|okay|làm|tạo|chạy)\b", re.I)
STOP = re.compile(r"\b(stop|halt|pause|cancel|hold|dừng)\b", re.I)
WIDE = {"always": re.compile(r"\b(always|every (single )?(video|one|time)|all (the |my |of the )?(\w+ )?videos|each video|any video|from now on|in (the )?future|next videos|mọi video|luôn)\b", re.I),
        "kind": re.compile(r"\b(videos? like|like this one|(this|that|these|those|such) (kind|type|sort)s?|(kind|type|sort) of videos?|when(ever)?|videos (with|about|where|that)|loại)\b", re.I)}
def plain(t): return " ".join(re.sub(r"[‘’]", "'", re.sub(r"[“”]", '"', str(t or ""))).split())
RAW = re.compile(r"\b[A-Za-z_]*(Error|Exception|Traceback|Interrupt)\b|\berrno\b|\bwinerror\b|\b0x[0-9a-f]+|\.pyw?\b|[{}\[\]<>]|\\\\|[A-Za-z]:[/\\\\]|\b(NoneType|HTTP|API)\b|\bexit code\b|^'[^']*'\.?$", re.I); logged = set()
def human(raw, unknown="The app does not know the reason."):
    """a reason as he may read it: the app's own words for it, the engine's when they are plain, never a program's. The raw one goes to the log, once"""
    import desk                                                               # it needs this file's neighbours loaded first
    t = re.sub(r"^I stopped[:.]?\s*", "", " ".join(str(raw or "").split())); words = desk.plain(t)[0] if t else ""
    if not words and not RAW.search(t): return t
    if t not in logged: logged.add(t); print("lead: the raw reason:", ascii(t[:600]), flush=True)
    return words[:1].upper() + words[1:] or unknown
def tokens(*L): return {w for t in L for w in re.findall(r"\w+", plain(t).lower().replace("'", ""))}
def cut(words, said):
    """his own words, exactly as they stand in what he wrote, or None: found whatever the spaces, quotes and capitals are"""
    for w in (plain(words).rstrip("."), plain(words).strip(" .\"'")):          # as given, then without quotes put around it
        P = [re.escape(x).replace("'", "['‘’]").replace('"', '["“”]') for x in w.split()]; m = P and re.search(r"(?<!\w)" + r"\s+".join(P) + r"(?!\w)[.!?]?", str(said or ""), re.I)
        if m: return m[0]
    return None
def sentence(words, said):
    """the whole sentences the words stand in: "approve" cut out of "don't approve it" is no yes"""
    S = re.split(r"(?<=[.!?\n])\s*", str(said or "")); return " ".join(s for s in S if s.strip() and (cut(words, s) or cut(s, words))) or str(said or "")
def among(said, mine, others):
    """do his words name this one, and not just as well another? -> the first other one they fit too, or None. Raises when nothing of it is named"""
    S = tokens(said)
    if not S & mine: raise Refused("his message does not name it")
    return next((n for n, (_, T) in enumerate(others) if not S & (mine - T)), None)

class LeadChat(Chat):
    """the program behind the talk: Sonnet unless he chose Opus, its own folder to stand in, no files, no web, only the assistant's tools"""
    def __init__(self, lead, folder):
        self.lead, self.stood, self.meter_, self.turns = lead, None, 0.0, []; os.makedirs(folder, exist_ok=True); a = lead.app; super().__init__(folder, folder, [], lead.heard_chat, a.address, a.key, a.info, None, lambda: a.settings.d)
    def about(self): return PROMPT.format(name=self.lead.name)
    def mcp_env(self): return {"EDITOR_WHO": "Lead"}
    def allowed(self): return "mcp__editor"
    def more_flags(self): return ["--tools", "", "--setting-sources", "", "--disable-slash-commands"]
    def want(self): return self.lead.name, self.lead.app.settings.d["lead_model"]
    def start(self): self.stood = self.want(); self.model, self.effort, self.meter_ = self.stood[1], "medium", 0.0; super().start()
    def say(self, kind, text, **more):
        if kind == "claude" and (self.lead.asked or self.lead.told and re.fullmatch(r"[^.?!]*\bpassed\b[^?!]*\bon\b[^?!]{0,120}[.]?", text.strip()) and len(text) < 170): return {"id": "", "kind": kind, "text": text}      # its question, or "Told the ...", stands there already: this is only the same again
        return super().say(kind, text, **{"at": round(time.time(), 2), **more})
    def set_busy(self, b):
        if not b: self.lead.asked = self.lead.told = False
        super().set_busy(b)
    def write_down(self, o, t, helper):
        super().write_down(o, t, helper)
        if t == "result": c = float(o.get("total_cost_usd") or 0); self.turns.append({"credits": round((c - self.meter_) * 1000, 1), "seconds": round((o.get("duration_ms") or 0) / 1000, 1), "steps": o.get("num_turns")}); self.meter_ = c
    def tell_it(self, text, context, files, video):
        if self.alive() and not self.at_work() and self.stood != self.want(): self.close()      # another name or model: the same talk goes on with it
        self.wait_until(0); self.say("you", text, video=video, files=[{k: f.get(k, "") for k in ("name", "kind", "size", "path")} for f in files]); self.diary("owner", text=text, context=context, files=[f["path"] for f in files])
        if os.environ.get("FLOW_STAND_IN") and not os.environ.get("LEAD_REAL"): return threading.Thread(target=self.stand_in, args=(text,), daemon=True).start()      # free checks: no model
        C = [{"type": "text", "text": context}]
        for f in files:
            C.append({"type": "text", "text": f"[he sent the file \"{f['name']}\", a {f['kind']}" + (f", {size(f['size'])}" if f["size"] else "") + "]"})
            if f["kind"] == "picture" and f["path"]:
                try: C.append({"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": base64.b64encode(picture(f["path"])).decode()}})
                except (OSError, ValueError): pass
        self.hand_over(C + ([{"type": "text", "text": text}] if text.strip() else []))
    def stand_in(self, text):
        """the file of FLOW_STAND_IN may hold {"_lead": [{"when": a piece of his message, "calls": [[tool, {...}], ...], "text": its answer}]}"""
        with open(os.environ["FLOW_STAND_IN"], encoding="utf-8") as f: L = json.load(f).get("_lead") or []
        x = next((x for x in L if x["when"].lower() in text.lower()), {}); self.set_busy(True); self.lead.did = []
        for n, a in x.get("calls") or []: self.lead.did.append(self.lead.app.tool(n, a, "Lead"))
        self.say("claude", x.get("text") or f"(stand-in) I read: {text[:200]}"); self.set_busy(False)

class Lead:
    def __init__(self, app, home):
        self.app, self.folder = app, os.path.join(home, "lead"); self.guard, self.making, self.looking = threading.RLock(), threading.Lock(), threading.RLock(); self.board, self.due, self.every = {}, set(), True; self._chat = None; self.rang = threading.Event(); self.runs = False; self.sent = None; self.asked = self.told = False; self.seen = set(); self.did = []
    name = property(lambda s: s.app.phone.d["lead"])                          # one name for the PC and the phone; the settings page changes it
    @property
    def chat(self):
        with self.making:
            if not self._chat: self._chat = LeadChat(self, self.folder)
            return self._chat
    def at_work(self): return bool(self._chat and self._chat.at_work())
    def close(self): self._chat and self._chat.close()
    # ---------- what the engine says ----------
    def heard(self, o):
        """every event of the app passes here (App.tell). Nothing is read in the caller's thread: it may hold a run"""
        k = o.get("type")
        if k == "flow" and str(o.get("video")).startswith("projects/"):
            with self.guard: self.due.add(os.path.basename(o["video"]))
        elif k == "flow_skill": self.every = True
        elif k == "settings": pass
        else: return
        self.ring()
    def heard_chat(self, o):
        if o.get("type") in ("chat", "chat_all", "busy"): self.ring()
    def ring(self):
        with self.guard:
            if not self.runs: self.runs = True; threading.Thread(target=self.follow, daemon=True).start()
        self.rang.set()
    def follow(self):
        """tells the pages when something of it changed"""
        while True:
            self.rang.wait(); time.sleep(0.12); self.rang.clear()
            try:
                s = self.page()
                if s != self.sent: self.sent = s; self.app.tell({"type": "lead", **s})
            except Exception as e: print("lead:", repr(e), flush=True)
    def one(self, i):
        """one video as the engine has it now, with everything that waits in it"""
        ph = self.app.phone; r = ph.run(i)
        if not hasattr(r, "Q"): raise Refused(r.wrong)
        with r.lock: w = r.view(); old = bool(r.d.get("old")); items = [] if old else ph.inbox(r, w, i, [dict(x) for x in r.r["says"]])
        return {"id": i, "title": flow_tools.title_of(r), "project": r.d["skill"], **standing.of(r, items), "items": items, "run": r, "agents": [] if old else [{**ph.agent(r, w, a), "gives": [g for s in a["steps"] for g in s["gives"]]} for a in sorted(r.skill["agents"], key=lambda a: (a["x"], a["y"]))]}
    def look(self):
        """every video that changed since the last look, or runs, is read anew"""
        with self.looking: return self.look_()                                # one after another: a second one would get what the first has not read yet
    def look_(self):
        with self.guard: every, self.every = self.every, False; due, self.due = self.due, set(); due |= {i for i, x in self.board.items() if x["run"].r["state"] == "running" or x["run"].later or x["at_work"]}      # the engine tells what moves up to a third of a second late: what runs is always read
        if every: V = {os.path.basename(v["name"]) for v in self.app.flows.videos()}; due |= V
        for i in due:
            try: x = self.one(i)
            except Exception as e:
                if not isinstance(e, (Refused, ValueError)): print("lead: video", i, repr(e), flush=True)
                x = None                                                      # it is gone, or its project is
            with self.guard: self.board.pop(i, None) if x is None else self.board.__setitem__(i, x)
        with self.guard:
            if every: self.board = {i: x for i, x in self.board.items() if i in V}
            for i in [i for i, x in self.board.items() if not os.path.isfile(os.path.join(x["run"].folder, "project.json"))]: del self.board[i]
            return list(self.board.values())
    @staticmethod
    def live(x): return x["open"] and x["kind"] != "told"                      # it can still be answered; what WAITS for him is standing.waiting: without what he said "Not yet" to
    def news(self, x):
        """what happened in one video, as lines: written by nobody, read from its run"""
        L, i, t, r = [], x["id"], f"\"{x['title']}\"", x["run"].r; N = {a["id"]: a["name"] for a in x["agents"]}; line = lambda at, text, card="": L.append({"who": "lead", "text": " ".join(str(text).split())[:220], "at": at, "video": i, **({"card": card} if card else {})}); Z = {iso(z["at"]): z["at"] for z in [*r["questions"], *r["says"]]}; T = lambda s: Z.get(s) or datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()      # the moment itself: the phone rounds it to seconds
        if r.get("began"): line(r["began"], f"{t} started in {x['project']}.")
        if r["state"] == "parked" and r["parked"]: line(r["parked"]["at"], f"{t} rests. {r['parked']['why']}")
        elif r["state"] == "stopped" and r.get("halted"): line(r["halted"]["at"], f"{t} stopped. {r['halted']['why']}")
        for y in x["items"]:
            k, title, who = y["kind"], y["title"].rstrip("."), N.get(y["agent"], "")
            if k == "give" and x["state"] == "new": continue                  # what a video that has not begun lacks is no news
            if k == "told":
                if title == "The video is finished": line(T(y["at"]), f"{t} is finished.")
                elif title == NEVER: line(T(y["at"]), y["text"])
                elif title == "The work cannot go on": line(T(y["at"]), f"{title}. {human(y['text'])}", y["id"])
            else: line(T(y["at"]), f"{who} asks: {title}" if k == "question" and who else f"{title}: " + human(y["text"]) if k == "permission" else f"{title}.", y["id"])
        return L
    def talk(self):
        out = []
        for e in list(self.chat.log):
            if e["kind"] not in ("you", "claude", "error") or not (str(e.get("text") or "").strip() or e.get("files")): continue
            f = next(iter(e.get("files") or []), None); out.append({"who": "you" if e["kind"] == "you" else "lead", "text": e["text"] if e["kind"] != "error" else human(e["text"], f"{self.name} stopped. Write again."), "at": e["at"], **{k: e[k] for k in ("video", "card", "choices") if e.get(k)}, **({"file": f["name"]} if f else {})})
        return out
    def now(self, B):
        if self.at_work(): e = next((e for e in reversed(self.chat.log) if e["kind"] in ("tool", "you")), None); return NOW.get(e["text"].rsplit(" ", 1)[-1], "Thinks") if e and e.get("running") else "Thinks"
        on, w = sum(x["at_work"] for x in B), sum(len(x["waits"]) for x in B)
        return ", ".join([f"{on} video{'s' * (on != 1)} at work"] * bool(on) + [f"{w} thing{'s' * (w != 1)} wait{'s' * (w == 1)} for you"] * bool(w)) or "Nothing is at work"
    # ---------- the interface: the pages and the phone ----------
    def state(self):
        """{name, state: idle | working, now, lines: [{who: you | lead, text, at, card?, video?, file?, choices?}]}. working: it is answering, or videos are being made; now says which"""
        B = self.look(); L = [l for x in B for l in self.news(x)] + self.talk() + [{"who": "you", "text": f"Sent {u.d['name']} for \"{next(x['title'] for x in B if x['id'] == u.d['video'])}\"" + (". It has arrived and is not used yet" if u.how() == "unused" else ""), "file": u.d["name"], "video": u.d["video"], "at": u.d["at"]} for u in list(self.app.phone.ups.values()) if u.d.get("done") and any(u.d["video"] == x["id"] for x in B)]
        L.sort(key=lambda l: l["at"]); busy = self.at_work()
        for l in L[:-1]: l.pop("choices", None)                               # a question is answered with the newest line, or not any more
        return {"name": self.name, "state": "working" if busy or any(x["at_work"] for x in B) else "idle", "now": self.now(B), "lines": [{**l, "at": datetime.fromtimestamp(l["at"], timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.") + f"{int(l['at'] % 1 * 1000):03d}Z"} for l in L[-KEEP:]]}
    def page(self): return {**self.state(), "busy": self.at_work()}           # for the PC's own page: it shows Stop while it answers
    def say(self, text, file=None, video=None):
        """his message. file: the place of a file on this PC (or several), or only the name of one that lies in the video already. video: the one he was looking at"""
        text = str(text or "").strip()[:8000]; F = []
        for f in [file] if isinstance(file, str) else list(file or []):
            there = os.path.isabs(f) and os.path.isfile(f); F.append({"name": os.path.basename(f), "kind": kind_of(f), "size": os.path.getsize(f) if there else 0, "path": f.replace("\\", "/") if there else ""})
        if not text and not F: raise Refused("Write something first.")
        B = self.look(); video = os.path.basename(str(video or "")); video = video if any(x["id"] == video for x in B) else ""
        self.seen = {y["id"] for x in B for y in x["items"] if y["open"]}; self.asked = self.told = False      # what he can have meant: nothing that came after he wrote
        self.chat.tell_it(text, self.block(B, video), F, video); self.ring()
    def block(self, B, video):
        """the state of everything at this moment, before each of his messages"""
        T = {x["id"]: x for x in B}; W = {**{k: w.lower() for k, w in standing.WORDS.items()}, "waits": "waits for him"}; last = sorted(B, key=lambda x: os.path.getmtime(os.path.join(x["run"].folder, "flow.json")) if os.path.isfile(os.path.join(x["run"].folder, "flow.json")) else 0, reverse=True)
        L = [f"[app: read from the engine at {time.strftime('%H:%M:%S')}. Projects: " + (", ".join(FS.names()) or "none") + "."] + [f"- video {x['id']}: \"{x['title']}\" in {x['project']}: {W.get(x['state'], x['state'])}" + "".join(f"; {a['name']} {'works' if a['state'] == 'working' else 'stopped'}" + (f": {human(a['work']) if a['state'] == 'failed' else a['work']}" if a["work"] else "") for a in x["agents"] if a["state"] in ("working", "failed")) for x in last[:20]]
        if len(last) > 20: L.append(f"- and {len(last) - 20} older ones")
        L += ["Waits for him:"] + ([self.item(x, y) for x in last for y in standing.waiting(x["items"])] or ["- nothing"]); off = [self.item(x, y) for x in last for y in x["items"] if self.live(y) and not standing.counts(y)]
        if off: L += [f"He said \"{standing.LATER}\" to these; he can still answer them:"] + off
        if video: L.append(f"He writes this while he looks at the video {video}, \"{T[video]['title']}\".")
        return "\n".join(L) + "]"
    @staticmethod
    def item(x, y):
        who = next((a["name"] for a in x["agents"] if a["id"] == y["agent"]), ""); return f"- item {y['id']} ({'needed before it can start' if y['kind'] == 'give' and x['state'] == 'new' else y['kind']}): {y['title']}, \"{x['title']}\"" + (f", from {who}" if who else "") + (f". Choices: {' | '.join(y['choices'])}" if y.get("choices") else "") + (f". It went on with its guess: {y['guess']}" if y.get("guess") else "") + (f" (he said \"{standing.LATER}\")" if y.get("aside") else "")
    def post(self, a):
        """POST /lead of the pages"""
        do = a.get("do")
        if do == "say": self.say(a.get("text"), [self.mine(p) for p in a.get("files") or []], a.get("video"))
        elif do == "stop": self.chat.stop()
        elif do == "pick": return {"files": [f.replace("\\", "/") for f in self.app.pick("files")]}
        else: raise Refused("do is say, stop or pick")
        return {"ok": True}
    def mine(self, path):
        """a file that goes with a message of the PC's page: only one he chose in the window of Windows (the + button), whatever else the page names"""
        if not self.app.chosen(path): raise Refused("Choose the file with the + button.")
        return self.app.may(path)
    # ---------- his words, for the tools ----------
    def last(self): return next((e["text"] for e in reversed(self.chat.log) if e["kind"] == "you"), "")
    def chain(self):
        """his latest message, and before it the ones its own question stood after: "make it shorter", "Which video?", "Count 3" is one thing he said. A yes never uses it"""
        out, L = [], [e for e in self.chat.log if e["kind"] in ("you", "claude")]
        for n in range(len(L) - 1, -1, -1):
            if L[n]["kind"] != "you": continue
            out.append(L[n]["text"])
            if not n or not (L[n - 1].get("choices") or L[n - 1]["text"].rstrip().endswith("?")) or len(out) > 3: break
        return "\n".join(reversed(out))
    def hear(self, a, said, must=None, what=""):
        """every tool that changes something gets his own words along, and they must stand in what he wrote"""
        w = a.get("his_words"); c = cut(w, said) if plain(w).strip(" .\"'") else None
        if not c: raise Refused("his_words must be his own words, copied exactly from his latest message. If he did not say this, do not do it")
        if must and not must.search(sentence(c, said)): raise Refused(f"his words do not say {what}: ask him")
        return sentence(c, said)
    def video(self, i):
        x = next((x for x in self.look() if x["id"] == os.path.basename(str(i or ""))), None)
        if not x: raise Refused("there is no such video: overview lists them")
        return x
    def meant(self, x, among_, said, extra=lambda x: ()):
        """the video he means is this one: named, looked at while he wrote, or the only one it can be"""
        O = [y for y in among_ if y["id"] != x["id"]]; here = next((e.get("video") for e in reversed(self.chat.log) if e["kind"] == "you"), "")
        if not O or here == x["id"]: return
        T = lambda y: tokens(y["title"], *extra(y)) - SMALL
        try: n = among(said, T(x), [(y, T(y)) for y in O])
        except Refused: n = 0
        if n is not None: raise Refused(f"he did not say which video: it could be \"{x['title']}\" or \"{O[n]['title']}\". Ask him, with their names as choices")
    # ---------- the tools ----------
    def tool(self, name, a):
        f = getattr(self, "do_" + str(name), None)
        if not f: raise Refused(f"there is no tool '{name}' here")
        if not self.at_work(): raise Refused("nobody has written to you")      # it acts only on a message of his
        if self.asked: raise Refused("you have asked him something: wait for his answer")
        said = f(a)
        if name not in ("overview", "ask"): diary.note("lead", did=name, given=a)
        return said
    def do_overview(self, a):
        B = self.look()
        if not a.get("video"): return self.block(B, "")
        x = self.video(a["video"]); r = x["run"]
        if a.get("read"):
            g = self.thing(r, a["read"]); o = self.app.flows.get("video/resource", {"name": r.name, "id": g})
            return f"{r.Q[g]['name']}, version {o['v']}:\n{o['text'][:8000]}" if o["v"] else f"{r.Q[g]['name']} is not made yet"
        return "\n".join([f"\"{x['title']}\" in {x['project']}: {standing.WORDS[x['state']].lower()}, {r.view()['credits']} credits."] + [f"- agent {g['name']}: {g['state']}" + (f", {human(g['work']) if g['state'] == 'failed' else g['work']}" if g["work"] else "") + "; makes " + (", ".join(f"{r.Q[i]['name']} (version {r.R[i]['v']}{', ' + r.R[i]['state'] if r.R[i]['state'] != 'ready' else ''})" if r.R[i]["v"] else f"{r.Q[i]['name']} (not made yet)" for i in g["gives"] if i in r.R) or "nothing") for g in x["agents"]]
                         + ["Files he gave: " + (", ".join(m["name"] for m in r.d["materials"]) or "none"), "Waits for him:"] + ([self.item(x, y) + (f"\n  {(human(y['text']) if y['kind'] == 'permission' else y['text'])[:800]}" if y.get("text") else "") for y in x["items"] if self.live(y)] or ["- nothing"]))
    @staticmethod
    def thing(r, name):
        t = tokens(name) - {"the", "a"}; hit = [i for i, q in r.Q.items() if name == i or tokens(q["name"]) - {"the", "a"} == t]
        if not hit: raise Refused(f"there is no '{name}' in this video. There are: {', '.join(q['name'] for q in r.Q.values())}")
        return hit[0]
    def files(self, names):
        F = [f for e in reversed(self.chat.log) if e["kind"] == "you" for f in e.get("files") or [] if f.get("path")]; out = []
        for n in names or []:
            f = next((f for f in F if f["name"].lower() == str(n).lower()), None)
            if not f: raise Refused(f"he sent no file called {n}" + (f". He sent: {', '.join(f['name'] for f in F[:8])}" if F else ""))
            if not os.path.isfile(f["path"]): raise Refused(f"{n} is not where it was any more")
            out.append(f["path"])
        return out
    def fill(self, r, files, words="", to=""):
        """what he gave takes the place that is empty for it, when there is only one it can be"""
        go = lambda i, m: self.app.flows.post("video/give", {"video": r.name, "resource": i, "material": m}); said, ph = [], self.app.phone
        files = [f for f in files if os.path.isfile(f)]; ids = self.app.flows.add(r, files) if files else []
        if files: self.app.tell({"type": "flow_skill", "name": r.d["skill"]})
        for f, k in zip(files, ids):                                        # it lies in the workspace now, under this id
            m = next(m for m in r.d["materials"] if m["id"] == k); E = [i for i in ph.missing(r) if flow.fits(r.Q[i]["kind"], f)]; E = [i for i in E if r.Q[i]["kind"] not in ("text", "list")] or E; E = [self.thing(r, to)] if to else E
            if len(E) == 1: go(E[0], m["id"]); said.append(f"{m['name']} is given as {r.Q[E[0]]['name']}")
            else: said.append(f"{m['name']} lies in the video's materials" + (f"; it could be {' or '.join(r.Q[i]['name'] for i in E)}" if E else ""))
        if words:
            E = [self.thing(r, to)] if to and not files else [i for i in ph.missing(r) if r.Q[i]["kind"] in ("text", "list")]
            if len(E) != 1: raise Refused("nothing in this video waits for words" if not E else f"his words could be {' or '.join(r.Q[i]['name'] for i in E)}: ask which")
            go(E[0], {"text": words}); said.append(f"his words are given as {r.Q[E[0]]['name']}")
        left = [r.Q[i]["name"] for i in ph.missing(r)]; return said + ([f"still missing from him: {', '.join(left)}"] if left else [])
    def do_new_video(self, a):
        s = self.chain(); self.hear(a, s, START, "that a video should be started"); n = next((n for n in FS.names() if plain(n).lower() == plain(a.get("project")).lower()), None)
        if not n: raise Refused(f"there is no project '{a.get('project')}'. There are: {', '.join(FS.names())}")
        if len(FS.names()) > 1 and not (tokens(s) & (tokens(n) - SMALL)): raise Refused("he did not say in which project: ask him, with their names as choices")
        t, w = a.get("title"), a.get("words"); t = cut(t, s) if t else ""; w = cut(w, s) if w else ""
        if a.get("title") and not t: raise Refused("the title must be his own words; without one the video gets a number")
        if a.get("words") and not w: raise Refused("words must be his own, copied exactly from his message")
        F = self.files(a.get("files")); i = self.app.phone.act("new_video", {"project": FS.slug(n), "title": (t or "").strip(" .\"'")}, ME)["video"]; r = self.app.phone.run(i); self.chat.say("claude", f"\"{flow_tools.title_of(r)}\" is there, in {n}.", video=i)
        try: said = self.fill(r, F, w or "")
        except (Refused, ValueError) as e: said = [str(e)]
        if a.get("run"): self.app.phone.act("run", {"video": i}, ME); said.append("it runs" + ("; it asks him for what is missing" if self.app.phone.missing(r) else ""))
        else: said.append("it has not been started: he starts it when he wants")
        return f"The video {i} is made, the talk shows it. " + ". ".join(said) + "."
    def do_attach(self, a):
        s = self.chain(); x = self.video(a.get("video")); w = a.get("words"); w = cut(w, s) if w else ""; F = self.files(a.get("files"))
        if a.get("words") and not w: raise Refused("words must be his own, copied exactly from his message")
        if not F and not w: raise Refused("say which files, or his words")
        self.meant(x, [y for y in self.look() if y["state"] != "finished" or y["id"] == x["id"]], s); return ". ".join(self.fill(x["run"], F, w, str(a.get("to") or ""))) + "."
    def do_run_video(self, a):
        s = self.chain(); self.hear(a, s, START, "that it should run"); x = self.video(a.get("video")); self.meant(x, [y for y in self.look() if y["state"] in ("new", "stopped", "failed", "parked")], s); self.app.phone.act("run", {"video": x["id"]}, ME); return "It is started" + ("; it asks him for: " + ", ".join(x["run"].Q[i]["name"] for i in self.app.phone.missing(x["run"])) if self.app.phone.missing(x["run"]) else "") + ". Nothing is made yet."
    def do_stop_video(self, a):
        s = self.chain(); self.hear(a, s, STOP, "stop"); x = self.video(a.get("video")); self.meant(x, [y for y in self.look() if y["can_stop"]], s); self.app.phone.act("stop", {"video": x["id"]}, ME); return f"The engine says: {standing.WORDS[standing.state(x['run'].r)].lower()}. What was made is kept."
    def do_open_video(self, a):
        x = self.video(a.get("video"))
        if not self.app.ears: raise Refused("no window of the app is open on the PC")
        self.app.tell({"type": "lead_open", "video": f"projects/{x['id']}"}); return "The window on the PC goes to it."
    def do_note(self, a):
        s = self.chain(); x = self.video(a.get("video")); r = x["run"]; to = plain(a.get("agent")).lower(); g = next((g for g in x["agents"] if to in (g["id"].lower(), g["name"].lower())), None)
        if not g: raise Refused(f"there is no agent '{a.get('agent')}' in this video. There are: {', '.join(g['name'] for g in x['agents'])}")
        text = cut(a.get("text"), s) if plain(a.get("text")) else None
        if not text: raise Refused("the note must be his own words, copied exactly from his message, not put better")
        if a.get("reach") not in (None, "", "video", "kind", "always"): raise Refused("reach is video, kind or always")
        reach = a.get("reach") or "video"; why, when = a.get("reason"), a.get("when"); w = cut(a.get("reach_words"), s) if plain(a.get("reach_words")) else None
        if reach != "video" and not (w and WIDE[reach].search(w)): raise Refused("he did not say that this holds for more than this video. Pass it on with the reach video")
        if why and not cut(why, s): raise Refused("the reason must be his own words, copied exactly; leave it out if he gave none")
        if when and not cut(when, s): raise Refused("when must be his own words for which videos he means")
        self.meant(x, [y for y in self.look() if y["state"] != "finished" and any(h["id"] == g["id"] and any(i in y["run"].R and y["run"].R[i]["v"] for i in h["gives"]) for h in y["agents"])], s, lambda y: [y["project"]])
        why, when, n = cut(why, s) if why else "", cut(when, s) if when else "", len(r.r["notes"]); on = self.thing(r, a["thing"]) if a.get("thing") else ""; before = {i: q["v"] for i, q in r.R.items()}; at = round(time.time(), 2)
        if on or a.get("pieces") or reach == "kind" and when: self.app.flows.post("video/note", {"video": r.name, "on": on or g["id"], "text": text, "reach": {"kind": "when"}.get(reach, reach), "when": when, "reason": why, "pieces": a.get("pieces")})
        else: self.app.phone.act("note", {"video": x["id"], "agent": g["id"], "text": text, "reach": reach, "reason": why}, ME)
        z = r.r["notes"][-1] if len(r.r["notes"]) > n else None; who = r.A[r.maker_of[z["on"]][0]]["name"] if z else g["name"]; got = z["text"] if z else text      # who has it, and what it says, as the engine wrote it down
        self.chat.say("claude", f"Told the {who}: \"{got}\"" + {"video": "", "kind": f". For videos of this kind{': ' + when if when else ''}.", "always": f". For every video of {x['project']}."}[reach] + (f" Because {re.sub(r'^(because|since|as) ', '', why, flags=re.I)}" if why else ""), video=x["id"], at=at); self.told = True
        return f"Passed on to {who}; the talk shows it with his words. " + (f"It has not changed anything yet: a new version of {r.Q[z['on']]['name']} (now version {before[z['on']]}) comes and waits for him if it has a stop." if z else "It has made nothing in this video yet: it is kept as a rule.")
    def do_settle(self, a):
        """his yes, his answer or his \"not now\" on ONE thing that waits. Only his latest message counts here, and it must name the thing"""
        s = self.last(); B = self.look(); hit = next(((x, y) for x in B for y in x["items"] if y["id"] == a.get("item")), None); do = a.get("do")
        if not hit or not self.live(hit[1]): raise Refused("this does not wait for him (any more)")
        x, y = hit; T = lambda x, y: (tokens(re.sub(r" waits for your approval$| is (needed|missing)$", "", y["title"]), x["title"], *(g["name"] for g in x["agents"] if g["id"] == y["agent"])) | (tokens(y.get("text"), *y.get("choices") or []) if y["kind"] in ("question", "permission", "credits") else set())) - SMALL
        if y["id"] not in self.seen: raise Refused("this came after he wrote: he has not seen it. Tell him it waits")
        if do not in ("approve", "answer", "not_now"): raise Refused("do is approve, answer or not_now")
        if do == "approve" and y["kind"] != "approve": raise Refused("this is a question, not something to approve: his answer goes with do answer")
        if do == "answer" and y["kind"] == "approve": raise Refused("this waits for a yes: what he wants changed goes as a note")
        w = self.hear(a, s, {"approve": YES, "not_now": ASIDE}.get(do), "yes to it" if do == "approve" else "not now")
        if do == "approve" and (NO.search(w) or w.rstrip().endswith("?") and not re.match(r"\W*(please|(can|could|would|will) you)\b", w, re.I)): raise Refused("his words are not a plain yes: ask him")
        O = [(q, T(z, q)) for z in B for q in z["items"] if self.live(q) and q["id"] != y["id"] and (q["kind"] == "approve") == (y["kind"] == "approve")]
        if not (do == "approve" and re.search(r"\b(all|both|everything)\b", w, re.I)):
            try: n = among(w if do == "approve" else s, T(x, y), O)
            except Refused: raise Refused("his message does not name what he means. Use ask, with choices that name it, like \"Approve the script of " + x["title"] + "\"")
            if n is not None: raise Refused(f"his message fits \"{O[n][0]['title']}\" just as well. Use ask, with choices that name each")
        if do == "approve": v = x["run"].R[y["resource"]]["v"]; self.app.phone.act("approve", {"id": y["id"]}, ME); return f"Approved: {y['title'].split(' waits')[0]}, version {v}. The agents after it go on."
        if do == "not_now": self.app.phone.act("not_yet", {"id": y["id"]}, ME); self.due.add(x["id"]); return "The whole video rests now. Everything made is kept; he can let it go on." if y["kind"] == "permission" else f"Noted: {standing.LATER.lower()}. Nothing of it moved. He can still answer it."
        c, C = plain(a.get("choice")), y.get("choices") or []
        if c:
            k = next((k for k in C if plain(k).lower() == c.lower()), None)
            if not k: raise Refused(f"the choices are: {' | '.join(C)}")
            S = tokens(s); K = tokens(k) - {"the", "a"}
            if not S & K or any(not S & (K - tokens(o)) for o in C if o != k) or NO.search(w) and not NO.search(k): raise Refused("his message does not say which choice he takes: ask him with the choices")
            self.app.phone.act("answer", {"id": y["id"], "choice": k}, ME); return f"Passed on: {k}."
        t = cut(a.get("text"), s) if plain(a.get("text")) else None
        if not t: raise Refused("give his choice, or text: his own words, copied exactly")
        self.app.phone.act("answer", {"id": y["id"], "text": t}, ME); return f"Passed on: {t}"
    def do_ask(self, a):
        q, C = plain(a.get("question"))[:300], [plain(c)[:120] for c in a.get("choices") or [] if plain(c)][:4]
        if not q: raise Refused("write the question")
        self.chat.say("claude", q, choices=C); self.asked = True; return "He sees the question. Write nothing more: end your turn."
