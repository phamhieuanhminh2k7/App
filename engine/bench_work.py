# What the boxes of engine/flow_tools_bench.py do. The workbench itself (the tools the agent calls) is engine/bench.py.
import collections, glob, json, os, re, shutil, threading, time
import bench as B, safe, programs
from flow import Broke, content
APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TURNS = 1500
def given(job):
    """what it works on, from the things it reads: a film, and the folder in which the app watched it"""
    t = "\n".join(job.read(x)["text"] for x in job.used); at = lambda p: os.path.abspath(p if os.path.isabs(p) else os.path.join(APP, p)); film = re.search(r"^film: *(.+)$", t, re.M); watched = re.search(r"^watched: *(.+)$", t, re.M)
    if not film or not os.path.isfile(at(film[1].strip())): raise Broke("the reference is named by a line 'film: <the file>'", True)
    w = at(watched[1].strip()) if watched else ""; c = safe.read_json(os.path.join(w, "code.json"), {}); info = c.get("info") or {}
    if not info.get("seconds") or not os.path.isfile(os.path.join(w, "words.json")): raise Broke("the app has not watched this film yet (the line 'watched: <its folder>')", True)
    return {"video": at(film[1].strip()), "words": os.path.join(w, "words.json"), "seconds": info["seconds"], "fps": info["fps"]}
def ledger(d):
    """the tokens of every message, laid to the kind of work that its next log entry names -> (rows by kind, sums)"""
    M, L, C = B.lines(d, "messages.jsonl"), B.lines(d, "log.jsonl"), B.lines(d, "calls.jsonl"); K, whole = {}, collections.Counter(); was = {}
    kind = lambda t: next((x["kind"].strip().lower() for x in L if x["t"] >= t), "after the last entry")
    for x in L: K.setdefault(x["kind"].strip().lower(), collections.Counter())["entries"] += 1
    for m in M:
        o = was.get(m["talk"], {}); D = {k: max(0, m[k] - o.get(k, 0)) for k in ("new", "read", "out", "worth")}; was[m["talk"]] = m; c = K.setdefault(kind(m["t"]), collections.Counter()); c.update(D); c["messages"] += 1; whole.update(D); whole["messages"] += 1
    for x in C: c = K.setdefault(kind(x["t"]), collections.Counter()); c["calls"] += 1; c["pictures"] += x["pictures"]; whole["calls"] += 1; whole["pictures"] += x["pictures"]
    return K, whole
def told(d):
    K, S = ledger(d); row = lambda n, c: f"| {n} | {c['entries']} | {c['messages']} | {c['calls']} | {c['pictures']} | {c['new']:,.0f} | {c['read']:,.0f} | {c['out']:,.0f} | {c['worth'] * 1000:,.0f} |"; S["entries"] = len(B.lines(d, "log.jsonl"))
    T = collections.Counter(x["tool"] for x in B.lines(d, "calls.jsonl"))
    return "| Kind of work (the log's words) | Log entries | Messages | Tool calls | Pictures seen | Tokens in, new | Tokens in, read again | Tokens out | Credits |\n|---|---|---|---|---|---|---|---|---|\n" + "\n".join(row(n, c) for n, c in sorted(K.items(), key=lambda x: -x[1]["worth"])) + "\n" + row("All", S) + "\nTool calls: " + ", ".join(f"{k} {n}" for k, n in T.most_common())
def whole(d):
    """is every picture of the page, as it is now, filmed?"""
    S = safe.read_json(os.path.join(d, "bench.json"), {}); n = int(S["seconds"] * S["fps"])
    try: return len(glob.glob(os.path.join(glob.escape(d), "frames", B.state(d), "green", "f*.jpg"))) >= n
    except B.No: return False
def hands(job, maker, d, names, turns=TURNS):
    """the agent at its bench d: every message is kept with its tokens, and a long tool does not count as a stuck agent -> (the talk, over: set it when the work is done)"""
    talk = f"{time.time():.0f}"; w = maker.worker(job, names, turns=turns); old = w.heard
    def heard(o):
        old(o)
        if o.get("type") == "assistant":
            c = o["message"].get("content", []); B.line(d, "messages.jsonl", {"at": time.strftime("%H:%M:%S"), "t": round(time.time(), 1), "talk": talk, "model": o["message"].get("model"), "does": [x["name"].split("__")[-1] for x in c if x.get("type") == "tool_use"], "says": " ".join(x["text"] for x in c if x.get("type") == "text")[:2000], **w.use, "worth": round(w.worth, 5)})
        elif o.get("type") == "system" and o.get("subtype") not in ("init", "status"): B.line(d, "events.jsonl", {"at": time.strftime("%H:%M:%S"), "what": o.get("subtype"), "more": json.dumps(o, ensure_ascii=False)[:600]})
    w.heard = heard; over = threading.Event()
    def alive():
        """an agent whose tool is at work is not stuck, however long it takes: the app ends who says nothing for ten minutes"""
        while not over.wait(15):
            b = safe.read_json(os.path.join(d, "busy.json"))
            if b and time.time() - b["t"] < 3000 and isinstance(getattr(w, "asked", 0), (int, float)) and w.asked: w.asked = time.time()
    threading.Thread(target=alive, daemon=True).start()
    return w, over
END = "\n\nWhen you judge that it is done, answer in at most ten short lines: what stands, where it is as good as the reference and where it is not, and the seconds that are weakest."
def work(job, maker):
    import flow_work as FW
    run, a = job.run, job.agent; d = B.home(run.name); os.makedirs(os.path.join(d, "page"), exist_ok=True); safe.write_json(os.path.join(d, "bench.json"), given(job)); begun = bool(B.page_files(d) or B.lines(d, "log.jsonl"))
    text = FW.own_things(a) + [FW.told(run.Q[x], job.read(x)) for x in job.used]
    if begun: text.append("YOU HAVE WORKED ON THIS BEFORE. Your page's folder and your log are as you left them (files, read, and log with read: true). " + ("Keep your work; change what the note touches." if job.notes else "You were broken off in the middle: go on from there, and begin nothing anew that stands."))
    if job.notes: text.append("THE USER'S NOTE\n" + "\n".join(f"- " + (f"at {x['at']} s: " if x.get("at") is not None else "") + x["text"] for x in job.notes))
    text.append(f"YOUR JOB NOW: {'; '.join(job.step['works']) or 'the whole picture'}." + END); w, over = hands(job, maker, d, B.NAMES)
    try:
        said = maker.talk(job, w, "\n\n".join(text))
        for _ in range(4):
            lack = []
            if not whole(d): lack.append("the page as it stands now is not filmed whole: call film for the whole length, and look at what came out, before you say that it is done")
            if not B.lines(d, "log.jsonl"): lack.append("the production record is empty")
            if not lack: break
            said = maker.talk(job, w, "Not yet: " + "; and ".join(lack) + "." + END)
        safe.write_text(os.path.join(d, "last words.md"), said)
        kinds = maker.talk(job, w, "The picture is done. Last, a short production description of this film for a team that will make the next ones: the sorts of work it took. For each sort: what goes in, what comes out, which other sort has to be finished before it, "
                           "how the result is checked and what the usual faults were, how often it was done and how many tokens it took as far as the count below shows, and whether code can do it. Name also what has to stay the same through the whole film. Change nothing any more, call no tool.\n\nCOUNTED BY THE APP (every message is laid to the sort that the next entry of the record names, so the borders are rough)\n" + told(d))
        safe.write_text(os.path.join(d, "kinds of work.md"), kinds + "\n\n" + told(d))
    finally: over.set(); w.close()
    out = {}
    for g in job.gives:
        n = (run.Q[g]["name"] + g).lower(); out[g] = content(kinds + "\n\nCounted by the app\n" + told(d)) if "kind" in n else content(B.log_text(d)) if "log" in n else content(f"{said}\n\nThe page lies in {os.path.relpath(d, APP)}, state {B.state(d)}:\n" + "\n".join(B.page_files(d)[:200]), [], {"home": d, "state": B.state(d)})
    return {**out, "said": said}
def film(job, maker):
    from PIL import Image
    d = B.home(job.run.name); S = safe.read_json(os.path.join(d, "bench.json"), {}); fps, n = S["fps"], int(S["seconds"] * S["fps"]); F = list(range(n)); f = os.path.join(d, "films"); os.makedirs(f, exist_ok=True); v = len(glob.glob(os.path.join(glob.escape(f), "film v*[0-9].mp4"))) + 1; out = {}
    with safe.heavy("filming a page", sort="stills"):
        for who, name in (("green", ""), ("black", " black")):
            job.tell("Films every picture" if who == "green" else "The same with a black place"); P = {}
            for k in range(0, n, 240): P.update(B.mine(d, F[k:k + 240], who)[0]); job.check()
            out[who] = os.path.join(f, f"film v{v}{name}.mp4"); q = os.path.dirname(P[0])
            r = programs.run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-framerate", f"{fps:g}", "-i", os.path.join(q, "f%05d.jpg"), "-i", S["video"], "-map", "0:v", "-map", "1:a?", "-c:a", "copy", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-crf", "16", "-preset", "medium", "-threads", "6", "-movflags", "+faststart", out[who]], 1200, "the film")
            if r.returncode: raise Broke("the film could not be joined: " + r.stderr[-300:])
        both = os.path.join(f, f"both v{v}, the original above.mp4"); job.tell("Lays both above each other"); r = programs.run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-i", S["video"], "-i", out["green"], "-filter_complex", "[0:v]scale=1280:720,setsar=1[a];[1:v]scale=1280:720,setsar=1[b];[a][b]vstack=inputs=2[v]", "-map", "[v]", "-map", "0:a?", "-c:a", "copy", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "veryfast", "-threads", "6", both], 1200, "both films")
        if r.returncode: raise Broke("both films could not be joined: " + r.stderr[-300:])
    job.tell("Lays the pictures beside each other"); T = [min(n - 1, round((s + .5) * fps)) for s in range(int(S["seconds"]) + 1) if (s + .5) * fps < n]; R = B.ref_pictures(d, T); sheets = []; mine = lambda x: os.path.join(d, "frames", B.state(d), "green", f"f{x + 1:05d}.jpg")
    for k in range(0, len(T), 20):
        L = T[k:k + 20]; rows = []
        for i in range(0, len(L), 5): rows += [[(R[x], f"original {x / fps:.1f} s") for x in L[i:i + 5]], [(mine(x), f"remake {x / fps:.1f} s") for x in L[i:i + 5]]]
        g = os.path.join(f, f"side by side v{v}, part {k // 20 + 1}.jpg"); B.board(rows, 5, 480).save(g, quality=88); sheets.append(g)
    bad = B.seen_by_code({x: mine(x) for x in F}, safe.read_json(os.path.join(d, "frames", B.state(d), "letters.json"), []) or [], fps); safe.write_json(os.path.join(f, f"seen by code v{v}.json"), bad); res = {}
    for g in job.gives:
        k = job.run.Q[g]["kind"]; res[g] = content(f"Version {v}: {n / fps:.1f} s, with the reference's own sound, untouched. First with a green place for the person, then with a black one, then the original above the remake.", [out["green"], out["black"], both], {"film": out["green"], "version": v}) if k == "video" else content("One pair for every second: the original above, the remake below.", sheets) if k == "list" else content("What code saw in every picture (it does not know what is meant):\n" + ("\n".join("- " + b for b in bad) or "- nothing"))
    return {**res, "said": f"Version {v}: {n / fps:.1f} s"}
