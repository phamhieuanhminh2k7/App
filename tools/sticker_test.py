# REPORT.md sections 14-16 for the chooser: (1) the rules over whole videos, free; (2) 40 sentences, three ways of choosing (tags alone, Haiku among
# the 3, Sonnet among the 3), (3) an Opus judge and a Sonnet judge rate each pick blind: fits / does not fit / should be none.
#   SKILLS_HOME=D:/Claude/App/skills python tools/sticker_test.py rules | choose | judge | report
import os, sys, json, random, collections
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path[:0] = [os.path.join(APP, "engine"), HERE]
import resources as R, finder, safe, stickers as K, sticker_sentences as SS
SET = os.environ.get("STICKER_SET", "1")          # 1: the first judged test (chooser with a threshold of 2); 2: a fresh 40 sentences after the threshold was raised to 3
OUT = os.path.join(APP, "cache", "sticker_test.json" if SET == "1" else f"sticker_test_{SET}.json"); FIRST = os.path.join(APP, "cache", "sticker_test.json"); SKILL = "among_us_short"
def state(): return safe.read_json(OUT, {}) or {}
def save(d): safe.write_json(OUT, d)
def say(x): print(x, flush=True)

def rules():
    """the rules over every sentence of the five videos by tags alone (free): how many stickers, none, repeats, same feeling in a row, per minute"""
    lib = K.load(); res = {}; A = SS.all_sentences(); T = {"sentences": len(A), "stickers": 0, "none": collections.Counter(), "videos": {}}
    for v in SS.FILES:
        L = [a for a in A if a["video"] == v[:8]]; vid = K.Video(); picks = []
        for a in L:
            r = K.choose(a["text"], (a["before"], a["after"]), a["t"], vid, lib, use_usage=False)
            if r["picks"]: K.commit(vid, r["picks"][0], a["t"], lib); picks.append((a["t"], r["picks"][0]["id"], r["picks"][0]["feeling"], a["text"]))
            else: T["none"][r["none"].split(" (")[0].split(" in the")[0][:40]] += 1
        groups = [next(p["group"] for p in lib if p["id"] == x[1]) for x in picks]; mins = max((sum(1 for y in picks if m * 60 <= y[0] < m * 60 + 60) for m in range(0, 6)), default=0)
        T["videos"][v[:8]] = {"sentences": len(L), "seconds": round(L[-1]["t"]), "stickers": len(picks), "same_piece_twice": len(picks) - len(set(x[1] for x in picks)), "same_emoji_twice": len(groups) - len(set(groups)),
                              "same_feeling_in_a_row": sum(1 for a, b in zip(picks, picks[1:]) if a[2] == b[2]), "most_in_a_minute": mins, "feelings": dict(collections.Counter(x[2] for x in picks)), "first": [x[3][:50] + " -> " + x[1] for x in picks[:4]]}
        T["stickers"] += len(picks)
    T["none"] = dict(T["none"]); T["share_with_sticker"] = round(T["stickers"] / len(A), 3); d = state(); d["rules"] = T; save(d); say(json.dumps(T, indent=1)); return T

def forty():
    """8 sentences from each video, the same every time: 4 where the tags have something to offer, 4 where they have not (to see if a model would, wrongly or rightly, want one)"""
    lib = K.load(); out = []
    for v in SS.FILES:
        L = [a for a in SS.all_sentences() if a["video"] == v[:8]]; yes, no = [], []
        for a in L:
            (yes if K.choose(a["text"], (a["before"], a["after"]), None, None, lib, use_usage=False)["picks"] else no).append(a)
        if SET != "1":
            seen = set((safe.read_json(FIRST, {}) or {}).get("choose", {}).keys()); yes = [a for a in yes if f"{a['video']}|{a['i']}" not in seen]; no = [a for a in no if f"{a['video']}|{a['i']}" not in seen]
            step = max(1, len(no) // 4); out += yes[:4] + no[step // 2 + 1::step][:8 - len(yes[:4])]; continue
        step = max(1, len(yes) // 4); out += yes[step // 2::step][:4]; step = max(1, len(no) // 4); out += no[step // 2::step][:4]
    return out

def choose(models=("haiku", "sonnet")):
    lib = K.load(); byid = {p["id"]: p for p in lib}; d = state(); S = forty(); res = d.get("choose") or {}; money = d.get("choose_money") or {}
    for a in S:
        k = f"{a['video']}|{a['i']}"
        if k in res and all(m in res[k] for m in ("tags",) + tuple(models)): continue
        r = K.choose(a["text"], (a["before"], a["after"]), None, None, lib, use_usage=False); c = res.setdefault(k, {"sentence": a["text"], "before": a["before"], "after": a["after"], "cands": [p["id"] for p in r["picks"]]})
        c["tags"] = r["picks"][0]["id"] if r["picks"] else None
        for m in models:
            if m in c: continue
            if not r["picks"]: c[m] = None; continue
            i, w = K.ask_pick(a["text"], (a["before"], a["after"]), r["picks"], m); c[m] = r["picks"][i]["id"] if i is not None else None; money[m] = money.get(m, 0) + w
        d["choose"] = res; d["choose_money"] = money; save(d); say(f"{k} tags={c['tags']} " + " ".join(f"{m}={c.get(m)}" for m in models))
    say(f"cost {money}")

JUDGE = """You judge sticker choices for a short story video (first person, an Among Us mastermind story told in a fast, dry, confident voice). A sticker is a small reaction picture laid on the corner of the scene for about a second. A good sticker says what the sentence says at that moment (the feeling), is not a cliche laid on plain information, and is not a joke the sentence does not make. Most sentences deserve NO sticker.
You get one sentence (with the one before and after) and a picture of numbered pieces (some choice has been made among them by different people; you do not know who). For EACH numbered piece say: "fits" (a good choice for this sentence), "no_fit" (wrong feeling or unrelated or a cliche), or "none" (the sentence should have no sticker at all, whatever the piece). Also say "wanted": true if you think the sentence deserves a sticker (some sticker), false if it should have none. Answer {"wanted": true, "pieces": [{"n": 1, "verdict": "fits"}]} JSON only."""
def judge(models=("opus", "sonnet")):
    lib = K.load(); byid = {p["id"]: R_path(p) for p in lib}; d = state(); res = d.get("choose") or {}; J = d.get("judge") or {}; money = d.get("judge_money") or {}; rnd = random.Random(11)
    for k, c in res.items():
        ids = [x for x in dict.fromkeys([c.get(m) for m in ("tags", "haiku", "sonnet")]) if x]; rnd.shuffle(ids)
        for m in models:
            if f"{m}|{k}" in J: continue
            if ids:
                task = f"SENTENCE: {c['sentence']}\nBEFORE: {c['before']}\nAFTER: {c['after']}\nPieces: {len(ids)}"; pics = [finder.sheet([byid[i] for i in ids])]
            else: task = f"SENTENCE: {c['sentence']}\nBEFORE: {c['before']}\nAFTER: {c['after']}\nNo pieces were chosen (everybody chose no sticker). Only answer \"wanted\" (and pieces: [])."; pics = []
            a, w = judge_ask(m, task, pics); money[m] = money.get(m, 0) + w
            try: j = json_in(a)
            except ValueError: j = {}
            J[f"{m}|{k}"] = {"ids": ids, "wanted": j.get("wanted"), "verdicts": {ids[int(p["n"]) - 1]: p.get("verdict") for p in j.get("pieces") or [] if str(p.get("n")).isdigit() and 0 < int(p["n"]) <= len(ids)}}
            d["judge"] = J; d["judge_money"] = money; save(d); say(f"{m}|{k} {J[f'{m}|{k}']['wanted']} {J[f'{m}|{k}']['verdicts']}")
    say(f"cost {money}")
def R_path(p): return R.items("skill", SKILL, "picture")[0]["path"] if False else os.path.join(R.folder_of("skill", SKILL), p["file"])
def json_in(a):
    import skills as S; return S.json_in(a)
def judge_ask(model, task, pics):
    import skills as S; return S.ask(f"stickers: judge ({model})", model, JUDGE, task, pics, step="sticker_judge")

def report():
    d = state(); res = d["choose"]; J = d["judge"]; out = {}
    for jm in ("opus", "sonnet"):
        for m in ("tags", "haiku", "sonnet"):
            n = fits = nofit = none_ok = none_bad = picked = 0
            for k, c in res.items():
                j = J.get(f"{jm}|{k}")
                if not j: continue
                n += 1; pid = c.get(m)
                if pid is None:
                    if j.get("wanted") is False or j.get("wanted") is None: none_ok += 1
                    else: none_bad += 1
                else:
                    picked += 1; v = j["verdicts"].get(pid)
                    if v == "fits": fits += 1
                    elif v == "none": nofit += 1
                    else: nofit += 1
            out[f"{jm} judge | {m}"] = {"sentences": n, "picked": picked, "fits": fits, "does_not_fit_or_should_be_none": nofit, "none_right": none_ok, "none_but_a_sticker_was_wanted": none_bad}
    d["report"] = out; save(d); say(json.dumps(out, indent=1)); say(f"money: {d.get('choose_money')} {d.get('judge_money')}")
if __name__ == "__main__":
    for step in sys.argv[1:]: globals()[step]()
