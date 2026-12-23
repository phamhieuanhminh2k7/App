# The code tools of "a screen tutorial" (kind "screen tutorial"): tut_map, tut_walk, tut_draft, tut_film, and the checks tut_path and tut_order.
# Loaded by the last lines of engine/flow_tools.py. First used on 24 December 2026 (research/kinds by skill/screen tutorial/app run).
# An agent writes one order (JSON); the page is filmed and drawn by tool/tutorial.py of that folder, which this file only calls:
#   tut_map    the idea (it names the page: "Page: https://...") -> what stands on the page, with the names an order may use, and a picture
#   tut_path   (check) a first order with only the acts is really walked through on the page; what does not work goes back to the agent
#   tut_walk   the walked path -> after every act: what is new on the page, what is gone; and sheets
#   tut_order  (check) the whole order is walked and measured; every fault goes back to the agent
#   tut_draft  the order -> sheets of four steps each (the press and the end of every step), for a crew's eyes
#   tut_film   the order -> the narrator's voice (once, only through engine/voice.py; without it silent), then the film with the real seconds
# The page an order opens is always the one the owner named: another "start" is put right, another site in "goto" is refused.
import os, re, sys, json, glob, shutil, hashlib, subprocess, urllib.parse
import safe
from flow import Broke, content, clock
from flow_tools import tool, made, CHECKS
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); TOOL = "research/kinds by skill/screen tutorial/tool/tutorial.py"
WORK = os.environ.get("TUTORIAL_HOME") or os.path.join(os.path.expanduser("~"), "kinds-work", "screen tutorial")
VOICE, STYLE, FEWEST, MOST = "Charon", "a calm, friendly teacher, clear and brisk, no selling", 105, 160; MOST_TRIED = 10
QUIET = {"creationflags": getattr(subprocess, "CREATE_NO_WINDOW", 0)}
mark = lambda *x: hashlib.sha1("\n".join(map(str, x)).encode("utf-8")).hexdigest()[:8]

def run(job, *args, seconds=420):
    """tutorial.py from the app's folder -> (its number, what it said); it ends with the job and takes its Chrome with it"""
    p = subprocess.Popen([sys.executable.replace("pythonw.exe", "python.exe"), "-W", "ignore", TOOL, *args], cwd=APP, env={**os.environ, "PYTHONIOENCODING": "utf-8"}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, text=True, encoding="utf-8", errors="replace", **QUIET)
    def kill():
        if p.poll() is None: subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True, **QUIET) if os.name == "nt" else p.kill()
    job.procs.append(kill)
    try: out, _ = p.communicate(timeout=seconds)
    except subprocess.TimeoutExpired: kill(); p.communicate(); raise Broke(f"the page was not walked through in {seconds} seconds")
    finally: job.procs.remove(kill)
    job.check(); return p.returncode, (out or "").strip()
def own(job): d = os.path.join(job.run.folder, "flow", "tutorial"); os.makedirs(d, exist_ok=True); return d
def work(job): return f"app {re.sub(r'[^A-Za-z0-9]+', '-', os.path.basename(job.run.folder)).strip('-')[:30]}"
def idea(job):
    t = "\n".join(job.read(x)["text"] for x in job.reads if job.read(x)["text"].strip()); m = re.search(r"^\s*Page:\s*(\S+)", t, re.M); z = re.search(r"^\s*Stage:\s*(\d+)\s*x\s*(\d+)", t, re.M)
    if not m: raise Broke("the idea does not name its page: a line \"Page: https://...\"", True)
    return m[1], [int(z[1]), int(z[2])] if z else [520, 580]
def page_of(job):
    f = os.path.join(own(job), "page.json"); d = safe.read_json(f)
    if d: return d["page"], d["stage"]
    p, s = idea(job); return p, s
def order_of(job, text):
    """the order out of an answer -> (order or None, what is wrong)"""
    m = re.search(r"```(?:json)?[ \t]*\n(.*?)\n[ \t]*```", text, re.S | re.I); t = m[1] if m else text; a, b = t.find("{"), t.rfind("}")
    if a < 0 or b < a: return None, "there is no order in the answer: one JSON object, from { to }"
    try: O = json.loads(t[a:b + 1])
    except ValueError as e: return None, f"the order is no valid JSON: {e}"
    if not isinstance(O, dict) or not isinstance(O.get("steps"), list) or not all(isinstance(s, dict) for s in O["steps"]): return None, "the order needs \"steps\", a list of {...}"
    page, stage = page_of(job); O["start"] = page; O.setdefault("stage", stage); O.pop("voice", None); site = urllib.parse.urlsplit(page).netloc
    if re.search(r"style|innerHTML|insertAdjacent|outerHTML|\.remove\(|textContent\s*=[^=]|innerText\s*=[^=]", str(O.get("prepare") or "")): return None, "\"prepare\" changes how the page looks. The viewer must see the page as it is: prepare may only press or scroll (a message that is in the way: press its button)"
    for i, s in enumerate(O["steps"], 1):
        if s.get("do") == "goto" and urllib.parse.urlsplit(urllib.parse.urljoin(page, str(s.get("to")))).netloc != site: return None, f"step {i}: goto leaves the given site; stay on {site}"
    return O, ""
def walked(job, O):
    """the order really done on the page, once for the same order -> {ok, wrong, faults, notes, log, dir, file}"""
    n = f"{work(job)} {mark(json.dumps(O, sort_keys=True))}"; f = os.path.join(own(job), n + ".json"); keep = os.path.join(own(job), n + " walked.json"); old = safe.read_json(keep)
    if old and os.path.isdir(old["dir"]): return old
    safe.write_json(f, O); job.tell("Walks through the page"); rel = os.path.relpath(f, APP); code, out = run(job, "try", rel); d = os.path.join(WORK, n).replace("\\", "/")
    if code and re.search(r"Chrome did not start|ERR_|did not finish loading", out): code, out = run(job, "try", rel)      # the net or the PC, not the order: once more
    L = out.splitlines(); wrong = [l for l in L if re.match(r"(ORDER WRONG|FAILED|STOPPED)", l) and "was not filmed to the end" not in l] or ([out[-500:]] if code else [])
    R = {"ok": code == 0, "wrong": wrong, "faults": [l[5:].strip() for l in L if l.startswith("FAULT")], "notes": [l[5:].strip() for l in L if l.startswith("NOTE step")], "done": [l for l in L if re.match(r"step \d+ ok", l)], "dir": d, "file": rel, "log": []}
    if code == 0: R["log"] = [{"do": e["do"], "things": e.get("things", [])} for e in (safe.read_json(f"{d}/quick/film.json") or {}).get("log", [])]
    safe.write_json(keep, R); return R
def told(R):
    if R["ok"]: return []
    return [f"the page was opened and walked until it stopped. Steps that worked: {len(R['done'])}. {x}" for x in R["wrong"]]
def text_of(job, *names):
    for x in job.used:
        if x in names and job.read(x)["text"].strip(): return job.read(x)["text"]
    raise Broke("the order is not among what this step reads", True)

@tool("tut_map", "The page of a tutorial (the idea names it) -> what stands on it, with the names an order may use, and a picture")
def tut_map(job, maker):
    page, stage = idea(job); safe.write_json(os.path.join(own(job), "page.json"), {"page": page, "stage": stage}); f = os.path.join(own(job), f"{work(job)} map.json"); safe.write_json(f, {"title": "map", "start": page, "stage": stage, "steps": [{"say": "Look.", "do": "look"}]}); job.tell("Opens the page")
    code, out = run(job, "map", os.path.relpath(f, APP), seconds=150)
    if code: raise Broke("the page could not be read: " + out[-300:])
    pic = os.path.join(own(job), "page.jpg"); shutil.copyfile(re.search(r"picture: (.+)$", out, re.M)[1].strip(), pic)      # before the next map writes over it
    # what every button does: each is pressed once on a fresh page, so that nobody has to guess what comes after it
    G = safe.read_json(os.path.join(re.search(r"picture: (.+)$", out, re.M)[1].strip().rsplit(os.sep, 1)[0], "map.json")) or {}; T = [t for t in G.get("things", []) if t["clickable"] and not t.get("out") and t["kind"].split(":")[0] in ("button", "label", "summary", "select", "input") and "submit" not in t["kind"]][:MOST_TRIED]; at0 = {t["find"][0] for t in G.get("things", [])}; tried = []
    for k, t in enumerate(T):
        if t["kind"] == "select" or t["kind"].startswith("input:") and t["kind"] not in ("input:checkbox", "input:radio", "input:button"): continue
        job.tell(f"Tries {t['find'][0]}", (k + 1) / (len(T) + 1)); safe.write_json(f, {"title": "map", "start": page, "stage": stage, "steps": [{"say": "Look *here*.", "do": "click", "at": t["find"][0], "see": {"js": "(window.__asked = (window.__asked || 0) + 1) > 1"}, "look": "all"}]}); c2, o2 = run(job, "map", os.path.relpath(f, APP), "1", seconds=150)
        if c2: tried.append(f"{t['find'][0]}: could not be pressed ({o2.splitlines()[0][:160] if o2 else 'no answer'})"); continue
        N = safe.read_json(os.path.join(re.search(r"picture: (.+)$", o2, re.M)[1].strip().rsplit(os.sep, 1)[0], "map.json"))["things"]; new = [t2["find"][0] + (f" [{t2['kind']}]" if t2["clickable"] else "") + (" (below: scroll to it)" if t2.get("out") else "") for t2 in N if t2["find"][0] not in at0]; tried.append(f"after {t['find'][0]}: new: {'; '.join(new)[:3500] or 'nothing with a name'}. Gone: {len(at0 - {t2['find'][0] for t2 in N})} things")
    L = [l for l in out.splitlines() if re.match(r"(CLICK|      )", l)]
    return {**made(job, {"*": content(f"The page {page}, shown {stage[0]} x {stage[1]} large. What stands on it now, by the names an order may use (CLICK = something that can be pressed; x,y and size in the page's pixels):\n" + "\n".join(L[:110]) + "\n\nEVERY BUTTON WAS PRESSED ONCE, each on a fresh page. What came:\n" + "\n".join(tried), [pic])}), "said": f"{len(L)} named things on the page"}
def tut_path(job, out):
    bad = []
    for g, t in out.items():
        if job.run.Q[g]["kind"] != "text": continue
        O, w = order_of(job, t)
        if w: bad.append(w); continue
        bad += told(walked(job, O))
    return bad
CHECKS["tut_path"] = tut_path
def close_ups(job, O, R):
    """for every act that changed the picture: the part that changed, before and after, side by side and large. At the size of a sheet the witness and two judges missed a drawing that had broken"""
    from PIL import Image, ImageChops, ImageDraw
    q = f"{R['dir']}/quick"; L = (safe.read_json(f"{q}/film.json") or {}).get("log", []); out = []
    for i, e in enumerate(L):
        a = e.get("before") or (L[i - 1]["after"] if i else None)
        if not a or O["steps"][i]["do"] in ("scroll", "look", "hover"): continue
        x, y = (Image.open(f"{q}/{p}").convert("RGB") for p in (a, e["after"])); box = ImageChops.difference(x, y).convert("L").point(lambda v: 255 if v > 24 else 0).getbbox()
        if not box: continue
        box = (max(0, box[0] - 30), max(0, box[1] - 30), min(x.width, box[2] + 30), min(x.height, box[3] + 30)); k = min(690 / (box[2] - box[0]), 1200 / (box[3] - box[1]), 2); w, h = max(1, int((box[2] - box[0]) * k)), max(1, int((box[3] - box[1]) * k)); im = Image.new("RGB", (2 * w + 12, h + 30), (30, 30, 30))
        for n, p in enumerate((x, y)): im.paste(p.crop(box).resize((w, h), Image.LANCZOS), (n * (w + 12), 30)); ImageDraw.Draw(im).text((n * (w + 12) + 6, 8), f"act {i + 1}: {'after' if n else 'before'} (only the part that changed)", fill=(255, 230, 0))
        f = os.path.join(own(job), f"path {mark(R['dir'])} act {i + 1:02d} close.png"); im.save(f); out.append(f)
    return out[:8]
@tool("tut_walk", "A path of acts that was walked on the page -> what was new and what was gone after every act, with sheets")
def tut_walk(job, maker):
    O, w = order_of(job, text_of(job, "path"))
    if w: raise Broke(w, True)
    R = walked(job, O); old = set(re.findall(r"^(?:CLICK |      )(.+?)(?:   or .*?)?   \[", "\n".join(job.read(x)["text"] for x in job.used if x == "page_map"), re.M)); out = []
    for s, e in zip(O["steps"], R["log"]):
        now = {t[0] for t in e["things"]}; out.append(f"{len(out) + 1}. {s['do']} {json.dumps(s.get('at') or s.get('keys') or '')} worked. New: {'; '.join(t[0] for t in e['things'] if t[0] not in old)[:900] or 'nothing with a name'}. Gone: {'; '.join(sorted(old - now))[:300] or 'nothing'}"); old = now
    if not R["ok"]: out.append("IT DID NOT GO TO THE END: " + " ".join(R["wrong"]) + f" Only the first {len(R['done'])} steps are safe.")
    files = [shutil.copyfile(x, os.path.join(own(job), f"path {mark(R['dir'])} {os.path.basename(x)}")) for x in sorted(glob.glob(R["dir"] + "/steps *.png"))] + close_ups(job, O, R) if R["ok"] else []
    return {**made(job, {"*": content("The path was really walked on the page. After every act:\n" + "\n".join(out), files)}), "said": f"{len(R['done'])} of {len(O['steps'])} acts worked"}
def words(O): return sum(len(re.sub(r"[*^]", "", str(x)).split()) for x in [(O.get("open") or {}).get("say", ""), (O.get("end") or {}).get("say", "")] + [s.get("say", "") for s in O["steps"]])
def tut_order(job, out):
    """every fault of the walked order goes back; the length and the seconds are those of the estimated words, so little ones are left"""
    bad = []
    for g, t in out.items():
        if job.run.Q[g]["kind"] != "text": continue
        O, w = order_of(job, t)
        if w: bad.append(w); continue
        n = words(O)
        if not FEWEST <= n <= MOST: bad.append(f"the lines have {n} words, counted by code; they must have {FEWEST} to {MOST}")
        if not O.get("open"): bad.append("the order has no \"open\"")
        R = walked(job, O); bad += told(R) + [f"measured: {x}" for x in R["faults"]]
        if bad and R["notes"]: bad.append("only look whether you mean the right one: " + " / ".join(R["notes"][:6]))
    return bad[:20]
CHECKS["tut_order"] = tut_order
@tool("tut_draft", "The order of a tutorial -> it is walked on the page, and sheets of four steps each show the press and the end of every step")
def tut_draft(job, maker):
    O, w = order_of(job, text_of(job, "order"))
    if w: raise Broke(w, True)
    R = walked(job, O)
    if not R["ok"]: raise Broke("the order cannot be filmed: " + " ".join(R["wrong"])[:400], True)
    files = []
    for x in sorted(glob.glob(R["dir"] + "/steps *.png")): files.append(shutil.copyfile(x, os.path.join(own(job), f"draft {mark(open(x, 'rb').read())} {os.path.basename(x)}")))
    say = "\n".join(f"step {i}: \"{re.sub(r'[*^]', '', s['say'])}\" ({s['do']} {json.dumps(s.get('at') or s.get('keys') or '', ensure_ascii=False)}" + "".join(f"; a box round {json.dumps(m.get('at'), ensure_ascii=False)}" + (f" with the label \"{m['label']}\"" if m.get("label") else "") + (f" on the word \"{m['on']}\"" if m.get("on") else "") for m in s.get("marks", [])) + ")" for i, s in enumerate(O["steps"], 1))
    return {**made(job, {"*": content(f"Title: {O.get('title')}\nFirst line, over the end of step {(O.get('open') or {}).get('show', 'last')}: \"{(O.get('open') or {}).get('say', '')}\"\n{say}\n\nMeasured by code: " + ("; ".join(R["faults"]) or "no fault"), files)}), "said": f"{len(files)} sheets, {len(R['faults'])} faults by the numbers"}
def speak(job, text):
    """the voice of these words, once -> (its file for tutorial.py is written, what is told)"""
    import voice as V
    from flow import Stopped, Paused
    out = os.path.join(WORK, "voices", hashlib.md5(text.encode()).hexdigest()[:12] + ".json"); no = os.path.join(own(job), f"no voice {mark(text)}.json")
    if os.path.isfile(out): return "with the narrator's voice (it was there already)"
    if os.path.isfile(no) and not job.again: return "SILENT: " + safe.read_json(no)["why"]
    def none(why): safe.write_json(no, {"why": why}); return "SILENT, the seconds are estimated: " + why
    svc = V.service(); cached = os.path.isfile(os.path.join(V.CACHE, V._hash(svc, text, VOICE, STYLE) + ".wav"))
    if not cached: job.room(svc.price(len(text)), "google_voice")
    job.check(); job.tell("The narrator speaks")
    try: r = V.make(text, VOICE, STYLE, 1.0, "google", None, job.run.name, words=False)      # one call, no second try
    except V.VoiceStopped as e: return none(e.plain()["words"])
    job.spend(r["dollars"], "google_voice"); job.tell("Finds every word in the voice")
    try: r = {**V.make(text, VOICE, STYLE, 1.0, "google", None, job.run.name), "dollars": r["dollars"]}
    except (Stopped, Paused): raise
    except Exception as e: return none(f"the voice is there, but its words could not be timed ({type(e).__name__})")
    n = len(text.split()); shy = r.get("not_heard") or []
    if len(r["words"]) != n or len(shy) > .2 * n: return none(f"the voice is there, but {len(r['words'])} words were found for {n}, {len(shy)} of them not heard")
    os.makedirs(os.path.dirname(out), exist_ok=True); safe.write_json(out, {"text": text, **{k: r.get(k) for k in ("file", "length", "words", "not_heard", "voice", "model", "credits")}}); return f"with the narrator's voice ({n / r['length'] * 60:.0f} words a minute; not heard back clearly: {len(shy)})"
@tool("tut_film", "The order of a tutorial -> the narrator's voice, once, and the finished film (1080 x 1920) with the real seconds of the words")
def tut_film(job, maker):
    O, w = order_of(job, text_of(job, "order"))
    if w: raise Broke(w, True)
    say = [(O.get("open") or {}).get("say", "")] + [s["say"] for s in O["steps"]] + [(O.get("end") or {}).get("say", "")]; text = " ".join(" ".join(x.replace("\\*", "\u2217").replace("*", "").replace("\u2217", "*").split()) for x in (re.sub(r"(^|\s)\^", r"\1", t) for t in say) if x).strip(); sound = speak(job, text)
    n = f"{work(job)} film {mark(json.dumps(O, sort_keys=True), sound[:6])}"; f = os.path.join(own(job), n + ".json"); mp4 = os.path.join(own(job), n + ".mp4"); safe.write_json(f, O); job.tell("Films the page and draws the film", 0.3)
    code, out = run(job, "make", os.path.relpath(f, APP), os.path.relpath(mp4, APP), seconds=2400)
    if code or not os.path.isfile(mp4): raise Broke("the film could not be made: " + out[-400:])
    long = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4], capture_output=True, text=True, timeout=60, **QUIET).stdout.strip() or 0); F = [l[5:].strip() for l in out.splitlines() if l.startswith("FAULT")]; got = "with the voice" in out
    if sound.startswith("with") and not got: F.append("the voice is there but was not laid in: its words and the order's differ")
    return {**made(job, {"video": content(f"{clock(long)}, {sound}, with captions", [mp4]), "*": content(f"{clock(long)} ({long:.1f} s), 1080 x 1920, {sound}. Nobody has watched it move or listened to it.\nFAULTS BY THE NUMBERS THAT ARE STILL IN IT\n" + ("\n".join("- " + x for x in F) or "- none"), [])}), "said": f"{long:.1f} s, {sound}; {len(F)} faults by the numbers are left"}
