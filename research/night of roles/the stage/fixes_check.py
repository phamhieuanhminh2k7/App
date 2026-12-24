# every fix of the night, before against after: what changed that the note did not name.   python fixes_check.py
import sys, json
sys.path[:0] = ["research/night of roles/the stage", "engine"]
import safe, trace_words, stage_checks as C
from run import save
N = "research/night of roles"; H = N + "/the stage"
B, A, D = N + "/words B layers/runs/", N + "/words A orchestrator/runs/", N + "/the drawer/videos/"
# (the note, before, after, what the note names: screens / word numbers / attributes)
FIXES = [
 ("B: 'memory should be big, not leaks' (screen 5)", B+"first/score.json", B+"fix_big/score.json", {"screens": (5,)}),
 ("B: 'third moment calmer' (screen 3)", B+"first/score.json", B+"fix_calm/score.json", {"screens": (3,)}),
 ("B: 'warmer colours'", B+"first/score.json", B+"fix_warm/score.json", {"attrs": ("colour",)}),
 ("A: 'BUILDING big, not TALLER' (screen 13)", A+"v2/score.json", A+"fix1/score.json", {"screens": (13,)}),
 ("A: 'third moment calmer' (screen 3)", A+"v2/score.json", A+"fix2/score.json", {"screens": (3,)}),
 ("A: 'warmer colours'", A+"v2/score.json", A+"fix3/score.json", {"attrs": ("colour",)}),
 ("drawer: 'flowers stay two phrases longer'", D+"bees/score.json", D+"bees fix stay/score.json", {"names": ("flowers",)}),
]
def names_changed(a, b):
    """which named drawings are on screen at other seconds"""
    def spans(t): 
        S = {}
        for f in t["frames"]:
            for n in f["names"]: S.setdefault(n, set()).add(f["t"])
        return S
    x, y = spans(a), spans(b)
    return {n: (len(x.get(n, set()) - y.get(n, set())) / 10, len(y.get(n, set()) - x.get(n, set())) / 10) for n in set(x) | set(y) if x.get(n) != y.get(n)}
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); cache = {}; out = []
    for note, a, b, allow in FIXES:
        for p in (a, b):
            if p not in cache:
                with safe.heavy("the stage: a fix"): cache[p] = trace_words.trace(p)
        x, y = cache[a], cache[b]; named = allow.pop("names", None)
        changes, un = C.diff(x, y, **allow)
        extra = ""
        if named is not None:
            nc = names_changed(x, y); un = [c for c in changes]; extra = "; drawings on other seconds (lost, gained): " + ", ".join(f"{n} -{v[0]:.1f}/+{v[1]:.1f} s" for n, v in nc.items())
            unn = {n: v for n, v in nc.items() if n not in named and v[0] > .5}
            extra += f"; NOT ASKED: {', '.join(unn) or 'none'}"
        s = sorted({c[0] for c in un}); kinds = sorted({c[2] for c in un})
        line = f"{note}\n   changed {len(changes)} things; not named by the note {len(un)}" + (f" on screens {s} ({', '.join(kinds)})" if un else "") + extra + ("" if changes else "   NOTHING CHANGED: say 'I could not', not 'done'")
        print(line); out.append(line)
        for c in un[:6]: print("      ", c)
    open(H + "/fixes checked.txt", "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
