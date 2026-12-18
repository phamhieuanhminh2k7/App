---
title: Footage shots
for: footage, transition
---
## L1
A footage shot: {"do":"add","to":"picture","kind":"clip","id":"<id>","start":"marker(<beat>)","resource":"<clip>","source":{"from":1.0,"to":3.0},"view":[[0,540,960,1.0],[1,540,960,1.1]]}. source = which seconds of the clip (its own seconds); view = the camera: [when 0..1 of the shot, x, y of the middle in the clip's pixels, zoom (1 = whole height)]. The clips and their lengths are listed in your message (RESOURCES).
## L2
- Speed: seconds of footage / seconds of the shot must stay between 0.5 and 1.5. One still frame: "source":{"hold":2.0}.
- A slow push: zoom 1.0 to 1.12 over the shot. A slow drift: x moves 60 px over the shot.
- Words on footage: add a text part to the shot ("to": the shot's id) or put "parts":[...] into the clip itself.
## L3
One clip per shot unless the brief asks for cuts inside the part; shots 1.5-4 s; never the same clip twice in a row; source ranges inside the clip's length minus 0.1 s.
