# What a block needs to make subtitles with small workers (engine/block_jobs.py, "subtitles"): checks and joins by code. No model here.
# words: lines "shot_01, pictures 1-50: 1:Realistic@1 2:crafting@16 ..." (number:word@picture). change_log: lines "shot_08 | main (thing) | 358-377 | left 50 right 96 top 47 bottom 65".
#   code   sub_sheet  a row for each shot     sub_join  captions + heights + stressed words -> {"subtitles"}     sub_text  -> the text that is given
#   check  sub_cut, sub_lay, sub_stress: each table by itself    sub_joined: what shows only when all is together    sub_all: finished subtitles, words, seconds and what they cover
import re
from flow_block import check, code, num, rows, name_of, shown
LITTLE = {"a", "an", "the", "of", "to", "and", "or", "in", "for"}; HIGH = 6.5
def words_of(ctx):
    """-> [{n, word, at, shot, end}]"""
    out = []
    for m in re.finditer(r"^(shot_\d+), pictures (\d+)-(\d+): *(.*)$", str(ctx.get("words", "")), re.M): Q = re.findall(r"(\d+):(\S+)@(\d+)", m[4]); out += [{"n": int(a), "word": w, "at": int(p), "shot": m[1], "first": int(m[2]), "end": int(m[3]), "last": k == len(Q) - 1} for k, (a, w, p) in enumerate(Q)]
    return out
def log_of(ctx): return [{"shot": m[1], "what": m[2], "kind": m[3], "from": int(m[4]), "to": int(m[5]), "box": tuple(int(m[k]) for k in (6, 8, 7, 9))} for m in re.finditer(r"^(shot_\d+) \| ([^|]+?) \(([^)|]*(?:\([^)]*\))?[^)|]*)\) \| (\d+)-(\d+) \| left (\d+) right (\d+) top (\d+) bottom (\d+)", str(ctx.get("change_log", "")), re.M)]
def box_of(text, y): w = min(92, 4 * len(text)); return 50 - w / 2, y - HIGH / 2, 50 + w / 2, y + HIGH / 2
def over(a, b): return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))
def covered(text, y, t0, t1, log):
    """what a caption lies on -> [(the thing, its kind, how much of the thing in %, how much of the caption in %)]"""
    b = box_of(text, y); out = []
    for r in log:
        if r["from"] <= t1 and r["to"] >= t0 and (q := over(b, r["box"])): x = r["box"]; out.append((r["what"], r["kind"], 100 * q / max(1, (x[2] - x[0]) * (x[3] - x[1])), 100 * q / ((b[2] - b[0]) * HIGH)))
    return out
def bare(w): return re.sub(r"[^\w]", "", w).lower()
def bad_cut(W):
    """W: the words of one caption -> what is wrong with it"""
    t = " ".join(w["word"] for w in W); out = []
    if len(W) > 4: out.append(f"{len(W)} words; at most 4")
    if len(t) > 20 and len(W) > 1: out.append(f"{len(t)} letters; at most 20")
    if W and len(W) > 1 and bare(W[-1]["word"]) in LITTLE and not W[-1]["last"] and not re.search(r"[.,!?]$", W[-1]["word"]): out.append(f"it ends on \"{W[-1]['word']}\"")
    if len({w["shot"] for w in W}) > 1: out.append(f"it goes over the cut to {W[-1]['shot']}")
    return out
@check("sub_cut")
def c_cut(v, ctx, c):
    W, n, out = words_of(ctx), 1, []; say = lambda r, t: out.append({"text": f"captions, row {name_of(r)}: {t}", "table": "captions", "row": name_of(r)})
    for r in rows(v, {"table": "captions"}):
        a, z = num(r.get("first")), num(r.get("last"))
        if a is None or z is None or z < a: say(r, "first and last are word numbers"); continue
        if a != n: say(r, f"it begins with word {a:g}; the next word is {n}")
        n = int(z) + 1; L = W[int(a) - 1:int(z)]; [say(r, x) for x in bad_cut(L)]
        if L and re.search(r"\d", L[-1]["word"]) and n <= len(W) and W[n - 1]["shot"] == L[-1]["shot"]: say(r, f"the number {L[-1]['word']} is parted from \"{W[n - 1]['word']}\"")
    return out + ([f"captions: the words from {n} to {len(W)} are missing"] if n <= len(W) else [])
def faces(what, kind): return "face" in what or kind.startswith("label")
@check("sub_lay")
def c_lay(v, ctx, c):
    R = {name_of(r): num(r.get("y")) for r in rows(v, {"table": "heights"})}; L = log_of(ctx); W = words_of(ctx); out = []
    for i in dict.fromkeys(w["shot"] for w in W):
        y = R.get(i)
        if y is None or not 8 <= y <= 90: out.append({"text": f"heights: {i} needs a y from 8 to 90", "table": "heights", "row": i}); continue
        M = [w for w in W if w["shot"] == i]; hit = {a: d for a, k, d, _ in covered("x" * 14, y, M[0]["first"], M[0]["end"], L) if faces(a, k) and d > 10}
        if hit: out.append({"text": f"heights, row {i}: at y {y:g} it covers {', '.join(hit)}", "table": "heights", "row": i})
    return out
@check("sub_stress")
def c_stress(v, ctx, c):
    n, R = len(words_of(ctx)), rows(v, {"table": "stressed"}); return [{"text": f"stressed, row {name_of(r)}: word is a number from 1 to {n}", "table": "stressed", "row": name_of(r)} for r in R if not 1 <= (num(r.get("word")) or 0) <= n] + ([f"{len(R)} words are stressed; at most {n // 3}"] if len(R) > n // 3 else [])
@check("sub_joined")
def c_joined(v, ctx, c):
    S = {int(num(r.get("word")) or 0) for r in rows(v, {"table": "stressed"})}; out = []
    for r in rows(v, {"table": "captions"}):
        a, z = num(r.get("first")), num(r.get("last")); L = sorted(x for x in S if a is not None and z is not None and a <= x <= z)
        out += [{"text": f"stressed: the words {', '.join(map(str, L))} stand in the same caption; keep one", "table": "stressed", "row": f"w{L[-1]}"}] if len(L) > 1 else []
    return out + [{**f, "table": "heights", "row": f["shot"]} for f in lies(rows(v, {"table": "subtitles"}), ctx)]
def lies(R, ctx):
    L = log_of(ctx); shot = {w["at"]: w["shot"] for w in words_of(ctx)}; out = []
    for r in R:
        a, z, y = num(r.get("from")), num(r.get("to")), num(r.get("y"))
        if None in (a, z, y): out.append({"text": f"subtitles, row {name_of(r)}: from, to and y are numbers", "row": name_of(r), "table": "subtitles", "shot": ""}); continue
        hit = {x: d for x, k, d, _ in covered(str(r.get("words", "")), y, a, z, L) if faces(x, k) and d > 10}
        if hit: out.append({"text": f"subtitles, row {name_of(r)} (\"{r.get('words')}\", y {y:g}): it covers {', '.join(hit)}", "table": "subtitles", "row": name_of(r), "shot": shot.get(int(a), "")})
    return out
@check("sub_all")
def c_all(v, ctx, c):
    R, W, n, out = rows(v, {"table": "subtitles"}), words_of(ctx), 0, []; say = lambda r, t: out.append({"text": f"subtitles, row {name_of(r)}: {t}", "table": "subtitles", "row": name_of(r)})
    if not R: return ["the table \"subtitles\" is missing"]
    for r in R:
        T = str(r.get("words", "")).split(); L = W[n:n + len(T)]
        if [bare(t) for t in T] != [bare(w["word"]) for w in L]: say(r, f"\"{' '.join(T)}\" is not what is said next; the next words are \"{' '.join(w['word'] for w in W[n:n + 4])}\""); hit = next((k for k in range(n, min(len(W), n + 12)) if T and [bare(w["word"]) for w in W[k:k + len(T)]] == [bare(t) for t in T]), None); n = n if hit is None else hit + len(T); continue
        n += len(T); [say(r, x) for x in bad_cut(L)]
        if L and num(r.get("from")) != L[0]["at"]: say(r, f"it begins at picture {r.get('from')}; its first word is said at {L[0]['at']}")
        if r.get("stress") and bare(str(r["stress"])) not in [bare(t) for t in T]: say(r, f"the coloured word \"{r['stress']}\" is not in it")
        if L and re.search(r"\d", L[-1]["word"]) and n < len(W) and W[n]["shot"] == L[-1]["shot"]: say(r, f"the number {L[-1]['word']} is parted from \"{W[n]['word']}\"")
    return out + ([f"subtitles: the words from \"{W[n]['word']}\" on are missing"] if n < len(W) else []) + lies(R, ctx)
@code("sub_sheet")
def k_sheet(ctx):
    out = {}
    for w in words_of(ctx): out.setdefault(w["shot"], {"id": w["shot"], "pictures": f"{w['first']}-{w['end']}", "words": []})["words"].append(f"{w['n']}:{w['word']}@{w['at']}")
    return {"sheet": [{**r, "words": " ".join(r["words"])} for r in out.values()]}
def first(ctx, t): return next((v[t] for v in ctx.values() if isinstance(v, dict) and isinstance(v.get(t), list)), [])
@code("sub_join")
def k_join(ctx):
    W = words_of(ctx); Y = {name_of(r): num(r.get("y")) for r in first(ctx, "heights")}; S = {int(num(r.get("word")) or 0) for r in first(ctx, "stressed")}; out = []
    for r in first(ctx, "captions"):
        a, z = num(r.get("first")), num(r.get("last"))
        if a is None or z is None or not W[int(a) - 1:int(z)]: continue
        L = W[int(a) - 1:int(z)]; after = W[int(z)]["at"] - 1 if int(z) < len(W) else L[-1]["end"]; out.append({"id": name_of(r) or f"c{len(out) + 1}", "words": " ".join(w["word"] for w in L), "from": L[0]["at"], "to": min(after, L[-1]["end"]), "y": Y.get(L[0]["shot"]) or 65, "stress": next((bare(w["word"]) for w in L if w["n"] in S), "")})
    return {"subtitles": out}
@code("sub_text")
def k_text(ctx): return shown({"subtitles": first(ctx, "subtitles")})
