# Sound in a skill: the `sound` part of a .skill file, and what the runner does with it (tools/skill_run.py).
#   "sound": {
#     "voice":   {"service": "google", "writer": "haiku" | null (code), "say": "text",          <- the beat field that is spoken
#                 "kinds": {"line": "narrator", "step": "narrator", "card": ["chat_1", "chat_2", "chat_3"]},   <- a role, or roles taken in turn
#                 "roles": {"narrator": {"voice": "Charon", "style": "calm, clear, curious", "speed": 1.0}, ...},
#                 "timing": "voice" (the beats move to the measured words) | "beats" (the voice is laid on the beats as they are), "tail": 1.2},
#     "music":   {"tag": "music_bed", "loudness": "voice - 18", "duck": {"by": 10}, "fade_in": 0.8, "fade_out": 1.5, "silent": ["end"]},
#     "effects": {"card": {"tag": "hit", "at": "start", "loudness": "voice - 4"}, ...},       <- by kind of beat: a tag of the resources
#     "provides": {"hit_deep": "hit", "react_shock": "shock"},   <- names the skill's own pieces use, filled from the resources by tag
#     "targets": {"lufs": -14, "voice_over_music": 12}, "final_loudness": -14}
# Nothing heard is made here: voices come from the voice service, music and effects from the skill's resources (real files).
import os, sys, re, json, itertools
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
import voice as V, resources as R

DEFAULT = {"voice": None, "music": None, "effects": {}, "targets": {}}
def part(d): return {**DEFAULT, **((d or {}).get("sound") or {})}

def check_part(s):
    """the sound part's shape -> [problems in plain words]"""
    out = []; v = s.get("voice")
    if v is not None:
        if not isinstance(v, dict): return ["sound.voice must be an object"]
        if v.get("service", "google") not in V.SERVICES: out.append(f"sound.voice.service '{v.get('service')}' is not a voice service of the app ({', '.join(V.SERVICES)})")
        for k, r in (v.get("roles") or {}).items():
            vn = r if isinstance(r, str) else (r or {}).get("voice")
            if vn not in V.Google.VOICES: out.append(f"the role '{k}' uses '{vn}', which is not a stock voice")
        for k, r in (v.get("kinds") or {}).items():
            for x in (r if isinstance(r, list) else [r]):
                if x not in (v.get("roles") or {}): out.append(f"the beat kind '{k}' is said by '{x}', which is not one of the roles")
    for k, e in (s.get("effects") or {}).items():
        if not isinstance(e, dict) or not e.get("tag"): out.append(f"the effect on '{k}' needs a tag of the resources")
    m = s.get("music")
    if m is not None and (not isinstance(m, dict) or not m.get("tag")): out.append("sound.music needs a tag of the resources")
    return out

def lines(d, edl):
    """[(role, words, beat index)] in order: the words the voice says"""
    v = part(d).get("voice") or {}; say = v.get("say", "text"); kinds = v.get("kinds") or {}; turns = {}; out = []
    for k, b in enumerate(edl.get("beats") or []):
        r = kinds.get(b.get("kind"))
        if not r: continue
        words = " ".join(str(b.get(say) or "").replace("\\n", " ").split())
        if not re.search(r"[A-Za-z0-9]", words): continue
        if isinstance(r, list): turns.setdefault(b.get("kind"), itertools.cycle(r)); r = next(turns[b.get("kind")])
        out.append((r, words, k))
    return out

def make_voice(d, name, edl, folder, video_key=None, svc=None, model=None):
    """the voice file written (writer agent + code check), every block made by the service and measured.
    -> {"file_text", "made": make_file result, "lines", "dollars_writer", "problems"}"""
    v = part(d)["voice"]; L = lines(d, edl)
    if not v or not L: return None
    roles = v.get("roles") or {"narrator": {"voice": "Charon"}}
    text, w, bad = V.write_file([(r, t) for r, t, _ in L], roles, title=d.get("title", name), model=v.get("writer", "haiku") if model is None else model, what=f"skill {name}: voice file")
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "voice.md"), "w", encoding="utf-8") as f: f.write(text)
    made = V.make_file(text, os.path.join(folder, "takes"), roles, svc or v.get("service", "google"), skill=name, video=video_key)
    return {"file_text": text, "made": made, "lines": L, "dollars_writer": w, "problems": bad}

def retime(d, edl, res):
    """the picture hangs on the measured words: each spoken beat starts where its first word is said; a beat between keeps its
    distance to the spoken beat before it (never past the next one); the video ends `tail` s after the last word. -> new edl"""
    v = part(d)["voice"] or {}; key = (d.get("timing") or {}).get("start")
    if not res or res["made"]["state"] != "done" or (key and v.get("timing", "voice") != "voice"): return edl     # beats with their own starts keep them
    edl = json.loads(json.dumps(edl)); B = edl["beats"]
    blocks = res["made"]["blocks"]; spoken = line_times(res)
    if key:                                                    # beats carry their own start (text explainer: `a`)
        old = [float(b.get(key) or 0) for b in B]; new = list(old); last_o, last_n = 0.0, 0.0
        for k in range(len(B)):
            if k in spoken: new[k] = spoken[k]["s"]; last_o, last_n = old[k], new[k]
            else: new[k] = round(last_n + max(0.0, old[k] - last_o), 3)
        for k in range(1, len(B)): new[k] = max(new[k], new[k - 1] + 0.05)
        for k, b in enumerate(B): b[key] = new[k]
        edl["total"] = round(max(new[-1] + 0.8 if new else 0, res["made"]["end"] + float(v.get("tail", 1.2))), 2)
    else:                                                      # beats carry their length (`dur`): a spoken beat lasts as long as its line and its gap
        L = (d.get("timing") or {}).get("length", "dur")
        for k, b in enumerate(B):
            if k in spoken:
                b[L] = round(max(float(b.get(L) or 0), spoken[k]["e"] - spoken[k]["s"] + 0.25), 2)
    return edl

def line_times(res):
    """each spoken line (by its beat index) -> {"s", "e", "block"}: found by the order of the words, since the code check made sure
    every word of every line is said once and in order (the writer may put several lines in one block)"""
    W = [w for b in res["made"]["blocks"] for w in b.get("words") or []]; owner = [i for i, b in enumerate(res["made"]["blocks"]) for _ in b.get("words") or []]
    out, n = {}, 0
    for role, words, k in res["lines"]:
        c = len(V.spoken_words(words).split())
        if c and n < len(W): out[k] = {"s": W[n]["s"], "e": W[min(n + c, len(W)) - 1]["e"], "block": owner[n]}
        n += c
    return out

def place_voice_on_beats(d, edl, TD, res):
    """with timing 'beats' (or beats that carry a length): every take starts at the beat of its first line -> [(block, start)]"""
    lt = line_times(res); first = {}
    for role, words, k in res["lines"]:
        if k in lt: first.setdefault(lt[k]["block"], k)
    B = res["made"]["blocks"]; out, free = [], 0.0
    for i, k in sorted(first.items()):                       # never two voices at once: a take waits for the one before it
        at = round(max(TD[k][0] + 0.05, free), 3); out.append((B[i], at)); free = at + B[i]["length"] + 0.05
    return out

def calls(d, name, edl, TD, total, res, video_key=None):
    """the edit calls of the sound: voice takes on the voice track, the music bed under them (ducked), effects on their beats.
    -> (calls, files they bring in, notes)"""
    s = part(d); out, files, notes = [], [], []
    if res and res["made"]["blocks"]:
        key = (d.get("timing") or {}).get("start"); starts = [(b, b["start"]) for b in res["made"]["blocks"]] if key and (s["voice"] or {}).get("timing", "voice") == "voice" else place_voice_on_beats(d, edl, TD, res)
        for n, (b, at) in enumerate(starts, 1):
            rid = f"vo_{n:02d}"; files.append(b["file"])
            out.append({"do": "bring_in", "id": rid, "file": b["file"], "type": "voice", "text": V.spoken_words(b["say"])})
            out.append({"do": "add", "to": "voice", "kind": "voice", "id": f"line_{n:02d}", "resource": rid, "start": round(at, 3), **({"loudness": f"voice + {b['loud']}"} if b.get("loud") else {})})
    m = s.get("music")
    if m:
        got = R.items("skill", name, "music", [m["tag"]]) or R.items("skill", name, "music")
        if not got: notes.append(f"no music with the tag '{m['tag']}' in the resources: the video has none")
        else:
            x = got[0]; files.append(x["path"]); end = total
            for sil in m.get("silent") or []:
                if sil == "end": end = max(1.0, total - 1.5)
            length = min(end, float(x.get("length") or end))
            out.append({"do": "bring_in", "id": "music_bed", "file": x["path"], "type": "music"})
            out.append({"do": "add", "to": "music", "kind": "music", "id": "music_1", "resource": "music_bed", "start": 0, "length": round(length, 2), "source": {"from": 0},
                        "loudness": m.get("loudness", "voice - 18"), "fade_in": m.get("fade_in", 0.8), "fade_out": m.get("fade_out", 1.5), **({"duck": m.get("duck", True)} if res else {})})
            if length < end - 0.5: notes.append(f"the music is {length:.1f} s long; the video {end:.1f} s: it stops early")
    hits = []
    for kind, e in (s.get("effects") or {}).items():
        pool = R.items("skill", name, "sound", [e["tag"]])
        if not pool: notes.append(f"no sound with the tag '{e['tag']}' in the resources: the '{kind}' beats have no effect"); continue
        cyc = itertools.cycle(pool); n = 0
        for k, b in enumerate(edl.get("beats") or []):
            if b.get("kind") != kind: continue
            x = next(cyc); rid = f"fx_{x['id']}"[:40]
            if x["path"] not in files: files.append(x["path"]); out.append({"do": "bring_in", "id": rid, "file": x["path"], "type": "sound"})
            n += 1; at = round(TD[k][0] + float(e.get("offset", 0)), 3)
            out.append({"do": "add", "to": "sounds", "kind": "sound", "id": f"fx_{kind}_{n:02d}", "resource": rid, "start": at, "loudness": e.get("loudness", "voice - 4")})
            hits.append((at, f"fx_{kind}_{n:02d}"))
    # each resource brought in once
    seen, uniq = set(), []
    for c in out:
        if c["do"] == "bring_in":
            if c["id"] in seen: continue
            seen.add(c["id"])
        uniq.append(c)
    bring = [c for c in uniq if c["do"] == "bring_in"]; rest = [c for c in uniq if c["do"] != "bring_in"]
    if s.get("final_loudness") is not None: rest.append({"do": "set", "items": "video", "final_loudness": s["final_loudness"]})
    return bring + rest, files, notes, hits

def provided_files(d, name, folder):
    """the files the skill's own pieces name (`provides`), made from its resources by tag: copies named as the pieces expect -> [paths]"""
    import shutil; out = []; used = {}
    for rid, tag in ((part(d).get("provides") or {}).items()):
        pool = [x for x in R.items("skill", name) if tag in (x.get("tags") or []) and x["kind"] in ("sound", "clip", "picture", "music")]
        if not pool: continue
        x = pool[used.get(tag, 0) % len(pool)]; used[tag] = used.get(tag, 0) + 1
        os.makedirs(folder, exist_ok=True); dest = os.path.join(folder, rid + os.path.splitext(x["path"])[1])
        if not os.path.isfile(dest): shutil.copy2(x["path"], dest)
        out.append(dest.replace("\\", "/"))
    return out

def needs(d, name):
    """the resources the sound part names that the skill does not have yet -> [(kind, tag, line)]"""
    s = part(d); out = []
    m = s.get("music")
    if m and not R.items("skill", name, "music", [m["tag"]]): out.append(("music", m["tag"], m.get("what") or f"a music bed ({m['tag']}) to lie under the voice"))
    for kind, e in (s.get("effects") or {}).items():
        if not R.items("skill", name, "sound", [e["tag"]]): out.append(("sound", e["tag"], e.get("what") or f"a {e['tag']} sound on each {kind} beat"))
    for tag, w in (s.get("wants") or {}).items():                 # what `provides` names: {tag: {"kind": "clip", "what": "..."}}
        if not [x for x in R.items("skill", name, w.get("kind")) if tag in (x.get("tags") or [])]: out.append((w.get("kind", "sound"), tag, w.get("what") or tag))
    return out

def fetch_missing(d, name, model="haiku", n_effects=2):
    """the finder fetches what the sound part needs and the resources lack (within the allowance) -> [fetch results]"""
    import finder
    out = []
    for kind, tag, line in needs(d, name):
        n = int(((part(d).get("wants") or {}).get(tag) or {}).get("n") or (n_effects if kind == "sound" else 1))
        try: r = finder.fetch(line, kind, n, skill=name, tags=[tag], model=model)
        except Exception as e: r = {"got": [], "refused": [], "problems": [f"{type(e).__name__}: {str(e)[:150]}"]}
        out.append({"kind": kind, "tag": tag, "line": line, "got": [x["id"] for x in r["got"]], "refused": r.get("refused"), "problems": r.get("problems"), "credits": r.get("credits", 0), "mb": r.get("mb", 0)})
    return out

def after(d, name, project, video_file, res, hits, ask=True, transcribe=True):
    """the sound check of the finished video; faults whose fix is a number come back as repair calls; what only ears can judge goes to the
    skill's waiting list as kind 'listen'. -> the check's report"""
    import sound
    script = " ".join(V.spoken_words(b["say"]) for b in res["made"]["blocks"]) if res and res["made"]["blocks"] else None
    rep = sound.check(project, video_file, script, part(d).get("targets"), hits or None, transcribe=transcribe)
    if ask:
        for x in rep["listen"]:
            q = R.ask_owner(name, x["question"], why="only ears can judge this; the measurements are in the run's sound_check.json", kind="listen", moments=[x["at"]],
                            videos=[{"label": "A", "path": video_file}], choices=["fine", "notes"])
            x["queue"] = q.get("id") if isinstance(q, dict) else None
    return rep

def badness(rep):
    """a sound check's measured faults as a number to compare (lower is better): faults with a number fix, words lost, loudness off its aim"""
    M = rep.get("measured") or {}; n = sum(1 for f in rep.get("faults") or [] if f.get("fix") == "number")
    return (n, M.get("words_lost") or 0, round(sum(abs(float(x.get("by", 0))) for x in rep.get("repairs") or [] if x.get("do") == "move"), 3))
def better(after_, before):
    """is the repaired video measured better than before (never 'good': only better by these numbers)"""
    return badness(after_) < badness(before)
