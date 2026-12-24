"""the approved works 1..10 one after the other (step 2 and 3)"""
import sys; sys.path.insert(0, "research/foundation/growing/cut"); from block import *
def make(i, st, taste, run, name=None, start=None):
    t = talk(i); d = s = 0; notes = []; log = []
    a = start or sonnet(run, t, st, "work"); d += a["dollars"]; s += a["seconds"]; R, story, others = a["rows"], a["story"], a["others"]; first = a["first"]; judge = 0; say = None
    for rnd in (1, 2):
        ok, N, dj, _ = client(run, t, R, taste, say); judge += dj; log.append({"round": rnd, "rows": R, "story": story, "approve": ok, "notes": N})
        if ok or not N: break
        for n in N: notes.append({**n, "round": rnd, "on": R})
        say = [f"({n['row']}) {n['text']}" if n.get("row") else n["text"] for n in N]
        a = sonnet(run, t, st, "work after notes", R, say); d += a["dollars"]; s += a["seconds"]
        if a["rows"]: R, story, others = a["rows"], a["story"], a["others"] or others
    out = []; have = {"rules": list(st["rules"])}
    for n in notes:                                         # the taking: one haiku call a note, in order, each sees the rules made just before
        x, dn = take_note(run, n, n["on"], have, t); d += dn; x["round"] = n["round"]
        if x["check"] and run_check(x["check"], R): x["check"] = None; x["check_fell"] = "the approved work itself breaks it"
        if not x["same_as"] and x["rule"]: have["rules"].append({"part": x["part"], "rule": x["rule"], "check": x["check"]})
        out.append(x)
    v, dp = patterns(run, R, story, st); d += dp; row = {p["row"]: p for p in v["pieces"]}; known = {p["id"]: p["what"] for p in st["patterns"]}
    P = lambda p: {"id": p["id"], "what": known.get(p["id"]) or p.get("what", "")}
    w = {"id": name or i, "input": {"talk": f"talks/{i}.json", "guest": t["guest"]}, "story": story, "others": others, "story_index": story_of(t, [(r["sentence_from"], r["sentence_to"]) for r in R]), "rows": R, "story_pattern": P(v["story"]), "row_patterns": [P(row[r["id"]]) for r in R],
         "new_patterns": sum(P(row[r["id"]])["id"] not in known for r in R), "pieces": [], "notes": out, "rounds": log, "first_faults": first, "seconds_long": round(total(R), 1), "dollars": round(d, 4), "judge_dollars": round(judge, 4), "seconds": round(s, 1), "standin": True, "who": "sonnet"}
    return w
if __name__ == "__main__":
    taste = read(D + "/taste.md")
    for i in range(1, 11):
        if os.path.exists(f"{D}/works/{i}.json"): continue
        w = make(str(i), store(i - 1), taste, D + "/runs/works"); save(f"{D}/works/{i}.json", w); t = talk(str(i))
        print(i, t["stories"][w["story_index"]]["kind"] if w["story_index"] is not None else None, w["story"], w["seconds_long"], "s, notes", len(w["notes"]), "new rules", sum(not n["same_as"] for n in w["notes"]), "$", w["dollars"], w["seconds"], "s", w["story_pattern"]["id"], flush=True)
        for n in w["notes"]: print("    ", n["part"], "|", n["text"], "->", n["rule"], n["check"], n["same_as"], flush=True)
