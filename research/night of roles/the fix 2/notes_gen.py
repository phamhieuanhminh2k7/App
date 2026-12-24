# 80 notes by a Haiku playing impatient users. Written to notes.json and not looked at before the path is frozen.
from common import *
import re
SEEN = {"data": "Charts on an upright video: huge counting numbers, piles of coins drawn as stacked bars, rows of small figures of people, headings and small subtitles. Backgrounds change between cream, black and pale blue. Orange marks the poorest half.",
        "map": "A dark globe that zooms into southern Africa; countries are coloured (a green one, a red one inside it), a name label, a big '40x' number, little dots and a line for a water tunnel, subtitles low in the picture.",
        "paper": "The narrator's words stand big on a plain background (cream, blue or black). Under them one red sheet of paper folds into a thick block with a number on it, next to a yellow finger, hand, tower, a space line and the Moon.",
        "bees": "Words big and white low or high on an orange ground; one simple drawing at a time: a spoon of honey with bees, a globe with a flying bee, flowers, a honey jar, a honeycomb."}
KINDS = "size, colour, move, earlier/later, slower/faster, bouncy, comes-from-a-side, calmer/livelier, simpler, remove, add-something, another-drawing, change-a-word, keep-longer, whole-look, vague-dislike, two-wishes, not-there"
WHO = {"data": "a hurried small-business owner who types short and sloppy", "map": "a picky teenager who watches on a phone", "paper": "an older teacher, polite but impatient, long sentences", "bees": "a blunt marketing person who uses vague design talk"}
run = f"{HERE}/runs/notes"; os.makedirs(run, exist_ok=True); out = []
def one(n):
    v = Video(n); ws = v.words["words"]; s, cur = [], []
    for w in ws:
        cur.append(w)
        if re.search(r"[.!?]$", w["w"]) or w is ws[-1]: s.append(f"[{cur[0]['s']:.0f} s] " + " ".join(x["w"] for x in cur)); cur = []
    p = f"""Play {WHO[n]}. You just watched your own {v.length:.0f}-second video and you want it changed. Write 20 SEPARATE notes, each as you would really type it into the app, each about something different. Never use the app's inner names or numbers of things.
What the narrator says:
{chr(10).join(s)}
What you see: {SEEN[n]}
Spread the 20 over these sorts, at least one of each of most: {KINDS}. Some clear, some loose or vague, some with a spelling slip. Four or five about movement. Each note has the second where you pressed pause.
Answer with only a JSON list: [{{"note": "...", "second": 12, "sort": "one of the sorts"}}]"""
    r = role_run.call(run, f"user|{n}", "haiku", p, f"{run}/{n}.txt", timeout=300)
    L = json.JSONDecoder().raw_decode(r["text"][r["text"].find("["):])[0][:20]
    return [{"id": f"{n}{i + 1:02d}", "video": n, "note": x["note"], "at": float(x["second"]), "sort": x.get("sort", "")} for i, x in enumerate(L)]
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(4) as pool:
    for L in pool.map(one, JOBS): out += L
json.dump(out, open(f"{HERE}/notes.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(len(out), "notes written")
