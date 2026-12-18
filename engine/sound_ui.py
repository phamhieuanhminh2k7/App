# What the pages show and ask about SOUND AND RESOURCES of a skill: the allowance (storage, where it may fetch from, credits a video), what the skill has
# (sound effects, music, pictures, clips, a watermark), the voice settings, the log of downloads and paid calls. The real work is in engine/resources.py,
# engine/voice.py, engine/finder.py and engine/skill_sound.py (the sound agent's); this file only turns them into what the pages read, and refuses what is not allowed.
# Nothing heard is made here: a voice sample comes from the voice service, a sound only from a real file. The voice key file is never opened here:
# only its path is shown, and only whether a file is there.
import os, re, json, shutil, time
import formats_ui as FU, skills_ui as SU
import resources as R, voice as V, credits as C
SOURCES = [
    {"id": "given", "label": "Only what I give it", "about": "It never downloads anything. You give it every sound, picture and clip yourself."},
    {"id": "free_licence", "label": "Non-copyrighted only", "about": "It may download only things that are free to use by their licence: public domain or Creative Commons."},
    {"id": "public", "label": "Free to download", "about": "It may download anything that anyone can get for free, a video on YouTube too. The licence may be unclear: fine for testing, not for posting."}]
KINDS = {"sound": "Sound effects", "music": "Music", "picture": "Pictures", "clip": "Clips", "watermark": "Watermark", "voice": "Voices", "footage": "Footage"}
FETCH_MB = {"sound": 1.0, "music": 8.0, "picture": 1.0, "watermark": 0.5, "clip": 15.0}              # what a fetch is counted at before it is measured (the same table as the finder's)

def free_mb():
    """room left on the drive the skills live on"""
    try: return round(shutil.disk_usage(SU.SKILLS if os.path.isdir(SU.SKILLS) else os.path.dirname(SU.SKILLS)).free / 1e6)
    except OSError: return None
def allowance_page(name=None):
    """the three things asked before a skill is made, and what each option means"""
    a = R.allowance(name) if name else {**R.DEFAULT_ALLOWANCE}
    return {"allowance": {"storage_mb": a["storage_mb"], "source": a["source"], "credits_per_video": a["credits_per_video"]}, "sources": SOURCES, "free_mb": free_mb(), "used_mb": R.used(name)["storage_mb"] if name else 0, "credits_per_dollar": C.PER_DOLLAR}
def clean_allowance(a):
    """what a page sent -> the allowance in its true shape (plain ValueError otherwise)"""
    a = a if isinstance(a, dict) else {}
    try: mb = float(a.get("storage_mb", R.DEFAULT_ALLOWANCE["storage_mb"])); cr = float(a.get("credits_per_video", R.DEFAULT_ALLOWANCE["credits_per_video"]))
    except (TypeError, ValueError): raise ValueError("storage and credits must be numbers")
    if not (0 <= mb <= 10_000_000): raise ValueError("storage must be between 0 and 10,000,000 MB")
    if not (0 <= cr <= 100_000_000): raise ValueError("credits for one video must be a number of 0 or more")
    if a.get("source", R.DEFAULT_ALLOWANCE["source"]) not in R.SOURCES: raise ValueError("choose where it may fetch from: only what you give it, non-copyrighted only, or free to download")
    return {"storage_mb": mb, "source": a.get("source", R.DEFAULT_ALLOWANCE["source"]), "credits_per_video": cr}
def set_allowance(name, a):
    n = SU.known(name); r = R.set_allowance(n, **clean_allowance({**R.allowance(n), **(a or {})})); return {k: r[k] for k in ("storage_mb", "source", "credits_per_video")}
def source_words(sid): return next((x["label"] for x in SOURCES if x["id"] == sid), sid)
def size_words(mb): return f"{mb / 1000:g} GB" if mb >= 1000 else f"{mb:g} MB"

def lines_for_creation(al):
    """the plan of "Create a skill" shows downloads (megabytes) and voice (credits) as their own lines: nothing is fetched or spoken while a skill is made, so these say what may come later"""
    src = source_words(al["source"]).lower()
    return [{"what": "Downloads", "mb": 0, "credits": 0, "words": "none while the skill is made" + (f". Later it may fetch sounds, pictures and clips, up to {size_words(al['storage_mb'])} in all ({src})." if al["source"] != "given" else ". Later you give it every file yourself.")},
            {"what": "Voice", "mb": 0, "credits": 0, "words": f"none while the skill is made. A video's voice costs about {FU.cwords(C.voice_credits(1000))} for every 1,000 characters it says (about a minute); one video may cost {FU.cwords(al['credits_per_video'])} at most."}]
def lines_for_video(name, plan, text=""):
    """the plan of "Make a video" with the skill: what will be downloaded (megabytes) and what the voice costs (credits)"""
    n = SU.known(name); d = SU.show(n); snd = d.get("sound") or {}; out = []; al = R.allowance(n); left = max(0, al["storage_mb"] - R.used(n)["storage_mb"])
    if not (snd.get("voice") or snd.get("music") or snd.get("effects")): return out
    try: import skill_sound; miss = skill_sound.needs(d, n)
    except Exception as e: print("needs:", repr(e), flush=True); miss = []
    if miss:
        mb = sum(FETCH_MB.get(k, 1.0) for k, _, _ in miss)
        out.append({"what": "Downloads", "mb": round(min(mb, left), 1), "credits": 0, "words": f"{len(miss)} missing thing{'s' if len(miss) != 1 else ''} will be fetched ({', '.join(sorted({k for k, _, _ in miss}))}): about {mb:.0f} MB, and {left:.0f} MB are left of the {al['storage_mb']:.0f} MB allowed. Allowed from: {source_words(al['source']).lower()}."})
    else: out.append({"what": "Downloads", "mb": 0, "credits": 0, "words": "none: everything it needs is in its resources"})
    step = next((s for s in plan.get("steps") or [] if s.get("id") == "sound"), None); ch = (step or {}).get("voice_chars") or 0
    if snd.get("voice"):
        vc = C.voice_credits(ch) if ch else 0
        out.append({"what": "Voice", "mb": 0, "credits": vc, "words": f"about {FU.cwords(vc)} for about {ch:,} characters, paid to the voice service; lines made before are never paid twice. One video may cost {FU.cwords(al['credits_per_video'])} at most."})
    return out

# ---------- what a skill has ----------
def item_view(x):
    p = x.get("path") or ""
    return {"id": x["id"], "kind": x.get("kind"), "tags": x.get("tags") or [], "for": FU.plain(x.get("for") or ""), "source": x.get("source") or {}, "licence": x.get("licence") or "", "size_mb": x.get("size_mb"), "length": x.get("length"),
            "description": FU.plain(x.get("description") or ""), "listened": x.get("listened") if x.get("kind") in ("sound", "music") else None, "owner_note": x.get("owner_note") or "", "added": x.get("added", ""), "path": p.replace("\\", "/"), "there": bool(p) and os.path.isfile(p),
            "given": (x.get("source") or {}).get("site") == "you", "loudness": x.get("loudness"), "attack_ms": x.get("attack_ms")}
def wants(name):
    """what the skill's sound part names and its resources lack, in the words the page shows"""
    d = SU.show(name)
    try: import skill_sound; return [{"kind": k, "tag": t, "line": FU.plain(l)} for k, t, l in skill_sound.needs(d, name)]
    except Exception as e: print("needs:", repr(e), flush=True); return []
def ledger_line(x):
    return {"when": x.get("when", ""), "what": FU.plain(x.get("what") or ""), "from": FU.plain(x.get("from") or ""), "mb": x.get("mb") or 0, "credits": x.get("credits") or 0, "video": x.get("video") or "", "refused": FU.plain(x.get("refused") or "")}
def resources_page(name):
    n = SU.known(name); s = R.summary(n); al = s["allowance"]
    return {"allowance": {"storage_mb": al["storage_mb"], "source": al["source"], "credits_per_video": al["credits_per_video"]}, "sources": SOURCES, "free_mb": free_mb(), "used_mb": s["used_mb"], "items": [item_view(x) for x in s["items"]], "missing": wants(n), "kinds": KINDS,
            "credits_spent": s["credits_spent"], "refused": [ledger_line(x) for x in s["refused"]], "folder": R.skill_folder(n).replace("\\", "/"), "has_sound": bool(SU.show(n).get("sound"))}
def log_page(name=None, last=300):
    """every download and paid call: of one skill, or of all of them (History)"""
    if name: who = {SU.known(name): R.ledger(SU.known(name), last=last)}
    else:
        who = {n: R.ledger(n, last=last) for n in SU.listed()}; who[""] = R.ledger(None, last=last)
    out = [{**ledger_line(x), "skill": n} for n, L in who.items() for x in L]
    out.sort(key=lambda x: x["when"], reverse=True); return out[:last]

def remove(name, rid):
    n = SU.known(name)
    if not R.remove("skill", n, str(rid)): raise ValueError("that one is not in the list any more")
    return resources_page(n)
def listened(name, rid, note=""):
    n = SU.known(name)
    if not any(x["id"] == rid and x.get("kind") in ("sound", "music") for x in R.items("skill", n)): raise ValueError("that one is not a sound")
    R.mark_listened("skill", n, rid, str(note or "")[:300]); return resources_page(n)
def give(name, path, kind, tag="", what=""):
    """a file the owner chose joins the resources: checked to be real media of that kind and measured; it is copied as it is (a sound is never changed)"""
    import finder
    n = SU.known(name); path = str(path)
    if kind not in ("sound", "music", "picture", "clip", "watermark"): raise ValueError("say what it is: a sound effect, music, a picture, a clip or a watermark")
    if not os.path.isfile(path): raise ValueError("this file is not there")
    t = finder.media_type(path); want = {"sound": ("sound", "video"), "music": ("sound", "video"), "picture": ("picture",), "watermark": ("picture",), "clip": ("video",)}[kind]
    if t not in want: raise ValueError(f"this file is not {'music' if kind == 'music' else 'a ' + kind}: it looks like {t or 'something that is not media'}")
    mb = os.path.getsize(path) / 1e6; al = R.allowance(n); u = R.used(n)
    if u["storage_mb"] + mb > al["storage_mb"]: raise ValueError(f"it needs {mb:.1f} MB and the skill has {max(0, al['storage_mb'] - u['storage_mb']):.1f} MB left of its {al['storage_mb']:.0f} MB: remove something, or give it more room")
    facts, desc = {}, ""
    if kind in ("sound", "music"):
        facts = finder.sound_facts(path)
        if facts.get("silent"): raise ValueError("this file is silent")
        desc = f"Given by you; {facts.get('length', 0):.1f} s, peak {facts.get('peak')} dB. Not listened to: only measured."
    elif kind == "clip":
        p = finder.probe(path); facts = {"length": round(float((p.get("format") or {}).get("duration") or 0), 2)}; desc = f"Given by you; {facts['length']} s."
    else:
        from PIL import Image
        with Image.open(path) as im: facts = {"width": im.width, "height": im.height}
        desc = "Given by you."
    title = os.path.splitext(os.path.basename(path))[0]
    e = R.file_in("skill", n, path, kind, tags=[x for x in re.split(r"[\s,]+", tag) if x], for_=what or title, source={"site": "you", "title": title}, licence="yours", description=desc, facts=facts, move=False)
    R.book(n, f"given by you: {title[:60]}", source="you", mb=mb, scope="skill", file=e["path"]); return resources_page(n)

def fetch_plan(name, kind, line):
    """what fetching one thing may cost, before anything is fetched: megabytes (never more than is left or than a file may be) and credits for the helper model"""
    import skills as SK, finder
    n = SU.known(name); al = R.allowance(n); u = R.used(n); left = max(0, al["storage_mb"] - u["storage_mb"])
    if kind not in FETCH_MB: raise ValueError("say what to fetch: a sound effect, music, a picture, a clip or a watermark")
    if not str(line or "").strip(): raise ValueError("say in a few words what you need")
    if al["source"] == "given": raise ValueError("this skill may fetch nothing: its source is \"Only what I give it\". Change the allowance, or give a file.")
    lo, hi, frm = SK.price("finder", "haiku", 3); mb = FETCH_MB[kind]
    return {"kind": kind, "line": str(line).strip()[:200], "mb": mb, "mb_left": round(left, 1), "mb_most": round(min(getattr(finder, "MAX_FILE_MB", 300), left), 1), "credits_low": C.credits(lo), "credits_high": C.credits(hi), "from": frm, "source": source_words(al["source"]), "dollars_low": lo, "dollars_high": hi}

# ---------- voice settings of a skill ----------
def voices(): return [{"name": v["name"], "about": v["about"]} for v in V.Google().voices()]
def key_state():
    """the path of the voice key file and whether a file is there: never its content"""
    p = V.key_file(); return {"path": str(p), "there": os.path.isfile(p), "default": os.path.normcase(str(p)) == os.path.normcase(V.DEFAULT_KEY_FILE)}
def voice_page(name):
    n = SU.known(name); v = (SU.show(n).get("sound") or {}).get("voice") or None
    if not v: return {"has": False, "roles": [], "voices": voices(), "key": key_state()}
    roles = []
    for role, r in (v.get("roles") or {}).items():
        r = {"voice": r} if isinstance(r, str) else (r or {}); said = sorted({k for k, x in (v.get("kinds") or {}).items() if role in (x if isinstance(x, list) else [x])})
        roles.append({"role": role, "voice": r.get("voice", ""), "style": r.get("style", ""), "speed": float(r.get("speed") or 1.0), "says": [k.replace("_", " ") for k in said]})
    return {"has": True, "service": v.get("service", "google"), "roles": roles, "voices": voices(), "key": key_state()}
def set_voice(name, role, voice, style, speed):
    import skills as SK
    n = SU.known(name)
    try: sp = float(speed or 1.0)
    except (TypeError, ValueError): raise ValueError("speed is a number between 0.5 and 2")
    if voice not in {x["name"] for x in voices()}: raise ValueError("choose a voice from the list")
    if not 0.5 <= sp <= 2.0: raise ValueError("speed is between 0.5 and 2")
    style = " ".join(str(style or "").split())[:200]
    def fn(d):
        roles = (((d.get("sound") or {}).get("voice") or {}).get("roles") or {})
        if role not in roles: raise ValueError("this skill has no role called that")
        roles[role] = {**(roles[role] if isinstance(roles[role], dict) else {}), "voice": voice, "style": style, "speed": sp}
    try: SK.change(n, fn, why=f"voice of {role}")
    except SK.SkillError as e: raise ValueError(str(e))
    return voice_page(n)
def sample_plan(text, voice, style, speed):
    """what one sample costs, and whether it was made before (then nothing is paid)"""
    text = " ".join(str(text or "").split())[:300]
    if not text: raise ValueError("write the line to hear")
    if voice not in {x["name"] for x in voices()}: raise ValueError("choose a voice from the list")
    style = " ".join(str(style or "").split())[:200]; made = os.path.isfile(os.path.join(V.CACHE, V._hash(V.service("google"), text, voice, style) + ".wav"))
    return {"text": text, "chars": len(text), "credits": 0 if made else C.voice_credits(len(text)), "made": made, "key": key_state()}
def sample(name, text, voice, style, speed):
    n = SU.known(name); p = sample_plan(text, voice, style, speed)
    try: r = V.make(p["text"], voice, " ".join(str(style or "").split())[:200], float(speed or 1.0), skill=n, words=False)
    except V.VoiceStopped as e: return {"ok": False, "stopped": e.plain()}
    return {"ok": True, "file": r["file"], "length": r["length"], "credits": r["credits"], "paid": r["paid"]}

# ---------- the sound check of a run ----------
def sound_check(name, rid):
    """the lines of the sound check of a run: what was measured, in words (nothing here says that the sound is good)"""
    import formats
    if not re.fullmatch(r"\d{4}_\d{6}", str(rid or "")): raise ValueError("there is no such video")
    c = formats.read(SU.known(name), f"runs/{rid}/sound_check.json") or {}
    return {"lines": [FU.plain(x) if isinstance(x, str) else x for x in (c.get("lines") or [])][:40], "faults": c.get("faults") or [], "listen": c.get("listen") or []}

# ---------- over the allowance: "Allow this once" ----------
def _num(t): return float(str(t).replace(",", ""))
def allow_once(name, qid=None):
    """the question 'over the allowance' is answered yes: the allowance is raised by just what that one thing needs, and goes back to what it was when the next piece of work of this skill ends"""
    import formats
    n = SU.known(name); Q = [q for q in formats.queue(n, waiting=True) if q.get("kind") == "question" and (not qid or q.get("id") == qid)]
    if not Q: raise ValueError("nothing over the allowance waits for you")
    q = Q[-1]; text = f"{q.get('why') or ''} {q.get('question') or ''}"; al = R.allowance(n); new = {}
    m = re.search(r"needs ([\d,.]+) MB; the skill uses ([\d,.]+) of its", text)
    if m: new["storage_mb"] = max(al["storage_mb"], _num(m[2]) + _num(m[1]) + 1)
    m = re.search(r"costs ([\d,.]+) credits?; this video has spent ([\d,.]+) credits? of its", text)
    if m and not new: new["credits_per_video"] = max(al["credits_per_video"], _num(m[2]) + _num(m[1]) + 1)
    m = re.search(r"it is (.+?), and the skill allows", text)
    if m and not new:
        for sid, words in R.SOURCES.items():
            if words == m[1]: new["source"] = sid
    if not new: raise ValueError("I cannot tell from the question how much to allow: change the allowance instead")
    if not formats.read(n, "allow_once.json"): formats.write(n, "allow_once.json", {"was": {k: al[k] for k in ("storage_mb", "source", "credits_per_video")}, "when": FU.now()})
    set_allowance(n, new); FU.answer(n, q["id"], "yes", "allowed this once"); return {"allowed": new, "words": {"storage_mb": f"The skill may now use {size_words(new.get('storage_mb', 0))} for this one thing.", "credits_per_video": f"One video may now cost {FU.cwords(new.get('credits_per_video', 0))} this once.", "source": f"This skill may now fetch from: {source_words(new.get('source', '')).lower()}, this once."}[next(iter(new))]}
def restore_once(name):
    """what 'allow this once' raised goes back to what it was"""
    import formats
    try:
        o = formats.read(name, "allow_once.json")
        if o and o.get("was"): R.set_allowance(name, **o["was"])
        if o: os.remove(formats.home(name, "allow_once.json"))
    except Exception as e: print("allow once:", repr(e), flush=True)
