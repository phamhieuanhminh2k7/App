import json
TEXT=("Save one coin today. Tomorrow, two. Then four. It feels like nothing. But keep doubling. "
      "On day ten you add 512 coins. On day twenty, over half a million. Your room is full. "
      "Doubling is not slow. It only looks slow. Until it explodes.")
KEY="one two four doubling 512 million full explodes".split()
t,W=0.2,[]
for w in TEXT.split():
    p=w.strip(".,"); d=0.13+0.05*len(p)+(0.5 if p=="512" else 0)
    W.append({"w":w,"s":round(t,2),"e":round(t+d,2)}); t+=d+(0.55 if w[-1]=="." else 0.25 if w[-1]=="," else 0)
end=round(W[-1]["e"]+1.3,2)
json.dump({"source":"given in the order","audio":None,"length":end,"words":W},open("wave1/times.json","w",encoding="utf-8"),indent=0)
table="\n".join(f'{x["s"]:6.2f} s  {x["w"]}' for x in W)
open("wave1/order.md","w",encoding="utf-8",newline="\n").write(f"""# The order: a words-on-screen short (about 21 s, upright 1080 x 1920)
A narrator says the text below. The words themselves are the picture: they appear, move, grow and act in time with the voice, with a few simple shapes. Nothing heard is made. No drawn people.
## The words and the second each one is spoken
{table}
The video ends at {end} s.
## The words that carry the meaning (they must be the big ones)
{", ".join(KEY)}
## Rules the result is checked against
1. Every spoken word is on screen once, in order, and appears when it is spoken.
2. No word leaves the frame or lies on another word at any second. Words stay in x 90-950, y 288-1440.
3. Each word of the list above is at least 1.25 times as tall as any other word on its screen, and at least 150 points tall.
4. No two neighbouring screens use the same MOVE. A screen's MOVE = its acts if it has any, else its marks, else how its words come in ("in", usual value "pop").
5. Every word can be read on its ground (strong contrast). No word is under 60 points.
6. 8 to 12 screens (one thought one screen). A screen's last word stays at least 14 frames (30 frames = 1 s).
7. 2 to 5 screens have a simple shape or row (dots, bar, circle, line, block); at least 6 screens have an act, a mark, a shape or a row.
8. The ground changes colour only at the story's 2 or 3 turns.
""")
print(end)
