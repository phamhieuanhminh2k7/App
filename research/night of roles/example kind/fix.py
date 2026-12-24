# Three notes of an imagined user on video v1. A Haiku reads the note and says who is needed; only that one is called; code redraws.
import copy, json, os, sys, shutil, tempfile, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
sys.stdout.reconfigure(encoding="utf-8")
import pipeline as P
from catalogue import AGENTS
from shoot import node, checks
from PIL import Image, ImageDraw, ImageFont
NOTES = ["I don't like the picture for \"I couldn't take a holiday\", give me another idea.",
         "Less pictures, it is too busy.",
         "The slanted word in line 3 should be \"me\"."]
W, M = P.W, P.M
def script(): return "\n".join(f"line {m['m']}: " + " ".join(f"{i}:{W[i]['w']}" for i in range(m["from"], m["to"] + 1)) for m in M)
def fix(n, note):
    name = f"fix_{n}"; run = os.path.join(H, "runs", name); shutil.rmtree(run, True); os.makedirs(run)
    plan = json.load(open(os.path.join(H, "runs", "a_opus", "plan.json"), encoding="utf-8")); rows = plan["rows"]; old = copy.deepcopy(rows)
    sets = {r["ms"][0]: r.get("set") for r in json.load(open(os.path.join(H, "runs", "a_opus", "film.json"), encoding="utf-8")) if r["agent"] != "talk"}
    t0 = time.time()
    route = P.parse(P.ask(run, "router of the note", "haiku", f"""A user of a video app left a note on a video. The video's lines:\n{script()}\n\nTHE NOTE: {note}

Answer with only JSON: {{"kind": "new_idea" (another picture for one place) | "less_pictures" | "slanted_word", "line": line number or null, "word": the number of the wished word or null}}""", "route", effort="low"))
    called = ["router (Haiku)"]
    pics = [r for r in rows if r["a"] not in ("talk", "punch_in", "same")]
    if route["kind"] == "slanted_word":
        word = P.to_int(route["word"]); line = next((m["m"] for m in M if m["from"] <= word <= m["to"]), None)
        rows[line - 1]["slant"] = word; called.append("code")
        changed = [line]
    elif route["kind"] == "less_pictures":
        drop = P.parse(P.ask(run, "editor, picks pictures to drop", "haiku", f"""The video is too busy. Its picture moments:\n""" + "\n".join(f"line {r['m']}: \"{' '.join(W[i]['w'] for i in range(M[r['m'] - 1]['from'], M[r['m'] - 1]['to'] + 1))}\" -> {r.get('idea')}" for r in pics) +
            f"""\n\nPick {round(len(pics) / 3)} of them to go back to the speaker alone: the ones that add least (keep the strongest claims, the first and the last). Answer with only JSON: {{"drop": [line numbers]}}""", "drop", effort="low"))["drop"]
        drop = [int(x) for x in drop]; changed = []
        for k, r in enumerate(rows):
            if r["m"] in drop and r["a"] not in ("talk", "punch_in"):
                r["a"] = "talk"; changed.append(r["m"]); j = k + 1
                while j < len(rows) and rows[j]["a"] == "same": rows[j]["a"] = "talk"; changed.append(rows[j]["m"]); j += 1
        called.append("editor (Haiku)")
    else:
        line = int(route["line"]); r = rows[line - 1]; m = M[line - 1]
        a = P.parse(P.ask(run, "opus, one new idea", "opus", f"""{P.catalogue_text()}\n\n{P.LOOK}\n\nThe user does not like the picture of ONE moment of a planned video and wants another idea.
THE VIDEO (line: words -> agent)\n""" + "\n".join(f"{x['m']}: {' '.join(W[i]['w'] for i in range(M[x['m'] - 1]['from'], M[x['m'] - 1]['to'] + 1))} -> {x['a']}{' [' + x['obj'] + ']' if x.get('obj') else ''}" for x in old) +
            f"""\n\nTHE MOMENT: line {line}: """ + " ".join(f"{i}:{W[i]['w']}" for i in range(m["from"], m["to"] + 1)) + f"""\nNOW: {r['a']}: {r.get('idea')}
Give a DIFFERENT idea: another agent, not the same as the lines before and after. Answer with only JSON, one row: {{"m": {line}, "a": "agent", "idea": "...", "obj": null, "big": null, "slant": word number or null, "at": "top|left|right|bottom", "in": "cut|flash|blur|whip", "must": ["1 or 2 checkable lines"]}}""", "idea", system=P.SYS + "\n\n" + P.SKILL))
        new, _ = P.mend([a if x["m"] == line else x for x in old]); rows = new; changed = [line]; called.append("planner (Opus, one moment)")
    pieces = P.groups(rows)
    todo = [p for p in pieces if set(p["ms"]) & set(changed) and AGENTS[p["a"]][2] and route["kind"] == "new_idea"]
    for p in pieces:
        if p not in todo and p["ms"][0] in sets: p["set"] = sets[p["ms"][0]]
    if todo:
        _, logs = P.agents_work(run, todo); called += [f"{p['a']} (Haiku) + its reviewer" for p in todo]
    seconds_models = time.time() - t0
    film, joins = P.join(pieces); P.save_job(run, film)
    led = [json.loads(l) for l in open(os.path.join(run, "ledger.jsonl"), encoding="utf-8")]
    dollars = sum(x["dollars"] for x in led)
    return {"note": note, "route": route, "called": called, "lines_changed": changed, "dollars": round(dollars, 5), "seconds_models": round(seconds_models, 1), "name": name}
if __name__ == "__main__":
    res = [fix(i + 1, n) for i, n in enumerate(NOTES)]
    for r in res:
        r["faults"] = checks(r["name"])["faults"]; print(json.dumps(r, ensure_ascii=False))
    json.dump(res, open(os.path.join(H, "runs", "fixes.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    # before / after, one row a fix
    moment = {1: 9, 2: None, 3: 3}
    w, h = 480, 270; im = Image.new("RGB", (w * 2 + 12, 3 * (h + 30)), (45, 45, 50)); d = ImageDraw.Draw(im); font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 17)
    for k, r in enumerate(res):
        ln = moment[k + 1] or r["lines_changed"][0]; t = round(M[ln - 1]["e"] - .12, 2)
        for col, run in enumerate(("a_opus", r["name"])):
            tmp = tempfile.mkdtemp(prefix="exk-"); node(os.path.join(H, "runs", run, "job.json"), "stills", str(t), tmp)
            y = k * (h + 30); im.paste(Image.open(os.path.join(tmp, "s00.jpg")).resize((w, h), Image.LANCZOS), (col * (w + 12), y + 26))
            d.text((col * (w + 12) + 4, y + 4), ("after: " if col else "before: ") + r["note"][:52], font=font, fill=(255, 220, 60)); shutil.rmtree(tmp, True)
    im.save(os.path.join(H, "fixes.png")); print("fixes.png")
