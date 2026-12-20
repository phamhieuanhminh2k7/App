# The hand-over part of a Short's script, checked by CODE (no model): its cuts, the real events it tells, the side footage.
# What code cannot see (does each sentence that tells a real event have a line under "Real events told"?) is left to the agent
# side_checker. The flow stops twice for the owner: he approves the script; he records the side footage (or says "go without").
#   python engine/script_check.py check <script.md> <state.md> [--recording file.mp4]      the issues, as JSON
#   python engine/script_check.py side <script.md>                                         the plain list of what he must record
#   python engine/script_check.py recorded <script.md> <work folder>                        is the side footage there, readable, the right colour
import os, re, sys, json, glob, difflib, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
COLOURS = ("Red", "Blue", "Green", "Pink", "Orange", "Yellow", "Black", "White", "Purple", "Brown", "Cyan", "Lime", "Maroon", "Rose",
           "Banana", "Gray", "Tan", "Coral")
LIMIT = 300.0           # seconds: all cuts together, at most (the owner: "about 5 mins")
SPEECH = 3.6            # spoken words a second in his approved videos (624 words in 2:53)
CLIPS = (".mp4", ".mkv", ".mov", ".webm", ".avi", ".png", ".jpg", ".jpeg")

def words(t): return re.sub(r"[^a-z0-9 ]+", " ", str(t).lower().replace("’", "'").replace("'", "")).split()
def same(a, b): return difflib.SequenceMatcher(None, " ".join(words(a)), " ".join(words(b))).ratio()
def secs(x):
    x = str(x).strip()
    m = re.fullmatch(r"(\d+):(\d\d(?:\.\d+)?)", x)
    return int(m[1]) * 60 + float(m[2]) if m else float(x)
NUM = r"\d+(?::\d\d)?(?:\.\d+)?"

# ---------- reading ----------
def parse(text):
    """a script in the writer's form -> {title, parts, cuts, events, side, never}. Tolerant: an older cut list without ids is read too"""
    t = text.replace("\r\n", "\n"); sec = {}; name = "script"; sec[name] = []
    for l in t.split("\n"):
        h = re.match(r"##\s+(.*)", l)
        if h and not re.match(r"##\s+\d+\s", l):
            k = h[1].strip().lower()
            name = "cuts" if k.startswith("cuts") else "events" if k.startswith("real events") else "side" if k.startswith("side footage") else "made" if k.startswith("what is made up") else k
            sec.setdefault(name, []); continue
        if l.lower().startswith("never shown"): sec["never"] = [l.split(":", 1)[1].strip() if ":" in l else ""]; name = "never"; continue
        sec[name].append(l)
    parts = []
    for l in sec.get("script", []):
        h = re.match(r"##\s+(\d+)\s+(.*?)\s*(?:\(([^)]*)\))?\s*$", l)
        if h: parts.append({"n": int(h[1]), "name": h[2], "feeling": h[3] or "", "text": ""})
        elif parts and l.strip() and not l.startswith("#"): parts[-1]["text"] = (parts[-1]["text"] + " " + l.strip()).strip()
    if not parts and "what the voice says" in sec:                              # the owner's approval file: **Part** (notes), then > lines
        for l in sec["what the voice says"]:
            h = re.match(r"\*\*([^*]+)\*\*\s*(?:\(([^)]*)\))?", l)
            if h and not l.startswith(">"): parts.append({"n": len(parts) + 1, "name": h[1].strip(), "feeling": h[2] or "", "text": ""})
            elif l.startswith(">") and parts: parts[-1]["text"] = (parts[-1]["text"] + " " + re.sub(r"\*?\((?:the |silence)[^)]*\)\*?|\*\*", "", l.lstrip("> ")).strip()).strip()
        parts = [p for p in parts if p["text"]]
    title = next((l[2:].strip() for l in sec.get("script", []) if l.startswith("# ")), "")
    cuts = []
    for l in sec.get("cuts", []):
        m = re.match(rf"\s*-\s*(?:(c\d+)\s+)?({NUM})\s*-\s*({NUM})\s*(?:\((c\d+)\))?\s*:?\s*(.*)", l)      # "- 205-216 (c1): ..." (also "- c1 205-216:" and no id)
        if m: cuts.append({"id": m[1] or m[4] or f"c{len(cuts) + 1}", "a": secs(m[2]), "b": secs(m[3]), "what": m[5].strip(), "line": l.strip()})
    events = []
    for l in sec.get("events", []):
        m = re.match(rf"\s*-\s*({NUM})\s*\(([^)]*)\)\s*:?\s*(.*)", l)
        if not m: continue
        inside = m[2]; pn = re.search(r"part\s*(\d+)", inside); cn = re.search(r"\b(c\d+)\b", inside); what = m[3].strip()
        ch = re.search(r'chat\s+\[?(' + "|".join(COLOURS) + r')\]?\s*(?:\w+\s*)?:?\s*"([^"]+)"', what, re.I)
        events.append({"t": secs(m[1]), "part": int(pn[1]) if pn else None, "cut": cn[1] if cn else None, "what": what,
                       "chat": {"colour": ch[1].capitalize(), "text": ch[2]} if ch else None, "line": l.strip()})
    side = {"colour": None, "lines": [], "none": False}
    for l in sec.get("side", []):
        c = re.search(r"colou?r\s*:?\s*(" + "|".join(COLOURS) + r")\b", l, re.I)
        if c and not side["colour"]: side["colour"] = c[1].capitalize()
        for q in re.finditer(r'(?:type|typ\w*)[^"]*"([^"]+)"(?:\s*\(part\s*(\d+)\))?', l, re.I): side["lines"].append({"text": q[1], "part": int(q[2]) if q[2] else None})
        if re.search(r"\bnone\b", l, re.I): side["none"] = True
    return {"title": title, "parts": parts, "cuts": cuts, "events": events, "side": side, "never": (sec.get("never") or [""])[0],
            "has": {k: k in sec for k in ("cuts", "events", "side")}}

def state(path):
    """the state file -> {seconds: set, rows: {second: (place, doing, events)}, me: colour, chat: [(second, colour, name, text)], end}"""
    s = open(path, encoding="utf-8").read().replace("\r\n", "\n"); rows = {}
    for l in s.split("\n"):
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if len(c) >= 8 and re.fullmatch(r"\d+:\d\d", c[0]): rows[int(secs(c[0]))] = (c[2], c[3], c[7])
    me = None
    for l in s.split("\n"):
        m = re.match(r"\|\s*(\w+)\s*\|\s*Salami\b", l)
        if m and m[1].capitalize() in COLOURS: me = m[1].capitalize(); break
    chat = []
    for t, (_, _, ev) in sorted(rows.items()):
        for m in re.finditer(r'\[(' + "|".join(COLOURS) + r')\]\s*([^:"\[]{0,40}?):\s*"([^"]*)"', ev): chat.append((t, m[1], m[2].strip(), m[3]))
        for m in re.finditer(r'(?<![\[\w])(' + "|".join(COLOURS) + r')\s+(\w{2,24})\s*:?\s*"([^"]*)"|"[^"]*"', ev):      # also Green Majorcrumb "guys is not me" (lines already in the chat when it opens); a quoted text is skipped whole
            if m[1] and not any(c[0] == t and c[3] == m[3] for c in chat): chat.append((t, m[1], m[2], m[3]))
    return {"rows": rows, "seconds": set(rows), "me": me, "chat": chat, "end": max(rows) + 1 if rows else 0}

def length(f):
    try: return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip())
    except (OSError, ValueError): return None

# ---------- the check ----------
def spoken_words(P): return sum(len(p["text"].split()) for p in P["parts"])
def typed_in_speech(P):
    """what the spoken words say Salami typed: 'I typed: not Lime.' / 'I typed two words. Trust me.' / 'So I said it. "It was nana and gray."' """
    out = []
    for p in P["parts"]:
        t = p["text"]
        for m in re.finditer(r'\bI (?:typed|wrote)\b[^.:"!?]*[:.]?\s*"?([^."!?]+)|\bI (?:told the lobby|warned the lobby|said|asked)\s*[:,]\s*"?([^."!?]+)', t):
            said = (m[1] or m[2] or "").strip()
            if re.fullmatch(r"(?:one|two|three|four|five|\w+) words?", said, re.I) or not said: nxt = t[m.end():].strip(); said = re.split(r"[.!?]", nxt)[0].strip(' "')
            if said and len(said.split()) <= 12: out.append({"part": p["n"], "text": said})
        for m in re.finditer(r'So I said it\.\s*"([^"]+)"', t): out.append({"part": p["n"], "text": m[1]})
    return out
def chat_found(S, text, colour=None, near=None, room=20):
    """the best line of the game's chat for these words -> (score, (second, colour, name, text))"""
    best = (0.0, None)
    for c in S["chat"]:
        if colour and c[1] != colour: continue
        if near is not None and abs(c[0] - near) > room: continue
        s = same(text, c[3]); s = max(s, 0.9 if words(text) and " ".join(words(text)) in " ".join(words(c[3])) else 0)
        if s > best[0]: best = (s, c)
    return best

def check(text, state_path, recording=None):
    """-> {"issues": [{"at", "problem", "fix"}], "facts": {...}}: everything here is decided by code"""
    P = parse(text); S = state(state_path); I = []
    def bad(at, problem, fix): I.append({"at": at, "problem": problem, "fix": fix})
    end = (length(recording) if recording else None) or S["end"]
    # the script itself: the hook, the length
    if not P["parts"]: bad("script", "no parts were found (## 1 Hook (feeling) ...)", "Write the script in the agreed form.")
    else:
        h = P["parts"][0]["text"]
        if not re.match(r"\s*You might be wondering why", h): bad("part 1", "the hook does not start with 'You might be wondering why'", "Start: You might be wondering why I [the most striking real moment], fully knowing [what it costs].")
        if "back to the beginning" not in h: bad("part 1", "the hook does not end with 'we have to go back to the beginning'", "End the hook: But for you to understand, we have to go back to the beginning.")
        if not h.count("fully knowing"): bad("part 1", "the hook has no 'fully knowing [what it costs]'", "Add what the act costs: fully knowing ...")
    n = spoken_words(P); voice = n / SPEECH
    if P["parts"] and not 430 <= n <= 700: bad("script", f"{n} spoken words (about {voice:.0f} s); his approved scripts have 500 to 630", "Bring it to 500 to 630 words.")
    react = sum(len(re.findall(r"\b(?:what\?|wha+t\?|dang it|impossible)", p["text"], re.I)) for p in P["parts"])
    if react > 2: bad("script", f"{react} reaction words (What?, Dang it, Impossible); the owner allows at most two", "Keep at most two, only where the game calls for one.")
    # the cuts
    if not P["cuts"]: bad("cuts", "there are no cuts", "List the cuts: - <from>-<to> (c1): <what is seen>.")
    tot = 0.0; ids = {}
    for c in P["cuts"]:
        ids[c["id"]] = c
        if c["b"] <= c["a"]: bad(c["id"], f"the cut {c['a']:g}-{c['b']:g} ends before it starts", "Write the earlier second first."); continue
        if c["a"] < 0 or c["b"] > end + 0.5: bad(c["id"], f"the cut {c['a']:g}-{c['b']:g} lies outside the recording (0 to {end:g} s)", "Keep every cut inside the recording.")
        miss = [s for s in range(int(c["a"]), int(min(c["b"], end))) if s not in S["seconds"]]
        if miss: bad(c["id"], f"the state file describes nothing at {len(miss)} second(s) of the cut {c['a']:g}-{c['b']:g} (first {miss[0]} s)", "Cut only seconds the notes describe.")
        tot += c["b"] - c["a"]
    srt = sorted(P["cuts"], key=lambda c: c["a"])
    for x, y in zip(srt, srt[1:]):
        if y["a"] < x["b"] - 0.01: bad(y["id"], f"{y['id']} ({y['a']:g}-{y['b']:g}) overlaps {x['id']} ({x['a']:g}-{x['b']:g})", "Join them into one cut.")
    if tot > LIMIT: bad("cuts", f"the cuts together are {tot:.0f} s; the limit is {LIMIT:.0f} s", "Drop or shorten the cuts the story uses least.")
    elif P["parts"] and P["cuts"] and tot < min(1.2 * voice, 0.5 * end): bad("cuts", f"the cuts together are {tot:.0f} s for about {voice:.0f} s of voice; the editors need about twice the voice", "Give each told moment 1 to 2 s of room on both sides.")
    # the real events
    if P["has"]["events"] or P["events"]:
        used = set()
        for e in P["events"]:
            at = f"{e['t']:g} s (part {e['part']})"
            inside = [c for c in P["cuts"] if c["a"] - 0.01 <= e["t"] <= c["b"] + 0.01]
            if e["cut"] and e["cut"] not in ids: bad(at, f"the event names the cut {e['cut']}, which is not in the list", "Name a cut that exists.")
            elif e["cut"] and not (ids[e["cut"]]["a"] - 0.01 <= e["t"] <= ids[e["cut"]]["b"] + 0.01): bad(at, f"the event at {e['t']:g} s lies outside its cut {e['cut']} ({ids[e['cut']]['a']:g}-{ids[e['cut']]['b']:g})", "Widen the cut, or give the event's real second.")
            elif not inside: bad(at, f"no cut holds the event at {e['t']:g} s: {e['what'][:80]}", "Add a cut around it (1 to 2 s on both sides).")
            used |= {c["id"] for c in inside}
            if e["t"] < 0 or e["t"] > end: bad(at, f"the second {e['t']:g} is outside the recording", "Give the real second.")
            if e["chat"]:
                ch = e["chat"]; s, c = chat_found(S, ch["text"], ch["colour"], e["t"])
                if s < 0.75:
                    s2, c2 = chat_found(S, ch["text"], ch["colour"])
                    if s2 >= 0.75: bad(at, f"{ch['colour']} typed \"{ch['text']}\" at {c2[0]} s, not near {e['t']:g} s", f"Give the second {c2[0]}.")
                    elif ch["colour"] == S["me"]:
                        if not any(same(ch["text"], x["text"]) >= 0.75 for x in P["side"]["lines"]): bad(at, f"Salami never typed \"{ch['text']}\" in this game, and it is not asked for as side footage", f"Ask for it under Side footage: - type: \"{ch['text']}\" (part {e['part']}).")
                    else: bad(at, f"{ch['colour']} never typed \"{ch['text']}\" in this game (closest: \"{c2[3] if c2 else '-'}\"); only Salami's own lines can be recorded", "Quote the line as it was typed, or drop it.")
            else:
                near = [k for k in range(int(e["t"]) - 2, int(e["t"]) + 3) if S["rows"].get(k, ("", "", ""))[2]]
                if not near: bad(at, f"the notes show no event within 2 s of {e['t']:g} s ({e['what'][:60]})", "Give the second where the notes show it, or tell it as made up.")
        for c in P["cuts"]:
            if c["id"] not in used: bad(c["id"], f"no real event told lies in the cut {c['a']:g}-{c['b']:g}", "Drop it, or list the event it is for.")
    else: bad("events", "there is no list of the real events told (## Real events told)", "List every real event a sentence tells, with its second, part and cut.")
    # Salami's chat lines: in the game, or side footage
    for x in typed_in_speech(P):
        s, c = chat_found(S, x["text"], S["me"])
        if s < 0.75 and not any(same(x["text"], y["text"]) >= 0.7 for y in P["side"]["lines"]): bad(f"part {x['part']}", f"the voice says Salami typed \"{x['text']}\"; he never typed it in this game and it is not asked for as side footage", f"Ask for it under Side footage: - type: \"{x['text']}\" (part {x['part']}), or use his real words.")
    # the side footage
    sd = P["side"]
    if not P["has"]["side"]: bad("side footage", "there is no Side footage part", f"Add: ## Side footage, - colour: {S['me']}, then the lines or - none.")
    elif not sd["colour"]: bad("side footage", "the colour of Salami is not given", f"Write - colour: {S['me']}.")
    elif S["me"] and sd["colour"] != S["me"]: bad("side footage", f"the colour asked is {sd['colour']}, but Salami is {S['me']} in this game", f"Write - colour: {S['me']}.")
    for y in sd["lines"]:
        s, c = chat_found(S, y["text"], S["me"])
        if s >= 0.9: bad("side footage", f"\"{y['text']}\" is asked for, but Salami typed it in the game at {c[0]} s", "Use the real line (a real event) and drop it from the side footage.")
        if len(y["text"]) > 100: bad("side footage", f"\"{y['text'][:40]}...\" is longer than the chat allows (100 letters)", "Shorten it.")
    facts = {"spoken_words": n, "voice_s": round(voice), "cuts": len(P["cuts"]), "cuts_s": round(tot, 1), "events": len(P["events"]), "salami": S["me"],
             "side": [y["text"] for y in sd["lines"]], "recording_s": round(end, 1)}
    return {"issues": I, "facts": facts}

# ---------- the owner's second stop: the side footage ----------
def side_list(text, folder=None):
    """the plain list of what the owner must record, or '' when nothing is asked"""
    P = parse(text); L = P["side"]["lines"]
    if not L: return ""
    where = os.path.join(folder, "side footage") if folder else "<the video's folder>\\side footage"
    out = [f"PLEASE RECORD {len(L)} SHORT CLIP{'S' if len(L) > 1 else ''} (side footage). Your colour: {P['side']['colour'] or '?'}.",
           "In a meeting, type each line in the chat and send it; one clip per line. Exactly these words:"]
    out += [f"{k + 1}. \"{y['text']}\"" + (f" (for part {y['part']})" if y["part"] else "") for k, y in enumerate(L)]
    out.append(f"Put the clips in: {where}. Then start \"Side footage\" again. To go on without them, say \"go without\" (a file named go without.txt in that folder); those moments then become animations.")
    return "\n".join(out)

def recorded(text, folder, every=0.5):
    """is the side footage there: enough clips, each asked line readable in them (engine/find.py), sent in the right colour -> {ok, found, issues}"""
    sys.path.insert(0, HERE); import find
    P = parse(text); L = P["side"]["lines"]; want = P["side"]["colour"]; d = os.path.join(folder, "side footage"); I = []; found = []
    F = sorted(f for f in glob.glob(os.path.join(glob.escape(d), "*")) if f.lower().endswith(CLIPS)) if os.path.isdir(d) else []
    if not L: return {"ok": True, "found": [], "issues": [], "clips": len(F)}
    if len(F) < len(L): I.append(f"{len(F)} clip(s) in {d}; {len(L)} line(s) were asked for")
    for y in L:
        hit = None
        for f in F:
            dur = 0.0 if f.lower().endswith((".png", ".jpg", ".jpeg")) else (length(f) or 0.0)
            frames = [{"t": 0.0, "cands": find.at(f, 0.0)["cands"]}] if dur == 0.0 else find.stretch(f, 0.0, dur, every)
            for fr in frames:
                for c in fr["cands"]:
                    s, _, _ = find.match(y["text"], c)
                    if s < 0.8: continue
                    col = next((k for L in c.get("lines", []) for k in COLOURS if find.norm(L["text"]) == [k.lower()]), None)      # the colour word under the avatar, a line of its own
                    if hit is None or (col and not hit["colour"]): hit = {"text": y["text"], "file": os.path.basename(f), "at": fr["t"], "read": c["text"], "colour": col}
                    if col: break
                if hit and hit["colour"]: break
            if hit and hit["colour"]: break
        if not hit: I.append(f"\"{y['text']}\" was not found readable in any clip")
        elif not hit["colour"]: I.append(f"\"{y['text']}\" is typed ({hit['file']} at {hit['at']} s) but never seen SENT with a colour under the avatar")
        elif want and hit["colour"] != want: I.append(f"\"{y['text']}\" was sent as {hit['colour']}; the video needs {want}")
        if hit: found.append(hit)
    return {"ok": not I, "found": found, "issues": I, "clips": len(F)}

# ---------- in the crew (engine/crew.py calls attach(Run, Gives) once, as it does for crew_slots) ----------
MODELS = os.path.join(os.path.dirname(HERE), "crew", "short_models.json")      # which approved scripts the writer copies (form, length, voice)
def _given_state(run):
    g = run.given; rec = str(g.get("recording") or "")
    return str(g.get("state") or (os.path.splitext(rec)[0] + " - state.md" if rec else "")), (rec if os.path.isfile(rec) else None)
def attach(Run, Gives):
    import crew
    Gives.ALL = tuple(Gives.ALL) + tuple(k for k in ("card", "models", "rules_full", "game_full") if k not in Gives.ALL)
    def card(self, part): return open(os.path.join(os.path.dirname(HERE), "crew", "short_script_card.md"), encoding="utf-8").read()
    def models(self, part):
        """the approved scripts named in crew/short_models.json (read where they lie); a video's later approved changes (1b ...) follow its script"""
        try: names = json.load(open(MODELS, encoding="utf-8"))["videos"]
        except (OSError, ValueError, KeyError): names = []
        folder = str(self.r.given.get("folder") or ""); work = os.path.dirname(folder.rstrip("/\\")) if folder else os.path.join(crew.GAME, "work"); out = []
        for n in names:
            if not os.path.isfile(os.path.join(work, n, "script", "1 - script to approve.md")) and os.path.isfile(os.path.join(crew.GAME, "work", n, "script", "1 - script to approve.md")): work = os.path.join(crew.GAME, "work")      # the video's folder is not beside the approved ones: they are read where they lie
            d = os.path.join(work, n, "script"); f = os.path.join(d, "1 - script to approve.md")
            if not os.path.isfile(f) or os.path.normcase(os.path.abspath(os.path.join(work, n))) == os.path.normcase(os.path.abspath(folder or "-")): continue
            t = open(f, encoding="utf-8").read()
            for x in sorted(glob.glob(os.path.join(glob.escape(d), "1b*.md"))): t += "\n\nTHE CHANGES HE ASKED FOR AFTERWARDS AND APPROVED (the final version is the script with these changes)\n" + open(x, encoding="utf-8").read()
            out.append(t)
        return "SCRIPTS THE OWNER APPROVED (for their form, length and voice, never their story)\n\n" + ("\n\n-----\n\n".join(out) or "(none found)")
    def rules_full(self, part):
        return "THE RULES OF THE GAME\n" + "\n\n".join(open(os.path.join(crew.GAME, "game", f), encoding="utf-8").read() for f in ("GAME_RULES.md", "GAME_REASONING.md") if os.path.isfile(os.path.join(crew.GAME, "game", f)))
    def game_full(self, part):
        """every second of the game, nothing cut short (the short notes cut chat lines at 170 letters)"""
        return "THE GAME, SECOND BY SECOND (second | place | what the owner does | who is near | what happens)\n" + "\n".join(f"{t} | {p} | {me[:90]} | {near} | {w}" for t, p, me, near, w in self.r.data.get("notes", []))
    for f in (card, models, rules_full, game_full): setattr(Gives, f.__name__, f)

    def code_check_script(self, job):
        """the cuts, the real events and the side footage checked by code; what is wrong goes back to the writer once, then is checked again"""
        st, rec = _given_state(self); d = self.data.get("draft", "")
        r = check(d, st, rec); found = r["issues"]
        if found:
            self.rewrite({"back_to": "write"}, found, job); r = check(self.data.get("draft", ""), st, rec)
        f = r["facts"]; head = f"{f['spoken_words']} words (about {f['voice_s']} s); {f['cuts']} cuts, {f['cuts_s']:.0f} s of footage; {f['events']} real events; side footage: {len(f['side'])}"
        return head + (". Sent back once; still wrong: " + "; ".join(x["problem"] for x in r["issues"]) if r["issues"] else (". Corrected after one round." if found else ". Nothing wrong.")), [{"at": x["at"], "text": f"{x['problem']} -> {x['fix']}", "fixed": False} for x in r["issues"]]
    Run.code_check_script = code_check_script

    def code_side_footage(self, job):
        """the owner's second stop: the plain list of what he must record, and whether it is in <folder>/side footage yet"""
        folder = str(self.given.get("folder") or "")
        f = self.given.get("script") or next(iter(sorted(glob.glob(os.path.join(glob.escape(folder), "script", "1 *.md")), key=os.path.getmtime, reverse=True)), None)
        if not f or not os.path.isfile(f): raise RuntimeError(f"there is no approved script in {folder}\\script")
        t = open(f, encoding="utf-8").read(); L = side_list(t, folder)
        if not L: return "Nothing to record: every chat line of the story is in the game.", []
        if os.path.isfile(os.path.join(folder, "side footage", "go without.txt")): return "You said: go without. The video is made without side footage; those moments become animations.", []
        r = recorded(t, folder)
        if r["ok"]: return f"All side footage is there and readable, in the right colour: " + "; ".join(f"\"{x['text']}\" in {x['file']} at {x['at']} s" for x in r["found"]), []
        os.makedirs(os.path.join(folder, "side footage"), exist_ok=True)
        with open(os.path.join(folder, "side footage", "TO RECORD.txt"), "w", encoding="utf-8") as h: h.write(L + "\n")
        self.report = (self.report + "\n\n" if self.report else "") + L + ("\n\nWhat is missing now:\n- " + "\n- ".join(r["issues"]) if r["clips"] else "")
        return "Waiting for your side footage (the list is in side footage\\TO RECORD.txt). Start this again when the clips are in.", [{"at": None, "text": x, "fixed": False} for x in r["issues"]]
    Run.code_side_footage = code_side_footage

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); a = sys.argv[1:]
    if not a: print(__doc__ or open(__file__, encoding="utf-8").read().split("\nimport")[0]); sys.exit()
    rec = a[a.index("--recording") + 1] if "--recording" in a else None
    t = open(a[1], encoding="utf-8").read()
    if a[0] == "check": print(json.dumps(check(t, a[2], rec), ensure_ascii=False, indent=1))
    elif a[0] == "side": print(side_list(t, a[2] if len(a) > 2 else None) or "Nothing to record.")
    elif a[0] == "recorded": print(json.dumps(recorded(t, a[2]), ensure_ascii=False, indent=1))
