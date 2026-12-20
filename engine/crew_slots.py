# The owner's workflow for a Short (2026-12-20), as steps of a flow (crew/flows/make_short.json):
#   the allocator (one agent) says for every moment of the finished voice WHAT is shown: a cut of the footage, a chat line, a screen,
#   an animation. It owns the timing. Code lays those slots (place). Then, at the same time: the effects agent works on the footage
#   and the cut-outs of its part, the animator fills the slots left blank. Code lays the captions; the finisher lays music and sounds.
#   Code checks how they fit together (fit): blank frames, changed timing, one thing touched by two agents, things on top of each
#   other; each problem goes back once to the agent it belongs to. The final rater only writes: it changes nothing.
# Everything here that needs no thinking is code: no model is paid for it.
import os, re, json, glob, time, threading
COLOURS = ("red", "blue", "green", "pink", "orange", "yellow", "black", "white", "purple", "brown", "cyan", "lime", "maroon", "rose", "banana", "gray", "grey", "tan", "coral")
KINDS = ("footage", "chat", "screen", "animation", "rewind")
SCREENS = ("banner", "dead_screen", "role_screen", "my_role", "grid", "card")
NEUTRAL = [[0, 960, 540, 1.15]]                                              # the camera of a cut before the effects agent has aimed it
CAPTION = {"note": "The words being said, below the picture: white, two or three at a time", "font": "Segoe UI Bold", "size": 62, "color": [255, 255, 255], "outline": True, "shadow": True}
CAP_Y, CAP_CHARS, CAP_WORDS = 1650, 16, 3

def num(x, other=None):
    try: return float(x)
    except (TypeError, ValueError): return other
def short_id(s, used):
    i = re.sub(r"[^a-z0-9_]+", "_", str(s or "").lower()).strip("_")[:28] or "slot"
    if i[0].isdigit(): i = "s_" + i
    if i.startswith(("todo_", "raw_", "line_", "take_", "cap_")): i = "x_" + i
    k, base = 2, i
    while i in used: i = f"{base}_{k}"; k += 1
    used.add(i); return i

def read_pauses(answer):
    """the pauses the allocator put into the voice: {"pause": seconds, "at": a second of the voice as given} -> [(at, length)]"""
    out = []
    for l in answer.splitlines():
        l = l.strip().rstrip(",")
        if not l.startswith("{") or '"pause"' not in l: continue
        try: d = json.loads(l)
        except ValueError: continue
        at, n = num(d.get("at", d.get("t"))), num(d.get("pause"))
        if at is not None and n is not None and 0.15 <= n <= 2.5: out.append((at, round(n, 2)))
    return sorted(out)[:12]

def read_slots(answer):
    """the allocator's answer: one JSON object per line -> (slots in order of time, what was wrong with the others)"""
    out, bad = [], []
    for l in answer.splitlines():
        l = l.strip().rstrip(",")
        if not l.startswith("{"): continue
        try: d = json.loads(l)
        except ValueError: bad.append(f"not readable: {l[:80]}"); continue
        if "pause" in d and "kind" not in d: continue                        # a pause in the voice, read by read_pauses
        t, k = num(d.get("t")), str(d.get("kind") or "").lower()
        if t is None or k not in KINDS: bad.append(f"needs t (a second of the video) and kind ({', '.join(KINDS)}): {l[:80]}"); continue
        d["t"], d["kind"] = max(0.0, t), k
        if k in ("footage", "rewind") and num(d.get("hold")) is None and (num(d.get("from")) is None or num(d.get("to")) is None): bad.append(f"a {k} slot needs from and to (seconds of the recording), or hold: {l[:80]}"); continue
        if k in ("chat", "screen") and num(d.get("hold")) is None: bad.append(f"a {k} slot needs hold: the second of the recording where it can be read: {l[:80]}"); continue
        out.append(d)
    out.sort(key=lambda d: d["t"]); kept = []
    for d in out:                                                            # two slots at the same moment: the later one wins
        if kept and d["t"] - kept[-1]["t"] < 0.25: kept[-1] = {**d, "t": kept[-1]["t"]}
        else: kept.append(d)
    if kept: kept[0]["t"] = 0.0
    return kept, bad

def attach(Run, Gives, Setup):
    Gives.ALL = tuple(Gives.ALL) + ("words", "cuts", "slots", "audio", "log")

    # ---------- what the agents of this flow are given ----------
    def words(self, part):
        """the time tag of every word: the one thing everybody builds on"""
        out = []
        for l in self.r.plan()["say"]:
            if part and l["id"] not in part["lines"]: continue
            out.append(f"{l['id']} {l['a']:.2f}-{l['b']:.2f}: " + " ".join(f"{w}@{t:.2f}" for w, t in l["words"]))
        return "EVERY WORD WITH THE SECOND IT IS SAID (seconds of the video)\n" + "\n".join(out)
    def cut_list(run):
        """the cuts the script writer chose, from the approved script -> [(from, to, what)]"""
        if "cut_list" not in run.data:
            m = re.search(r"^##+\s*(?:The )?cuts?\b.*?\n(.*?)(?=^##+ |\Z)", run.data.get("script", ""), re.M | re.S | re.I); L = []
            for a, b, what in re.findall(r"^\s*[-*]\s*(\d+(?:\.\d+)?)\s*(?:-|to)\s*(\d+(?:\.\d+)?)\s*(?:s\b)?\s*[:|]?\s*(.*)$", m[1] if m else "", re.M): L.append((float(a), float(b), what.strip()))
            run.data["cut_list"] = L
        return run.data["cut_list"]
    def cuts(self, part):
        """the footage the script writer chose, with the notes of only those seconds; and the side footage the owner recorded"""
        r = self.r; C = cut_list(r); rows = r.data.get("notes", []); text = []
        if C:
            want = set()
            for a, b, _ in C: want |= set(range(int(a) - 1, int(b) + 2))
            text.append("THE CUTS THE SCRIPT WRITER CHOSE (seconds of the recording: use only these)\n" + "\n".join(f"- {a:g}-{b:g}: {w}" for a, b, w in C)); rows = [x for x in rows if x[0] in want]
        else: text.append("THE SCRIPT HAS NO CUT LIST: the whole game is open to you.")
        ev = re.search(r"^##+\s*Real events told\b.*?\n(.*?)(?=^##+ |\Z)", r.data.get("script", ""), re.M | re.S | re.I)
        if ev and ev[1].strip(): text.append("THE REAL EVENTS THE SENTENCES TELL (the script writer's list: second of the recording, which part, what): show these moments where their sentence is said\n" + ev[1].strip())
        m = re.search(r"^##+\s*Side footage\b.*?\n(.*?)(?=^##+ |\Z)", r.data.get("script", ""), re.M | re.S | re.I); S = r.data.get("side") or []
        if m and m[1].strip(): text.append("SIDE FOOTAGE THE SCRIPT ASKED THE OWNER FOR\n" + m[1].strip())
        if S: text.append("SIDE FOOTAGE THAT IS THERE (use it like the recording, with \"res\")\n" + "\n".join(f"- res \"{i}\": {name}, {long:.1f} s long" + (f"; on screen: {said}" if said else "") for i, name, long, said in S))
        elif m and m[1].strip(): text.append("NO side footage was recorded: where the script needs it, make that moment an animation slot and say so in its note.")
        text.append("THE GAME IN THOSE SECONDS (second | place | what the owner does | who is near | what happens)\n" + "\n".join(f"{t} | {place} | {me[:90]} | {near} | {what[:220]}" for t, place, me, near, what in rows))
        return "\n\n".join(text)
    def slots(self, part):
        """the slots as the allocator laid them, for one part or all"""
        a, b = self.span(part); L = [s for s in self.r.data.get("slots", []) if a - 1e-3 <= s["a"] < b - 1e-3]
        def one(s):
            src = f"recording {s['from']:g}-{s['to']:g} s" if s["kind"] in ("footage", "rewind") and s.get("from") is not None else f"recording at {s['hold']:g} s" if s.get("hold") is not None else "-"
            if s.get("res"): src = src.replace("recording", s["res"])
            found = " | CUT OUT BY CODE already: give it nothing but at most one effect" if s.get("built") else f" | found by code: hold {s['found']['hold']:g}, crop {s['found'].get('region') or s['found'].get('box')}" if s.get("found") and s["found"].get("box") else ""
            return f"{s['item']} | {s['a']:.2f}-{s['b']:.2f} s, starts at {json.dumps(s.get('start', 0))} | {s['kind']}" + (f" ({s['what']})" if s.get("what") else "") + f" | {src} | {s.get('note', '')}" + (f" | words to cut out: \"{s['words']}\"" if s.get("words") else "") + found
        return "THE SLOTS (item in the video | seconds of the video and its start as you must write it | kind | where it comes from | what it is for)\n" + "\n".join(one(s) for s in L) + "\nThe timing is fixed: never change when a slot starts or ends, and never the voice."
    def audio(self, part):
        p = self.r.show.dr.p["resources"]; m = self.r.show.dr.proj.m
        long = lambda k: (m.get(k) or {}).get("length") or (m.get(k) or {}).get("duration") or 0
        return "MUSIC AND SOUNDS THAT ARE THERE\nMusic: " + (", ".join(f"{k} ({long(k):.0f} s)" for k, v in p.items() if v.get("type") == "music") or "none") + "\nSounds: " + ", ".join(k for k, v in p.items() if v.get("type") == "sound") + f"\nThe video is {self.r.plan()['total']:.1f} s long."
    def log(self, part): return "WHO CHANGED WHAT (the log of this run)\n" + "\n".join(f"- {x['who']}: {x['did']}" for x in self.r.data.get("log", [])[-200:])
    for f in (words, cuts, slots, audio, log): setattr(Gives, f.__name__, f)

    # ---------- the log: every change an agent makes, as it happens ----------
    def logged(self, who, calls, ok):
        """called by the app for every `edit` of an agent of this run: who touched which items"""
        ids = []
        for c in calls:
            if c.get("do") in ("show", "find"): continue
            for k in ("id", "item", "items", "to"):
                v = c.get(k)
                for i in (v if isinstance(v, list) else [v]):
                    if isinstance(i, str) and i not in ("picture", "voice", "music", "sounds", "over_frame", "over_picture", "video"): ids.append((c["do"], k, i))
        if not ids: return
        job = re.sub(r"^Crew[^:]*:\s*", "", who); L = self.data.setdefault("log", []); L.append({"who": job, "ok": bool(ok), "at": time.time(), "calls": [{"do": d, "id": i, "as": k} for d, k, i in ids], "did": ("" if ok else "REFUSED ") + ", ".join(f"{d} {i}" for d, k, i in ids[:14]) + (f" and {len(ids) - 14} more" if len(ids) > 14 else "")})
        try:
            with open(os.path.join(self.dir, self.id + ".log.jsonl"), "a", encoding="utf-8") as h: h.write(json.dumps(L[-1], ensure_ascii=False) + "\n")
        except OSError: pass
    Run.logged = logged

    # ---------- the setup of this flow: as the old one, without the music, with the side footage ----------
    def code_setup_short(self, job):
        g = self.given; g.setdefault("music_later", g.get("music") or True); had = g.pop("music", None); g["music"] = "none"
        try: out = Setup(self, job).go()
        finally: g["music"] = had
        folder = str(g.get("folder") or ""); side = []
        have = self.show.dr.p["resources"]
        for k, f in enumerate(sorted(x for x in glob.glob(os.path.join(glob.escape(folder), "side footage", "*")) if x.lower().endswith((".mp4", ".mkv", ".mov", ".webm"))), 1):
            i = f"side_{k}"
            if i not in have:
                ok, a = self.edit([{"do": "bring_in", "id": i, "file": f.replace("\\", "/"), "type": "footage", "private": True}], "Crew: Lay it out")
                if not ok: raise RuntimeError(f"the side footage {os.path.basename(f)} could not be brought in: {a[:300]}")
            self.fresh(); long = (self.show.dr.proj.m.get(i) or {}).get("length") or 0; said = ""
            try:                                                             # what is typed in it, read by code: free
                import find as _find
                T = _find.texts(f, 0, long, 1.0) if hasattr(_find, "texts") else []
                said = "; ".join(dict.fromkeys(f"\"{x['words']}\" at {x['at']:g} s" for x in T if x.get("words")))[:400]
            except Exception: pass
            side.append((i, os.path.basename(f), long, said))
        self.data["side"] = side; music = [f for p in ("audio/*.wav", "audio/*.mp3", "audio/*.m4a") for f in sorted(glob.glob(os.path.join(glob.escape(folder), p)))]
        if isinstance(g.get("music_later"), str) and os.path.exists(g["music_later"]): music = [g["music_later"]] + music
        for k, f in enumerate(dict.fromkeys(music), 1):
            if f"music_{k}" not in self.show.dr.p["resources"]: self.edit([{"do": "bring_in", "id": f"music_{k}", "file": f.replace("\\", "/"), "type": "music"}], "Crew: Lay it out")
        self.fresh(); return out[0] + (f" Side footage: {len(side)}." if side else "") + f" Music to choose from: {len(dict.fromkeys(music))}.", out[1]
    Run.code_setup_short = code_setup_short

    # ---------- place: the allocator's slots become items of the video ----------
    def anchor(self, t):
        """a second of the video as a time that hangs on the voice"""
        say = self.plan()["say"]
        if t < 0.05 or not say: return 0
        l = next((x for x in reversed(say) if x["a"] <= t + 0.02), say[0]); d = round(t - l["a"], 2)
        return f"{l['id']}.start" if abs(d) < 0.03 else f"{l['id']}.start + {d}" if d > 0 else f"{l['id']}.start - {-d}"
    def regions(self, res):
        return (self.show.dr.p["resources"].get(res) or {}).get("regions") or {}
    def found(self, s):
        """a chat line or a vote card, looked up on screen by code -> {hold, box or region, text, how} or None.
        A chat line: find.cut (it waits until the line stands still, never the typing box). A card: only inside the vote-card places
        (card_RC) of the recording, the one whose text holds the name. Typed words of a footage slot ("words" on a hold): the second
        they are complete."""
        if not s.get("words"): return None
        try:
            import find as _find
            res = s.get("res") or "recording"; f = self.show.dr.media.path(res); w = str(s["words"]); h = float(s.get("hold") if s.get("hold") is not None else s.get("from") or 0); R = regions(self, res)
            bad = lambda txt: bool(re.search(r"\bsend\b|has voted|who is the impostor|remaining\.?$", str(txt), re.I))
            with self.heavy:
                if s["kind"] == "screen" and s.get("what") == "card":
                    cards = {k: v for k, v in R.items() if k.startswith("card_")}; q = _find.norm(w)
                    for dt in sorted((x * 0.5 for x in range(-16, 31)), key=lambda x: (abs(x), -x)):          # a card is hidden while the chat is open: any second of the same meeting will do
                        d = _find.at(f, max(0, h + dt))
                        if any(re.search(r"\bsend\b|/100\b", c["text"], re.I) for c in d["cands"]) or not any(re.search(r"impostor\?|voting|skip", c["text"], re.I) for c in d["cands"]): continue          # the chat is open over the cards, or it is not the meeting screen
                        for c in d["cands"]:
                            cx, cy = (c["box"][0] + c["box"][2]) / 2, (c["box"][1] + c["box"][3]) / 2
                            k = next((k for k, b in cards.items() if b[0] - 12 <= c["box"][0] and c["box"][2] <= b[2] + 12 and b[1] - 12 <= c["box"][1] and c["box"][3] <= b[3] + 12), None)      # wholly inside one card place: a chat line over the cards is wider
                            T = _find.norm(c["text"])
                            if k and q and len(T) <= len(q) + 2 and any(_find._sim(q, T[i:i + len(q)]) >= 0.8 for i in range(len(T))): return {"hold": round(h + dt, 2), "region": k, "box": cards[k], "text": c["text"][:80], "how": "card place"}
                    return None
                if s["kind"] == "footage":                                   # typed words (an ejection): wait until all of them are there
                    for dt in [x * 0.3 for x in range(-6, 16)]:
                        c, sc, _ = _find.lookup(w, _find.at(f, max(0, h + dt))["cands"], 0.0)
                        if c and sc >= 0.93:
                            c2, sc2, _ = _find.lookup(w, _find.at(f, max(0, h + dt + 0.4))["cands"], 0.0)      # still there a moment later (the screen may end right after)
                            return {"hold": round(h + dt + (0.4 if c2 and sc2 >= 0.93 else 0), 2), "text": c["text"][:80], "how": "typed words complete"}
                    return None
                for t0 in (h, h + 1.5, h - 1.5, h + 3):
                    d = _find.cut(f, w, max(0, t0), "strip", (-3, 4))
                    if d and not bad(d.get("text")): return {"hold": round(float(d["hold"]), 2), "box": [int(x) for x in d["crop"]], "text": str(d.get("text", ""))[:80], "how": "chat line"}
            return None
        except Exception as e: print("crew place: find", repr(e), flush=True); return None
    def cutout(self, s, start, res):
        """the cut-out of a chat or screen slot as a ready-made piece of engine/cutout.py (code finds it and draws it big and sharp);
        the second is the one code found when it found one (a card: the meeting screen with the chat closed) -> an add call"""
        F, what = s.get("found") or {}, str(s.get("what") or "").lower(); src = {"hold": float(F.get("hold", s["hold"]))}
        if s["kind"] == "chat": part = {"piece": "chat_line", "words": str(s.get("words") or ""), **{k: str(s[k]) for k in ("who", "colour") if s.get(k)}}; style = "chat"
        elif what == "card": part = {"piece": "vote_card", "words": str(s.get("words") or "")}; style = "on_blur"
        elif what == "grid" and isinstance(s.get("counts"), dict) and s["counts"]: part = {"piece": "vote_grid", "counts": {str(k): int(v) for k, v in s["counts"].items() if num(v) is not None}}; style = "on_blur"
        elif what == "banner": part = {"piece": "banner_line"}; style = "on_blur"; src = {"hold": float(s["hold"])}
        else: part = {"style": "screen", "crop": what if what in SCREENS and what in regions(self, res) else "grid"}; style = "on_blur"
        return {"do": "add", "to": "picture", "kind": "scene", "id": s["slot"], "style": style, "start": start, "parts": [{"id": s["slot"] + "_c", "kind": "cutout", "resource": res, "source": src, **part}]}
    def code_place(self, job):
        answer = self.answers.get("allocate") or self.data.get("slots_text") or ""
        S, bad = read_slots(answer)
        if len(S) < 3: raise RuntimeError("the allocator gave no usable slots" + (": " + "; ".join(bad[:3]) if bad else ""))
        self.fresh(); paused = []
        if not self.data.get("paused"):                                      # the allocator's pauses in the voice, latest first, so every "at" means the voice as it was given
            for at, n in sorted(read_pauses(answer), reverse=True):
                before = [t for l in self.plan()["say"] for _, t in l["words"]]
                ok, a = self.edit([{"do": "pause", "at": round(at, 2), "length": n}], "Crew: Allocate")
                if not ok: bad.append(f"the pause of {n} s at {at:.2f} s was refused: {a[:160]}"); continue
                self.fresh(); after = [t for l in self.plan()["say"] for _, t in l["words"]]
                k = next((k for k, (x, y) in enumerate(zip(before, after)) if y - x > n / 2), None)
                if k is None: continue
                q = before[k]; paused.append((round(q, 2), n))
                for s in S:                                                  # what comes after the silence moves with the voice; a slot that starts in the gap fills the silence
                    if s.get("t0", s["t"]) >= q - 0.03: s.setdefault("t0", s["t"]); s["t"] = round(s["t"] + n, 2)
            self.data["paused"] = paused or [(None, 0)]
        total = self.plan()["total"]; S = [s for s in S if s["t"] < total - 0.3]; used = {i["id"] for i in self.now_items()}; calls, kinds = [], {}
        for k, s in enumerate(S):
            s["a"], s["b"] = s["t"], S[k + 1]["t"] if k + 1 < len(S) else total; s["slot"] = short_id(s.get("id") or s.get("note") or s["kind"], used); kind = s["kind"]; kinds[kind] = kinds.get(kind, 0) + 1; start = s["start"] = anchor(self, s["a"]); res = s.get("res") or "recording"
            if kind in ("chat", "screen") or (kind == "footage" and s.get("words") and num(s.get("hold")) is not None): s["found"] = found(self, s)
            if kind == "footage" and s.get("found"): s["hold"] = s["found"]["hold"]
            if kind in ("chat", "screen"):
                c = cutout(self, s, start, res)
                if s.get("words") and not s.get("found"): bad.append(f"{s['slot']} at {s['a']:.1f} s: \"{s['words']}\" not found near {s['hold']} s by place; the piece looks for it itself")
                if c: s["item"] = s["slot"]; s["built"] = "code"; calls.append(c); continue

            if kind == "animation":
                s["item"] = "todo_" + s["slot"]; calls.append({"do": "add", "to": "picture", "kind": "scene", "id": s["item"], "style": "made_up", "made_up": True, "start": start, "background": {"glow": [30, 34, 44], "strength": 0.3}, "parts": [{"id": s["item"] + "_text", "kind": "text", "style": "heading", "text": "animation", "size": 52, "place": {"x": 540, "y": 560}}]})
            elif kind in ("chat", "screen"):
                s["item"] = "raw_" + s["slot"]; calls.append({"do": "add", "to": "picture", "kind": "clip", "id": s["item"], "start": start, "resource": res, "source": {"hold": (s.get("found") or s)["hold"]}, "view": [[0, 960, 540, 1.0]]})
            elif kind == "rewind":
                s["item"] = s["slot"]; calls.append({"do": "add", "to": "picture", "kind": "clip", "id": s["item"], "start": start, "resource": res, "source": {"from": s["from"], "to": s["to"]}, "view": [[0, 960, 540, 1.2]], "effects": [{"type": "rewind"}]})
            else:
                s["item"] = s["slot"]; long = s["b"] - s["a"]
                if num(s.get("hold")) is not None and num(s.get("from")) is None: src = {"hold": float(s["hold"])}
                else:
                    f, t = float(s["from"]), float(s["to"])
                    if t - f < 0.06: src = {"hold": f}
                    else:
                        v = (t - f) / max(0.05, long)                           # the footage keeps a speed a viewer accepts: arithmetic, around the middle of the cut
                        if not 0.5 <= v <= 1.5: half = long * (0.55 if v < 0.5 else 1.45) / 2; mid = (f + t) / 2; f, t = max(0.0, mid - half), mid + half; s["from"], s["to"] = round(f, 2), round(t, 2)
                        src = {"from": round(f, 2), "to": round(t, 2)}
                calls.append({"do": "add", "to": "picture", "kind": "clip", "id": s["item"], "start": start, "resource": res, "source": src, "view": NEUTRAL})
        C, seen = cut_list(self), []                                         # the allocator's choices checked by code, for the record (not refused)
        for s in S:
            if (s.get("res") or "recording") != "recording": continue
            x = [float(v) for v in (s.get("hold"), s.get("from"), s.get("to")) if num(v) is not None]
            if C and x and not all(any(a - 1 <= v <= b + 1 for a, b, _ in C) for v in x): bad.append(f"{s['slot']} at {s['a']:.1f} s uses seconds {', '.join(f'{v:g}' for v in x)} of the recording, outside the script writer's cuts")
            mid = sum(x) / len(x) if x else None; same = next((o for o, m, kd in seen if mid is not None and abs(m - mid) < 0.6 and kd == s.get("what", s["kind"])), None)
            if same: bad.append(f"{s['slot']} at {s['a']:.1f} s shows the same moment of the recording as {same}")
            if mid is not None: seen.append((s["slot"], mid, s.get("what", s["kind"])))
        self.data["allocator_notes"] = list(bad)
        todo = [i["id"] for i in self.shots() if i["todo"]]; first =[{"do": "remove", "items": todo, "then": "stop"}] if todo else []
        ok, a = self.edit(first + calls, "Crew: Place")
        if not ok:                                                           # one refused slot must not hold up the others: one by one, the refused ones become blank slots the fit check reports
            ok0, a0 = self.edit(first + calls[:1], "Crew: Place")
            if not ok0: raise RuntimeError(f"the first slot could not be laid: {a0[:500]}")
            for s, c in zip(S[1:], calls[1:]):
                ok1, a1 = self.edit([c], "Crew: Place")
                if not ok1: s["refused"] = a1[:200]; bad.append(f"{s['item']} at {s['a']:.1f} s was refused: {a1[:160]}")
        self.fresh(); now = {i["id"]: i for i in self.shots()}
        S = [s for s in S if s["item"] in now]
        for s in S: s["a"], s["b"] = now[s["item"]]["a"], now[s["item"]]["b"]
        if self.given.get("stickers", "sonnet") != "none":
            try:
                C2 = lay_stickers(self, self.given.get("stickers", "sonnet"))
                if C2:
                    ok2, a2 = self.edit(C2, "Crew: Stickers")
                    if not ok2: bad.append(f"the stickers were refused: {a2[:160]}")
            except Exception as e: bad.append(f"the sticker chooser failed: {e!r}"[:200])
        job["worth"] = round(job.get("worth", 0) + self.data.get("sticker_dollars", 0), 4)
        self.data["slots"] = S; self.data["laid"] = {s["item"]: (round(s["a"], 2), round(s["b"], 2)) for s in S}; self.data["said"] = [(l["id"], round(l["a"], 2), round(l["b"], 2)) for l in self.plan()["say"]]
        with open(os.path.join(self.dir, self.id + ".slots.txt"), "w", encoding="utf-8") as h: json.dump(S, h, ensure_ascii=False, indent=1)
        return f"{len(S)} slots laid: " + ", ".join(f"{n} {k}" for k, n in kinds.items()) + (". Not usable: " + "; ".join(bad[:6]) if bad else "."), [{"at": None, "text": b, "fixed": False} for b in bad]
    Run.code_place = code_place

    # ---------- captions: the words being said, by code ----------
    def code_captions(self, job):
        self.fresh(); calls = []
        if "caption" not in self.show.dr.p.get("styles", {}): calls.append({"do": "style", "name": "caption", **CAPTION})
        for l in self.plan()["say"]:
            W, group = l["words"], []
            def flush():
                if group: calls.append({"do": "add", "to": "over_frame", "kind": "text", "id": f"cap_{l['id'][5:]}_{len([c for c in calls if c.get('id', '').startswith('cap_' + l['id'][5:] + '_')]) + 1}", "style": "caption", "text": " ".join(w for w, _ in group), "start": anchor(self, group[0][1]), "place": {"x": 540, "y": CAP_Y}, "_end": None})
            for k, (w, t) in enumerate(W):
                gap = group and t - group[-1][1] > 0.7
                if group and (len(group) >= CAP_WORDS or len(" ".join(x for x, _ in group)) + len(w) + 1 > CAP_CHARS or gap or re.search(r"[.!?,:;]$", group[-1][0])): flush(); group = []
                group.append((w, t))
            flush(); group = []
            mine = [c for c in calls if c.get("id", "").startswith("cap_" + l["id"][5:] + "_")]
            for c, n in zip(mine, mine[1:] + [None]): c["end"] = n["start"] if n else f"{l['id']}.end + 0.15"
        for c in calls: c.pop("_end", None)
        had = [i["id"] for i in self.now_items() if i["id"].startswith("cap_")]
        if had: calls.insert(0, {"do": "remove", "items": had, "then": "stop"})
        n = len([c for c in calls if c["do"] == "add"])
        for k in range(0, len(calls), 60):
            ok, a = self.edit(calls[k:k + 60], "Crew: Captions")
            if not ok: raise RuntimeError(f"the captions could not be laid: {a[:500]}")
        self.fresh(); return f"{n} captions, two or three words at a time, under the picture.", []
    Run.code_captions = code_captions

    # ---------- a step that has nothing to do in a part needs no agent ----------
    _work = Run.work
    def work(self, job, s):
        only = s.get("only")
        if only and job["part"]:
            part = next(p for p in self.parts if p["n"] == job["part"]); a, b = self.gives.span(part)
            if not any(x["kind"] in ([only] if isinstance(only, str) else only) and a - 1e-3 <= x["a"] < b - 1e-3 for x in self.data.get("slots", [])): job["report"] = "Nothing of this kind in this part."; job["model"] = None; return
        return _work(self, job, s)
    Run.work = work

    # ---------- fit: how the agents' work fits together ----------
    def boxes(self, t):
        """the things lying on the picture at second t with their boxes in the band -> [(id, left, top, right, bottom)]"""
        dr = self.show.dr; out = []; st = dr.p.get("styles", {})
        for i in self.now_items():
            if i["kind"] not in ("image", "text") or not (i["a"] <= t < i["b"]) or i["track"] != "picture" or not i["parent"]: continue
            it = {**st.get(i["it"].get("style"), {}), **i["it"]}
            try: x, y = dr.where(i["id"], t)[:2]; k = float(dr.size_now(i["id"], t) or 1)
            except Exception: continue
            if i["kind"] == "text": L = str(it.get("text", "")).split("\n"); z = float(it.get("size", 84)); w, h = max(len(l) for l in L) * z * 0.55, len(L) * z * 1.15
            else: h = float(it.get("height") or it.get("width") or 200); w = float(it.get("width") or h)
            w, h = w * k, h * k
            if w > 4 and h > 4: out.append((i["id"], x - w / 2, y - h / 2, x + w / 2, y + h / 2))
        return out
    def owner_of(self, item, t):
        """the job a problem goes back to: the agent of this run that last touched the item, else by kind -> (step id, part number)"""
        p = next((p for p in self.parts if self.gives.span(p)[0] - 1e-3 <= t < self.gives.span(p)[1]), self.parts[-1] if self.parts else None); n = p["n"] if p else None
        last = next((x for x in reversed(self.data.get("log", [])) if x["ok"] and any(c["id"] == item for c in x["calls"])), None); who = (last or {}).get("who", "")
        step = next((s["id"] for s in self.steps if not s["code"] and who.startswith(s["title"])), None)
        return (step or ("animate" if str(item).startswith("todo_") else "effects")), n
    def read_back(self, shots):
        """every slot that must show words, read back from the finished picture by Windows text reading -> [(slot, why)]"""
        import find as _find
        L = [s for s in self.data.get("slots", []) if s.get("words") and s["kind"] in ("chat", "screen", "footage")]; out = []
        for s in L:
            i = next((i for i in shots.values() if abs(i["a"] - s["a"]) < 0.08), None)
            if not i: continue
            s["now"], s["mid"] = i["id"], round(i["a"] + (i["b"] - i["a"]) * 0.6, 2)
        L = [s for s in L if s.get("now")]
        with self.show.drawing:
            self.show.dr.media.fetch(self.show.dr.needs([s["mid"] for s in L]))
            for s in L:
                try: im = self.show.dr.frame(s["mid"]).convert("RGB")
                except Exception as e: print("crew fit: frame", repr(e), flush=True); continue
                c, sc, _ = _find.lookup(str(s["words"]), [b for b in _find.blocks(im) if (b["box"][1] + b["box"][3]) / 2 < CAP_Y - 120], 0.0)      # not the captions: they say the same words
                s["read_back"] = round(sc, 2)
                if sc < 0.72 and s.get("what") == "card" and c and re.search(r"\b(" + "|".join(COLOURS) + r")\b", c.get("text", ""), re.I): s["read_back"] = "colour shown"; continue      # a card piece shows the colour under the name
                if sc < 0.72: out.append((s, f"the picture does not show \"{s['words']}\" (read back: {(c or {}).get('text', 'nothing')[:60]!r})"))
        return out
    def focused(self, s, L):
        """the message for a correction: only the problems and the slots they touch (not the whole part again)"""
        ids = {x["shot"] for x in L}; at = [x["at"] for x in L]
        rows = [x for x in self.data.get("slots", []) if x.get("item") in ids or x.get("now") in ids or any(x["a"] - 0.1 <= t < x["b"] for t in at)]
        def one(x): return f"{x.get('now') or x['item']} | {x['a']:.2f}-{x['b']:.2f} s, starts at {json.dumps(x.get('start', 0))} | {x['kind']}" + (f" ({x['what']})" if x.get("what") else "") + (f" | recording {x.get('hold', x.get('from'))} s" if x.get("hold") is not None or x.get("from") is not None else "") + f" | {x.get('note', '')}" + (f" | words: \"{x['words']}\"" if x.get("words") else "")
        said = [f"{l['id']}: \"{l['text']}\"" for l in self.plan()["say"] if any(l["a"] - 0.5 <= t <= l["b"] + 0.5 for t in at)]
        return ("You did a job on this video before. Code put the crew's work together and found these problems in YOUR work. Correct exactly these, in one `edit`, then `look` once at only these moments. Leave everything else alone; never change when a slot starts, the voice, or another agent's items.\n"
                + "\n".join(f"- {x['shot']} at {x['at']} s: {x['problem']} What to do: {x['fix']}" for x in L)
                + "\n\nTHE SLOTS THEY TOUCH (item | seconds, start as you must write it | kind | source | what it is for)\n" + "\n".join(one(x) for x in rows)
                + ("\n\nWHAT IS SAID THERE\n" + "\n".join(said) if said else "") + "\nAnswer in at most 3 short lines.")
    def code_fit(self, job):
        self.fresh(); out = []; add = lambda item, t, p, fix: out.append({"shot": item, "at": round(t, 1), "problem": p, "fix": fix})
        shots = {i["id"]: i for i in self.shots()}; laid = self.data.get("laid", {}); starts = sorted(i["a"] for i in shots.values())
        # 1. blank frames: a slot nobody filled
        for i in shots.values():
            kids = [x["id"] for x in self.now_items() if x.get("parent") == i["id"]]
            if i["id"].startswith("todo_") and all(k.endswith("_text") for k in kids): add(i["id"], i["a"], "this slot is still blank: no animation was built", f"Build the animation of this slot: remove {i['id']} and add the scene at the same start, in one edit.")
            elif i["id"].startswith("raw_"): add(i["id"], i["a"], "this slot still shows the whole game screen: the chat line or screen was not cut out", f"Remove {i['id']} and add the cut-out scene at the same start, in one edit.")
        # 2. the timing belongs to the allocator: every cut it made must still be a cut, and the voice must not have moved
        for item, (a, b) in laid.items():
            if not any(abs(a - x) < 0.06 for x in starts): add(item, a, f"the cut the allocator made at {a:.2f} s is gone: somebody changed when this slot starts", f"Give the item of this slot its start back: it must start at {a:.2f} s of the video ({anchor(self, a)}).")
        for (i, a, b), l in zip(self.data.get("said", []), self.plan()["say"]):
            if l["id"] != i or abs(l["a"] - a) > 0.06 or abs(l["b"] - b) > 0.06: out.append({"shot": i, "at": a, "problem": f"the voice line {i} moved or changed ({a:.2f}-{b:.2f} s before, {l['a']:.2f}-{l['b']:.2f} s now): nobody but the allocator may touch the voice", "fix": "Undo what moved the voice (a pause or a move of a line)."}); break
        # 3. one thing touched by two agents
        by = {}
        for x in self.data.get("log", []):
            if not x["ok"]: continue
            for c in x["calls"]:
                if c["do"] in ("set", "remove", "trim", "move", "cut", "replace") or (c["do"] == "add" and c["as"] == "id"): by.setdefault(c["id"], set()).add(x["who"])
        CODE = ("Place", "Lay it out", "Captions", "Allocate")                     # code lays what an agent then works on: not a clash
        double = {i: sorted(w) for i, w in by.items() if len({re.sub(r":.*", "", x) for x in w if x not in CODE}) > 1 and not i.startswith(("todo_", "raw_"))}
        # 4. things on top of each other
        seen = set()
        for i in shots.values():
            for t in (i["a"] + (i["b"] - i["a"]) * 0.35, i["a"] + (i["b"] - i["a"]) * 0.8):
                B = boxes(self, t)
                for k, (p, l1, t1, r1, b1) in enumerate(B):
                    for q, l2, t2, r2, b2 in B[k + 1:]:
                        w, h = min(r1, r2) - max(l1, l2), min(b1, b2) - max(t1, t2)
                        if w <= 0 or h <= 0 or (p, q) in seen: continue
                        share = w * h / max(1.0, min((r1 - l1) * (b1 - t1), (r2 - l2) * (b2 - t2)))
                        A1, A2 = (r1 - l1) * (b1 - t1), (r2 - l2) * (b2 - t2)
                        if max(A1, A2) > 4 * min(A1, A2) and share > 0.5: continue      # a figure standing on a picture that fills the band (a map, a room): that is its ground
                        par = {x["id"]: x["parent"] for x in self.now_items()}
                        if share > 0.3 and par.get(p) != q and par.get(q) != p and not (str(self.show.dr.it.get(q, {}).get("place", {}).get("on")) == p or str(self.show.dr.it.get(p, {}).get("place", {}).get("on")) == q): seen.add((p, q)); add(q, t, f"{q} lies on top of {p} ({share:.0%} of the smaller one is covered) at {t:.1f} s", f"Move {q} to a free place, or remove it.")
        # 5. a wrong picture: a slot that must show words (a chat line, a card, typed words) is read back from the finished picture
        wrong = read_back(self, shots)
        for s, why in wrong:
            if s.get("built") == "code": self.data.setdefault("unread", []).append({"shot": s["now"], "at": s["mid"], "problem": why + " (a ready-made piece laid by code: for the record and the rater, no agent can mend it)"})
            else: add(s["now"], s["mid"], why, f"Show \"{s['words']}\" in this slot: the line or card must be readable and nothing else of the chat.")
        # 6. what the machine measures on every shot (black, too long, the same picture twice, footage too fast or slow)
        r, _ = self.code_measure(job); seen_by_machine = [x for x in self.data.get("measured", []) if "nothing was built" not in x["problem"]]
        self.data["fit"] = out; self.data["double"] = double
        # back to the agent it belongs to, once (a skill's run: the workflow reviewer decides that instead)
        sent = {}
        for x in ([] if getattr(self, "fit_only", False) else out):
            st, n = owner_of(self, x["shot"], x["at"]); sent.setdefault((st, n), []).append(x)
        T = []
        for (st, n), L in sent.items():
            j = next((j for j in self.jobs if j["step"] == st and j["part"] in (n, None)), None); s = next((s for s in self.steps if s["id"] == st), None)
            if not j or not s or s["off"]: continue
            p = next((p for p in self.parts if p["n"] == n), None)
            def do(j=j, s=s, p=p, L=L):
                with self.room2:
                    was = j["state"]; j.update(state="run", round=j["round"] + 1, now="Corrects what the fit check found", ended=None, started=j["started"] or time.time()); j["issues"] = [{"at": x["at"], "text": f"{x['problem']} -> {x['fix']}", "fixed": False} for x in L]; self.tell(True)
                    j["model"] = j["model"] or (self.agent_of(j) or {}).get("model")
                    try:
                        text, pics = focused(self, s, L), []
                        rr = self.ask(j, text, pics); j["report"] = (j["report"] + "\nAfter the fit check: " if j["report"] else "") + (rr or ""); [x.update(fixed=True) for x in j["issues"]]; j["state"] = "done"
                    except RuntimeError as e: j["state"] = was if was == "done" else "failed"; j["report"] = (j["report"] + "\n" if j["report"] else "") + f"The correction did not work: {e}"
                    j.update(now="", ended=time.time()); w = self.workers.pop(j["id"], None); w and w.close(); self.tell(True)
            T.append(threading.Thread(target=do, daemon=True)); self.threads.append(T[-1]); T[-1].start()
        for t in T: t.join(900)
        self.fresh(); left = []
        if T:                                                                # what is still wrong after the one correction goes into the report, not back again
            shots = {i["id"]: i for i in self.shots()}; starts = sorted(i["a"] for i in shots.values())
            left += [f"{i} is still blank" for i in shots if i.startswith(("todo_", "raw_"))] + [f"the cut at {a:.2f} s ({item}) is still gone" for item, (a, b) in laid.items() if not any(abs(a - x) < 0.06 for x in starts)]
            for x in out:                                                    # is a thing still on top of another one
                if "lies on top of" not in x["problem"]: continue
                B = {b[0]: b[1:] for b in boxes(self, x["at"])}; p, q = x["shot"], x["problem"].split("lies on top of ")[1].split(" ")[0]
                if p in B and q in B and min(B[p][2], B[q][2]) - max(B[p][0], B[q][0]) > 0 and min(B[p][3], B[q][3]) - max(B[p][1], B[q][1]) > 0 and (min(B[p][2], B[q][2]) - max(B[p][0], B[q][0])) * (min(B[p][3], B[q][3]) - max(B[p][1], B[q][1])) > 0.3 * min((B[p][2] - B[p][0]) * (B[p][3] - B[p][1]), (B[q][2] - B[q][0]) * (B[q][3] - B[q][1])): left.append(f"{p} still lies on top of {q} at {x['at']} s")
        text = (f"{len(out)} things did not fit" + (f", sent back to {len(T)} agent(s)" if T else "") + ": " + "; ".join(f"{x['at']} s {x['problem']}" for x in out[:10]) if out else "Everything fits: no blank slot, the timing is as the allocator laid it, nothing lies on top of something else.")
        if seen_by_machine: text += " The machine also measured (for the rater, not sent back): " + "; ".join(f"{x['at']} s {x['shot']} {x['problem']}" for x in seen_by_machine[:8]) + "."
        if double: text += " Touched by two agents: " + "; ".join(f"{i} ({' and '.join(w)})" for i, w in list(double.items())[:8]) + "."
        if left: text += " STILL WRONG after the correction: " + "; ".join(left[:8]) + "."
        self.report = (self.report + "\n" if self.report else "") + "FIT CHECK: " + text
        with open(os.path.join(self.dir, self.id + ".fit.txt"), "w", encoding="utf-8") as h: json.dump({"found": out, "double": double, "left": left}, h, ensure_ascii=False, indent=1)
        return text, [{"at": x["at"], "text": f"{x['shot']}: {x['problem']}", "fixed": bool(T) and not any(x["shot"] in l for l in left)} for x in out]
    Run.code_fit = code_fit
    Run.agent_of = lambda self, j: __import__("crew").agent(j["agent"])        # also an agent of a skill's workflow
    _init = Run.__init__
    def init(self, *a, **k): _init(self, *a, **k); self.room2 = threading.Semaphore(3)      # corrections run beside the fit step, which holds a place of its own
    Run.__init__ = init
    attach_record(Run); attach_tests(Run); attach_finish_rules(Run)

def attach_record(Run):
    """the plain record of a run for the owner: per step the model, credits, seconds and what it changed; the rating's proposals
    numbered, waiting for the owner (the rater changes nothing; the owner says which to do)"""
    _edit = Run.edit
    def edit(self, calls, who):                                              # the code steps of this flow are in the log too (who changed what)
        ok, a = _edit(self, calls, who)
        if self.flow.get("id") == "make_short": self.logged(who, calls, ok)
        return ok, a
    Run.edit = edit
    def code_record(self, job):
        cr = lambda d: f"{round(d * 1000):,}"
        secs = lambda j: round((j.get("ended") or time.time()) - j["started"]) if j.get("started") else 0
        did = {}
        for x in self.data.get("log", []):
            if not x["ok"]: continue
            for c in x["calls"]:
                k = {"add": "added", "set": "changed", "remove": "removed", "pause": "paused the voice", "replace": "replaced", "trim": "trimmed", "move": "moved", "cut": "cut"}.get(c["do"], c["do"])
                did.setdefault(x["who"], {}).setdefault(k, set()).add(c["id"])
        rows = []
        for j in self.jobs:
            if j["id"] == job["id"]: continue
            who = j["title"]; ch = did.get(who) or did.get(re.sub(r"^Crew:\s*", "", who)) or {}
            if j["step"] in ("place", "captions", "setup") and not ch: ch = did.get({"place": "Place", "captions": "Captions", "setup": "Lay it out"}[j["step"]], {})
            what = "; ".join(f"{k} {len(v)}" for k, v in ch.items()) or ("nothing to do" if "Nothing of this kind" in str(j.get("report")) else "-")
            said = str(j.get('report') or '').splitlines()[0][:110] if j.get('report') else ''
            if j["step"] == "allocate" and said.startswith("{"): said = f"{len(self.data.get('slots', []))} slots" + (f", {len([p for p in self.data.get('paused', []) if p[0] is not None])} pauses in the voice" if self.data.get('paused') else "")
            rows.append(f"| {who} | {j.get('model') or ('code + ' + str(self.given.get('stickers', 'sonnet')) + ' (stickers)' if j['step'] == 'place' else 'code')} | {cr(j.get('worth', 0))} | {secs(j)} | {what} | {said} |")
        total = sum(j.get("worth", 0) for j in self.jobs); took = round(time.time() - self.started)
        out = [f"# The record of a run: {self.title} ({self.id})", "", f"{getattr(self, 'record_head', 'Flow make_short.')} {len(self.data.get('slots', []))} slots, {self.plan()['total']:.1f} s of video. All in: {cr(total)} credits (1000 credits = $1), {took // 60} min {took % 60} s.", "",
               "| Step | Model | Credits | Seconds | What it changed (items) | What it said |", "|---|---|---|---|---|---|"] + rows
        P = [p for p in self.data.get("paused", []) if p[0] is not None]
        if P: out += ["", "Pauses the allocator put into the voice: " + ", ".join(f"{n} s before the word at {q} s" for q, n in P) + "."]
        A = self.data.get("allocator_notes") or []
        if A: out += ["", "## What code noticed in the allocator's slots", *[f"- {x}" for x in A[:20]]]
        F = (self.data.get("fit") or []) + (self.data.get("unread") or [])
        out += ["", "## Fit check (code read the log of who changed what)", *([f"- {x['at']} s {x['shot']}: {x['problem']}" for x in F[:20]] or ["- everything fits"])]
        if self.data.get("double"): out += [f"- touched by two agents: {i} ({', '.join(w)})" for i, w in list(self.data["double"].items())[:10]]
        m = re.search(r"\{.*\}", self.answers.get("review") or "", re.S); R = {}
        try: R = json.loads(m[0]) if m else {}
        except ValueError: R = {}
        if R:
            out += ["", f"## The final rating: {R.get('rating')} of 10", "", str(R.get("feedback", "")), "", "Nothing was changed. To have some of these done, tell Claude for example \"do 1, 3 and 5 of the rating\".", ""]
            out += [f"{k}. {x.get('at')} s, {x.get('shot')}: {x.get('problem')} Proposal: {x.get('fix')}" for k, x in enumerate(R.get("issues", []), 1)]
            with open(os.path.join(self.dir, self.id + ".rating.json"), "w", encoding="utf-8") as h: json.dump({"rating": R.get("rating"), "notes": [{"n": k, "at": x.get("at"), "about": x.get("shot"), "text": f"{x.get('problem')} {x.get('fix')}"} for k, x in enumerate(R.get("issues", []), 1)]}, h, ensure_ascii=False, indent=1)
        text = "\n".join(out) + "\n"
        for d in [self.dir] + ([os.path.join(str(self.given["folder"]), "records")] if self.given.get("folder") and os.path.isdir(str(self.given["folder"])) else []):
            try:
                os.makedirs(d, exist_ok=True)
                with open(os.path.join(d, f"{self.id} record.md"), "w", encoding="utf-8") as h: h.write(text)
            except OSError: pass
        return f"The record is written: {self.id} record.md ({cr(total)} credits in all).", []
    Run.code_record = code_record

def attach_tests(Run):
    """for trying models per job on the same input: given "models" {step: model} chooses the model of a step; given "slots_from" (a file
    with an allocator's answer) stands in for the allocator. Every first message a job gets is kept beside the run (<run> asked/<job>.txt):
    what each agent was told can be read later"""
    _ask, _work = Run.ask, Run.work
    def ask(self, job, text, pics=()):
        m = (self.given.get("models") or {}).get(job["step"])
        if m and not job.get("forced"): job["model"] = m; job["forced"] = True
        f = os.path.join(self.dir, self.id + " asked", job["id"].replace("/", "_") + ".txt")
        if not os.path.exists(f):
            try:
                os.makedirs(os.path.dirname(f), exist_ok=True)
                with open(f, "w", encoding="utf-8") as h: h.write(text + (f"\n\n[{len(pics)} pictures]" if pics else ""))
            except OSError: pass
        return _ask(self, job, text, pics)
    def work(self, job, s):
        src = self.given.get("slots_from")
        if s["id"] == "allocate" and src and os.path.exists(str(src)):
            self.answers["allocate"] = open(str(src), encoding="utf-8").read(); job["report"] = f"The slots were read from {os.path.basename(str(src))} (no model)."; job["model"] = None; return
        return _work(self, job, s)
    Run.ask, Run.work = ask, work

def attach_finish_rules(Run):
    """agent 4's music and sounds by the owner's rules, as code (given "finish_by": "code"): to compare with the finisher agent"""
    def code_finish_rules(self, job):
        self.fresh(); total = self.plan()["total"]; m = self.show.dr.proj.m; p = self.show.dr.p["resources"]
        long = lambda k: (m.get(k) or {}).get("length") or (m.get(k) or {}).get("duration") or 0
        music = [k for k, v in p.items() if v.get("type") == "music"]; music = next((k for k in music if long(k) >= total), max(music, key=long, default=None))
        calls = [{"do": "add", "to": "music", "kind": "music", "id": "music_main", "start": 0, "resource": music, "source": {"from": 0}, "loudness": "voice - 14.3", "fade_in": 0.5, "fade_out": 1.2, **({"end": round(long(music) - 0.1, 2)} if long(music) < total else {})}] if music else []
        shots = sorted(self.shots(), key=lambda i: i["a"]); at = lambda t: next((i for i in shots if abs(i["a"] - t) < 0.08), None)
        S = sorted(self.data.get("slots", []), key=lambda s: s["a"]); used = []; n_short = 0; prev = None
        free = lambda t, gap=2.5: all(abs(t - u) >= gap for u in used)
        for s in S:                                                          # the alarms first: they belong to a banner
            if s.get("what") == "banner" and at(s["a"]):
                w = (s.get("note", "") + " " + s.get("id", "")).lower(); r = "body_reported" if re.search(r"report|body|dead", w) else "emergency_meeting"
                calls.append({"do": "add", "to": "sounds", "kind": "sound", "id": f"al_{at(s['a'])['id']}"[:40], "style": "game_alarm", "align": "peak", "start": f"{at(s['a'])['id']}.start + 0.2", "resource": r, "loudness": "voice - 4"}); used.append(s["a"] + 0.2)
        last_long = -99
        for s in S:
            i = at(s["a"]); k = s["kind"]
            if not i or s["a"] < 0.5: prev = s; continue
            new_thing = k == "animation" or (k == "chat" and (prev or {}).get("kind") != "chat") or s.get("what") == "grid" or (k == "footage" and s.get("words"))
            if new_thing and s["a"] - last_long >= 6 and free(s["a"]): calls.append({"do": "add", "to": "sounds", "kind": "sound", "id": f"ws_{i['id']}"[:40], "style": "whoosh_scene", "align": "peak", "start": f"{i['id']}.start - 0.09", "resource": "whoosh_long"}); used.append(s["a"]); last_long = s["a"]
            elif s.get("what") == "card" and n_short < 8 and free(s["a"]): calls.append({"do": "add", "to": "sounds", "kind": "sound", "id": f"cut_{i['id']}"[:40], "style": "whoosh_cut", "align": "peak", "start": f"{i['id']}.start - 0.1", "resource": "whoosh_short"}); used.append(s["a"]); n_short += 1
            prev = s
        ok, a = self.edit(calls, "Crew: Music and sounds")
        if not ok: raise RuntimeError(f"the music and sounds were refused: {a[:400]}")
        return f"By rule (code): music {music} ({long(music):.0f} s) and {len(calls) - 1} sounds.", []
    Run.code_finish_rules = code_finish_rules
    _work = Run.work
    def work(self, job, s):
        return _work(self, job, s)
    Run.work = work

def lay_stickers(self, model="sonnet"):
    """the sticker chooser (engine/stickers.py, code finds up to 3 pieces per sentence, a model picks one or none, never twice, at most 4 a minute)
    -> the calls that lay them over the frame, about 1.2 s from the start of their sentence. Code lays them: nobody guesses a place"""
    import stickers, resources as RS
    say = self.plan()["say"]; lines = [{"id": l["id"], "text": l["text"], "a": l["a"], "b": l["b"]} for l in say]
    plan = stickers.for_lines(lines, canvas=(1080, 1920), model=model); self.data["stickers"] = plan; calls = []; root = RS.folder_of("skill", stickers.SKILL)
    for x in plan:
        p = x["pick"]
        if not p: continue
        rid = "st_" + re.sub(r"[^a-z0-9_]", "_", p["id"].lower())[:30]; b = p["box"]
        if rid not in self.show.dr.p["resources"]: calls.append({"do": "bring_in", "id": rid, "file": os.path.join(root, p["file"]).replace("\\", "/"), "type": "animation" if p.get("animated") else "image"})
        calls.append({"do": "add", "to": "over_frame", "kind": "image", "id": f"{rid}_{x['line'][5:]}", "style": "sticker", "resource": rid, "height": int(b[3] - b[1]), "place": {"x": int((b[0] + b[2]) / 2), "y": int((b[1] + b[3]) / 2)}, "start": f"{x['line']}.start + 0.15", "end": f"{x['line']}.start + 1.35"})
    self.data["sticker_dollars"] = round(sum(x.get("dollars") or 0 for x in plan), 4)
    return calls
