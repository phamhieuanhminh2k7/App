# Writes measured.json for the example: the facts no agent should type (lengths, levels, silences, word times, the 1 FPS
# analysis). A stand-in for what the engine's add_resource will do later. It only READS the Among us (2) folder.
# usage: python tools/fill_measured.py example/i_solved_it/project.json
import sys, os, json, re, subprocess
import numpy as np

SR = 48000
VIDEO = "D:/Claude/Among us (2)/work/video 03 - the yellow sign"
STATE = "D:/Claude/Among us (2)/analyzed footage/2026-12-15/Recording 2026-12-15 180634 - state.md"

def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height,r_frame_rate", "-of", "json", path],
                       capture_output=True, text=True, check=True)
    return json.loads(r.stdout)

def audio(path, sides):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", str(sides), "-ar", str(SR), "pipe:"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).astype(float).reshape(-1, sides)

def db(x): return 20 * np.log10(x + 1e-9)

def measure_audio(path, voice):
    x = audio(path, 1 if voice else 2); hop = int(0.01 * SR)
    env = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x), hop)])
    peak_env = np.array([np.abs(x[i:i + hop]).max() for i in range(0, len(x), hop)])
    quiet = env < max(env.max() * 0.03, 0.002)
    sil, i = [], 0
    while i < len(quiet):
        if quiet[i]:
            j = i
            while j < len(quiet) and quiet[j]: j += 1
            if (j - i) * 0.01 >= 0.12: sil.append([round(i * 0.01, 2), round(min(j * 0.01, len(x) / SR), 2)])
            i = j
        else: i += 1
    used = env[~quiet] if voice else env
    # the loudest point (the louder of the two sides): the middle of the loudest 30 ms, as the Short's own sound code finds it
    smooth = np.convolve(np.abs(x).max(axis=1), np.ones(int(0.03 * SR)) / int(0.03 * SR), "same")
    out = {"length": round(len(x) / SR, 3), "loudness": round(float(db(np.sqrt(np.mean(used ** 2)))), 1), "peak": round(float(db(peak_env.max())), 1)}
    if not voice: out["peak_at"] = round(int(np.argmax(smooth)) / SR, 3)
    if sil: out["silences"] = sil
    return out

# ---------- the words of each take ----------
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
def words_by_take():
    words = json.load(open(VIDEO + "/voice/script_words.json", encoding="utf-8"))
    lines = {l["n"]: l for l in json.load(open(VIDEO + "/voice/voice_lines.json", encoding="utf-8"))}
    missed, cur = {}, None
    for row in open(VIDEO + "/voice/heard.txt", encoding="utf-8"):
        m = re.match(r"(\d\d) \[", row)
        if m: cur = int(m.group(1))
        elif "NOT MATCHED:" in row: missed[cur] = [norm(w) for w in row.split("NOT MATCHED:")[1].split()]
    out = {}
    for n, l in lines.items():
        ws, left = [], list(missed.get(n, []))
        mine = [w for w in words if w["block"] == n]
        count = {}
        for w in mine: count[norm(w["w"])] = count.get(norm(w["w"]), 0) + 1
        for w in mine:
            e = {"w": w["w"], "s": round(max(0.0, w["s"] - l["start"]), 3), "e": round(w["e"] - l["start"], 3)}
            # the read-back lists the words it missed but not which of two equal ones: then all of them count as estimates
            if norm(w["w"]) in left: e["guessed"] = True
            ws.append(e)
        out[f"take_{n:02d}"] = ws
    return out

# ---------- the 1 FPS analysis ----------
KINDS = ("CHAT", "VOTE", "ROLEUSE", "ROSTER", "MEETING", "KILL", "SABOTAGE", "ROLE", "FIXED", "BODY", "SHIFT", "LEFT", "INTERROGATE")
def moments():
    rows = []; inside = False
    sec = lambda s: sum(int(p) * 60 ** i for i, p in enumerate(reversed(s.split(":"))))
    for line in open(STATE, encoding="utf-8"):
        if line.startswith("## "): inside = line.startswith("## Second by second"); continue
        if not inside: continue
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(c) < 8 or not re.fullmatch(r"\d+:\d\d(:\d\d)?", c[0]): continue
        t, phase, place, doing, who, alive, sabotage = c[:7]; events = " | ".join(c[7:]).strip()
        e = {"from": sec(t), "to": sec(t) + 1}
        tags = sorted({m.lower() for part in events.split(" / ") for m in re.findall(r"^([A-Z]{4,})\b", part.strip()) if m in KINDS})
        e["what"] = events or doing or phase
        if place and place != phase: e["place"] = place
        people = [p.strip() for p in who.split(",") if p.strip() and p.strip() != "-"]
        if people: e["who"] = sorted(people)
        if tags: e["tags"] = tags
        facts = {"phase": phase}
        if alive.isdigit(): facts["alive"] = int(alive)
        if sabotage: facts["sabotage"] = sabotage
        if events and doing and doing != "meeting": facts["doing"] = doing
        e["facts"] = facts
        if "checked by Claude" in events: e["checked"] = True
        last = rows[-1] if rows else None
        same = lambda a, b: {k: v for k, v in a.items() if k not in ("from", "to")} == {k: v for k, v in b.items() if k not in ("from", "to")}
        if last and not events and same(last, e) and last["to"] == e["from"]: last["to"] = e["to"]
        else: rows.append(e)
    return rows

def marks():
    out = {}
    for line in open(STATE, encoding="utf-8"):
        m = re.match(r"### (\d+):(\d\d) Meeting (\d+) starts", line)
        if m: out[f"meeting_{m.group(3)}"] = int(m.group(1)) * 60 + int(m.group(2))
    return out

def main(project_file):
    p = json.load(open(project_file, encoding="utf-8"))
    out = {}; words = words_by_take(); cache = {}
    for rid, r in p["resources"].items():
        folder, rel = r["file"].split(":", 1); path = p["folders"][folder] + "/" + rel
        m = {}
        if r["type"] in ("voice", "music", "sound"):
            m = measure_audio(path, r["type"] == "voice")
            if rid in words: m["words"] = words[rid]
        else:
            info = cache.get(path) or probe(path); cache[path] = info
            v = next(s for s in info["streams"] if s["codec_type"] == "video")
            m.update(width=v["width"], height=v["height"])
            if r["type"] in ("footage", "animation"):
                m["length"] = round(float(info["format"]["duration"]), 3)
                a, b = v["r_frame_rate"].split("/"); m["fps"] = round(int(a) / int(b), 3)
        if rid == "recording": m["marks"] = marks(); m["moments"] = [dict(x, to=min(x["to"], m["length"])) for x in moments() if x["from"] < m["length"]]
        out[rid] = m; print(rid, {k: (v if not isinstance(v, (list, dict)) else len(v)) for k, v in m.items()})
    dest = os.path.join(os.path.dirname(project_file), p["measured"])
    with open(dest, "w", encoding="utf-8", newline="\n") as f:      # one line per moment or word list: readable and small
        f.write('{"format": 1, "resources": {\n')
        for i, (rid, m) in enumerate(out.items()):
            mo = m.pop("moments", None); s = json.dumps(m, ensure_ascii=False)
            if mo: s = s[:-1] + ', "moments": [\n  ' + ",\n  ".join(json.dumps(x, ensure_ascii=False) for x in mo) + "]}"
            f.write(f'"{rid}": {s}' + (",\n" if i < len(out) - 1 else "\n"))
        f.write("}}\n")
    print("written", dest, os.path.getsize(dest), "bytes")

if __name__ == "__main__": main(sys.argv[1])
