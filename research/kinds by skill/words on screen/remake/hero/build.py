# writes score.json: python build.py
import json, os
def show(t, xy, size=150, **k): return {"say": t, "xy": xy, "size": size, **k}
def own(t, xy=(540, 700)): return {"say": t, "xy": list(xy), "size": 100, "painted": True}
S = []
def sc(lines, **k): S.append({"enter": "cut", "paint": "hero", "ground": "blue", "text": "paper", "lines": lines, **k})
low = {"zone": [90, 1165, 950, 1440]}
sc([show("Take a", [540, 390], 170), show("sheet of", [540, 560], 170), own("paper.")], text="ink")
sc([{"say": "It is", "size": 150, "colour": "ink"}, {"say": "*nothing.*", "size": "fill"}], zone=[90, 430, 950, 810], place="bottom", acts=[{"do": "colour", "of": ["it", "is"], "colour": "paper", "at": "is+1", "over": 3}])
sc([show("A tenth of a", [540, 400], 170), show("*millimetre.*", [540, 1340], "fill")])
sc(["Now *fold* it.", own("Two")], **low)
sc([{"say": "layers.", "size": 1000}], **low)
sc([{"say": "Fold again.", "size": 1000}, own("Four.")], **low)
sc([{"say": "Again.", "size": 1000}, own("Eight.")], **low)
sc([{"say": "Every fold *doubles*", "size": 2000}, {"say": "everything before it.", "size": 2000}], **low, gap=30)

sc([{"say": "Seven folds:", "size": 1000}], **low)
sc([own("thick"), show("as a", [540, 905], 150), own("finger.")])
sc([show("And here your", [540, 370], 2000), own("hands"), show("give up.", [540, 1340], 210)])
sc([show("The paper", [540, 380], 200), show("*fights* back.", [540, 1345], 2000)])
sc([{"say": "But numbers", "size": 140}, {"say": "never get", "size": 140}, {"say": "*tired.*", "size": 260}], zone=[90, 288, 950, 740], place="top", gap=26)
sc([{"say": "So keep", "size": 120}, {"say": "*folding,*", "size": 190}, {"say": "in your head.", "size": 120}], zone=[90, 1100, 950, 1440], gap=22)
under = {"zone": [90, 1105, 950, 1440], "gap": 24}
sc([{"say": "Ten:", "size": 190, "colour": "accent"}, {"say": "as wide as your", "size": 2000}, own("hand.", (640, 700))], **under)
sc([{"say": "Twenty-three:", "size": 2000, "colour": "accent"}, {"say": "taller than the", "size": 120}, own("tallest building", (640, 700)), {"say": "on Earth.", "size": 120}], **under)
sc([{"say": "Thirty:", "size": 170, "colour": "accent"}, {"say": "you are in", "size": 170}, show("*space.*", [540, 390], 260)], **under, ground="night")
sc([{"say": "Forty-two folds,", "size": 2000, "colour": "accent"}, {"say": "and you have", "size": 110}, {"say": "passed the", "size": 110}, show("*Moon.*", [690, 600], 210)], zone=[90, 1170, 950, 1440], gap=20, ground="night")
sc([show("Forty-two.", [540, 1060], 170), show("Not a million.", [540, 1220], 130), show("Not a thousand.", [540, 1370], 130)], ground="paper", text="ink",
   acts=[{"do": "strike", "of": "million", "at": "million+7", "colour": "blue", "by": 24}, {"do": "strike", "of": "thousand", "at": "thousand+7", "colour": "blue", "by": 24}])
sc([{"say": "That is what", "size": 2000}, {"say": "doubling", "size": 2000, "colour": "blue"}, {"say": "does.", "size": 2000}], ground="paper", text="ink")
sc([show("It looks like", [540, 380], 150), show("nothing,", [540, 570], 170), show("nothing,", [540, 760], 170), show("nothing.", [540, 950], 170)])

sc([show("And then it is", [540, 380], 140, **{"in": "cut"}), own("everything.")], acts=[{"do": "colour", "of": ["and", "then", "it", "is"], "colour": "ink", "at": "everything-2", "over": 1}, {"do": "fade", "of": ["and", "then", "it", "is"], "at": "everything+20", "over": 3}])
sc([show("So if your", [540, 360], 140), show("*small* thing", [540, 505], 140), show("still looks small,", [540, 650], 2000), show("maybe it is", [540, 1180], 150), show("*not* failing.", [540, 1345], 2000)])
sc([show("Maybe you are", [540, 380], 150), show("only on", [540, 540], 150), show("fold *seven.*", [540, 1345], 2000)])
sc([show("Keep", [540, 370], 200), show("*folding.*", [540, 1350], 2000)])
d = {"title": "Forty-two folds", "times": "../times.json", "code": "moves.py", "look": {"font": "impact", "lead": 1, "accent": "accent", "ground": "blue", "text": "paper",
     "colours": {"paper": "#F2EEE6", "ink": "#12131A", "accent": "#FFD23F", "blue": "#1E37D8", "night": "#0D0F1C"}}, "screens": S}
json.dump(d, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "score.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
