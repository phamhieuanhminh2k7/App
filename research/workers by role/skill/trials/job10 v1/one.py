exec(open("research/workers by role/skill/trials/job10 v1/run.py",encoding="utf-8").read())
words=WORDS
p="""Make subtitle cards for a 19.5 second video. You do all of it.
File form (example, NN cannot be used):
{"cards":[{"id":"cNN","from":"wNN","to":"wNN"}],"stress":[{"sentence":"sNN","word":"wNN"}],"holds":[{"card":"cNN","stay":"until_next"}]}
A card is 1 to 4 neighbouring words of ONE sentence; every word in exactly one card, in order. A card's id is "c" plus the number of its first word.
At most one stressed word per sentence, the word a viewer must not miss.
holds: one row per card in order; "until_next" = stays until the next card, "clear" = goes 0.7 s after its last word starts.
%s
Answer with only the file."""%words
r=call(role="one",model="haiku",prompt=p,out=D+"/one/one.txt",run=D+"/one")
d=parse(r["text"]); F=checks(d,d,d,4); print(F)
if not F:
    for x in join(d,d,d): print(x["start"],x["end"],x["text"],"["+x.get("stress","")+"]")
json.dump(d,open(D+"/one/one.json","w"))
