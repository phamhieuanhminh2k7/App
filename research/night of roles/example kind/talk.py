# The talk (written for this test, nobody says it) and its word seconds at 2.6 words a second. Code cuts it into moments.
TEXT = """For two years I was the only one who knew how anything worked. Every question came to me.
Where is the invoice, what do we charge, who calls the angry customer. I thought that made me important.
It actually made me a bottleneck. I couldn't take a holiday, not even one day. So I did something boring.
Every time somebody asked me a question, I wrote the answer down, once. The first month it felt slow.
By month six we had two hundred pages, and my phone went quiet. A new hire used to need three weeks.
Now she needs four days. Your memory does not grow with your company. A page does.
So write it down once, and let it work while you sleep."""
import os
MORE = {
"2": """I used to give a discount to anyone who asked. It felt kind. One Friday I added it up, and we had given away a whole month of rent.
So I put one price on the wall. Same for my cousin, same for a stranger. People argued for about two weeks.
Then they stopped. The ones who only wanted it cheap left. Three of my best clients told me they never noticed.
Now quoting takes one minute instead of an afternoon. A price is not a negotiation. It is a promise. Say it once, and look them in the eye.""",
"3": """My first hire was my friend. We opened at seven, we closed at nine, and we never wrote down who did what.
So we both did the fun part. Nobody did the taxes. Nobody called the supplier. By spring the shelves were half empty and we were not talking.
I almost lost the shop and the friend. What saved us was one sheet of paper with two columns. His name, my name, six jobs each.
It is not romantic. But you cannot be angry at someone for a job that was never theirs.""",
"4": """Every Monday we had a meeting that lasted two hours. Twelve people in one room. I did most of the talking.
I thought that was leadership. Then my designer asked what it cost. I did the math. That is twenty four hours of work, every single week.
We cut it to fifteen minutes, standing up. Each person says one thing that is stuck. Everything else goes in a message.
The first week was awkward. Now the room is empty by nine fifteen, and the work starts before the coffee is cold."""}
def words(text=None):
    text = text or (MORE[os.environ["TALK"]] if os.environ.get("TALK", "1") != "1" else TEXT)
    out, t = [], 0.3
    toks = text.split()
    lens = [len(w.strip(".,")) + 3 for w in toks]; k = (len(toks) / 2.6 - 0.22 * sum(w[-1] in ".?" for w in toks) - 0.08 * sum(w[-1] == "," for w in toks)) / sum(lens)
    for w, n in zip(toks, lens):
        d = n * k; out.append({"w": w, "s": round(t, 2), "e": round(t + d, 2)}); t += d
        t += 0.22 if w[-1] in ".?" else 0.08 if w[-1] == "," else 0
    return out
def moments(W):
    """phrases of 2 to 8 words: cut at every mark, a long one again before a joining word"""
    cuts, cur = [], []
    for i, w in enumerate(W):
        cur.append(i); d = W[cur[-1]]["e"] - W[cur[0]]["s"]
        nxt = W[i + 1]["w"].lower() if i + 1 < len(W) else ""
        left = 0
        while i + 1 + left < len(W) and W[i + left]["w"][-1] not in ".,?": left += 1
        if w["w"][-1] in ".?" or (w["w"][-1] == "," and d > 0.7) or (d > 1.6 and left > 2 and nxt in ("the", "who", "and", "i", "we", "to", "with", "a", "two", "let")) or d > 2.5:
            cuts.append(cur); cur = []
    if cur: cuts.append(cur)
    out = []
    for c in cuts:                                                             # no crumbs
        if out and (len(c) < 2 or W[c[-1]]["e"] - W[c[0]]["s"] < 0.75) and W[out[-1][-1]]["w"][-1] not in ".?": out[-1] += c
        else: out.append(c)
    res = []
    for n, c in enumerate(out):
        res.append({"m": n + 1, "from": c[0], "to": c[-1], "s": 0 if n == 0 else round(W[c[0]]["s"] - 0.04, 2)})
    for a, b in zip(res, res[1:]): a["e"] = b["s"]
    res[-1]["e"] = round(W[-1]["e"] + 0.9, 2)
    return res
if __name__ == "__main__":
    W = words(); M = moments(W)
    print(len(W), "words", M[-1]["e"], "s", len(M), "moments", round(len(M) / M[-1]["e"] * 60), "a minute")
    for m in M: print(m["m"], round(m["e"] - m["s"], 2), " ".join(f'{i}:{W[i]["w"]}' for i in range(m["from"], m["to"] + 1)))
