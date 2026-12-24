# What everything that is laid INTO the film has in common. A thing is one row of the edit: {"thing": kind, "from": "words", "to": "words", "near": s, "hold": s, "lead": s, ...its own keys}
from core import *
class Thing:
    mode = "over"                                                              # over: lies on the footage | behind: between the wall and the person | insert: is the whole picture for its time
    size = None
    def __init__(s, show, it, k):
        s.show, s.it, s.k, s.L = show, it, k, show.look; s.f0, s.f1, s.a, s.b = show.times(it, f"thing {k + 1} ({it.get('thing')})"); s.mode = it.get("how", s.mode); s.seed = 31 * (k + 1); s.box = None; s.ready()
        if s.f1 - s.f0 < 18: raise Wrong(f"thing {k + 1} ({it['thing']}): only {(s.f1 - s.f0) / FPS:.1f} s on the screen; take more words or \"hold\"")
        s.show.note("thing", it["thing"], s.f0, s.f1, s.box if s.mode != "insert" else [0, 0, W, H], mode=s.mode, words=" ".join(w["w"] for w in show.words[s.a:s.b + 1])[:90], **({"open": True} if s.mode == "insert" else {}))
    def ready(s): pass                                                         # finds its place (s.place) and prepares its pictures
    def place(s, w, h, like="top", inside=SAFE, shrink=(1, .85, .7, .6)):
        """the box for something w x h that never touches the face in its whole time, nor what lies there already -> s.box, and how much it had to shrink. The row's own "where" goes first"""
        T = s.show.taken(s.f0, s.f1, .06)
        for k in shrink:
            if b := free_box(T, w * k, h * k, inside, s.it.get("where", like)): s.box = b; return k
        raise Wrong(f"thing {s.k + 1} ({s.it['thing']}): there is no free place for it between \"{s.it.get('from')}\" and \"{s.it.get('to', s.it.get('from'))}\" (the face or another thing is there): take other words, or make it an insert")
    def on(s, word, default=None):
        """the frame a word begins at, looked for from this thing's first word on"""
        i = find(s.show.words, word, None, s.a)
        if i is None or i > s.b + 6:
            if default is not None: return default
            raise Wrong(f"thing {s.k + 1} ({s.it['thing']}): \"{word}\" is not said between \"{s.it.get('from')}\" and \"{s.it.get('to')}\"")
        return s.show.at(i)
    def come(s, f, f0=None):
        """0 to 1 (over 1 when the look bounces) while it arrives, in the look's own way; whole at once when the look has no movement"""
        m = s.L["motion"]; f0 = s.f0 if f0 is None else f0; return float(f >= f0) if m["in"] == "none" else ease((tick(s.L, f) - f0 + 1) / m["in_frames"], m["in"])
    def go(s, f): m = s.L["motion"]; return 1. if m["out"] == "none" else ease((s.f1 - f) / max(1, m["out_frames"]), "soft")       # 1 = still there, 0 = gone
    def draw(s, img, f, mask=None): raise NotImplementedError                  # over, behind: lays itself on img (BGR, in place); behind gets mask (1 where the person is NOT)
    def picture(s, f): raise NotImplementedError                               # insert: the whole picture, BGR
