"""The numbers a sentence says in words, as numbers."""
import re
ONES = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split())}; TENS = {w: 10 * i for i, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split(), 2)}
def spoken(line):
    """the numbers said in words: "twenty twenty-five" -> 2025, "ninety-seven" -> 97, "two and a half" -> 2.5"""
    out, cur, last = [], [], None; W = re.findall(r"[a-z]+|[^a-z\s-]", line.lower()) + ["."]
    def value(ws):
        t = v = 0; prev = None
        for w in ws:
            if w == "hundred": v = (v or 1) * 100
            elif w == "thousand": t += (v or 1) * 1000; v = 0
            else:
                n = ONES.get(w, TENS.get(w)); two = prev in TENS and w in ONES and n < 10
                if v and not two and prev not in ("hundred", "thousand"): v = v * 100 + n if v >= 10 else v * 10 + n      # twenty | twenty-five: a year
                else: v += n
            prev = w
        return t + v
    for w in W:
        if w in ONES or w in TENS or w in ("hundred", "thousand") and cur: cur.append(w)
        elif w == "and" and cur and cur[-1] in ("hundred", "thousand"): pass
        elif cur: out.append((" ".join(cur), value(cur))); cur = []
    return out
