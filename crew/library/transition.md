---
title: Transitions between shots
for: transition
---
## L1
A transition joins the last shot of one part and the first shot of the next. You change only those two shots, with `set`. What the engine can do today is below; newer recipes may follow under EFFECT RECIPES.
## L2
RECIPES
- Dissolve: on the second shot "enter":{"how":"dissolve","length":0.4} (half before the cut, half after).
- Flash cut: on the second shot "enter":{"how":"flash","length":0.2}, or an effect {"type":"flash","start":"<second>.start","length":0.15,"strength":0.8}.
- Whip pan: last 0.15 s of the first shot (when 1 - 0.15/length) its camera rushes 700 px sideways; the second shot starts 700 px to the other side and arrives within 0.15 s (when 0.15/length); same zoom during the rush; keep the other keys.
- Zoom punch: the first shot's camera zooms +0.6 in its last 0.15 s, the second starts at zoom +0.6 and settles in 0.15 s.
- Shake on the cut: {"type":"shake","start":"<second>.start","length":0.3,"strength":20}.
## L3
Show both shots first ({"do":"show","what":"<shot>"}) to read their length and view; `set` replaces the whole view list, so write all keys again. A transition lasts 0.15-0.5 s; only one per cut.
