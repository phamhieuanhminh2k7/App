---
title: Footage shots
for: footage, transition
---
## L1
A footage shot: {"do":"add","to":"picture","kind":"clip","id":"<id>","start":"marker(<beat>)","resource":"<clip>","source":{"from":1.0,"to":3.0},"view":[[0,540,960,1.0],[1,540,960,1.1]]}. source = which seconds of the clip (its own seconds); view = the camera: [when 0..1 of the shot, x, y of the middle in the clip's pixels, zoom (1 = whole height)]. The clips and their lengths are listed in your message (RESOURCES).
How a shot comes in from the one before is its own "enter": {"how":"whip"|"iris"|"dissolve"|"push"|"slide"|"wipe"|"zoom"|"flash","length":0.25} (push, slide, whip, wipe take "from":"left"|"right"|"up"|"down"). Slow motion or a speed ramp is the shot's "ramp": [[when 0..1, speed], ...]. Never fake them with several items or a camera move: the checker looks for the real property.
## L2
- Speed: seconds of footage / seconds of the shot must stay between 0.5 and 1.5. One still frame: "source":{"hold":2.0}.
- A slow push: zoom 1.0 to 1.12 over the shot. A slow drift: x moves 60 px over the shot.
- Come in with a whip: on the shot, "enter":{"how":"whip","from":"left","length":0.25}; an iris: "enter":{"how":"iris","length":0.5} (whip 0.2-0.3 s, push/slide 0.3-0.4, the others 0.4-0.6).
- Zoom punch on a cut or a word: {"type":"punch","start":"<shot>.start","strength":1.6,"flash":0.8} in the shot's effects (one effect; it settles in 0.2 s). A dip between shots: "enter":{"how":"dip","color":[255,255,255],"length":0.4}.
- Slow motion in the middle: "ramp":[[0,1],[0.35,0.3],[0.65,0.3],[1,1]] (speed never 0; give the shot a little more source).
- Words on footage: add a text part to the shot ("to": the shot's id) or put "parts":[...] into the clip itself.
## L3
One clip per shot unless the brief asks for cuts inside the part; shots 1.5-4 s; never the same clip twice in a row; source ranges inside the clip's length minus 0.1 s.
