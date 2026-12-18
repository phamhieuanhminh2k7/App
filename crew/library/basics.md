---
title: Working in the video
for: text_anim, shape_anim, footage, text_over, transition, sound, title
---
## L1
You change the open video with the tool `edit` (a list of calls; all happen or none) and see it with `look` {"at":[seconds]} (up to 12 moments side by side).
- Look: {"do":"show"} (the shots), {"do":"show","what":"<id>"} (one item), {"do":"show","when":[a,b]}.
- Change: add, remove, set, move, cut, trim. A refused call changed nothing: read why, correct, send all of it again.
- The picture is 1080 x 1920 (upright); place x, y are its pixels, 0,0 top left. Keep words inside x 80-1000, y 200-1700.
- Track "picture" holds the shots: each lasts until the next one starts, so there is never a hole. Things on a shot (text, image) are added with "to": the shot's id and last as long as the shot unless they have their own start/end.
- Times: seconds, or an anchor: "marker(p1_2)", "marker(p1_2) + 0.3", "<item>.start", "<item>.end - 0.2". Hang every time on the beat markers you are given, never on a bare second.
- `set` REPLACES a whole list (changes, effects, view): write again the entries that were there.
## L2
- A new shot: {"do":"add","to":"picture","kind":"scene","id":"<id>","start":"marker(<beat>)","background":{"color":[R,G,B]},"parts":[...]}. A plain colour: "background":{"color":[14,16,24]}; a soft light: {"glow":[R,G,B],"strength":0.5}.
- Your placeholder: remove it in the same `edit` that adds your first shot: {"do":"remove","items":"<placeholder>","then":"stop"}; your first shot starts exactly where it started.
- changes on a part: [{"at": time, "over": s, "ease": "straight"|"smooth"|"pop", "set": {x, y, scale, opacity, rotation}}]; no "over" = at once; "every": s = it repeats (a pulse, a blink) while the thing shows. enter/exit of a thing on a shot: {"how":"pop"|"fade"|"shrink","length":s}. A shot's enter is the way in from the shot before: "whip"|"iris"|"dissolve"|"push"|"slide"|"wipe"|"zoom"|"dip"|"flash"|"mask".
- effects on a shot: [{"type":"flash"|"shake"|"dim"|"edges"|"grey"|"drained"|"glitch"|"grade"|"vignette"|"motion_blur"|"rewind"|"punch"|"zoom_blur","start":time,"length":s,"strength":...}] (punch = a zoom punch: jumps to strength and settles in 0.2 s, "flash":0.8 with it). An effect "on a cut" is short (about 0.3 s from the later shot's start), never the whole shot.
## L3
HOW TO WORK (few steps)
1. One `edit` that only looks ({"do":"show"}), unless your message already lists what is there.
2. One `edit` with ALL your changes, in time order.
3. One `look` at 4 to 8 moments of your seconds (the middle of each beat). Correct what is cut off, overlapping, unreadable or empty in one more `edit`.
Then answer in at most 3 lines: what you made, and what you are unsure of.
Numbers: an enter 0.15-0.3 s; a part shows at least 0.8 s; nothing moves faster than 2000 px/s; at most 3 things move at once.
