# The phone door: a second small server of the app, for the phone page (folder phone\, its contract is phone\api.js). OFF until the owner turns
# it on in Settings. The app's own server stays as it is: this PC only, with its key. This one listens on the home network, and everything but
# the page itself and the pairing needs the token a paired phone holds (only its hash is kept here, in cache\phone.json).
#   what the phone sees is built anew at every question from the engine's own runs (engine/flow.py); nothing is kept twice, except what was
#   answered on the phone (cache\phone\answers.json) and uploads that are not finished (cache\phone\uploads).
# What the engine does not know stays empty ("" or [], and 0 for a number of credits): phone\BACKEND.md has the list.
import os, re, sys, json, time, glob, uuid, shutil, socket, hashlib, secrets, threading, contextlib, subprocess
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path.insert(0, HERE); PAGES = os.path.join(APP, "phone")
import check, diary, library, standing, places, safe, flow, flow_skill as FS, flow_tools, phone_link
ALL, SHUT, AT_ONCE = 15, 60, 8                                                # wrong tries for one code of his, whoever tries: then it is gone; seconds one source is shut out after TRIES wrong ones (twice as long each time, an hour at most); tries that may stand in line
CROWD, EACH = 256, 48                                                         # connections at once: in all, and from one address
FILE, OPEN, DAY = 50 << 30, 20, 300                                           # of uploads: the largest file; unfinished ones of a phone; files of a phone in a day
TAKES = {*flow.PICTURES, *flow.CLIPS, *flow.SOUNDS, *"txt md csv json srt vtt ass pdf rtf doc docx odt xls xlsx ods ppt pptx odp heic heif avif tif tiff aif aiff wma wmv mpg mpeg mts m2ts 3gp".split()}      # what a phone may send: nothing that a PC runs
ORDERS = {"claude.md", "claude.local.md", "agents.md"}                        # files that an agent would read as its instructions
CODE_FOR, TRIES, KEEP, TICKET = 600, 5, 7 * 86400, 600                                     # a code's life in seconds; wrong tries before another code; how long an unfinished upload is kept
MODELS = {"opus": "Opus 5.6", "sonnet": "Sonnet 5.6", "haiku": "Haiku 5.5"}; STATES = {"waits": "waiting", "finished": "done"}      # the phone's names for two of the states of engine/standing.py; the others are the same
FILES = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp", ".ico": "image/x-icon", ".webmanifest": "application/manifest+json", ".json": "application/manifest+json", ".woff2": "font/woff2"}
Refused = check.Refused; NO = (Refused, ValueError)                             # what is refused in plain words, by the app or by the engine
class Wrong(ValueError):
    """an answer with a code of its own"""
    def __init__(self, code, what): super().__init__(what if isinstance(what, str) else what.get("error", "")); self.code, self.what = code, what
# Told to the page when this door serves it: it talks to this PC, and starts at sign in and pairing. Before it is paired the PC answers nothing (401),
# and there are no accounts yet: so "signed in" is only remembered on the phone.
BOOT = """(function () {
  var P = window.PhoneAPI, S = "phone.signed"; if (!P || /[?&]demo/.test(location.search)) return;
  var link = function () { try { return JSON.parse(localStorage.getItem("phone.link") || "{}"); } catch (e) { return {}; } };
  if (link().base !== location.origin) P.connect(location.origin);
  var state = P.state, act = P.do, live = function () { return P.mode() === "live"; };
  var blank = function () { return { v: 0, signed: localStorage.getItem(S) === "1", paired: false, account: { name: "", email: "", plan: "", credits: "", per_dollar: 1000, renews: "", spent_month: "", bills: [] }, pc: { name: "", state: "off", seen: "", working: 0, version: "", limits: { five_hours: "", week: "" }, disk_free_gb: "" }, projects: [], videos: [], inbox: [], chats: {}, uploads: [], lead: { name: "Lead", state: "", now: "", lines: [] } }; };
  P.state = function () {
    if (!live()) return state(); if (!link().token) return Promise.resolve(blank());
    return state().then(function (s) { s.signed = localStorage.getItem(S) !== "0"; return s; }, function (e) { if (!link().token) return blank(); throw e; });
  };
  P.do = function (what, body) {
    if (live() && (what === "signin" || what === "signout")) { localStorage.setItem(S, what === "signin" ? "1" : "0"); return Promise.resolve({ ok: true }); }
    return act(what, body);
  };
})();
"""

def iso(t): return datetime.fromtimestamp(t or 0, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
def sha(x): return hashlib.sha256(str(x).encode()).hexdigest()
def ident(*x): return "i" + hashlib.sha1("|".join(map(str, x)).encode()).hexdigest()[:12]
def names(L, most=4): L = list(dict.fromkeys(L)); return ", ".join(L[:most]) + (f" and {len(L) - most} more" if len(L) > most else "")
def kind_of(f): e = f.rsplit(".", 1)[-1].lower(); return "video" if e in flow.CLIPS else "sound" if e in flow.SOUNDS else "picture" if e in flow.PICTURES else "text" if e in ("txt", "md", "csv", "json", "srt") else "file"
def here():
    """this PC's address on the home network. Nothing is sent: Windows only says which way it would go"""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s: s.connect(("10.255.255.255", 1)); return s.getsockname()[0]
    except OSError: return "127.0.0.1"
def phone_name(agent):
    a = "".join(c for c in str(agent or "") if c.isprintable()); m = re.search(r"Android[^;)]*; ([^;)]+?)(?: Build|\))", a); return "iPhone" if "iPhone" in a else "iPad" if "iPad" in a else (m[1][:40] if m and m[1] != "K" else "Android phone") if "Android" in a else "Browser"

class Phone:
    def __init__(self, app, home):
        self.app, self.file, self.home = app, os.path.join(home, "phone.json"), os.path.join(home, "phone"); self.guard, self.pairing = threading.RLock(), threading.Lock(); self.server = None; self.port = 0; self.problem = ""; self.code = None; self.wrong = self.missed = self.trying = 0; self.sources = {}      # wrong tries: at this code, at all codes since his last one, by source
        d = safe.read_json(self.file, {}); d = d if isinstance(d, dict) else {}; self.d = {"on": bool(d.get("on")), "page": d.get("page") or "h", "lead": d.get("lead") or "Lead", "phones": d.get("phones") or [], "since": d.get("since") or 0}
        self.log = safe.read_json(os.path.join(self.home, "answers.json"), {}) or {}; self.ups = {}; self.copies = Copies(self); self.posters = Posters(self); self.sizes = {}; self.states = {}; self.tickets = {}; self.first = {}
        self.aside = safe.read_json(os.path.join(self.home, "aside.json"), {}) or {}      # what he answered with "Not yet": {the id: when}
        for f in glob.glob(os.path.join(glob.escape(self.home), "uploads", "*.json")):
            u = safe.read_json(f)
            if isinstance(u, dict) and u.get("id"): self.ups[u["id"]] = Upload(self, u)
        self.link = phone_link.Link(self)                                      # the way from outside, through a relay: off until its address is set
    # ---------- on and off, and what the settings page shows ----------
    def save(self): safe.write_json(self.file, self.d)
    def told(self): self.app.tell({"type": "settings", "settings": self.app.choices()})
    def wake(self):
        if self.d["on"]:
            try: self.open()
            except OSError as e: self.problem = f"The door for the phone could not be opened ({e})"; print("phone:", self.problem, flush=True)
    def open(self):
        with self.guard:
            if self.server: return
            to = os.environ.get("PHONE_BIND") or "0.0.0.0"; self.problem = ""      # checks listen on this PC only
            for p in range(self.app.port + 1, self.app.port + 41):
                try: s = Door((to, p), Answer); break
                except OSError: continue
            else: raise OSError("no free port was found")
            s.phone, self.server, self.port, self.local = self, s, p, to == "127.0.0.1"; threading.Thread(target=s.serve_forever, daemon=True).start(); threading.Thread(target=self.watch, args=(s,), daemon=True).start(); diary.note("phone door", event="open", port=p)
        self.link.start()
    def close(self):
        with self.guard: s, self.server, self.code = self.server, None, None
        self.link.stop(); self.copies.stop(); self.tickets.clear()
        if s: s.shutdown(); s.server_close(); diary.note("phone door", event="closed")
    def address(self): return f"http://{'127.0.0.1' if self.local else here()}:{self.port}" if self.server else ""
    def pages(self): return [x for x in "abcdefgh" if os.path.isfile(os.path.join(PAGES, x, "index.html"))]
    def view(self):
        """for the settings page of the PC"""
        n = time.time(); link = self.link.view()                               # n: how old this is, an answer that was overtaken never covers a newer message; asked for before the door's own lock is taken: the two locks are never held together
        with self.guard:
            c = self.code if self.code and self.code["until"] > time.time() else None
            return {"at": n, "on": bool(self.server), "address": self.address(), "code": c["code"] if c else "", "until": c["until"] if c else 0, "page": self.d["page"], "pages": self.pages(), "lead": self.d["lead"], "problem": self.problem, "link": link, "phones": [{"id": p["id"], "name": p["name"], "at": p["at"], "seen": p.get("seen") or p["at"]} for p in self.d["phones"]]}
    def new_code(self, until=None):
        """until: another code in the place of one that was guessed at, by the door itself. Without it he asked for one at the PC: then the counts begin anew"""
        if not until: self.missed = 0; self.sources = {}
        self.code = {"code": f"{secrets.randbelow(10 ** 6):06d}", "until": until or time.time() + CODE_FOR}; self.wrong = 0
    def hand(self, a):
        """POST /phone on the app's own server: the owner's hand on the settings page"""
        do = a.get("do")
        if do == "on":
            try: self.open()
            except OSError as e: raise Refused(f"The door for the phone could not be opened: {e}")
            with self.guard: self.d["on"] = True; self.new_code(); self.save()
        elif do == "off":
            self.close()
            with self.guard: self.d["on"] = False; self.save()
        elif do == "code":
            if not self.server: raise Refused("Turn the phone door on first.")
            with self.guard: self.new_code()
        elif do == "remove": self.forget(str(a.get("id") or ""))
        elif do == "page":
            if a.get("page") not in self.pages(): raise Refused("There is no such page.")
            with self.guard: self.d["page"] = a["page"]; self.save()
        elif do == "lead":                                                    # the name the assistant has on the phone
            with self.guard: self.d["lead"] = " ".join(str(a.get("name") or "").split())[:24] or "Lead"; self.save()
        elif do == "relay":                                                   # the address of the relay; "" turns it off
            try: self.link.set(a.get("relay"))
            except ValueError as e: raise Refused(str(e))
        elif do == "renew":                                                   # another key for the way through the relay: every phone needs the new address
            if not self.link.d["relay"]: raise Refused("There is no relay.")
            self.link.renew()
        else: raise Refused("do is on, off, code, remove, page, lead, relay or renew")
        self.told(); return {"ok": True, "phone": self.view()}
    def days(self): return self.app.settings.d["phone_days"]
    def old(self, p): return time.time() - (p.get("seen") or p["at"]) > self.days() * 86400
    def knows(self, i): return any(p["id"] == i for p in self.d["phones"])
    def forget(self, i):
        with self.guard: self.d["phones"] = [p for p in self.d["phones"] if p["id"] != i]; self.save(); self.tickets = {k: t for k, t in self.tickets.items() if t["phone"] != i}
        diary.note("phone door", event="phone removed")
    def watch(self, mine):
        """while the door is open: a code that ran out goes from the settings page, a video that has just been finished gets its small copy, old pieces are thrown away"""
        while self.server is mine:
            time.sleep(2)
            try:
                if self.code and self.code["until"] <= time.time(): self.code = None; self.told()
                for p in [p for p in self.d["phones"] if self.old(p)]: self.forget(p["id"]); self.told()      # not used for so long: it is out, and hears nothing more
                for r in list(self.app.flows.runs.values()):
                    was, now = self.states.get(r.name), r.r["state"]; self.states[r.name] = now
                    if self.d["phones"] and was and was != "finished" and now == "finished": self.copies.want(r)
                for u in list(self.ups.values()): u.tend()
            except Exception as e: print("phone: watch", repr(e), flush=True)
    # ---------- who may ----------
    def shut_out(self, source):
        s = self.sources.get(source); left = s["until"] - time.time() if s else 0
        if left > 0: raise Wrong(429, f"Too many wrong codes. Try again in {f'{left / 60:.0f} minutes' if left > 90 else 'a minute'}, or make a new code on the PC.")
    def pair(self, code, agent, source=""):
        """source: where the try comes from. Wrong tries are counted for each source and for all together, and neither count ends with a new code that the door made itself"""
        none = lambda: Wrong(403, "There is no pairing code now. Make one in the app on the PC: Settings, Phone.")
        if not self.code or self.code["until"] <= time.time(): raise none()
        self.shut_out(source)
        with self.guard:
            if self.trying >= AT_ONCE: raise Wrong(429, "Too many tries at once. Try again in a moment.")
            self.trying += 1
        try: return self.try_code(code, agent, source, none)
        finally:
            with self.guard: self.trying -= 1
    def try_code(self, code, agent, source, none):
        with self.pairing:                                                    # one try at a time, each wrong one slower than the one before
            self.shut_out(source); c = self.code                              # looked at again: others of the same source were before it in the line
            if not c or c["until"] <= time.time(): raise none()
            if not secrets.compare_digest(str(code or "").strip().encode(), c["code"].encode()):
                with self.guard:
                    self.wrong += 1; self.missed += 1; s = self.sources.setdefault(source, {"wrong": 0, "until": 0}); s["wrong"] += 1
                    if s["wrong"] >= TRIES: s["until"] = time.time() + min(3600, SHUT * 2 ** (s["wrong"] - TRIES))
                time.sleep(min(3, 0.4 * self.missed))
                if self.missed >= ALL:
                    with self.guard: self.code = None
                    diary.note("phone door", event="too many wrong codes"); self.told(); raise Wrong(403, "That code is not right. There were too many wrong ones: make a new code on the PC.")
                if self.wrong >= TRIES:
                    with self.guard: self.new_code(c["until"])                # another code, but not more time: whoever guesses has ten minutes in all
                    self.told(); raise Wrong(403, "That code is not right. The PC shows a new one now.")
                raise Wrong(403, "That code is not right.")
            t = secrets.token_urlsafe(32); now = time.time()
            with self.guard: self.code = None; self.missed = 0; self.sources = {}; self.d["phones"].append({"id": uuid.uuid4().hex[:8], "name": phone_name(agent), "hash": sha(t), "at": now, "seen": now}); self.d["since"] = self.d["since"] or now; self.save()
        diary.note("phone door", event="phone paired"); self.told(); return {"ok": True, "token": t}
    def who(self, token):
        h = sha(token or ""); p = next((p for p in list(self.d["phones"]) if secrets.compare_digest(p["hash"], h)), None) if token else None
        if not p: raise Wrong(401, "This phone is not paired with the PC.")
        if self.old(p): self.forget(p["id"]); self.told(); raise Wrong(401, f"This phone was not used for {self.days()} days. Pair it again.")
        if time.time() - (p.get("seen") or 0) > 60:
            with self.guard: p["seen"] = time.time(); self.save()
        return p
    def ticket(self, a, me):
        """tickets for pictures and previews, because a <video> and an <img> can send no header: each opens the poster and the preview of ONE video, for ten
        minutes, and nothing else. want: he wants to watch it now, so its small copy is made when there is none"""
        L = a.get("videos"); out, now = {}, time.time()
        if not isinstance(L, list) or len(L) > 500: raise Refused("Which videos?")
        with self.guard: self.tickets = {k: t for k, t in self.tickets.items() if t["until"] > now}
        for i in dict.fromkeys(map(str, L)):
            try: r = self.run(i)
            except NO: continue                                                # it is gone since the phone last looked
            t = secrets.token_urlsafe(24); say = self.copies.want(r) if a.get("want") else ""
            with self.guard: self.tickets[sha(t)] = {"video": i, "phone": me["id"], "until": now + TICKET}
            out[i] = {"ticket": t, "seconds": TICKET, "ready": bool(self.copies.ready(r)), "say": say}
        return {"ok": True, "tickets": out}
    def may_see(self, ticket, video):
        t = self.tickets.get(sha(ticket)) if ticket else None
        if not t or t["until"] <= time.time() or t["video"] != str(video or ""): raise Wrong(401, "This address is too old. Open the video again.")
    # ---------- the picture of everything ----------
    def run(self, video):
        if not re.fullmatch(r"[\w\- .()]+", str(video or "")): raise Refused("There is no such video.")
        r = self.app.flows.run(f"projects/{video}"); r.refresh(); return r
    def state(self):
        fl = self.app.flows; V, inbox, chats = [], [], {}
        for v in fl.videos():
            i = os.path.basename(v["name"])
            try:
                r = self.run(i)
                if not hasattr(r, "Q"): raise Refused(r.wrong)                # its skill is not there any more
                one, items, talk = self.video(r, i, v)
            except Exception as e:
                if not isinstance(e, NO): print("phone: video", i, repr(e), flush=True)
                one, items, talk = self.bare(i, v), [], {}
            V.append(one); inbox += items; chats.update(talk)
        V.sort(key=lambda x: x["updated"], reverse=True); info = self.app.info; info.past(); L = {x["kind"]: x["percent"] for x in info.d.get("limits") or []}
        [x.pop("_do", None) for x in inbox]; now = time.time(); P = self.projects()
        for p in P: p["cover"] = next((v["preview"]["poster"] for v in V if v["project"] == p["id"] and v["preview"] and v["preview"]["poster"]), "")
        o = {"v": int(now * 1000), "signed": True, "paired": True,
             "account": {"name": "", "email": "", "plan": f"Claude {info.d['plan']}" if info.d.get("plan") else "", "credits": "", "per_dollar": 1000, "renews": "", "spent_month": "", "bills": []},      # no accounts yet: only the plan the PC works with is known
             "pc": {"name": socket.gethostname(), "state": "on", "seen": iso(now), "working": sum(v["at_work"] for v in V), "version": datetime.fromtimestamp(self.app.version / 1e9).strftime("%Y.%m.%d"), "limits": {"five_hours": L.get("session", ""), "week": L.get("weekly_all", "")}, "disk_free_gb": round((safe.free_bytes(APP) or 0) / 1e9)},
             "projects": P, "videos": V, "inbox": self.sorted(inbox), "chats": chats, "uploads": [u.view() for u in list(self.ups.values()) if u.how() != "used"],
             "lead": self.app.lead.state()}
        return o
    def sorted(self, L): L.sort(key=lambda x: x["at"], reverse=True); return [x for x in L if x["open"]] + [x for x in L if not x["open"]][:60]
    def projects(self):
        out = []
        for n in FS.names():
            try: d = FS.read(n); A = FS.on(d, FS.MAIN)["agents"]
            except (FS.SkillError, OSError): continue
            out.append({"id": FS.slug(d["name"]), "name": d["name"], "kind": "", "agents": len(A), "branch": FS.MAIN, "learnt": sum(len(a.get("rules") or []) for a in A)})
        return out
    def video(self, r, i, v=None):
        """one video for the phone -> (the video, its part of the inbox, its talks)"""
        with r.lock:
            w = r.view(); old = bool(r.d.get("old")); says = [dict(x) for x in r.r["says"]]; notes = {x["id"]: x for x in r.r["notes"]}
            agents = [] if old else [self.agent(r, w, a) for a in sorted(r.skill["agents"], key=lambda a: (a["x"], a["y"])) if not all(f"{a['id']}.{n}" in r.r["asleep"] for n in range(len(a["steps"])))]
            inbox = [] if old else self.inbox(r, w, i, says); top = r.r.get("limit") or r.numbers["video"] or 0
            needs = [] if old else [{"id": x, "name": r.Q[x]["name"], "kind": r.Q[x]["kind"]} for x in self.missing(r)]; mats = self.materials(r)
        try: at = os.path.getmtime(r.file())
        except OSError: at = os.path.getmtime(os.path.join(r.folder, "project.json"))
        st = standing.of(r, inbox); src = self.copies.source(r); long = self.seconds(r, src); ready = self.copies.ready(r)
        one = {"id": i, "project": FS.slug(r.d["skill"]), "title": flow_tools.title_of(r), "state": STATES.get(st["state"], st["state"]), "at_work": st["at_work"], "can_stop": st["can_stop"], "credits": w["credits"], "expected": round(w["expected"]["credits"] or 0), "ceiling": round(top), "seconds": long, "updated": iso(at),
               "preview": {"url": f"/phone/preview?video={i}" if ready else "", "poster": self.posters.of(r, src, i, long), "seconds": long} if src else None, "agents": agents, "materials": mats, "needs": needs}
        return one, inbox, self.talks(r, i, says, notes)
    def bare(self, i, v):
        """a video whose workflow cannot be read any more (its skill is gone): what its own files still say"""
        d = places.at(f"projects/{i}"); k = safe.read_json(os.path.join(d, "flow.json"), {}) or {}; S = (k.get("run") or {}).get("steps") or {}
        try: at = max(os.path.getmtime(f) for f in (os.path.join(d, "flow.json"), os.path.join(d, "project.json")) if os.path.isfile(f))
        except ValueError: at = 0
        try: r = self.app.flows.run(f"projects/{i}"); src = self.copies.source(r); ready = self.copies.ready(r); long = self.seconds(r, src)
        except Exception: src = ready = None; long = 0
        return {"id": i, "project": FS.slug(v["skill"]), "title": v["title"], "state": STATES.get(v["state"], v["state"]), "at_work": False, "can_stop": False, "credits": round(sum(x.get("credits") or 0 for x in S.values())), "expected": 0, "ceiling": 0, "seconds": long, "updated": iso(at), "preview": {"url": f"/phone/preview?video={i}" if ready else "", "poster": self.posters.of(r, src, i, long), "seconds": long} if src else None, "agents": [], "materials": [], "needs": []}
    def seconds(self, r, src):
        if not src: return 0
        c = self.copies.ready(r)
        if c and c.get("stamp") == src[1]: return c["seconds"]
        if src[0] == "file": return self.copies.length(src[2])
        fl = self.app.flows; s = next((s for s in [self.app.show, *list(fl.shows.values())] if s and s.plan and os.path.normcase(s.dir) == os.path.normcase(r.folder)), None)
        if s: return round(s.plan["total"], 1)
        return round(library.length(r.folder, safe.read_json(os.path.join(r.folder, "project.json"), {}) or {}) or 0, 1)
    def agent(self, r, w, a):
        K = [f"{a['id']}.{n}" for n in range(len(a["steps"]))]; S = [w["steps"][k] for k in K if k in w["steps"] and k not in r.r["asleep"]]; is_ = lambda st: next((s for s in S if s["state"] == st), None); gives = [g for k in K if k in r.S for g in r.gives(k)]
        done = sum(s["state"] in ("done", "left") for s in S); share = round((done + sum(s["progress"] for s in S if s["state"] == "working")) / len(S), 3) if S else 0; Q = [x for x in w["questions"] if x["step"] in K and x["state"] == "open"]; stop = [g for g in gives if r.R[g]["state"] == "approval"]; wait = is_("waits"); req = next((x for x in w["requests"] if x["step"] in K and x["state"] == "open"), None)
        if is_("working"): st, work = "working", is_("working")["now"] or "Working"
        elif is_("failed"): st, work = "failed", is_("failed")["error"]
        elif Q or wait and req and req["to"] == "you": st, work = "asked", Q[0]["text"] if Q else req["text"]
        elif wait and (wait.get("waits") or {}).get("for") == "hold": st, work = "stopped", "Stopped at the ceiling" + (f": {wait['now']}" if wait["now"] else "")
        elif wait: st, work = "waiting", f"Waits for {r.split(req['to'])[0]['name']}" if req and req["to"] in r.S else "Waits for an answer"
        elif stop: st, work = "waiting", f"{names([r.Q[g]['name'] for g in stop])} waits for your approval"
        elif S and done == len(S): st, work = "done", "Left out, as you chose" if any(s["state"] == "left" for s in S) else "Not used in this video" if all(s.get("unused") for s in S) else ""
        elif w["state"] in ("stopped", "parked") and (done or any(s["seconds"] or s["credits"] for s in S)): st, work = "stopped", (w["parked"] or {}).get("why") or ""
        else: st, work = "waiting", ""
        return {"id": a["id"], "name": a["name"], "kind": "model" if a["kind"] == "one" else a["kind"], "model": MODELS.get(a["model"], a["model"] or "") if a["kind"] != "tool" else "", "state": st, "share": share, "credits": sum(s["credits"] for s in S), "work": " ".join(str(work).split())[:300], **({"unused": True} if st == "done" and all(s.get("unused") for s in S) else {})}
    def missing(self, r):
        """what he still has to give: what is asked for now, and before the start what the video begins from"""
        return [i for i, q in r.Q.items() if r.loose(i) and i not in r.r["asleep"] and (r.R[i]["state"] == "give" or r.R[i]["state"] == "empty" and r.r["state"] == "new" and not q.get("asked_by") and any(i in r.needs(k) for k in r.S))]
    def size(self, r, i, v):
        k = (r.folder, i, v)
        if k not in self.sizes:
            c = r.load_content(i, v) or {"text": "", "files": []}; n = 0
            for f in c.get("files") or []:
                try: n += os.path.getsize(f)
                except OSError: pass
            self.sizes[k] = (n or len(c["text"].encode()), bool(c.get("none")), len(c.get("files") or []))
        return self.sizes[k]
    def materials(self, r):
        out = []
        for m in r.d["materials"]:
            try: n = os.path.getsize(m["path"])
            except OSError: n = 0
            out.append({"id": m["id"], "name": m["name"], "kind": kind_of(m["path"]), "size": n, "from": "you", "v": 1})
        for i, x in r.R.items():
            if not x["v"] or r.d.get("old"): continue
            q = r.Q[i]; n, none, files = self.size(r, i, x["v"])
            if none or r.loose(i) and not x.get("words"): continue              # what he gave as a file is there already, under its own name
            out.append({"id": i, "name": q["name"], "kind": q["kind"], "size": n, "from": "you" if r.loose(i) else r.A[r.maker_of[i][0]]["name"], "v": x["v"], **({"state": "approval"} if x["state"] == "approval" else {})})
        return out
    def talks(self, r, i, says, notes):
        """what an agent said in this video and what he wrote to it"""
        out, N = {}, {}
        for a in r.skill["agents"]: N.setdefault(a["name"], a["id"])
        for x in says:
            n = notes.get(x.get("note")) if x.get("note") else next((n for n in notes.values() if x["who"] == "you" and x["text"].endswith(n["text"])), None) if x["who"] == "you" and not x.get("to") else None      # a note from before the lines knew whose they are
            a = x.get("to") or (r.maker_of.get(n["on"]) or [None])[0] if n else x.get("to") or N.get(x["who"])
            if not a or a not in r.A: continue
            reach = (n or x).get("reach"); out.setdefault(f"{i}/{a}", []).append({"who": x["who"], "text": x["text"], "at": iso(x["at"]), **({"reach": {"when": "kind", "fits": "kind"}.get(reach, reach)} if reach else {}), **({"reason": (n or x)["reason"]} if (n or x).get("reason") else {})})
        return out
    # ---------- the inbox ----------
    def inbox(self, r, w, i, says, words=True):
        """everything that asks or tells. Each item is one thing of the engine; its hidden _do says what an answer to it does; counts: it waits for him (engine/standing.py).
        words: False where only what waits is asked for, not what it says: then no text is read from the disk"""
        out, since = [], self.d["since"]; one = lambda *key, **x: {"id": ident(i, *key), "video": i, **x}; since_ = lambda s, k=None: iso(s["at"] if s else self.first.setdefault(i, time.time())); E = {k: s["expected"]["credits"] for k, s in w["steps"].items() if s.get("expected")}; about = lambda n: f"{round(n):,} credits"
        first = lambda rid: next((r.split(k)[0]["id"] for k in r.order() if rid in r.needs(k)), ""); open_ = lambda kind, what=None: next((x for x in reversed(says) if x["ask"] and not x["done"] and x["ask"]["kind"] == kind and (what is None or what in (x["ask"].get("resource"), x["ask"].get("agent"), x["ask"].get("question")))), None)
        def after(rid):
            """what a yes sets going: known from the drawing, and its credits from the videos before"""
            K = [k for k in r.S if k not in r.r["asleep"] and rid in r.needs(k) and r.S[k]["state"] != "left"]
            if not K: return ""
            who = list(dict.fromkeys(r.split(k)[0]["name"] for k in K)); D = [k for k in r.downstream([rid]) if r.S[k]["state"] == "todo"]; c = sum(E.get(k, 0) for k in D)
            return f"After your yes {len(who)} agent{'s' * (len(who) > 1)} work{'s' * (len(who) == 1)} from it: {names(who)}." + (f" What comes after it usually takes about {about(c)}." if c and all(k in E for k in D) else "")
        # what waits for his yes
        for g, x in r.R.items():
            if x["state"] != "approval": continue
            s = open_("approve", g); a = r.maker_of[g][0] if g in r.maker_of else ""; st = r.S.get("{}.{}".format(*r.maker_of[g]), {}) if a else {}; c = r.load_content(g, x["v"]) if words else None; name = r.Q[g]["name"] + (f" v{x['v']}" if x["v"] > 1 else "")
            out.append(one("approve", s["id"] if s else f"{g} {x['v']}", agent=a, kind="approve", resource=g, title=f"{name} waits for your approval", text=st.get("said") or (s["text"] if s else ""), body=flow_tools.view(r, g, c)[:20000] if c else "", cost=after(g) if words else "", at=since_(s), open=True, _do=("approve", g)))
        # what he has to give
        R = {q["id"]: q for q in w["requests"]}
        for g in self.missing(r):
            x = r.R[g]; q = R.get(x.get("request")); s = open_("give", g); who = r.split(q["step"])[0] if q else r.A.get(r.maker_of[r.Q[g]["asked_by"]][0]) if r.Q[g].get("asked_by") in r.maker_of else None; mid = bool(q or r.Q[g].get("asked_by"))
            text = q["text"] + (f"\nIt offers: {q['offer']}" if q["offer"] else "") if q else s["text"] if s and mid else ""
            out.append(one("give", g, x.get("request") or x.get("asked_v") or "", agent=who["id"] if who else first(g), kind="give", title=f"{r.Q[g]['name']} is {'needed' if mid else 'missing'}", text=text, needs=g, **({"choices": ["Go without"]} if mid else {}), at=iso(s["at"] if s else os.path.getctime(r.folder)), open=True, _do=("give", g, q["id"] if q else "")))
        # its questions
        for q in w["questions"]:
            if q["step"] not in r.S: continue
            live = q["state"] in ("open", "guess") and w["state"] != "finished" or q["state"] == "open"; D = names([r.split(k)[0]["name"] for k in r.downstream(r.gives(q["step"])) if r.S[k]["state"] == "done"]); me = r.split(q["step"])[0]
            cost = f"Only {me['name']} waits; the others go on." if q["state"] == "open" else f"It went on with its guess. Another answer: {me['name']} changes its work" + (f", and so do {D}." if D else ".") if q["state"] == "guess" else ""
            out.append(one("question", q["id"], agent=me["id"], kind="question", title=q["name"] or q["text"].strip().splitlines()[0][:120], text=q["text"], choices=q["choices"], guess=q["guess"] or "", waits=q["state"] == "open", cost=cost, at=iso(q["at"]), open=live, **({} if live else {"answer": q["answer"] or (q["guess"] or "" if q["state"] == "guess" else "Not asked any more")}), _do=("question", q["id"])))
        # what stopped, and the ceiling
        for a in r.skill["agents"]:
            k = next((k for k in r.S if k.rsplit(".", 1)[0] == a["id"] and r.S[k]["state"] == "failed"), None)
            if k: s = open_("go_on", a["id"]); out.append(one("go_on", s["id"] if s else k, agent=a["id"], kind="permission", title=f"{a['name']} stopped", text=r.S[k]["error"], choices=["Go on", standing.REST], cost=f"This step usually takes about {about(E[k])}." if E.get(k) else "", at=since_(s), open=True, _do=("go_on", a["id"])))
        h = w["hold"]
        if h: s = open_("ceiling"); out.append(one("ceiling", s["id"] if s else h["limit"], agent=r.split(h["step"])[0]["id"] if h["step"] in r.S else "", kind="credits", title=f"The ceiling is reached: {about(h['limit'])}", text=s["text"] if s else "", choices=["Go on", "Leave the rest"], cost=f"Not done yet: {names(h['missing'], 6)}." if h["missing"] else "", at=since_(s), open=True, _do=("ceiling",)))
        # plain news, and what was asked and answered before
        N = {}
        for a in r.skill["agents"]: N.setdefault(a["name"], a["id"])
        here_ = {x["id"] for x in out}; Z = {"approve": "approve", "give": "give", "go_on": "permission", "ceiling": "credits"}
        for x in says:
            a = x.get("to") or N.get(x["who"], "")
            if x["ask"] and x["ask"]["kind"] in Z and x["done"]:
                g = x["ask"].get("resource"); n = r.Q[g]["name"] if g in r.Q else ""; k = x["ask"]["kind"]; y = one("give" if k == "give" else k, x["id"], agent=a or (first(g) if k == "give" and n else ""), kind=Z[k], title={"approve": f"{n} waited for your approval", "give": f"{n} was needed", "go_on": f"{x['who']} stopped", "ceiling": "The ceiling was reached"}[k], text=x["text"], at=iso(x["at"]), open=False, answer="")
                if (n or k in ("go_on", "ceiling")) and y["id"] not in here_: out.append(y)
            elif x.get("news"):
                k, fresh = x["news"], x["at"] > since; end = w["state"] == "finished"
                if k == "credits": out.append(one("credits", x["id"], agent=a, kind="credits", title="Above the expected credits", text=x["text"], choices=["Go on", "Stop this video"], guess="Go on", waits=False, cost="Stopping keeps everything made so far.", at=iso(x["at"]), open=fresh and w["state"] == "running", **({} if fresh and w["state"] == "running" else {"answer": ""}), _do=("warned",)))
                else: out.append(one("told", x["id"], agent=a, kind="told", title={"finished": "The video is finished", "stuck": "The work cannot go on"}.get(k) or f"{x['who']} says", text=f"{w['credits']:,} credits." if k == "finished" and "Left out" not in x["text"] else x["text"], at=iso(x["at"]), open=fresh, **({} if fresh else {"answer": ""}), _do=("told",)))
        # a file that never came whole
        for u in list(self.ups.values()):
            if u.d["video"] == i and u.d.get("gone"): out.append(one("upload", u.d["id"], agent="", kind="told", title=NEVER, text=u.why(), at=iso(u.d["gone"]), open=True, _do=("told",)))
        # what was answered on the phone keeps its words, also when the engine has forgotten the question
        mine = {k: y for k, y in list(self.log.items()) if y["item"]["video"] == i}
        for x in out:
            y = mine.pop(x["id"], None)
            if y and not (x["open"] and x.get("_do", [""])[0] in ("approve", "give", "question", "ceiling", "go_on") and not (y["answer"] in (standing.REST, "Not now") and w["state"] == "parked")): x.update(open=False, answer=y["answer"])      # "Not now": what this answer was called before 24 December 2026
        for x in out:
            if x["open"] and x["id"] in self.aside: x["aside"] = True
        out += [{**y["item"], "open": False, "answer": y["answer"]} for y in mine.values()]
        for x in out: x["counts"] = standing.counts(x)
        return out
    def keep(self, item, answer):
        with self.guard:
            self.log[item["id"]] = {"answer": str(answer)[:500], "at": time.time(), "item": {k: (v[:4000] if isinstance(v, str) else v) for k, v in item.items() if k != "_do"}}
            for k in sorted(self.log, key=lambda k: self.log[k]["at"])[:-300]: del self.log[k]
            safe.write_json(os.path.join(self.home, "answers.json"), self.log)
    def put_aside(self, r, x, go):
        """\"Not yet\". The engine's own rest (park) lets the WHOLE video rest, so it is used only where the video stands still anyway: an agent that broke.
        For an approval or a question it would stop the agents that work on beside it. There the gate simply stays shut, as it does without an answer; the door
        only remembers that he has seen it and does not want to be asked now. He may still approve or answer; a new version of the text asks again."""
        if x["_do"][0] == "go_on": return self.answer(r, x, standing.REST, "", go)
        if x["_do"][0] not in ("approve", "question", "give", "ceiling"): raise Refused("This asks for nothing.")
        with self.guard:
            self.aside[x["id"]] = time.time()
            for k in sorted(self.aside, key=self.aside.get)[:-300]: del self.aside[k]
            safe.write_json(os.path.join(self.home, "aside.json"), self.aside)
        diary.note("flow", video=r.name, do="not yet", on=x["_do"][1] if len(x["_do"]) > 1 else x["_do"][0]); self.app.tell({"type": "desk", "what": "notifications"}); r.tell(True); return {"ok": True}
    def item(self, i):
        for v in self.app.flows.videos():
            n = os.path.basename(v["name"])
            try:
                r = self.run(n)
                if not hasattr(r, "Q"): continue
                x = next((x for x in self.video(r, n, v)[1] if x["id"] == i), None)
            except NO: continue
            if x:
                if not x["open"] or "_do" not in x: raise Refused("This is answered already.")
                return r, x
        raise Refused("This is not asked any more.")
    # ---------- what the phone does ----------
    def act(self, what, a, me):
        fl = self.app.flows; go = lambda do, r, **x: (fl.post(f"video/{do}", {"video": r.name, **x}), self.his(r)); text = str(a.get("text") or "").strip()
        if what in ("signin", "signout"): return {"ok": True}                 # there are no accounts yet: nothing is checked and nothing is kept
        if what == "unpair": self.forget(me["id"]); self.told(); return {"ok": True}
        if what == "approve":
            r, x = self.item(str(a.get("id") or ""))
            if x["_do"][0] != "approve": raise Refused("This does not wait for your approval.")
            go("approve", r, resource=x["_do"][1]); self.keep(x, "Approved"); return {"ok": True}
        if what == "answer": return self.answer(*self.item(str(a.get("id") or "")), a.get("choice"), text, go)
        if what == "not_yet": return self.put_aside(*self.item(str(a.get("id") or "")), go)
        if what == "tickets": return self.ticket(a, me)
        if what == "give_file":                                               # one that has arrived and is not used yet: his one tap says for what
            u = self.ups.get(str(a.get("upload") or ""))
            if not u or u.how() != "unused": raise Refused("This file is used already, or it is not there any more.")
            u.give(str(a.get("need") or "")); return {"ok": True}
        if what == "new_video":
            n = next((n for n in FS.names() if FS.slug(n) == a.get("project")), None)
            if not n: raise Refused("There is no such project.")
            return {"ok": True, "video": os.path.basename(fl.new_video({"skill": n, "title": a.get("title")}, show=False)["video"])}
        if what == "say": self.app.lead.say(text, self.sent(a.get("file"), a.get("video"), me), a.get("video")); return {"ok": True}      # the assistant of the app (engine/lead.py)
        if what not in ("note", "run", "stop"): raise Wrong(404, f"The PC does not know: {what[:40]}")
        r = self.run(a.get("video"))
        if what == "stop": go("stop", r); return {"ok": True}
        if what == "run":
            if r.r["hold"]: raise Refused("The ceiling of credits is reached: answer that first.")
            if r.r["state"] == "finished": raise Refused("This video is finished. Write a note to change something.")
            go("run", r)
            for i in dict.fromkeys(k.rsplit(".", 1)[0] for k, s in list(r.S.items()) if s["state"] == "failed"): go("go_on", r, agent=i)      # Run after a stop: what broke tries again
            return {"ok": True}
        reach = {"video": "video", "kind": "when", "always": "always"}.get(a.get("reach") or "video"); i = str(a.get("agent") or ""); r.open()
        if not reach: raise Refused("A note reaches this video, this kind of video, or always.")
        if i not in r.A: raise Refused("There is no such agent in this video.")
        if any(r.R[g]["v"] for s in r.A[i]["steps"] for g in s["gives"]):
            asked = [x for x in self.video(r, a["video"])[1] if x["open"] and x["kind"] == "approve" and x["agent"] == i]; go("note", r, on=i, text=text, reach=reach, reason=a.get("reason"))
            for x in asked: r.R[x["_do"][1]]["state"] != "approval" and self.keep(x, f"Note: {text}")
        else: r.teach(i, text, reach, None, a.get("reason")); diary.note("flow", video=r.name, do="teach", on=i, text=text, reach=reach)
        return {"ok": True}
    def sent(self, file, video, me):
        """the names of files that go with a message of the phone. It may name only what came in through this door: the id of its own upload, or a file that lies in the video's own upload folder.
        A place on this PC is refused before anything looks at it, and only a name ever goes on: never a path"""
        no, out = Refused("This file was not sent from the phone. Send it first."), []
        for f in [] if file in (None, "") else file if isinstance(file, list) else [file]:
            if not isinstance(f, str) or not f or len(f) > 255 or len(out) >= 20 or re.search(r"[\\/:*?\"<>|\x00-\x1f]", f) or not f.strip(" .") or safe.device(f): raise no
            u = self.ups.get(f)
            if u and u.d.get("done") and u.d["phone"] == me["id"]: out.append(u.d["name"]); continue
            if not video: raise no
            d = os.path.join(self.run(video).folder, places.GIVEN); here_ = safe.inside(os.path.join(d, f), d) and os.path.isfile(os.path.join(d, f))
            if not here_ and not any(u.d.get("done") and u.d["video"] == video and u.d["name"] == f for u in list(self.ups.values())): raise no
            out.append(f)
        return out or None
    def his(self, r):
        """what a video says at once because of what he did on the phone (it is ready with his last yes, it ends as he chose, it cannot go on) is no news to him: no notification.
        What an agent does afterwards is"""
        i = os.path.basename(r.folder); self.link.skip([ident(i, "told", x["id"]) for x in list(r.r["says"]) if x.get("news") in ("finished", "stuck")])
    def answer(self, r, x, choice, text, go):
        do, said = x["_do"], str(choice or text or "").strip(); low = said.lower().strip(" .")
        if do[0] == "approve": raise Refused("This waits for your approval: approve it, or write a note.")
        if do[0] == "question":
            if not said: raise Refused("Choose, or write your answer.")
            n = x["choices"].index(choice) if choice in x["choices"] else None; go("answer", r, id=do[1], **({"choice": n} if n is not None else {"text": said}))
        elif do[0] == "give":
            if low == "go without": go("give", r, resource=do[1], material=None)
            elif not said: raise Refused("Send a file, or write your answer.")
            elif r.Q[do[1]]["kind"] in ("text", "list"): go("give", r, resource=do[1], material={"text": said})
            elif do[2]: go("answer", r, id=do[2], text=said)
            else: raise Refused(f"{r.Q[do[1]]['name']} needs a file.")
        elif do[0] == "go_on":
            if low in (standing.REST.lower(), "not now"): go("park", r, text=f"{x['title']}: {x['text']}")
            elif low == "go on": go("go_on", r, agent=do[1])
            else: raise Refused(f"The answer is Go on, or {standing.REST}.")
            said = "Go on" if low == "go on" else standing.REST
        elif do[0] == "ceiling":
            if low not in ("go on", "leave the rest"): raise Refused("The answer is Go on, or Leave the rest.")
            go("go_on" if low == "go on" else "leave", r)
        elif do[0] == "warned" and low == "stop this video": go("stop", r)
        self.keep(x, said or "Seen"); r.tell(True); return {"ok": True}
    def resource(self, video, i):
        r = self.run(video)
        with r.lock:
            if i in r.R: o = self.app.flows.get("video/resource", {"name": r.name, "id": i}); return {"text": o["text"], "kind": o["kind"], "v": o["v"]}
            m = next((m for m in r.d["materials"] if m["id"] == i), None)
        if not m: raise Refused("There is no such material in this video.")
        t = ""
        if kind_of(m["path"]) == "text" and os.path.isfile(m["path"]) and os.path.getsize(m["path"]) < 2 << 20:
            with open(m["path"], encoding="utf-8", errors="replace") as f: t = f.read()
        return {"text": t, "kind": kind_of(m["path"]), "v": 1}
    # ---------- files from the phone ----------
    def upload_start(self, a, me):
        try: size = int(a.get("size"))
        except (TypeError, ValueError, OverflowError): raise Refused("The size of the file is missing.")
        r = self.run(a.get("video")); r.open(); name, need = "".join(c for c in str(a.get("name") or "file").replace("\\", "/").split("/")[-1] if c.isprintable()).strip()[-200:] or "file", str(a.get("need") or "")
        if size <= 0: raise Refused("This file is empty.")
        if size > FILE: raise Refused(f"This file is too large: {FILE >> 30} GB is the most.")
        if name.rsplit(".", 1)[-1].lower() not in TAKES or "." not in name or name.lower() in ORDERS: raise Refused("The PC does not take this kind of file.")
        if need:
            if need not in r.R or not r.loose(need): raise Refused("The video does not need this.")
            if not flow.fits(r.Q[need]["kind"], name): raise Refused(f"{r.Q[need]['name']} needs {'a video or a picture' if r.Q[need]['kind'] == 'video' else 'a sound'}.")
        with self.guard:
            key = {"video": a["video"], "name": name, "size": size, "need": need, "phone": me["id"]}; u = next((u for u in list(self.ups.values()) if u.how() == "coming" and all(u.d.get(k) == v for k, v in key.items())), None)
            if not u:
                mine = [u for u in self.ups.values() if u.d["phone"] == me["id"]]
                if sum(u.how() == "coming" for u in mine) >= OPEN: raise Refused("Too many files are on their way. Let some of them finish first.")
                if sum(time.time() - u.d.get("began", u.d["at"]) < 86400 for u in mine) >= DAY: raise Refused("This phone has sent too many files today.")
                folder = os.path.join(self.home, "uploads"); os.makedirs(folder, exist_ok=True); lack = sum(u.d["size"] - u.have for u in list(self.ups.values()) if u.how() == "coming")
                if size + lack > (safe.free_bytes(folder) or 0) - 2e9: raise Refused("There is not enough free space on the PC for this file.")
                u = Upload(self, {"id": uuid.uuid4().hex, "at": time.time(), "began": time.time(), **key}); self.ups[u.d["id"]] = u; u.save()
        u.whole(); return {"id": u.d["id"], **u.said()}
    def upload(self, i, me):
        u = self.ups.get(i)
        if not u or u.d["phone"] != me["id"] or u.d.get("gone"): raise Wrong(404, "This upload is not known any more. Send the file again.")
        return u

NEVER = "A file did not arrive whole"
def big(n): return f"{n / 1e9:.1f} GB" if n >= 1e9 else f"{n / 1e6:.1f} MB" if n >= 1e5 else f"{max(1, round(n / 1e3))} KB"
def suits(kind, f):
    """may this file be offered for that missing thing? The engine takes any file for a text; a sound or a picture is offered for none"""
    return flow.fits(kind, f) and (kind in ("video", "sound") or kind_of(f) in ("text", "file"))
class Upload:
    """one file on its way: its pieces are written one after another, so what lies on the disk is what has come, also after a new start of the app.
    From its first moment it names what it is for: its video and, when he chose the file for a missing thing, that thing (need). Whole, it is given to exactly
    that; when that cannot be, or when it named nothing, it stays in sight as "arrived, not used yet" until he gives it (Phone.act give_file)"""
    def __init__(self, phone, d):
        self.phone, self.d, self.lock, self.turn, self.busy = phone, d, threading.RLock(), 0, 0; self.part = os.path.join(phone.home, "uploads", d["id"] + ".part"); self.out = None; self.closing = False; self.again = 0
        try: self.have = d["size"] if d.get("done") else os.path.getsize(self.part)
        except OSError: self.have = d["size"] if d.get("file") else 0          # the app ended after the file was moved into the video and before it was noted: whole() goes on there
    def save(self): safe.write_json(self.part[:-5] + ".json", self.d)
    def how(self):
        """coming | unused (whole, given to nothing yet) | used | gone (it was never finished, its pieces are thrown away)"""
        if self.d.get("gone"): return "gone"
        if not self.d.get("done"): return "coming"
        if not self.d.get("used") and self.d.get("material"):                  # given on the PC meanwhile
            try: r = self.phone.run(self.d["video"])
            except NO: return "used"                                           # its video is gone: nothing can be done with it
            if any(self.d["material"] in (x.get("given") or []) for x in list(r.R.values())): self.d["used"] = True; self.save()
        return "used" if self.d.get("used") or not self.d.get("material") else "unused"
    def fits(self):
        """the missing things of its video that it can be"""
        try: r = self.phone.run(self.d["video"]); return [{"id": i, "name": r.Q[i]["name"]} for i in self.phone.missing(r) if suits(r.Q[i]["kind"], self.d["name"])]
        except (AttributeError, *NO): return []
    def why(self):
        if self.d.get("gone"): return f"Only {big(self.d.get('came') or 0)} of {big(self.d['size'])} of {self.d['name']} came. After {KEEP // 86400} days without the rest they were deleted. Send the file again."
        return self.d.get("problem") or ""
    def view(self): h = self.how(); return {k: self.d[k] for k in ("id", "video", "name", "size", "need")} | {"have": self.have, "at": iso(self.d["at"]), "state": h, "why": self.why(), "fits": self.fits() if h == "unused" else []}
    def said(self): return {"have": self.have, "done": bool(self.d.get("done")), "used": bool(self.d.get("used")), **({"problem": self.d["problem"]} if self.d.get("problem") else {})}
    def drop(self):
        self.phone.ups.pop(self.d["id"], None)
        for f in (self.part, self.part[:-5] + ".json"):
            try: os.remove(f)
            except OSError: pass
    def tend(self):
        """now and then (Phone.watch): what is whole is taken in, what was never finished is cleaned away, and that is said"""
        try:
            old, h = time.time() - self.d["at"], self.how()
            if h == "coming" and self.have >= self.d["size"]: time.time() > self.again and self.whole()
            elif h == "coming" and old > KEEP and not self.busy: self.give_up()
            elif h == "used" and old > 86400 or h == "unused" and old > KEEP or h == "gone" and time.time() - self.d["gone"] > KEEP: self.drop()      # an unused one still lies in the video's materials
        except Exception as e: self.again = time.time() + 30; print("phone: upload", ascii(self.d.get("name")), repr(e), flush=True)
    def give_up(self):
        with contextlib.suppress(OSError): os.remove(self.part)
        try: r = self.phone.run(self.d["video"])
        except NO: return self.drop()                                          # its video is gone: nobody misses it
        self.d.update(gone=time.time(), came=self.have); self.have = 0; self.save(); diary.note("phone upload", video=r.name, name=self.d["name"], size=self.d["size"], ok=False, why="never finished"); self.phone.app.tell({"type": "desk", "what": "notifications"}); r.tell(True)
    def take(self, at, length, read):
        """a piece. What arrived before the connection broke counts; a second connection takes the place of a dead one"""
        with self.lock:
            if at != self.have: raise Wrong(409, {"error": f"The PC has {self.have} bytes of this file.", "have": self.have})
            if self.have + length > self.d["size"]: raise Wrong(400, {"error": "This is more than the file has.", "have": self.have})
            self.turn += 1; me = self.turn; self.busy += 1; self.out and self.out.close(); f = self.out = open(self.part, "ab", buffering=0)      # the dead one's file is closed for it, so it holds nothing up
        try:
            while length > 0:
                b = read(min(length, 1 << 18))
                if not b: raise ConnectionError("the piece did not come through completely")
                if not self.phone.knows(self.d["phone"]): raise Wrong(401, "This phone is not paired with the PC.")      # it was removed while it sent
                with self.lock:
                    if me != self.turn: raise Wrong(409, {"error": "Another connection goes on with this file.", "have": self.have})
                    f.write(b); self.have += len(b); length -= len(b); self.d["at"] = time.time()
        finally:
            with self.lock: self.busy -= 1; f.close()
        self.whole(); return self.said()
    def whole(self):
        """all of it is there: it is taken in, once, whoever notices it first (the last piece, a question of the phone, or watch()). An older line that still hangs is no reason to wait"""
        with self.lock:
            if self.how() != "coming" or self.have < self.d["size"] or self.closing: return
            self.closing = True; self.turn += 1; self.out and self.out.close()
        try: self.take_in()
        finally: self.closing = False
    def take_in(self):
        """it becomes a material of the video, as a dropped file does, and fills what it was sent for. "done" is written last: broken off anywhere before, it is done again"""
        ph, name = self.phone, self.d["name"]; r = ph.run(self.d["video"]); to = os.path.join(r.folder, places.GIVEN, self.d.get("file") or "")
        if os.path.isfile(self.part):
            if not self.d.get("file") or os.path.exists(to): to = ph.app.place_for(r.folder, name, 0); self.d["file"] = os.path.basename(to); self.save()
            os.replace(self.part, to)
        fl = ph.app.flows; got = fl.add(r, [to], self.d["id"]); m = next((m for m in r.d["materials"] if m["id"] in got or m.get("sent") == self.d["id"]), None)      # a film goes on to the footage, so it is known by who sent it
        if not m: raise RuntimeError("the file is not in the video's materials")
        self.d["material"] = m["id"]
        if self.d["need"]:
            try: self.fill(r, self.d["need"])
            except (*NO, KeyError) as e: self.d["problem"] = str(e)            # the file is in the video's materials; only its place is not filled
        self.d["done"] = True; self.save()
        diary.note("phone upload", video=r.name, name=m["name"], size=self.d["size"], ok=bool(self.d.get("used"))); ph.app.tell({"type": "flow_skill", "name": r.d["skill"]})      # an open page of the video reads its materials again
    def fill(self, r, need):
        ph = self.phone
        if need not in r.Q: raise Refused("The video does not need this any more.")
        if need not in ph.missing(r): raise Refused(f"{r.Q[need]['name']} is given already.")
        if not flow.fits(r.Q[need]["kind"], self.d["name"]): raise Refused(f"{r.Q[need]['name']} needs {'a video or a picture' if r.Q[need]['kind'] == 'video' else 'a sound'}.")
        x = next((x for x in ph.video(r, self.d["video"])[1] if x.get("needs") == need and x["open"]), None); ph.app.flows.post("video/give", {"video": r.name, "resource": need, "material": self.d["material"]}); self.d.update(used=True, need=need); self.d.pop("problem", None); x and ph.keep(x, f"Given: {self.d['file']}")
    def give(self, need):
        """his one tap: this file is that"""
        with self.lock:
            if self.how() != "unused": raise Refused("This file is used already, or it is not there any more.")
            r = self.phone.run(self.d["video"]); self.fill(r, need); self.save()
        self.phone.his(r); self.phone.app.tell({"type": "flow_skill", "name": r.d["skill"]})

class Copies:
    """the small copies for the phone, one at a time: the project as it is now, made by the app's own render, else the newest video file an agent gave"""
    def __init__(self, phone): self.phone, self.guard, self.line, self.now, self.proc, self.bad, self.over, self.lengths, self.has = phone, threading.Lock(), [], None, None, {}, False, {}, {}
    def folder(self, r): return os.path.join(places.cache(r.folder), "phone")
    def stop(self):
        self.over = True; p = self.proc
        if p and p.poll() is None: p.kill()
    def source(self, r):
        """-> (project | file, its stamp, its path) or None while there is nothing to see"""
        f = os.path.join(r.folder, "project.json"); st = []
        for x in (f, os.path.join(r.folder, "measured.json")):
            try: st.append(os.stat(x).st_mtime_ns)
            except OSError: st.append(0)
        if self.has.get(f, (0,))[0] != st[0]: p = safe.read_json(f, {}) or {}; self.has[f] = (st[0], any(t.get("items") for t in p.get("tracks") or []))
        if self.has[f][1]: return "project", f"p{st[0]:x}_{st[1]:x}", f
        best = None
        for i, x in list(r.R.items()) if hasattr(r, "Q") else ():
            if not x["v"] or r.loose(i) or r.Q[i]["kind"] != "video": continue
            for g in (r.load_content(i, x["v"]) or {}).get("files") or []:
                if kind_of(g) == "video" and os.path.isfile(g) and (not best or os.path.getmtime(g) > best[0]): best = (os.path.getmtime(g), g)
        return ("file", "f" + hashlib.sha1(f"{best[1]}|{best[0]}".encode()).hexdigest()[:16], best[1]) if best else None
    def length(self, f):
        try: k = (f, os.path.getmtime(f))
        except OSError: return 0
        if k not in self.lengths:
            try: self.lengths[k] = round(float(subprocess.run(["ffprobe", "-v", "error", *safe.SAFE_IN, "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True, timeout=60).stdout), 1)
            except (OSError, ValueError, subprocess.SubprocessError): self.lengths[k] = 0
        return self.lengths[k]
    def ready(self, r):
        d = safe.read_json(os.path.join(self.folder(r), "ready.json")) if os.path.isdir(self.folder(r)) else None; return {**d, "path": os.path.join(self.folder(r), d["file"])} if isinstance(d, dict) and os.path.isfile(os.path.join(self.folder(r), str(d.get("file")))) else None
    def want(self, r):
        """-> what to say while there is none"""
        s = self.source(r); c = self.ready(r)
        if not s: return "There is nothing to see in this video yet."
        if c and c.get("stamp") == s[1]: return ""
        why, at = self.bad.get((r.folder, s[1]), ("", 0))
        if time.time() - at < 60: return f"The preview could not be made: {why}"
        with self.guard:
            if self.now and self.now["r"] is r: return f"The preview is being made{': ' + self.now['at'] if self.now['at'] else ''}."
            if r not in self.line: self.line.append(r)
            if not self.now: self.over = False; self.now = {"r": None, "at": ""}; threading.Thread(target=self.work, daemon=True).start()
        return "The preview is being made."
    def work(self):
        while True:
            with self.guard:
                if not self.line or self.over: self.line.clear(); self.now = None; return
                r = self.line.pop(0); self.now = {"r": r, "at": ""}
            s = None
            try: s = self.source(r); s and self.make(r, s)
            except Exception as e:
                if not self.over: print("phone: preview", repr(e), flush=True); self.bad[(r.folder, s[1] if s else "")] = (" ".join(str(e).split())[:300], time.time())
    def make(self, r, s):
        d, tmp = self.folder(r), os.path.join(self.folder(r), "making"); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp, exist_ok=True); raw = os.path.join(tmp, "video.mp4")
        try:
            with safe.heavy("a small copy for the phone", sort="cut"):
                if s[0] == "file": raw = os.path.join(tmp, "video." + s[2].rsplit(".", 1)[-1]); shutil.copyfile(s[2], raw)
                else:
                    self.proc = p = subprocess.Popen([sys.executable.replace("pythonw.exe", "python.exe"), os.path.join(HERE, "render.py"), s[2], "--out", raw], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)); last = ""
                    for l in p.stdout:
                        last = l.strip() or last; g = re.match(r"picture (\d+) of (\d+)", l)
                        if g: self.now["at"] = f"{round(100 * int(g[1]) / int(g[2]))}%"
                    if p.wait(): raise RuntimeError(last or "the video could not be made")
                if not self.phone.app.small_copy(raw, tmp): raise RuntimeError("the small copy did not work")
            small = next(iter(glob.glob(os.path.join(glob.escape(tmp), "*_phone.mp4"))), None) or raw[:raw.rfind(".")] + "_phone.mp4"; name = f"{s[1]}.mp4"; os.replace(small, os.path.join(d, name)); safe.write_json(os.path.join(d, "ready.json"), {"file": name, "stamp": s[1], "seconds": self.length(os.path.join(d, name)), "at": time.time()})
            for f in glob.glob(os.path.join(glob.escape(d), "*.mp4")):
                if os.path.basename(f) != name:
                    try: os.remove(f)                                         # a phone may be playing it at this moment: then the next time
                    except OSError: pass
        finally: self.proc = None; shutil.rmtree(tmp, ignore_errors=True)

class Posters:
    """one small picture of each video as it is now, made in the background one after another, kept beside its small copy. While a newer one is made the last one stays"""
    def __init__(self, phone): self.phone, self.guard, self.line, self.busy, self.tried, self.have = phone, threading.Lock(), [], False, {}, {}
    def kept(self, r):
        d = self.phone.copies.folder(r)
        if d not in self.have:
            x = safe.read_json(os.path.join(d, "poster.json")) if os.path.isdir(d) else None; self.have[d] = x if isinstance(x, dict) and os.path.isfile(os.path.join(d, str(x.get("file")))) else None
        return self.have[d]
    def file(self, r): x = self.kept(r); f = os.path.join(self.phone.copies.folder(r), x["file"]) if x else ""; return f if f and os.path.isfile(f) else ""
    def of(self, r, src, i, long):
        """-> its address, "" while there is none. Asked with every state, so a change is seen here"""
        x = self.kept(r)
        if src and (not x or x["stamp"] != src[1]):
            k = (r.folder, src[1]); now = time.time(); at = self.tried.get(k, 0)
            if now - at > 120 and now - os.path.getmtime(src[2]) > 3:          # not in the middle of an agent's changes, and a picture that failed waits before the next try
                with self.guard:
                    self.tried[k] = now; self.line = [y for y in self.line if y[0] is not r] + [(r, src, long)]
                    if not self.busy: self.busy = True; threading.Thread(target=self.work, daemon=True).start()
        return f"/phone/poster?video={i}&v={x['stamp'][-12:]}" if x else ""
    def work(self):
        while True:
            with self.guard:
                if not self.line or not self.phone.server: self.line.clear(); self.busy = False; return
                r, src, long = self.line.pop(0)
            try: self.make(r, src, long)
            except Exception as e: print("phone: poster", ascii(" ".join(str(e).split())[-300:]), flush=True)
    def make(self, r, src, long):
        d = self.phone.copies.folder(r); os.makedirs(d, exist_ok=True); c = self.phone.copies.ready(r); film = src[2] if src[0] == "file" else c["path"] if c and c["stamp"] == src[1] else ""; name = f"poster_{src[1]}.jpg"; tmp = os.path.join(d, "poster_making.jpg"); quiet = {"stdin": subprocess.DEVNULL, "capture_output": True, "timeout": 300, "creationflags": getattr(subprocess, "CREATE_NO_WINDOW", 0)}
        at = (self.phone.copies.length(film) if film else long or 0) * 0.3
        if not film:                                                           # the project has no small copy of this moment: the app's own drawing of ONE picture, not the whole video
            film = os.path.join(d, "poster_making.png"); p = subprocess.run([sys.executable.replace("pythonw.exe", "python.exe"), os.path.join(HERE, "phone_picture.py"), src[2], str(at), film], **quiet); at = 0
            if p.returncode: raise RuntimeError(p.stderr.decode("utf-8", "replace")[-300:])
        p = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", *(["-ss", f"{at:.2f}"] if at else []), *safe.SAFE_IN, "-i", film, "-frames:v", "1", "-vf", "scale='if(gt(iw,ih),-2,480)':'if(gt(iw,ih),480,-2)'", "-q:v", "4", tmp], **quiet)
        if p.returncode or not os.path.isfile(tmp): raise RuntimeError(p.stderr.decode("utf-8", "replace")[-300:] or "no picture came")
        os.replace(tmp, os.path.join(d, name)); x = {"file": name, "stamp": src[1], "at": time.time()}; safe.write_json(os.path.join(d, "poster.json"), x); self.have[d] = x
        for f in glob.glob(os.path.join(glob.escape(d), "poster_*")):
            if os.path.basename(f) != name:
                try: os.remove(f)
                except OSError: pass

class Door(ThreadingHTTPServer):
    daemon_threads = True; allow_reuse_address = False; phone = None
    def __init__(self, *a): self.guard, self.here = threading.Lock(), {}; super().__init__(*a)
    def process_request(self, request, address):
        ip = address[0]
        with self.guard:
            n = self.here.get(ip, 0); full = sum(self.here.values()) >= CROWD or n >= EACH and ip != "127.0.0.1"      # the relay's lines all come from this PC itself: they have their own limit
            if not full: self.here[ip] = n + 1
        if full: return self.shutdown_request(request)
        try: super().process_request(request, address)
        except BaseException: self.less(ip); raise
    def process_request_thread(self, request, address):
        try: super().process_request_thread(request, address)
        finally: self.less(address[0])
    def less(self, ip):
        with self.guard:
            self.here[ip] = self.here.get(ip, 1) - 1
            if self.here[ip] <= 0: del self.here[ip]
    def server_bind(self):
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"): self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()
    def handle_error(self, request, address):
        if not isinstance(sys.exc_info()[1], OSError): super().handle_error(request, address)

class Answer(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"; timeout = 60; server_version = "Phone"; sys_version = ""      # a phone that is gone does not keep its place
    OPEN = (("Access-Control-Allow-Origin", "*"), ("Access-Control-Allow-Methods", "GET, POST, PUT, OPTIONS"), ("Access-Control-Allow-Headers", "X-Phone, Content-Type, Range"), ("Access-Control-Expose-Headers", "Content-Range, Content-Length"), ("Access-Control-Allow-Private-Network", "true"), ("Access-Control-Max-Age", "600"))
    def log_message(self, *a): pass
    def give(self, body, kind="application/json; charset=utf-8", code=200, more=()):
        body = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode(); self.send_response(code)
        for k, v in (("Content-Type", kind), ("Content-Length", str(len(body))), ("Cache-Control", "no-store"), ("X-Content-Type-Options", "nosniff"), *(self.OPEN if self.path.startswith("/phone/") else ()), *more): self.send_header(k, v)
        self.end_headers(); self.wfile.write(body)
    def body(self, most=1 << 20):
        try: n = int(self.headers.get("Content-Length") or 0)
        except ValueError: n = -1
        if not 0 <= n <= most: self.close_connection = True; raise Wrong(413, "This is too much at once.")
        try: a = json.loads(self.rfile.read(n) or b"{}")
        except ValueError: raise Wrong(400, "The PC could not read this.")
        return a if isinstance(a, dict) else {}
    def source(self):
        """where a request comes from, for the count of wrong codes. What the relay says of it is believed only on a line of this PC's own link"""
        ip = self.client_address[0]; far = str(self.headers.get("X-From") or "")[:60]; return f"relay {far}" if ip == "127.0.0.1" and far else ip
    def do_OPTIONS(self): self.give(b"", "text/plain", 204)
    def do_GET(self): self.handle_it("GET")
    def do_POST(self): self.handle_it("POST")
    def do_PUT(self): self.handle_it("PUT")
    def handle_it(self, how):
        ph = self.server.phone; self.path = (self.requestline.split() + ["", ""])[1]      # as it was sent: Python's own server makes / of // before it shows it
        if how != "GET": self.close_connection = how == "PUT"                 # after a refusal the rest of a piece is not read
        try: part = safe.address(self.path)
        except safe.Crooked: self.close_connection = True; return self.sorry(404, "There is no such page.")
        q = {k: v[0] for k, v in parse_qs(self.path.partition("?")[2]).items()}
        try:
            if ph.server is not self.server: self.close_connection = True; raise Wrong(503, "The phone door is closed.")      # this line belongs to a door that is gone: the phone has to come in anew
            if part[0] != "phone": return self.page(part) if how == "GET" else self.give(b"", "text/plain", 404)
            what = "/".join(part[1:])
            if how == "POST" and what == "do/pair": return self.give(ph.pair(self.body(4096).get("code"), self.headers.get("User-Agent"), self.source()))
            try:
                if how == "GET" and what in ("preview", "poster") and not self.headers.get("X-Phone"): ph.may_see(q.get("ticket"), q.get("video")); me = None
                else: me = ph.who(self.headers.get("X-Phone"))
            except Wrong: self.close_connection = True; raise
            if how == "PUT" and len(part) == 3 and part[1] == "upload":
                try: at, n = int(q.get("at")), int(self.headers.get("Content-Length"))
                except (TypeError, ValueError): raise Wrong(400, "The place or the length of the piece is missing.")
                if at < 0 or n <= 0: raise Wrong(400, "The place or the length of the piece is not right.")
                return self.give(ph.upload(part[2], me).take(at, n, self.rfile.read1))
            if how == "POST" and what == "upload/start": return self.give(ph.upload_start(self.body(), me))
            if how == "POST" and len(part) == 3 and part[1] == "do": return self.give(ph.act(part[2], self.body(), me))
            if how == "GET" and what == "state": return self.give(ph.state())
            if how == "GET" and what == "resource": return self.give(ph.resource(q.get("video"), q.get("id", "")))
            if how == "GET" and what == "preview": return self.film(ph.run(q.get("video")))
            if how == "GET" and what == "poster":
                f = ph.posters.file(ph.run(q.get("video")))
                if not f: raise Wrong(404, "There is no picture of this video yet.")
                with open(f, "rb") as h: return self.give(h.read(), "image/jpeg")
            if how == "GET" and len(part) == 3 and part[1] == "upload": x = ph.upload(part[2], me); x.whole(); return self.give(x.said())
            raise Wrong(404, "The PC does not know this.")
        except Wrong as e: self.sorry(e.code, e.what)
        except (BrokenPipeError, ConnectionError, TimeoutError): self.close_connection = True
        except NO as e: self.close_connection = how != "GET"; self.sorry(400, str(e))
        except Exception as e: print("phone:", self.command, ascii("/".join(part))[:200], repr(e), flush=True); self.close_connection = True; self.sorry(500, "The app on the PC made a mistake.")
    def sorry(self, code, what):
        try: self.give(what if isinstance(what, dict) else (what or "Refused").encode(), *(() if isinstance(what, dict) else ("text/plain; charset=utf-8",)), code=code)
        except OSError: pass
    def page(self, part):
        """the phone page that is chosen in the settings, and the shared api.js"""
        if part == ["boot.js"]: return self.give(BOOT.encode(), FILES[".js"])
        part = ["index.html"] if part == [""] else part; kind = FILES.get(os.path.splitext(part[-1])[1].lower())
        f = safe.served(PAGES if part == ["api.js"] else os.path.join(PAGES, self.server.phone.d["page"]), part) if kind and not part[0].lower().startswith("shots") else None
        if not f: return self.give("There is no such page.".encode(), "text/plain; charset=utf-8", 404)
        with open(f, "rb") as h: b = h.read()
        if part[-1] == "manifest.json" and places.product_name():                  # the name on the phone is the product's
            with contextlib.suppress(ValueError): b = json.dumps({**json.loads(b), "name": places.product_name(), "short_name": places.product_name()}, ensure_ascii=False).encode()
        if f.endswith("index.html"):
            t = b.decode("utf-8"); boot = '<script src="/boot.js"></script>'; t, n = re.subn(r"(<script[^>]*\bsrc=[\"']?(?:\.\./)?api\.js[\"']?[^>]*>\s*</script>)", lambda m: m[1] + boot, t, count=1); b = t.encode()
            if not n: print("phone: the page does not load api.js, so it cannot be told where it is", flush=True)
        self.give(b, kind)
    def film(self, r):
        ph = self.server.phone; say = ph.copies.want(r); c = ph.copies.ready(r)      # while a newer one is made, the last one can be watched
        if not c: raise Wrong(404, say)
        with open(c["path"], "rb") as f:
            n = os.fstat(f.fileno()).st_size; a, b, code, tag = 0, n - 1, 200, f'"{c["stamp"]}"'; m = re.fullmatch(r"bytes=(\d*)-(\d*)", (self.headers.get("Range") or "").strip())
            if m and (m[1] or m[2]) and self.headers.get("If-Range") in (None, tag):
                a, b = (int(m[1]), min(int(m[2]) if m[2] else n - 1, n - 1)) if m[1] else (max(0, n - int(m[2])), n - 1); code = 206
                if a > b: return self.give(b"", "text/plain", 416, (("Content-Range", f"bytes */{n}"),))
            self.send_response(code)
            for k, v in (("Content-Type", "video/mp4"), ("Content-Length", str(b - a + 1)), ("Accept-Ranges", "bytes"), ("ETag", tag), ("Cache-Control", "private, no-cache"), *self.OPEN, *((("Content-Range", f"bytes {a}-{b}/{n}"),) if code == 206 else ())): self.send_header(k, v)
            self.end_headers(); f.seek(a); left = b - a + 1
            while left > 0:
                x = f.read(min(left, 1 << 18))
                if not x: self.close_connection = True; return
                self.wfile.write(x); left -= len(x)
