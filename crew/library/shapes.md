---
title: Pictures and shapes that move
for: shape_anim, text_anim, title
---
## L1
A picture part: {"id":"<id>","kind":"image","resource":"<picture>","height":300,"place":{"x":540,"y":1200},"start":time}. "rotation" in degrees, "opacity" 0-1; "turn" in degrees turns it over like a card (90 = seen from the side). The pictures of this video are listed in your message (RESOURCES).
## L2
RECIPES
- Grow in: "enter":{"how":"pop","length":0.25,"from":0}.
- Drop in with a bounce: "changes":[{"at":"<its start>","set":{"y":-200}},{"at":"<its start>","over":0.3,"ease":"pop","set":{"y":<its y>}}].
- Card flip (a card or a text turned over): "changes":[{"at":"<its start>","set":{"turn":90}},{"at":"<its start>","over":0.5,"ease":"out","set":{"turn":0}}]. "turn" is the real flip: never fake it with rotation, scale or several items, the checker looks for "turn".
- Fall over: "changes":[{"at":"marker(<beat>)","over":0.6,"ease":"smooth","set":{"rotation":180}}].
- Travel: "changes":[{"at":"marker(<beat>)","over":0.8,"ease":"smooth","set":{"x":800,"y":1300}}].
- Pulse that repeats while it shows: "changes":[{"at":"<its start>","over":0.3,"ease":"smooth","every":0.6,"set":{"scale":1.2}}]. Blink: [{"at":"<its start>","every":0.4,"set":{"opacity":0}}] ("until": a time to stop earlier). One pulse only: scale 1.15 over 0.12 with "pop", back to 1 over 0.12.
- Slide in (a banner, a sticker crossing in): "enter":{"how":"slide","from":"left","length":0.35}.
- A list of things: the same add several times, each start 0.08 s later, enter pop 0.15, 140 px apart.
## L3
Pictures 200-500 px high; never under the words (keep 80 px between a picture and a text block); one moving thing at a time unless the brief says otherwise; a movement 0.25-0.8 s, with "smooth" for travel and "pop" for arrivals.
