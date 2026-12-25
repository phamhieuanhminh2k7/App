"""The films looked at, by short name, with the project whose script, seconds and voice belong to them."""
import glob, json, os, re
P = "cache/inside the app/user/projects/"; O = "research/inside the app/one time/"
T = {"1": "what_your_inventory_really_weighs", "2": "the_fastest_thing_is_a_rowing_boat", "3": "buckets_are_the_strongest_item", "4": "this_guy_digs_faster_than_a_tunnel_machi"}
num = lambda p: int(re.search(r"v(\d+)\.\w+$", p)[1])
def newest(pat): L = [x for x in glob.glob(pat) if 1]; L = [x for x in L if re.search(r"v\d+\.\w+$", x)]; return max(L, key=num) if L else None
def home(n): return "projects/your_cat_is_the_boss" if n == "cat" else P + T[n[1]]
def film(n):
    if n[0] == "o": return O + {"1": "v1/film before note.mp4", "2": "v2/film.mp4", "3": "v3/film.mp4"}[n[1]]
    return newest(home(n) + "/flow/mc/cut/video v*.mp4") or newest(home(n) + "/flow/studio/cut/video v*.mp4")
def text(n, d): f = newest(home(n) + f"/flow/{d}/v*.json"); return json.load(open(f, encoding="utf8")) if f else {"text": ""}
def words(n): return [(w, int(k)) for w, k in re.findall(r"(\S+)@(\d+)", text(n, "seconds" if n != "cat" else "seconds")["text"])]
def voice(n): L = (glob.glob(home(n) + "/flow/mc/voice *.wav") + glob.glob(home(n) + "/flow/studio/*.wav") + glob.glob(home(n) + "/flow/voice/*.wav")); return max(L, key=os.path.getmtime) if L else None
def subs(n):
    W = words(n); i = 0; out = []
    for l in text(n, "subs")["text"].splitlines():
        m = re.match(r"^(.+?) \| *(\d+) *\|", l)
        if not m or l.startswith("Received"): continue
        k = len(m[1].split()); out.append([m[1], W[i][1], None, int(m[2])]); i += k
    for p, q in zip(out, out[1:]): p[2] = q[1] - 1
    if out: out[-1][2] = 99999
    return out
