import json,os
here=os.path.dirname(__file__)
F=json.load(open(here+"/../../tests/facts/facts.json",encoding="utf-8"))["detour"]
S=[[p["lon"],p["lat"]] for p in F["route_suez"]]; C=[[p["lon"],p["lat"]] for p in F["route_cape"]]
def ix(r,name): return [p["place"] for p in F[r]].index(name)
s=lambda n:str(ix("route_suez",n))
fork=ix("route_cape","north of Sumatra"); L=C[fork:]
c=lambda n:str(ix("route_cape",n)-fork)
canal=S[ix("route_suez","Suez south entrance"):ix("route_suez","Port Said")+1]
start=[122.45,31.1]
cam=[
 {"at":0,"look":[124,29],"wide":2600,"drift":2},
 {"at":"leaving-0.2","look":[79,36],"wide":9800,"take":1.5},
 {"at":"Normally+0.1","follow":"usual","wide":5200,"take":1.2},
 {"at":"Then-0.2","look":[32.4,30.3],"wide":900,"tilt":20,"take":1.6},
 {"at":"Out-0.2","look":[18,40],"wide":5200,"take":1.4},
 {"at":"Now-0.4","look":[32.6,30.3],"wide":1400,"tilt":20,"take":1.15},
 {"at":"There-0.2","look":[33,27],"wide":4600,"take":1.2},
 {"at":"The ship-0.3","look":[30,3],"wide":10000,"take":1.6},
 {"at":"Down-0.2","follow":"long","wide":7200,"take":1.4},
 {"at":"Then back-0.2","look":[2,-4],"wide":9000,"take":1.4},
 {"at":"past Morocco-0.3","look":[-6,28],"wide":6000,"take":1.4},
 {"at":"Rotterdam at-0.2","look":[2,48],"wide":2600,"tilt":20,"take":1.3},
 {"at":"That is-0.3","look":[40,8],"wide":9200,"take":1.8},
 {"at":"In 2023-0.3","look":[33,27],"wide":3800,"take":1.6},
 {"at":"Starting-0.6","look":[124,29],"wide":3000,"take":2.75}
]
T=[
 {"do":"icon","name":"ship","place":start,"size":140,"color":"orange","how":"drop","dy":-55,"at":0,"until":"Normally"},
 {"do":"dot","place":[121.5,31.35],"text":"Shanghai","pulse":True,"color":"black","at":0,"until":"Normally","side":"down"},
 {"do":"dot","place":[4.05,51.98],"text":"Rotterdam","pulse":True,"color":"black","at":"Rotterdam","until":"Normally","side":"down"},
 {"do":"icon","name":"cross","place":[32.4,30.3],"size":170,"color":"red","at":"shortcut","until":"Normally+0.1","fade":0.05},
 {"do":"label","text":"shortcut","place":[32.4,30.3],"kind":"tag","color":"red","at":"shortcut","until":"Normally+0.1","side":"down"},

 {"do":"line","name":"usual","points":S,"head":"ship","color":"blue","width":11,"size":90,"at":"Normally",
  "by":{s("Singapore Strait"):"Singapore",s("south of Sri Lanka"):"Ocean",s("Bab el Mandeb"):"Red",s("Suez south entrance"):"Suez",s("Port Said"):"desert",s("south of Crete"):"Mediterranean",s("Rotterdam Maasvlakte"):"after close"},"until":"Now"},
 {"do":"label","text":"Singapore","place":[104,1.3],"kind":"tag","color":"black","at":"Singapore","until":"Then-0.3","side":"down"},
 {"do":"label","text":"Red Sea","place":[38.3,20.3],"kind":"sea","at":"up","until":"Then"},

 {"do":"paint","who":"Egypt","color":"sand","at":"Then","until":"Out"},
 {"do":"line","points":canal,"color":"white","width":22,"at":"Then","take":1.4,"until":"Out"},
 {"do":"line","points":canal,"color":"blue","width":10,"at":"Suez","take":1.4,"until":"Out"},
 {"do":"label","text":"Suez Canal","place":[32.4,30.6],"kind":"tag","color":"blue","at":"Suez","until":"Out","dx":190},
 {"do":"number","to":193,"after":" km","at":"ditch","lands":"kilometres","until":"Out"},
 {"do":"label","text":"desert","place":[30.3,28.6],"kind":"country","at":"desert","until":"Out"},
 {"do":"title","text":"1869","sub":"opened","at":"1869","until":"Out","y":1060,"size":90},

 {"do":"label","text":"Mediterranean","place":[17,35],"kind":"sea","at":"Mediterranean","until":"Now"},
 {"do":"label","text":"Europe","place":[14,49],"kind":"country","at":"Europe","until":"Now"},
 {"do":"paint","who":"Europe","color":"green","alpha":0.55,"at":"Europe","until":"Now"},
 {"do":"title","text":"about 27 days","sub":"by Suez, at sea","at":"About","until":"Now-0.3","size":90},

 {"do":"line","points":canal,"color":"blue","width":14,"at":"Now","take":0.1,"until":"The ship"},
 {"do":"icon","name":"cross","place":[32.45,30.4],"size":260,"color":"red","how":"drop","at":"close#2","until":"The ship"},
 {"do":"label","text":"closed","place":[32.4,30.4],"kind":"tag","color":"red","at":"close#2","until":"There","side":"down"},
 {"do":"paint","who":["Africa"],"color":"grey","from":[32.4,30.3],"how":"spread","take":1.1,"at":"There","until":"all"},
 {"do":"paint","who":["Asia"],"color":"grey","from":[32.4,30.3],"how":"spread","take":1.1,"at":"side#2","until":"all"},
 {"do":"title","text":"no side door","at":"There","until":"The ship+0.4","size":90},

 {"do":"paint","who":"Africa","color":"yellow","from":[20,5],"how":"spread","take":1.2,"at":"all","until":"In 2023"},
 {"do":"label","text":"Africa","place":[20,6],"kind":"country","size":70,"at":"round","until":"Down"},
 {"do":"line","points":S[:fork+1],"color":"orange","width":11,"at":"The ship","take":1.0,"until":"In 2023"},
 {"do":"line","name":"long","points":L,"head":"ship","color":"orange","width":12,"size":100,"at":"Down",
  "by":{c("south of Madagascar"):"Madagascar",c("off Cape of Good Hope"):"Hope",c("south of West Africa"):"Atlantic",c("off Dakar"):"Senegal",c("off Morocco west of Canaries"):"Morocco",c("off Portugal"):"Portugal",c("Rotterdam Maasvlakte"):"after last"},"until":"In 2023"},
 {"do":"label","text":"Madagascar","place":[46.5,-19],"kind":"tag","color":"black","at":"Madagascar","until":"Then back"},
 {"do":"label","text":"Good Hope","place":[18.5,-34.3],"kind":"tag","color":"black","at":"Cape","until":"Then back","side":"down"},
 {"do":"paint","who":"Senegal","color":"purple","at":"Senegal","until":"That is"},
 {"do":"label","text":"Senegal","place":[-14.5,14.5],"kind":"tag","color":"purple","at":"Senegal","until":"past Portugal"},
 {"do":"paint","who":"Morocco","color":"green","at":"Morocco","until":"That is"},
 {"do":"label","text":"Morocco","place":[-6,32],"kind":"tag","color":"green","at":"Morocco","until":"Rotterdam at"},
 {"do":"paint","who":"Portugal","color":"red","at":"Portugal","until":"That is"},
 {"do":"label","text":"Portugal","place":[-8,39.5],"kind":"tag","color":"red","at":"Portugal","until":"That is"},
 {"do":"dot","place":[4.05,51.98],"text":"Rotterdam","pulse":True,"color":"black","at":"Rotterdam#2","until":"That is","side":"down"},
 {"do":"title","text":"about 35 days","sub":"round Africa, at sea","at":"about#2","until":"That is","size":90},

 {"do":"line","points":S,"color":"blue","width":9,"dash":True,"at":"That is","take":0.8,"until":"In 2023"},
 {"do":"number","to":6000,"before":"+ ","after":" km","at":"That is","lands":"kilometres#2","until":"In 2023"},
 {"do":"title","text":"+ over a week","at":"lost-1.2","until":"In 2023","y":430,"size":84},

 {"do":"line","points":S[fork:],"color":"blue","width":11,"at":"In 2023","take":0.6,"until":"Starting-0.4"},
 {"do":"title","text":"12–15%","sub":"of world trade, 2023","at":"12","until":"So","fade":0.05,"size":130},
]
for i,(p,w) in enumerate([([38.8,19.8],"percent"),([35.9,24.6],"of#2"),([29.5,32.9],"world"),([24.5,34.0],"trade"),([20,34.8],"used")]):
    T.append({"do":"icon","name":"box","place":p,"size":120,"color":"orange","how":"drop","at":w,"until":"So","fade":0.1})
T.append({"do":"icon","name":"cross","place":[32.45,30.4],"size":220,"color":"red","how":"drop","at":"shuts","until":"Starting-0.4"})
for p,w in [([37.5,22.0],"the world"),([34.9,26.4],"world#2"),([27.0,33.4],"waits")]:
    T.append({"do":"icon","name":"ship","place":p,"size":110,"color":"orange","how":"drop","at":w,"until":"Starting-0.4"})
T+=[{"do":"title","text":"the world waits","at":"when","until":"Starting-0.4","size":90},
 {"do":"icon","name":"ship","place":start,"size":140,"color":"orange","how":"drop","dy":-55,"at":"this ship#2+0.45","take":0.3},
 {"do":"dot","place":[121.5,31.35],"text":"Shanghai","pulse":True,"color":"black","at":"this ship#2","side":"down"}]
json.dump({"style":"paper","words":"words.json","camera":cam,"things":T},open(here+"/film.json","w"),indent=1)
