"""the tidying: a library of one-video pieces is turned ONCE into a few general families.  python .../families.py K  -> families/<K>.json + pieces"""
from parts import *
import common
def tidy(k):
    st = upto(k); run = f"{H}/runs/families{k}"; use = {}
    for w in st.works:
        for r in w["rows"]: use.setdefault(r["piece"], []).append(f"\"{r['shows']}\" {json.dumps(r['props'], ensure_ascii=False)}")
    q = (f"A channel, {CLIENT}, has a library of drawn pieces. Every piece was made for one video, so it is too special and the next video can hardly use one. Turn the library into a FEW GENERAL pieces (at most 8), so that most pictures of ANY later video of this channel can be made from them without a new drawing.\n"
         + rules_text(st.rules, ["choosing", "inputs", "drawing"]) + "\nTHE PIECES NOW, and what each was used for:\n" + "\n".join(card(i, x["card"]) + "\n   used: " + " / ".join(use.get(i, [])[:2]) for i, x in st.lib.items())
         + "\n\nRules for a general piece: ONE thing people know at a glance (a jar that fills, a card, a paper bill, a price tag, two boxes side by side, a calendar page...). The states are what this thing can DO, in an order that later videos may use partly (a video may take only some of its states, and may go back). Everything that belongs to one story (names, sums, how full, how many, a kind out of a short list) is a prop; a prop may be empty text and then nothing is drawn for it. Not two pieces for the same thing."
         + '\nAnswer with only JSON: {"new":[' + NEWFORM + ', ...],"covers":{"<old piece>":"<general piece that can do its work>", ...}}')
    def chk(v):
        if not isinstance(v, dict): return ["answer {new, covers}"]
        n = newdict(v.get("new")); return new_faults(n, {}) + ([] if len(n) <= 8 else ["at most 8 pieces"]) or [f"old piece '{i}' is covered by '{(v.get('covers') or {}).get(i)}', which is not one of the new" for i in st.lib if (v.get("covers") or {}).get(i) not in n]
    a = ask_json(run, "families", "sonnet", q, chk); new = newdict(a["value"]["new"]); covers = a["value"]["covers"]; print("families", list(new), "from", len(st.lib), f"${a['dollars']:.3f}", a["faults"], flush=True)
    def one(i, c):                                                            # drawn with the old pieces it replaces as examples
        s2 = copy.copy(st); mine = [o for o, n in covers.items() if n == i and o in st.lib][-2:]; s2.lib = {o: st.lib[o] for o in mine} or dict(list(st.lib.items())[-1:]); return draw_many(run, [(i, i, c)], "sonnet", s2)[i]
    D = dict(zip(new, many([lambda i=i, c=c: one(i, c) for i, c in new.items()], 4))); cost = a["dollars"] + sum(d["dollars"] for d in D.values())
    for i, d in D.items(): save(f"{H}/families/{k}_{i}.js", d["code"]); print("  ", i, [x[0] for x in d["first"]], "->", [x[0] for x in d["faults"]], f"${d['dollars']:.3f}", flush=True)
    save(f"{H}/families/{k}.json", {"k": k, "pieces": [{"id": i, "card": c, "file": f"families/{k}_{i}.js", "faults": [f[:3] for f in D[i]["faults"]]} for i, c in new.items()], "covers": covers, "dollars": round(cost, 4)}); print(f"tidied for ${cost:.3f}")
    from drawtest import strip, pic
    J = [strip(i, new[i], D[i]["code"]) for i in new]; ims = [pic(R["shots"], new[R["key"]]["states"]) for R in chrome(J)]; W = Image.new("RGB", (max(i.width for i in ims), 262 * len(ims)), (236, 236, 236)); [W.paste(i, (0, n * 262)) for n, i in enumerate(ims)]; W.save(f"{H}/families/{k}.png")
class Tidy(Store):
    """the store after the tidying: the general pieces instead of the old ones; the works stay as examples of timing and placing"""
    def __init__(s, k, rules=True):
        super().__init__(range(1, k + 1)); f = load(f"{H}/families/{k}.json"); s.lib = {p["id"]: {"card": p["card"], "code": read(f"{H}/{p['file']}")} for p in f["pieces"]}
        for w in s.works: w["rows"] = [{**r, "piece": f["covers"].get(r["piece"], r["piece"])} for r in w["rows"]]
if __name__ == "__main__": tidy(int(sys.argv[1]))
