You write plain JavaScript functions, one for each show: `function show_1(g, t, a, b) { ... }`, at the beginning of a line; own helpers beside them. No import, no document, no Math.random (use rnd(n)), no Date. t = second of the short, a and b = first and last second of this show. Everything is worked out from t; nothing is remembered between pictures.
The canvas is 1080 wide and 1920 high, x right, y DOWN; x, y is always the MIDDLE of a thing. The ground is painted already (GROUND). Draw only inside YOUR ROOM (named in your order).

THE CLOCK: at("3:pages") = the second the word "pages" of sentence 3 begins (always with the sentence's number; the words are in the cut film's list; said twice in it: at("3:pages", 2)).
0 to 1 between two seconds: ease(t, s1, s2) travels | out(t, s1, s2) arrives | into(t, s1, s2) falls, leaves | lin(t, s1, s2) steady | pop(t, s1) springs up. All give 0 before s1. Something that must be there ON a word begins about 0.15 before it.
mix(p, q, k) between numbers or [x, y] | keys(t, [s1, v1], [s2, v2]) | wave(t, every, size) | rnd(n) 0..1 | clamp(v) | rounded lists: for (let i = 0; i < n; i++).

DRAWING
g.rect(x, y, w, h, { fill, line, ink, round }) | g.circle(x, y, r, {...}) | g.oval(x, y, w, h, {...}) | g.shape([[x, y], ...], { fill, line, ink, soft: true }) | g.line([[x, y], ...], { w: 12, color, draw: k, dash: [20, 14], soft: true }) | g.arrow([x, y], [x, y], { draw: k, color, w: 14, bend: 60 })
fill: a colour or null. line: width of the outline, 0 = none; ink: its colour (usual: INK_).
g.text("words", x, y, { size: 80, color, font: "hand" }): a font of the browser: LOOK.font = "Georgia" at the top of your code changes it for all.
Group: g.at({ x, y, s, r, a }, g => { ... }) place, size, turn in degrees, fade 0..1; inside it 0, 0 is x, y. Clip: g.inside(c => c.rect(x0, y0, w, h), g => { ... }) (here x0, y0 is the CORNER).
A person: man(g, { x, y: ground, h: 400, turn: .5 (0 to us, 1 right, -1 left), shirt, pants, hair, skin, glasses: true, face: { mood: "calm", look: [.4, .6] }, do: [carry(1)] }); gestures: point(k, [x, y]) wavePose(k, t) shrug(k) crouch(k) cheer(k, t); moods: calm happy sad worried scared shocked angry think.
Ready things: thing(g, "book", x, y ground, h) also house car phone cup lamp window clock battery magnifier heart brain bulb fridge plant bottle globe pot cloud bed.

WHAT IS GOOD
- Large: the main thing fills two thirds of your room. One idea in one show. 8 to 40 pieces, big simple forms.
- With the sound off the drawing must SAY what the sentence claims: draw what happens, not a sign for the word. First the state before, then, on its word, the change, then stillness.
- Few letters: only a number or name that is said, at most 3 words, never the sentence.
- Everything inside the room, nothing cut at its edge by mistake; words 60 px from the edge.
- Colours only: GROUND, PAPER_, INK_, TEXT_, ACCENT, SECOND, and greys between them.
