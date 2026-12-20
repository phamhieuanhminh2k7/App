# The test sentences: every sentence the narrator says in the owner's five voice files (read only), in order, with the sentences around them.
import os, re, json, sys
W = "D:/Claude/Among us (2)/work"
FILES = ["video 01 - voted out by the dead", "video 02 - I watched myself on cams", "video 03 - the yellow sign", "video 04 - the gavel", "video 05 - if not then me"]
def all_sentences():
    out = []
    for v in FILES:
        t = open(os.path.join(W, v, "script", "2 - voice.md"), encoding="utf-8").read(); say = re.findall(r"^Say:\s*(.+)$", t, re.M); text = " ".join(say)
        S = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if len(s.strip()) > 8]
        t = 0.0
        for i, s in enumerate(S):
            out.append({"video": v[:8], "i": i, "t": round(t, 1), "text": s, "before": S[i - 1] if i else "", "after": S[i + 1] if i + 1 < len(S) else ""}); t += len(s.split()) / 3.6      # about 215 words a minute
    return out
def forty():
    """8 sentences from each video, spread evenly (the same every time)"""
    A = all_sentences(); out = []
    for v in FILES:
        L = [a for a in A if a["video"] == v[:8]]; step = len(L) / 8; out += [L[int(k * step + step / 2)] for k in range(8)]
    return out
if __name__ == "__main__":
    A = all_sentences(); print(len(A), "sentences"); [print(x["video"], x["text"][:100]) for x in forty()]
