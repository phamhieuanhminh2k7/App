import json,sys
for f in sys.argv[1:]:
    d=f"{f}/joined" if f[0] in "CDEFGHN" and "/" not in f else f
    if f[0] in "AB" and "/" not in f: d=f"{f}/repaired" if __import__('os').path.exists(f"{f}/repaired/story.json") else f"{f}/joined"
    print("=== ",d)
    for l in json.load(open(d+"/lines.json",encoding="utf-8"))["lines"]: print(" ",l["s"],l["e"],l["text"])
    for b in json.load(open(d+"/story.json",encoding="utf-8")).get("beats",[]):
        p=b.get("picture")
        if isinstance(p,dict):
            p=p.get("kind")+" "+str(p.get("value",""))+" "+" | ".join(f"{s.get('year',s.get('value'))}@{s.get('on','-')}" for s in p.get("stops",p.get("bars",[])))+ (f" say={p.get('say')} note={p.get('note')}" if p.get("kind")=="number" else "")
        print("  ",b.get("line"),repr(b.get("title")),b.get("paper"),p)
