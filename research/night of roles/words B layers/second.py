# the second script (my own), silent: word seconds worked out by code at 2.6 words a second
import json, re, os
TEXT = ("Your bread is not just drying out. Even in a sealed bag, it turns hard. The reason is starch. Baking makes starch soft. "
        "As the loaf cools and waits, the starch slowly locks back into tight crystals. And the fridge makes it worse. Cold speeds it up. "
        "The freezer is different. It almost stops the clock. So keep tomorrow's bread on the counter. Freeze the rest. And if a slice went stiff, warm it. Soft again, for a while.")
W = TEXT.split(); stop = [1 if re.search(r"[.!?]$", w) else .4 if w.endswith(",") else 0 for w in W]; cost = [1.5 + len(re.sub(r"\W", "", w)) for w in W]
total = len(W) / 2.6; pause = .42; k = (total - pause * sum(stop[:-1])) / sum(cost); t, out = .1, []
for w, c, p in zip(W, cost, stop): out.append({"w": w, "s": round(t, 3), "e": round(t + c * k, 3)}); t += c * k + p * pause
json.dump({"source": "estimated, 2.6 words a second", "audio": None, "length": round(out[-1]["e"] + 1.4, 2), "words": out}, open(os.path.join(os.path.dirname(os.path.relpath(__file__)), "second times.json"), "w"), indent=0)
print(len(W), "words", round(out[-1]["e"] + 1.4, 1), "s")
