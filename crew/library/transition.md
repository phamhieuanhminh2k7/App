---
title: Transitions between shots
for: transition
---
## L1
A transition joins the last shot of one part and the first shot of the next. It is the SECOND shot's own "enter" (half before the cut, half after): {"do":"set","items":"<second shot>","enter":{"how":"whip","from":"left","length":0.25}}. Kinds: "whip", "iris", "dissolve", "push", "slide", "wipe", "zoom", "flash", "mask" (push, slide, whip, wipe take "from":"left"|"right"|"up"|"down"; mask takes "shape": a picture id). Never fake it with several items or a camera move: the checker looks for the real property.
## L2
RECIPES (one per kind; change the id and the length)
- Whip: {"do":"set","items":"<second shot>","enter":{"how":"whip","from":"left","length":0.25}} (0.2-0.3 s).
- Iris: {"do":"set","items":"<second shot>","enter":{"how":"iris","length":0.5}}.
- Dissolve: {"do":"set","items":"<second shot>","enter":{"how":"dissolve","length":0.5}}.
- Push or slide: {"do":"set","items":"<second shot>","enter":{"how":"push","from":"right","length":0.35}} (0.3-0.4 s).
- Wipe or zoom: {"do":"set","items":"<second shot>","enter":{"how":"wipe","from":"left","length":0.5}} (0.4-0.6 s).
- Flash cut: {"do":"set","items":"<second shot>","enter":{"how":"flash","length":0.2}}.
- Shake on the cut (besides the enter, only if asked): {"type":"shake","start":"<second shot>.start","length":0.3,"strength":20} added to the second shot's effects.
## L3
Show both shots first ({"do":"show","what":"<shot>"}) to read their length; `set` of enter touches nothing else. Only one transition per cut; never on the very first shot. No brief: a dissolve 0.4.
