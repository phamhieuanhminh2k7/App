import sys,os,json; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'tool')); import tutorial as T
f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'lens_film.json'); O=T.load(f); t,V=T.timed(f,O); P=T.Plan(O,t,V,os.path.join(T.home(f),sys.argv[1]))
print('pre',P.pre/30,'length',P.n/30)
for i,e in enumerate(P.log):
    b=P.pre+e['from']; print(i+1,*(f"{k} {(P.pre+e[k])/30:.2f}" for k in('from','act','done','end')),' '.join(f"{w['w']}@{b/30+w['s']:.2f}" for w in t[i+1]['words']))
print('open',' '.join(f"{w['w']}@{w['s']:.2f}" for w in t[0]['words'])); print('camera',[(round(a/30,2),round(b/30,2)) for a,b in P.moves])
