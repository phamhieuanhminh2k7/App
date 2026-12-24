"""placing by code alone: the piece's own last approved place, else the middle one of the last three approved videos. No model."""
from parts import *
import statistics as S
def place(st, piece):
    R = [r for w in st.works for r in w["rows"]]; own = [r for r in R if r["piece"] == piece]
    if own: return {k: own[-1][k] for k in "xywh"}
    L = [r for w in st.works[-3:] for r in w["rows"]]; return {k: S.median(r[k] for r in L) for k in "xywh"}
if __name__ == "__main__":
    for n in range(2, 11):
        w = work(n)
        if not w: continue
        st = upto(n - 1); made = [{**r, **place(st, r["piece"])} for r in w["rows"]]; hb = habits(upto(n - 1)); print(n, "agree", round(agree("placing", w["input"], made, w["rows"], set(st.lib)), 2), "| habits of the works before, broken by this approved work:", [q["rule"].split(" (so")[0] for q in hb if run_check(q["check"], flat(w["input"], w["rows"]))])
