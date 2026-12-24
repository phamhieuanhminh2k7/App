# way e: ONE cheap look. A strip of stills of one piece, the idea's lines, to Haiku or Sonnet. role_run's own program, environment and ledger; only the input carries a picture.
#   python look.py haiku|sonnet
import os, sys, json, base64, io, time, subprocess, re
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "../../.."))
sys.path[:0] = [os.path.join(APP, "tools"), HERE]
import role_run, specs
# (run, piece, my verdict: 1 = a user would accept it, why not)
CASES = [("b2", i, 1, "") for i in ("candle", "bridge", "piggy", "ring", "line", "courier", "student", "route", "sides", "zoom")] + [
 ("a1", "bars", 0, "other inputs: number and names dark on black"), ("a1", "ring", 0, "other inputs: number and words invisible"), ("a1", "line", 0, "other inputs: years and value invisible"),
 ("a2", "bars", 0, "other inputs: names invisible"), ("a2", "ring", 0, "other inputs: all words invisible"), ("a2", "candle", 0, "other inputs: label invisible"),
 ("c1", "ring", 0, "other inputs: words invisible"), ("c1", "line", 0, "other inputs: years and value invisible"), ("c1", "route", 0, "other inputs: names broken inside the word"),
 ("c1", "bars", 0, "other inputs: names invisible"), ("c2", "ring", 0, "other inputs: words invisible"), ("c2", "bars", 0, "other inputs: names invisible"),
 ("b2", "candle~", 0, "PLANTED: state lines 1 and 4 swapped"), ("b2", "piggy~", 0, "PLANTED: state lines 0 and 3 swapped"), ("b2", "student~", 0, "PLANTED: state lines 1 and 3 swapped"), ("b2", "courier~", 0, "PLANTED: state lines 2 and 4 swapped")]
SWAP = {"candle~": (1, 4), "piggy~": (0, 3), "student~": (1, 3), "courier~": (2, 4)}
def strip(run, id):
    n = len(specs.ALL[id]["states"]); font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 18)
    names = [(f"{run}/shots/{id}_A{k}.png", f"s={k}") for k in range(n)] + [(f"{run}/shots/{id}_B0.png", "other inputs")]
    W = Image.new("RGB", (3 * 222, 2 * 266), (128, 128, 128)); g = ImageDraw.Draw(W)
    for j, (p, cap) in enumerate(names):
        x, y = (j % 3) * 222, (j // 3) * 266; W.paste(Image.open(HERE + "/runs/" + p), (x, y + 24)); g.text((x + 4, y + 2), cap, font=font, fill=(0, 0, 0))
    b = io.BytesIO(); W.save(b, "PNG"); return base64.b64encode(b.getvalue()).decode()
def question(case):
    id = case.rstrip("~"); p = specs.ALL[id]; lines = [f"{n}: {seen}" for n, seen in p["states"]]
    if case in SWAP: a, b = SWAP[case]; lines[a], lines[b] = lines[b], lines[a]
    return (f"The picture shows stills of one drawn piece for a video: {p['what']}. Each tile is captioned. The tiles s=0, s=1 ... must show these, in order:\n"
            + "\n".join(f"s={k} {t}" for k, t in enumerate(lines)) + f"\nThe last tile shows the same piece with other inputs: {json.dumps(p['B'])}.\n"
            "Judge as a viewer on a phone. For EVERY tile s=k: is its line true in the picture? Then for EVERY tile (the last one too): can every piece of writing be read (not too faint against what is behind, not broken inside a word, not squeezed or cut)? "
            'Answer with only JSON: {"states":[{"s":0,"yes":true,"why":"5 words"}, ...],"writing_ok":true,"writing_why":"","accept":true}. accept is false if any state is false or the writing is not ok.')
def call(run, role, model, png, text):
    folder = os.path.join(run, "scratch"); os.makedirs(folder, exist_ok=True)
    cmd = [role_run.program(), "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose", "--model", model, "--no-session-persistence",
           "--system-prompt", role_run.SYSTEM, "--tools", "", "--mcp-config", '{"mcpServers":{}}', "--strict-mcp-config", "--setting-sources", "", "--disable-slash-commands"]
    msg = {"type": "user", "message": {"role": "user", "content": [{"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": png}}, {"type": "text", "text": text}]}}
    start = time.time()
    p = subprocess.run(cmd, input=json.dumps(msg) + "\n", cwd=folder, env=role_run._environment(False, False), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    d = {}
    for line in p.stdout.splitlines():
        try: x = json.loads(line)
        except ValueError: continue
        if x.get("type") == "result": d = x
    used = d.get("modelUsage") or {}; total = lambda k: sum(u.get(k, 0) for u in used.values())
    error = "" if d.get("result") and not d.get("is_error") else (p.stderr or p.stdout)[-300:]
    role_run._write(run, {"role": role, "model": model, "model_ids": sorted(used), "in": total("inputTokens"), "out": total("outputTokens"), "cache_written": total("cacheCreationInputTokens"), "cache_read": total("cacheReadInputTokens"),
                          "dollars": d.get("total_cost_usd", 0) or 0, "seconds": round(time.time() - start, 2), "start": round(start, 2), "try": 1, "ok": not error, "error": error, "think": False, "effort": None, "plain": False})
    return d.get("result") or "", error
if __name__ == "__main__":
    model = sys.argv[1]; run = f"{HERE}/runs/look_{model}"; os.makedirs(run, exist_ok=True)
    def one(c):
        r, case, truth, why = c; id = case.rstrip("~")
        text, err = call(run, "look " + case, model, strip(r, id), question(case))
        m = re.search(r"\{.*\}", text, re.S)
        try: a = json.loads(m.group(0))
        except Exception: a = {"accept": None, "raw": text[:200] or err}
        return {"run": r, "piece": case, "truth": truth, "why": why, "answer": a}
    with ThreadPoolExecutor(6) as pool: rows = list(pool.map(one, CASES))
    json.dump(rows, open(f"{run}/result.json", "w", encoding="utf-8"), indent=1)
    good = [r for r in rows if r["truth"]]; bad = [r for r in rows if not r["truth"]]
    print(model, "good accepted", sum(r["answer"].get("accept") is True for r in good), "of", len(good), "| bad refused", sum(r["answer"].get("accept") is False for r in bad), "of", len(bad))
    for r in rows:
        a = r["answer"]
        if a.get("accept") != bool(r["truth"]): print("  WRONG", r["run"], r["piece"], "truth", r["truth"], "| said", a.get("accept"), [s for s in a.get("states", []) if not s.get("yes")][:2], a.get("writing_why", "")[:80])
