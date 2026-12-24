# What every agent of the catalogue shares. A "moment" m = {words:[{w,s,e}], n, hero, ground, assign...}
import re
def plain(w): return re.sub(r"[^\w]", "", w).lower()
def split(w):
    """'paper.' -> ('paper', '.')"""
    x = re.match(r"^(.*?)([^\w%]*)$", w, re.U); return x[1], x[2]
def ref(m, i):
    """the name the drawing tool knows word i of this moment by: fold, fold#2"""
    k = plain(m["words"][i]["w"]); n = sum(plain(x["w"]) == k for x in m["words"][:i + 1]); return f"{k}#{n}" if n > 1 else k
def token(m, i, stress=(), figure=None):
    core, tail = split(m["words"][i]["w"])
    if figure: core = f"{core}:={figure}".replace("::", ":") if not core.endswith(":") else f"{core}={figure}"
    return (f"*{core}*" if i in stress else core) + tail
def lines(m, st, figure=None, **per):
    """the lines of a screen from the settings: st['lines'] = [[0,1],[2]] (word numbers), st['stress'] = [2]"""
    S = st.get("stress", []); out = []
    for L in st["lines"]:
        ln = {"say": " ".join(token(m, i, S, figure[1] if figure and figure[0] == i else None) for i in L)}
        if any(i in S for i in L): ln.update(per.get("big", {}))
        ln.update(per.get("every", {})); out.append(ln)
    return out
def poster(m, st, **more): return {"poster": True, "lines": lines(m, st, more.pop("figure", None), big=more.pop("big", {})), **more}
def word_of(st, key, default=None):
    v = st.get(key, default); return v if isinstance(v, int) else default
def first_stress(st): return st["stress"][0]
def alone(st, i):
    """the word an act falls on stands on a line of its own, or it would run into its neighbour"""
    out = []
    for L in st["lines"]:
        if i not in L: out.append(L); continue
        k = L.index(i); out += [x for x in (L[:k], [i], L[k + 1:]) if x]
    return dict(st, lines=out, stress=[i])
