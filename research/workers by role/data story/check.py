"""Holds one run's joined result against the order, with no picture and no model.  python check.py <folder>   (folder holds lines.json and story.json)
Writes words.json and numbers.json there, prints a JSON list of faults {"k": kind, "t": words}. The kit's own timeline is stepped with dry pictures."""
import os, sys, json, re, math
HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(HERE, "..", "..", "kinds by skill", "data story", "kit"); sys.path.insert(0, KIT)
import shutil
from said import spoken
import kit
F = []
def fault(k, t):
    if not any(x["t"] == t for x in F): F.append({"k": k, "t": t})
T = json.load(open(os.path.join(HERE, "numbers.json"), encoding="utf-8"))
SER = {k: {int(y): v for y, v in s["points"].items()} for k, s in T["series"].items()}
YEARS = sorted(SER["nor"]); COUNTRY = {"nor": r"norw", "chn": r"chin|chines", "wrl": r"world|globally|global"}
def close(v, x): return abs(v - x) <= .5 or (x < 1 and v == 1 and x >= .6)
def words_of(lines):
    """seconds for each word inside its line, by syllables"""
    L = []
    for l in lines:
        ws = str(l["text"]).split(); cost = [.09 + .15 * kit.syllables(w) + (.16 if w[-1] in ",:;" else .28 if w[-1] in ".?!" else 0) for w in ws]; k = (l["e"] - l["s"]) / max(.01, sum(cost)); t = l["s"]; q = []
        for w, c in zip(ws, cost): q.append({"w": w, "s": round(t, 3), "e": round(t + c * k * .9, 3)}); t += c * k
        L.append({"text": l["text"], "s": l["s"], "e": l["e"], "words": q})
    return {"from": "estimated", "end": L[-1]["e"], "lines": L}
def check_lines(lines):
    if not 4 <= len(lines) <= 5: fault("lines", f"there are {len(lines)} lines (4 or 5)")
    n = sum(len(l["text"].split()) for l in lines)
    if not 35 <= n <= 55: fault("lines", f"{n} words in all (35 to 55)")
    for i, l in enumerate(lines, 1):
        if re.search(r"\d", l["text"]): fault("lines", f"line {i} has digits; numbers are written as words")
        r = len(l["text"].split()) / max(.1, l["e"] - l["s"])
        if not 1.9 <= r <= 3.6: fault("lines", f"line {i} has {r:.1f} words a second (2 to 3.5)")
        if i > 1 and l["s"] < lines[i - 2]["e"] - .01: fault("lines", f"line {i} begins before line {i-1} ends")
    if lines[0]["s"] > .7: fault("lines", "line 1 starts later than 0.7 s")
    if not 17 <= lines[-1]["e"] <= 20: fault("lines", f"the last line ends at {lines[-1]['e']} s (17 to 20)")
    all_ = " ".join(l["text"] for l in lines).lower()
    for bad in ("fully electric", "all-electric", "no engine", "zero emission"):
        if bad in all_: fault("claim", f"'{bad}' claims more than the numbers say")
    if re.search(r"on the roads?", all_) and not re.search(r"\b(not|sold)\b[^.]*on the road", all_): fault("claim", "speaks of cars on the road")
    # numbers said: invented, wrong country, wrong year
    for i, l in enumerate(lines, 1):
        for sent in re.split(r"(?<=[.?!])\s+", re.sub(r"(?i)\b(twenty[ -](?:eleven|fifteen|nineteen|twenty[ -]five|twenty))(?=\s+(?!five\b)[a-z])", r"\1,", l["text"])):
            if re.search(r"\b\w+ point \w+", sent.lower()):
                m = re.search(r"\b(\w+) point (\w+)", sent.lower()); a_, b_ = spoken(m[1]), spoken(m[2])
                if a_ and b_:
                    v_ = a_[0][1] + b_[0][1] / 10
                    if not any(abs(v_ - x) < .051 for s_ in SER.values() for x in s_.values()): fault("number", f"line {i}: '{m[0]}' is not a number of the table")
                    sent = sent.lower().replace(m[0], "")
            low = sent.lower(); who = [k for k, p in COUNTRY.items() if re.search(p, low)]; S_ = spoken(sent); years = [v for _, v in S_ if v in YEARS]
            for w, v in S_:
                if v in YEARS or v == 100: continue
                after = low.split(w, 1)[1] if w in low else ""
                if re.match(r"[\s-]*(more )?(short )?(year|decade)", after):
                    if not any(abs(a - b) == v for a in YEARS for b in YEARS): fault("number", f"line {i}: '{w} years' is no difference of two given years")
                    continue
                if 1900 < v < 2100: fault("number", f"line {i}: the year '{w}' is not in the table"); continue
                if not any(close(v, x) for s in SER.values() for x in s.values()): fault("number", f"line {i}: '{w}' ({v:g}) is not a number of the table")
                elif len(who) == 1 and not any(close(v, x) for x in SER[who[0]].values()): fault("number", f"line {i}: '{w}' is said of {who[0]} but is not one of its numbers")
                elif len(who) == 1 and len(years) == 1 and len(S_) == 2 and not close(v, SER[who[0]][years[0]]): fault("number", f"line {i}: '{w}' is not {who[0]}'s number of {years[0]}")
def pictures(story):
    return [(i, b, b["picture"]) for i, b in enumerate(story.get("beats", []), 1) if isinstance(b.get("picture"), dict)]
def val(ref):
    a, _, y = str(ref).partition("."); 
    try: return a, int(y), SER[a][int(y)]
    except (KeyError, ValueError): return None
def check_story(story, lines):
    P = pictures(story); beats = story.get("beats", [])
    if not beats: fault("story", "no beats"); return
    first = beats[0].get("picture")
    if not (isinstance(first, dict) and first.get("kind") == "number" and first.get("value") == "nor.2025"): fault("order", "the first picture is not the huge number nor.2025")
    ln = [p for _, _, p in P if p.get("kind") == "line"]; co = [p for _, _, p in P if p.get("kind") == "columns"]
    if len(ln) != 1: fault("order", f"{len(ln)} line charts (one, held with \"same\")")
    if len(co) != 1: fault("order", f"{len(co)} columns charts (one, held with \"same\")")
    for p in ln:
        st = p.get("stops", [])
        if p.get("hero") != "nor": fault("order", "the line chart's hero is not Norway")
        if sum("on" in s for s in st) < 2: fault("sync", "the line chart's pen stops on fewer than 2 words")
        for s in st:
            if s.get("on") and s.get("year") in SER["nor"]:
                got = [v for _, v in spoken(s["on"])]; y = s["year"]
                if not (y in got or any(close(v, SER["nor"][y]) for v in got)): fault("sync", f"the pen reaches {y} on the words '{s['on']}', which say neither the year nor Norway's value {SER['nor'][y]:g}")
    for p in co:
        bars = p.get("bars", []); got = {str(b.get("value")) for b in bars}
        if got != {"nor.2025", "chn.2025", "wrl.2025"}: fault("order", f"the columns are {sorted(got)}, not Norway, China, World of 2025")
        for b in bars:
            v = val(b.get("value")); name = str(b.get("name", "")).lower()
            if v and not re.search(COUNTRY[v[0]], name): fault("order", f"the bar '{b.get('name')}' shows {v[0]}'s number")
            if not b.get("on"): fault("sync", f"the bar {b.get('value')} does not rise on a word")
            elif v and not any(close(x, v[2]) for _, x in spoken(b["on"])): fault("sync", f"the bar {b.get('value')} rises on '{b['on']}', which does not say {v[2]:g}")
    for i, _, p in P:
        if p.get("kind") == "number" and p.get("say") and val(p.get("value")) and not any(close(x, val(p["value"])[2]) for _, x in spoken(p["say"])): fault("sync", f"beat {i}: the number lights up on '{p['say']}', which does not say it")
        if p.get("kind") == "number" and p.get("on") and val(p.get("value")) and not any(close(x, val(p["value"])[2]) for _, x in spoken(p["on"])): fault("sync", f"beat {i}: the number lands on '{p['on']}', which does not say it")
def check_titles(story, W):
    clock = [(w["s"], v) for l in W["lines"] for ws in [l["words"]] for k, w in enumerate(ws) for _, v in spoken(" ".join(x["w"] for x in ws[k:k + 3]))[:1] if spoken(w["w"])]
    for i, b in enumerate(story.get("beats", []), 1):
        t = str(b.get("title", "")).replace("*", ""); n = b.get("line")
        if not isinstance(n, int) or not 1 <= n <= len(W["lines"]): continue
        a = W["lines"][n - 1]["s"]; e = W["lines"][n - 1]["e"]
        nums = [float(q) for q in re.findall(r"\d+(?:\.\d+)?", t)] + [v for _, v in spoken(t)]
        for v in nums:
            if 1900 < v < 2100:
                if int(v) not in YEARS: fault("number", f"title of beat {i}: the year {v:g} is not in the table")
                continue
            if v == 100 or v < 2: continue
            if not any(close(v, x) for s in SER.values() for x in s.values()) and not any(abs(a_ - b_) == v for a_ in YEARS for b_ in YEARS): fault("number", f"title of beat {i}: {v:g} is not a number of the table")
            elif i == 1 or v in (100,): pass
            elif not any(close(v, w) and s <= a + .8 for s, w in clock) and any(close(v, x) for s_ in SER.values() for x in s_.values()): fault("early", f"title of beat {i} tells {v:g} before the voice says it")
def run(folder):
    try:
        lines = json.load(open(os.path.join(folder, "lines.json"), encoding="utf-8"))["lines"]; lines[0]["s"] + lines[-1]["e"] + len(lines[0]["text"])
        for l in lines: float(l["s"]), float(l["e"]), l["text"].split()
    except Exception as e: fault("parse", f"lines: cannot be read ({type(e).__name__}: {e})"); return
    check_lines(lines)
    try: story = json.load(open(os.path.join(folder, "story.json"), encoding="utf-8"))
    except Exception as e: fault("parse", f"story.json does not parse ({e})"); return
    W = words_of(lines); json.dump(W, open(os.path.join(folder, "words.json"), "w", encoding="utf-8"), indent=1)
    shutil.copy(os.path.join(HERE, "numbers.json"), os.path.join(folder, "numbers.json"))
    try: check_story(story, lines); check_titles(story, W)
    except Exception as e: fault("parse", f"story.json has a wrong shape ({type(e).__name__}: {e})")
    try:
        import story as ST
        import copy
        S = ST.Story(copy.deepcopy(story), W, os.path.join(folder, "numbers.json"))
        for f in S.check():
            m = re.search(r"the voice says '([a-z]+)' \(line (\d+)\)", f)      # "one point four" is shown as 1.4: the kit hears a lone "four" (false alarm)
            if m and re.search(r"point[ -]" + m[1] + r"\b", lines[int(m[2]) - 1]["text"].lower()): continue
            fault("kit", f)
    except Exception as e:
        kind = "kit" if type(e).__name__ == "Fault" else "crash"
        for x in str(e.args[0] if e.args else e).split("\n"): fault(kind, x if kind == "kit" else f"{type(e).__name__}: {x}")
def dedupe():
    seen, out = set(), []
    for x in F:
        key = (x["k"], re.sub(r"^[\d.]+(-[\d.]+)? s: ", "", x["t"]))
        if key not in seen: seen.add(key); out.append(x)
    return out
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); run(os.path.abspath(sys.argv[1])); print(json.dumps(dedupe(), ensure_ascii=False, indent=1))
