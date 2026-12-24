import json
C=[0,0,456]; ALL="all"
hdr=["thead th:nth-child(1)","thead th:nth-child(9)"]
R="tbody tr:nth-child(%d)"%30
paid=R+" td:nth-child(4)"; ref=R+" td:nth-child(8)"; name=R+" td:nth-child(2)"
G="#grid"
o={"title":"Freeze rows and columns","start":"research/kinds by skill/screen tutorial/remake/lens/sheet.html","stage":[680,690],"ready":G,"pointer":[640,560],
"open":{"say":"In a long list, you can keep the headers and the names in view. Here's how.","play":[{"step":7,"on":0},{"step":8,"on":"and"}],
 "marks":[{"on":"headers","box":[2,97,661,34],"spot":False},{"on":"names","box":[2,97,205,576],"spot":False,"keep":True}]},
"steps":[
{"say":"Normally, when you ^scroll down, the headers are gone. Is this number paid, or open?","do":"scroll","at":G,"by":[0,950],"look":ALL,"hold":.5,
 "marks":[{"at":paid,"on":"this","label":"paid? open?","side":"below"}],"cam":[{"to":[0,92,560],"on":3.72,"s":1.6}]},
{"say":"And when you ^scroll right, you can't see whose number it is.","do":"scroll","at":G,"by":[311,0],"look":ALL,"hold":.6,
 "marks":[{"at":ref,"on":"whose","label":"whose?","side":"below"}]},
{"say":"So ^go back to the start,","do":"scroll","at":G,"by":[-900,-2000],"look":ALL,"hold":0,"secs":1.1,"cam":[{"to":C,"on":1.45,"s":1.4}]},
{"say":"and click the first ^cell below the headers, and right of the names.","do":"click","at":"tbody tr:first-child td:nth-child(3)","see":".sel","look":ALL,"point":[.8,.7],
 "marks":[{"at":hdr,"on":"headers"},{"at":["tbody tr:nth-child(1) td:nth-child(2)","tbody tr:nth-child(20) td:nth-child(2)"],"on":"right"}]},
{"say":"Open the *View* menu,","do":"click","at":"text=View","see":"text=Freeze panes","look":ALL,"hold":.2},
{"say":"and choose *Freeze panes*. Everything above that cell, and everything left of it, now stays.","do":"click","at":"text=Freeze panes","see":{"gone":"#menu"},"look":ALL,
 "marks":[{"at":hdr,"on":"above"},{"at":["thead th:nth-child(1)","tbody tr:nth-child(20) td:nth-child(2)"],"on":"left","keep":True}],"cam":[{"to":ALL,"on":"of","s":1.3}],"hold":1.0},
{"say":"^Scroll down: the headers are still there.","do":"scroll","at":G,"by":[0,950],"look":ALL,"hold":1.2,
 "marks":[{"at":hdr,"on":"headers","spot":False},{"at":["thead th:nth-child(4)",paid],"on":"there","label":"paid!","side":"right"}]},
{"say":"^Scroll right: so are the names.","do":"scroll","at":G,"by":[311,0],"look":ALL,"hold":1.2,
 "marks":[{"at":[name,ref],"on":"so","label":"Juniper Tea II","side":"below"}]},
{"say":"To undo it, open *View* again,","do":"click","at":"text=View","see":"text=Unfreeze panes","look":ALL,"hold":.2,"cam":[{"to":C,"on":0,"s":1.5}]},
{"say":"and choose *Unfreeze panes*.","do":"click","at":"text=Unfreeze panes","see":{"gone":"#menu"},"look":ALL,"hold":.6},
{"say":"Your list itself has not ^changed at all.","do":"scroll","at":G,"by":[-900,-2000],"look":ALL,"hold":.6,"secs":1.4,"cam":[{"to":ALL,"on":0,"s":1.4}]}]}
json.dump(o,open('lens_film.json','w',encoding='utf-8'),indent=1,ensure_ascii=False)
import sys; sys.path.insert(0,'tool'); import tutorial as T
a=T.spoken(T.load('lens_film.json')); b=T.spoken(json.load(open('../freeze_model.json',encoding='utf-8'))); print(a==b,len(a.split()),T.voice_file(o))
