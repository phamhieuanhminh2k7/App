# What the boxes of engine/flow_tools_piece.py do (28 December 2026, research/inside the app/who tells whom). Read from the disk each time.
#   alone     step 1: one agent makes the whole piece at its workbench (engine/bench_piece.py), then hands down what it learnt
#   film      code: films the page of a bench, lays the reference's own sound under it, and both above each other
import glob, json, os, re, shutil, threading, time
import bench as B, bench_piece as P, bench_work as W, record, safe, programs
from flow import Broke, content
APP = B.APP; HERE = os.path.dirname(os.path.abspath(__file__)); KIND = os.path.join(HERE, "kinds", "piece"); NIGHT = os.path.join(B.places.STATE, "night28")
def text_of(f):
    with open(f, encoding="utf-8") as h: return h.read()
PIECE = {"video": os.path.join(NIGHT, "ref", "piece.mp4"), "words": os.path.join(NIGHT, "ref", "words.json"), "seconds": 24.9, "fps": 30, "w": 1280, "h": 720}
def told_material():
    M = P.materials(); return (f"All lies at {M['place']} (use that address in the page).\nClips, picture by picture (30 a second, JPG, 1280 x 720): frames/<clip>/f00001.jpg ... The clips:\n" + "\n".join(f"- {c}: {x['seconds']} s. {x['about']}" for c, x in M["clips"].items())
        + "\nThe man at the microphone without his background (PNG, see-through, same size and place as in his clip): man_cut/f00001.png to f00510.png (its first 17 seconds; draft edges, finer ones take their place by themselves).\nOutline figures, black, SVG: silhouettes/" + ", ".join(M["silhouettes"]) + "\nLetters (TTF): fonts/<name>.ttf: " + "; ".join(f"{k} = {v}" for k, v in M["fonts"].items()))
def bench_of(job):
    d = B.home(job.run.name); os.makedirs(os.path.join(d, "page"), exist_ok=True); safe.write_json(os.path.join(d, "bench.json"), PIECE); return d
def alone(job, maker):
    import flow_work as FW
    d = bench_of(job); begun = bool(B.page_files(d) or B.lines(d, "log.jsonl")); down = os.path.join(d, "page", "handed down"); final = os.path.join(d, "handed down")
    text = FW.own_things(job.agent) + [FW.told(job.run.Q[x], job.read(x)) for x in job.used] + ["THE MATERIAL\n" + told_material()]
    if begun: text.append("YOU HAVE WORKED ON THIS BEFORE. Your page's folder is as you left it: go on from there, and begin nothing anew that stands.")
    if job.notes: text.append("THE USER'S NOTE\n" + "\n".join("- " + x["text"] for x in job.notes))
    text.append("YOUR JOB NOW: make the whole piece." + "\n\nWhen it is done, answer in at most ten short lines: what stands, what is weakest and at which seconds."); w, over = W.hands(job, maker, d, P.NAMES, 220)
    try:
        said = maker.talk(job, w, "\n\n".join(text))
        for _ in range(3):
            lack = (["the page as it stands now is not filmed whole: call film for the whole length and look at what came out"] if not W.whole(d) else []) + (["the decision log is empty"] if not B.lines(d, "log.jsonl") else [])
            if not lack: break
            said = maker.talk(job, w, "Not yet: " + "; and ".join(lack) + ".")
        safe.write_text(os.path.join(d, "last words.md"), said); shutil.copytree(os.path.join(d, "page"), os.path.join(d, "page as finished"), dirs_exist_ok=True, ignore=shutil.ignore_patterns("handed down"))
        if any("hand down: no" in job.read(x)["text"] for x in job.used): return {**{g: content(B.log_text(d)) if "log" in g else content("Not asked for in this film.") if "down" in g else content(f"{said}\n\nThe page: {os.path.relpath(d, APP)}, state {B.state(d)}", [], {"home": d}) for g in job.gives}, "said": said}
        works = maker.talk(job, w, text_of(os.path.join(KIND, "hand down.md")))
        for _ in range(3):
            lack = [f for f in ("works.json", "kit.js", "kit.md", "style.md") if not os.path.isfile(os.path.join(down, f))]
            L = safe.read_json(os.path.join(down, "works.json"), None) if not lack else None
            if not lack and not (isinstance(L, list) and L): lack = ["works.json is not a JSON list"]
            if L: lack += [f"{x.get('id')}.md" for x in L if not os.path.isfile(os.path.join(down, f"{x.get('id')}.md"))]
            if not lack: lack = kit_faults(d, down)
            if not lack: break
            works = maker.talk(job, w, "Still missing or wrong in \"handed down/\": " + "; ".join(map(str, lack)))
        shutil.copytree(down, final, dirs_exist_ok=True); shutil.rmtree(down)      # out of the page, so that the finished film is not filmed anew
    finally: over.set(); w.close()
    out = {}
    for g in job.gives: out[g] = content(B.log_text(d)) if "log" in g else content(works, [], {"home": final}) if "down" in g else content(f"{said}\n\nThe page: {os.path.relpath(d, APP)}, state {B.state(d)}", [], {"home": d})
    return {**out, "said": said}
def stage_page(d, to, layers, z, kit):
    """an index.html out of the stage, a kit and layer files (texts by id), in folder d/<to>"""
    p = os.path.join(d, to); os.makedirs(p, exist_ok=True); put = lambda n, t: safe.write_text(os.path.join(p, n), t); put("stage.js", text_of(os.path.join(KIND, "stage.js"))); put("kit.js", kit)
    for i, t in layers.items(): put(f"{i}.js", t)
    faces = "".join(f"@font-face{{font-family:'{n}';src:url('{P.materials()['place']}fonts/{n}.ttf');font-weight:100 900}}" for n in P.materials()["fonts"])
    put("index.html", f"<!doctype html><meta charset=utf-8><style>{faces}html,body{{margin:0;background:#000;overflow:hidden;width:1280px;height:720px}}#stage{{position:absolute;left:0;top:0;width:1280px;height:720px;overflow:hidden}}</style><body><div id=stage></div><script>window.LAYERS_Z={json.dumps(z)}</script><script src=stage.js></script><script src=kit.js></script>" + "".join(f'<script src="{i}.js"></script>' for i in layers)); return os.path.join(p, "index.html")
def kit_faults(d, down):
    """runs every example of kit.md on the stage, each alone -> what the page complained about"""
    md = text_of(os.path.join(down, "kit.md")); E = re.findall(r"```js\s*\n(.*?)```", md, re.S); out = []
    if len(E) < 3: return ["kit.md has fewer than three example calls in ```js blocks"]
    layers = {f"example_{k}": (e if "LAYER(" in e else f'LAYER("example_{k}", (box, K) => {{\n{e}\n}});') for k, e in enumerate(E, 1)}; page = stage_page(d, "kit test", layers, {}, text_of(os.path.join(down, "kit.js")))
    try: r = B.camera(d, page, [{"t": t, "file": os.path.join(d, "kit test", f"{t}.jpg")} for t in (.5, 2, 4)], wait=120); out += [x for x in r["said"] if "error" in x.lower() or "could not be loaded" in x]
    except B.No as e: out.append(str(e)[:900])
    return [f"the examples of kit.md, run by code as layers example_1, example_2 ... in their order, complain: {x}" for x in out[:8]]
def film(job, maker):
    d = next((c["data"]["home"] for x in job.used if isinstance((c := job.read(x)).get("data"), dict) and c["data"].get("home") and os.path.isdir(os.path.join(c["data"]["home"], "page"))), None) or B.home(job.run.name); return filmed(job, d)
def filmed(job, d):
    S = safe.read_json(os.path.join(d, "bench.json"), {}); fps, n = S["fps"], int(S["seconds"] * S["fps"]); F = list(range(n)); f = os.path.join(d, "films"); os.makedirs(f, exist_ok=True); v = len(glob.glob(os.path.join(glob.escape(f), "film v*[0-9].mp4"))) + 1; job.tell("Films every picture"); pics = {}
    with safe.heavy("filming a page", sort="stills"):
        for k in range(0, n, 250): pics.update(B.mine(d, F[k:k + 250], probe=4)[0]); job.check()
        q = os.path.dirname(pics[0]); out = os.path.join(f, f"film v{v}.mp4"); both = os.path.join(f, f"both v{v}, the reference above.mp4")
        for cmd in (["-framerate", f"{fps:g}", "-i", os.path.join(q, "f%05d.jpg"), "-i", S["video"], "-map", "0:v", "-map", "1:a?", "-c:a", "copy", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-crf", "17", "-preset", "medium", "-threads", "6", "-movflags", "+faststart", out],
                    ["-i", S["video"], "-i", out, "-filter_complex", "[0:v]scale=960:540,setsar=1[a];[1:v]scale=960:540,setsar=1[b];[a][b]vstack=inputs=2[v]", "-map", "[v]", "-map", "0:a?", "-c:a", "copy", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "21", "-preset", "veryfast", "-threads", "6", both]):
            r = programs.run(["ffmpeg", "-y", "-v", "error", "-nostdin", *cmd], 900, "the film")
            if r.returncode: raise Broke("the film could not be joined: " + r.stderr[-300:])
    T = [min(n - 1, round((s + .5) * fps)) for s in range(int(S["seconds"]) + 1) if (s + .5) * fps < n]; R = B.ref_pictures(d, T); rows = []
    for i in range(0, len(T), 5): rows += [[(R[x], f"reference {x / fps:.1f} s") for x in T[i:i + 5]], [(pics[x], f"ours {x / fps:.1f} s") for x in T[i:i + 5]]]
    g = os.path.join(f, f"side by side v{v}.jpg"); B.board(rows, 5, 384).save(g, quality=88); bad = B.seen_by_code(pics, [], fps); safe.write_json(os.path.join(f, f"seen by code v{v}.json"), bad); res = {}
    for x in job.gives:
        k = job.run.Q[x]["kind"]; res[x] = content(f"Version {v}: {n / fps:.1f} s, with the reference's own sound.", [out, both], {"film": out, "version": v}) if k == "video" else content("One pair a second: the reference above, ours below.", [g]) if k == "list" else content("What code saw in every picture (it does not know what is meant):\n" + ("\n".join("- " + b for b in bad) or "- nothing"))
    return {**res, "said": f"Version {v}"}
