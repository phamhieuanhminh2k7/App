# Three notes of an imagined user on v2. A Haiku router says who has to work; only that seat is called.
import sys, os, json, time, shutil
sys.path.insert(0, "research/night of roles/words A orchestrator")
import pipe as W
A = W.A; BASE = A + "/runs/v2"
NOTES = {"fix1": "On the line about the tallest building, BUILDING should be the big word, not TALLER.", "fix2": "I don't like the third moment, make it calmer.", "fix3": "The whole thing in warmer colours, please."}
def one(name):
    run = A + "/runs/" + name; os.makedirs(run + "/work", exist_ok=True)
    for f in ("plan.json", "agents.json", "times.json", "score.json"): shutil.copy(BASE + "/" + f, run + "/" + f)
    if os.path.exists(run + "/ledger.jsonl"): os.remove(run + "/ledger.jsonl")
    note = NOTES[name]; p, t, logs = W.read(run + "/plan.json"), W.read(run + "/times.json"), W.read(run + "/agents.json"); before = W.read(run + "/score.json")["screens"]; start = time.time()
    rows = "\n".join(f"{i + 1}. " + " ".join(f"{k}:{w['w']}" for k, w in list(enumerate(t['words']))[m['first']:m['last'] + 1]) for i, m in enumerate(p["moments"]))
    r = W.call(run, "note router", "haiku", f"""A user's note about a words-on-screen video. The screens (number. wordnumber:word):
{rows}
THE NOTE: "{note}"
Answer with ONLY JSON: {{"kind": "big_word" | "calmer" | "colours" | "other", "screen": <screen number or null>, "word": <word number that should be big, or null>}}""", None, effort="low")
    w = W.json_of(r["text"]); seat = None; i = (w.get("screen") or 1) - 1
    nth = next((k for k, x in enumerate("first second third fourth fifth sixth seventh eighth ninth tenth".split()) if x + " moment" in note.lower() or x + " screen" in note.lower()), None)
    if nth is not None and nth != i: w["router_said"] = i + 1; i = nth; w["screen"] = nth + 1                # an ordinal is read by code
    if w["kind"] == "big_word":
        p["moments"][i]["hero"] = w["word"]; m = W.moment(p, t, i); old = logs[i]["settings"].get("picture"); st = W._base.alone(logs[i]["settings"], m["hero"])
        d = W.screen(m, st); d = W.with_picture(d, m, old) if old is not None else d
        logs[i]["settings"] = dict(st, picture=old); logs[i]["screen"] = d; seat = "code only: the word gets its own line and the stress; no worker again"
    elif w["kind"] == "calmer":
        m = W.moment(p, t, i); calm = {n: W.CAT[n].LINE for n in ("quiet_line", "build_poster", "final_hold")}
        r = W.call(run, "calmer (settings)", "haiku", f"""One screen of a words-on-screen video was "too much". It used the treatment {p['moments'][i]['agent']}{' with the picture ' + p['moments'][i]['pic'] if p['moments'][i].get('pic') else ''}. Pick the calmer treatment: {json.dumps(calm)}. Keep the picture only if it stands still and quiet.
Answer with ONLY JSON: {{"treatment": name, "keep_picture": true|false}}""", None, effort="low"); c = W.json_of(r["text"])
        p["moments"][i]["agent"] = c["treatment"] if c["treatment"] in calm else "quiet_line"; st = logs[i]["settings"]; d = W.screen(W.moment(p, t, i), st)
        if c["keep_picture"] and st.get("picture") is not None: d = W.with_picture(d, m, st["picture"])
        for ln in d["lines"]: ln["in"] = "cut"
        logs[i]["screen"] = d; logs[i]["calm"] = True; seat = f"Haiku on settings: treatment -> {c['treatment']}, picture kept: {c['keep_picture']}; code redraws"
    elif w["kind"] == "colours":
        C = p["look"]["colours"]
        r = W.call(run, "colour sheet", "haiku", f"""The colour sheet of a video: {json.dumps(C)}. Grounds used: paper (text ink), night (text paper), sun (text ink). The note: "{note}"
Change the hex values so the whole video feels warmer. Keep paper very light, ink and night very dark, so that text stays easy to read. Answer with ONLY the JSON object with the same names.""", None, effort="low"); new = W.json_of(r["text"])
        p["look"]["colours"] = {k: (new[k] if k in new and str(new[k]).startswith("#") and len(new[k]) == 7 else v) for k, v in C.items()}; W.mend_plan(p, t)
        seat = "Haiku rewrites the colour sheet; no screen is drawn anew (screens name their colours)"
    W.write(run + "/plan.json", p); W.write(run + "/agents.json", logs)
    # only the screen the note is about is replaced in the finished score; the others are left as they were seen
    score = W.read(run + "/score.json")
    if w["kind"] == "colours": score["look"]["colours"] = p["look"]["colours"]
    else: new_ = logs[i]["screen"]; new_["enter"] = score["screens"][i]["enter"]; score["screens"][i] = new_
    W.write(run + "/score.json", score); F = W.K.Film(run + "/score.json"); rep = {"faults_whole_film": F.check()[0], "every_frame_faults": W.every_frame(F)}
    after = W.read(run + "/score.json")["screens"]; changed = [k + 1 for k, (a, b) in enumerate(zip(before, after)) if a != b]
    rows = [json.loads(l) for l in open(run + "/ledger.jsonl", encoding="utf-8")]
    out = {"note": note, "routed": w, "seat": seat, "dollars": round(sum(x["dollars"] for x in rows), 5), "calls": len(rows), "seconds": round(time.time() - start, 1), "screens_changed": changed, "faults": rep["faults_whole_film"] + rep["every_frame_faults"]}
    W.write(run + "/fix.json", out); print("FIX", json.dumps(out, ensure_ascii=False))
    n = 3 if name != "fix3" else 1
    W.stills(run, [str(i + 1)] if name != "fix3" else ["1", "8", "13", "14"], "still")
if __name__ == "__main__":
    for n in sys.argv[1:]: one(n)
