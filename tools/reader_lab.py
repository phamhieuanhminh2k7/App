# The video reader's test bench: runs an observing (or reasoning) agent on a stretch of a test video with frames at a chosen rate, size and
# model, keeps every run in cache/reader/lab/runs.jsonl, and scores runs on the app-made videos by code against what their project did.
# usage: python tools/reader_lab.py observe <clip> [--rates 1,2,smart] [--models haiku,sonnet] [--width 180] [--per 12] [--prompt observer.md] [--cap 1.0]
#        python tools/reader_lab.py score            -> the table of all runs on known clips
#   clips: k1, k2 (made by the app, truth known), ya, yb (stretches of the channel's videos, no truth)
import os, re, sys, json, time, argparse, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path.insert(0, os.path.join(APP, "engine"))
sys.stdout.reconfigure(encoding="utf-8")
import reader
LAB = os.path.join(APP, "cache", "reader", "lab"); WORK = os.path.join(APP, "cache", "reader", "work"); RUNS = os.path.join(LAB, "runs.jsonl")
CLIPS = {"k1": ("k1", 0, 20), "k2": ("k2", 0, 22), "ya": ("y1", 0, 24), "yb": ("y3", 20, 45)}

def worker(model, prompt, effort="low"):
    import crew, chat
    return crew.Worker("lab", {"model": model, "effort": effort, "tools": [], "prompt": prompt}, ("", ""), chat.program(), lambda o: None)
def ask(model, prompt, text, pics=(), effort="low"):
    w = worker(model, prompt, effort); t0 = time.time()
    try: a = w.ask(text, list(pics)); return a, w.worth, w.use, round(time.time() - t0, 1)
    finally: w.close()
def runs(): return [json.loads(l) for l in open(RUNS, encoding="utf-8")] if os.path.exists(RUNS) else []
def keep(r): open(RUNS, "a", encoding="utf-8").write(json.dumps(r, ensure_ascii=False) + "\n")
def spent(): return round(sum(r.get("worth", 0) for r in runs()), 3)

def observe(clip, rate, model, width=180, per=12, prompt="observer.md", batch="", rep=0):
    v, a, b = CLIPS[clip]; m = json.load(open(os.path.join(WORK, v, "measured.json"), encoding="utf-8"))
    key = f"{clip}|{rate}|{model}|{width}|{per}|{prompt}" + (f"|{rep}" if rep else "")
    old = next((r for r in runs() if r.get("key") == key), None)
    if old: return old
    T = reader.times(m, rate, a, b); S = reader.sheets(os.path.join(WORK, v), m, T, width, per); toks = sum(reader.tokens(s) for s in S)
    text = reader.in_words(m, a, b) + f"\n\nThe {len(S)} sheet(s) hold {len(T)} frames, {width} px wide. Write your lines."
    ans, worth, use, sec = ask(model, open(os.path.join(LAB, prompt), encoding="utf-8").read(), text, S)
    r = {"key": key, "batch": batch, "clip": clip, "rate": rate, "model": model, "width": width, "per": per, "prompt": prompt, "frames": len(T), "sheets": len(S),
         "picture_tokens": toks, "worth": round(worth, 4), "use": use, "seconds": sec, "answer": ans, "when": time.strftime("%Y-%m-%d %H:%M")}
    keep(r); return r

# ---------- scoring against the truth of the app-made videos ----------
LINE = re.compile(r"^\s*[-*]?\s*`?(\d+(?:\.\d+)?)\s*s?`?\s+`?([A-Z]+)`?\s*:?\s*(.*)")
KNOWN = {"CUT", "TRANSITION", "EFFECT", "CAMERA", "TEXT", "INSERT", "SOUND", "STEADY"}
def lines(ans): return [(float(m[1]), m[2] if m[2] in KNOWN else "EFFECT", (m[2] + " " + m[3]).lower() if m[2] not in KNOWN else m[3].lower()) for l in ans.splitlines() if (m := LINE.match(l))]
TAGS = {"transition": {"TRANSITION", "CUT", "EFFECT"}, "cut": {"CUT", "TRANSITION"}, "effect": {"EFFECT", "CAMERA", "TRANSITION", "INSERT"}, "camera": {"CAMERA", "EFFECT"},
        "text": {"TEXT"}, "insert": {"INSERT", "EFFECT"}}
WORDS = lambda s: set(re.findall(r"[a-z0-9]+", s.lower()))
def score(clip, ans):
    truth = json.load(open(os.path.join(APP, "cache", "reader", "known", "truth.json")))[clip]; L = lines(ans); used = set(); out = {}
    for it in truth:
        kind, t, keys = it[0], it[1], it[2]; text = it[3] if len(it) > 3 else None; span = it[4] if len(it) > 4 and it[4] else [t - 0.6, t + 0.6]
        if kind == "text": span = [t - 1.0, t + 1.5]
        if kind == "cut": span = [t - 0.4, t + 0.4]
        C = [(k, l) for k, l in enumerate(L) if span[0] <= l[0] <= span[1] and l[1] in TAGS[kind]]
        if kind == "text": C = [(k, l) for k, l in C if len(WORDS(text) & WORDS(l[2])) >= max(1, len(WORDS(text)) // 2)]
        found = bool(C)
        if kind == "transition": exact = any(any(x in l[2] for x in keys) for k, l in C if l[1] != "CUT") or any(any(x in l[2] for x in keys) for k, l in C if l[1] == "TRANSITION")
        elif kind == "cut": exact = any(l[1] == "CUT" for k, l in C)
        else: exact = found and (not keys or any(any(x in l[2] for x in keys) for k, l in C))
        if kind in ("effect", "camera", "insert"): found = exact          # an effect that is not named is not found
        used |= {k for k, l in C}; d = out.setdefault(kind, [0, 0, 0]); d[0] += 1; d[1] += found; d[2] += exact
    false = [l for k, l in enumerate(L) if k not in used and l[1] in ("TRANSITION", "EFFECT", "INSERT", "CAMERA", "TEXT")]
    n = sum(d[0] for d in out.values())
    return {"by_kind": {k: f"{d[2]}/{d[0]}" for k, d in out.items()}, "found": round(sum(d[1] for d in out.values()) / n, 2), "exact": round(sum(d[2] for d in out.values()) / n, 2),
            "false": len(false), "false_lines": [f"{l[0]} {l[1]} {l[2][:60]}" for l in false]}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("do"); ap.add_argument("clip", nargs="?"); ap.add_argument("--rates", default="1"); ap.add_argument("--models", default="sonnet")
    ap.add_argument("--width", default="180"); ap.add_argument("--per", default="12"); ap.add_argument("--prompt", default="observer.md"); ap.add_argument("--cap", type=float, default=1.0); ap.add_argument("--batch", default=""); ap.add_argument("--rep", type=int, default=0)
    g = ap.parse_args()
    if g.do == "observe":
        start = spent()
        for model in g.models.split(","):
            for rate in g.rates.split(","):
                for width in g.width.split(","):
                    for per in g.per.split(","):
                        if spent() - start > g.cap: print(f"cap ${g.cap} reached"); return
                        r = observe(g.clip, rate, model, int(width), int(per), g.prompt, g.batch, g.rep)
                        s = score(g.clip, r["answer"]) if g.clip.startswith("k") else judged(g.clip, r["answer"])
                        print(f"{g.clip} {model}{' rep' + str(g.rep) if g.rep else ''} rate={rate} w={width} per={per}: frames {r['frames']}, pic tokens {r['picture_tokens']}, ${r['worth']}, {r['seconds']} s", {k: s.get(k) for k in ("by_kind", "exact", "found", "false", "extra", "wrong")}, flush=True)
        print(f"spent in this call ${spent() - start:.3f}; all runs ${spent():.3f}")
    elif g.do == "score":
        for r in runs():
            if r.get("clip", "").startswith("k"):
                s = score(r["clip"], r["answer"]); print(r["clip"], r["model"], r["rate"], r["width"], r["per"], r["prompt"], f"${r['worth']}", s["by_kind"], "exact", s["exact"], "found", s["found"], "false", s["false"])

# ---------- scoring the channel's stretches against a checked reference, by a blind judge ----------
JUDGE = ("You compare two descriptions of the same stretch of a video, written by different watchers. The REFERENCE was checked by eye and is the truth. "
         "You do not know who wrote the OTHER one. Be strict and fair.")
def ref_lines(clip):
    r = next(r for r in runs() if r.get("batch") == "ref" and r["clip"] == clip); return [l for l in r["answer"].splitlines() if LINE.match(l)]
def judge(clip, ans):
    R = ref_lines(clip); old = next((r for r in runs() if r.get("batch") == "judge" and r.get("of") == hashlib.md5((clip + ans).encode()).hexdigest()), None)
    if old: return old["result"]
    text = ("REFERENCE (numbered)\n" + "\n".join(f"R{k + 1}: {l}" for k, l in enumerate(R)) + "\n\nOTHER\n" + ans +
            "\n\nFor every reference line say if the OTHER has it: 2 = there, with the right kind and the right name of the effect/transition/text (time within 0.5 s, "
            "exact quoted words for text, a few words may differ), 1 = there but vague or wrongly named, 0 = missing. Then count the OTHER's lines that state something the "
            "reference does not have: `extra` (could be true, only not in the reference) and `wrong` (contradicts the reference or the reference's timing clearly). "
            'Answer JSON only: {"r": [score for R1, R2, ...], "extra": n, "wrong": n}')
    a, worth, use, sec = ask("sonnet", JUDGE, text)
    res = json.JSONDecoder().raw_decode(a[a.index("{"):])[0]; keep({"batch": "judge", "of": hashlib.md5((clip + ans).encode()).hexdigest(), "clip": clip, "worth": round(worth, 4), "result": res}); return res
def judged(clip, ans):
    R = ref_lines(clip); res = judge(clip, ans); s = res["r"] + [0] * (len(R) - len(res["r"])); by = {}
    for l, v in zip(R, s):
        t = LINE.match(l)[2]; t = t if t in KNOWN else "EFFECT"; d = by.setdefault(t, [0, 0]); d[0] += 1; d[1] += v / 2
    n = sum(d[0] for d in by.values())
    return {"by_kind": {k: f"{d[1]:g}/{d[0]}" for k, d in by.items()}, "exact": round(sum(d[1] for d in by.values()) / n, 2), "extra": res.get("extra"), "wrong": res.get("wrong")}

# ---------- the reasoning job: the same notes to different models, and to 1..N videos ----------
def notes_text(style_dir, vids):
    """what the reasoner gets (as the flow's reader_all gives it), rebuilt from a finished run's folder, for these video ids only"""
    st = json.load(open(os.path.join(style_dir, "style.json"), encoding="utf-8")); T = {v["id"]: v["title"] for v in st["videos"]}
    out = [f"CHANNEL: {st.get('channel', 'YASB')}; {len(vids)} video(s)"]
    for v in vids:
        m = json.load(open(os.path.join(style_dir, "measure", v, "measured.json"), encoding="utf-8")); p = m["picture"]; s = m["sound"]
        W = " ".join(f"[{w[0]:.0f}]{w[2]}" for seg in (m.get("words") or []) for w in seg["words"])
        out.append(f"\n=== VIDEO {v}: {T[v]} ({m['info']['length']:.0f} s, {m['info']['width']}x{m['info']['height']})\n"
                   f"MEASURED: {p['shots']['count']} shots, shot length mean {p['shots']['mean']} s, median {p['shots']['median']} s, longest {p['shots']['longest']} s; cuts per 5 s: {p['cuts_per_5s']}; "
                   f"{len(p['flashes'])} flashes; {len(p['zooms'])} zoom jumps; {len(p['stills'])} still stretches; {len(s.get('hits', []))} sudden sounds; silences: {len(s.get('silences', []))}\n"
                   f"SPEECH (speech-to-text, [second]word): {W or 'none heard'}")
        n = open(os.path.join(style_dir, "notes", f"{v}.md"), encoding="utf-8").read().split("\n## ")[1:]
        for x in n:
            head, _, body = x.partition("\n"); tx, _, mo = body.partition("### motion"); out.append(f"-- {head}, text watcher:\n{tx.replace('### text', '').strip()}\n-- motion watcher:\n{mo.strip()}")
    return "\n".join(out)
def reason(style_dir, vids, model, rep=0, effort="medium"):
    key = f"reason|{','.join(vids)}|{model}|{effort}" + (f"|{rep}" if rep else "")
    old = next((r for r in runs() if r.get("key") == key), None)
    if old: return old
    text = notes_text(style_dir, vids) + "\n\nYOUR JOB: Find the style of this channel. JSON only."
    a, worth, use, sec = ask(model, open(os.path.join(LAB, "reasoner.md"), encoding="utf-8").read(), text, (), effort)
    r = {"key": key, "batch": "D" if len(vids) == 4 else "F", "vids": vids, "model": model, "effort": effort, "worth": round(worth, 4), "use": use, "seconds": sec, "answer": a, "input_chars": len(text), "when": time.strftime("%Y-%m-%d %H:%M")}
    keep(r); return r
def parsed(r): return json.JSONDecoder().raw_decode(r["answer"][r["answer"].index("{"):])[0]
def grounded(style_dir, st):
    """share of the findings' seen seconds that have a watcher line within 1 s in that video's notes"""
    L = {}
    for f in os.listdir(os.path.join(style_dir, "notes")):
        L[f[:-3]] = [float(m[1]) for m in re.finditer(r"^\s*(\d+(?:\.\d+)?)\s+[A-Z]+", open(os.path.join(style_dir, "notes", f), encoding="utf-8").read(), re.M)]
    ok = n = 0
    for f in st.get("findings", []):
        for s in f.get("seen", []):
            for t in (s.get("at") or []):
                try: t = float(t)
                except (TypeError, ValueError): continue
                n += 1; ok += any(abs(t - x) <= 1.0 for x in L.get(s.get("video"), []))
    return round(ok / max(1, n), 2), n
PAIR = ("You compare two write-ups of the same channel's editing style, made from the same notes (given). You do not know who wrote them. Judge which would help an editor "
        "copy the style better: rules that are true to the notes and concrete (timings, looks, places), reasons that explain what it does for the viewer, honest sure/unsure, useful try-outs, a sensible workflow. "
        "Penalise claims the notes do not support.")
def pair(notes, a, b):
    text = f"THE NOTES\n{notes}\n\nWRITE-UP A\n{a}\n\nWRITE-UP B\n{b}\n\n" + 'Answer JSON only: {"a": score 0-10, "b": score 0-10, "why": "two sentences"}'
    x, worth, use, sec = ask("sonnet", PAIR, text); res = json.JSONDecoder().raw_decode(x[x.index("{"):])[0]; keep({"batch": "pairjudge", "worth": round(worth, 4), "result": res}); return res

if __name__ == "__main__": main()
