import json
FORM = """THE FIXED FORM OF A PIECE. Plain browser JavaScript; no imports, no network, no timers, no Math.random, no Date.
KINDS["<id>"] = (function(){ ...helpers... return { draw(c, p, kit){...}, box(p){...}, report(p){...} }; })();
- c is a canvas 2d context on a frame 1080 x 1920 px. Leave it as you found it (save / restore).
- p are the props. p.x, p.y = the MIDDLE of your slot, p.w, p.h = its size (usually 960 x 1100, may differ: compute everything from them).
  p.s = where the piece is in its states: 0 = first, 1 = second ... any number between = on the way. p.t = seconds, only for small idle movement.
  p.col = {ground, ink, paper, accent, second, third}, hex colours. The piece's inputs are props too.
- Code glides p.s from one state to the next, so every number between must give a sensible in-between picture (things move, grow, slide, fade; nothing pops in).
  It is the same object in every state.
- draw paints inside the slot only. The ground colour is already painted behind it.
- box(p) returns [x0, y0, x1, y1] in frame px: the outline of what draw paints for these props.
- report(p) returns {state: "<name of the state nearest to p.s>", anchors: {...}}.
- All text goes through c.fillText, at least 40 px high, wholly inside the slot, never over other text.
- Nothing from the example inputs is typed into the code: every name and number comes from p."""
def idea(p):
    return (f"PIECE \"{p['id']}\": {p['what']}\nstates in order (s = 0, 1, 2 ...), each line must be true in the picture:\n"
            + "\n".join(f"  s={i} {n}: {seen}" for i, (n, seen) in enumerate(p["states"]))
            + f"\nwhat moves: {p['moves']}\ninputs: {p['needs']}\nexample inputs of one video: {json.dumps(p['A'])}")
END = "\n\nAnswer with the code only. Before each piece write a line `=== <id>` and nothing else between pieces."
CHECKLIST = """BEFORE the code of each piece, answer this checklist for it, one short line each, as // comments at the top of its code (after the === line). Then write code that keeps every answer.
// 1 STATES: for each state, the thing a viewer sees that the state before did not have.
// 2 MOVES: which values glide with p.s, and what is seen half way between each two states (never a pop).
// 3 BOX: how wide and tall the drawing is in each state as shares of the slot (a settled state uses at least 60% of the slot's width or height) and the box(p) formula that gives exactly that.
// 4 ANCHORS: what report() gives and how it is computed.
// 5 INPUTS: what changes with twice as many items, names three times as long, numbers in the millions, a tiny number: how the drawing still fits and no text touches text.
// 6 LEAST SIZES: the smallest text in px (>= 40), the smallest part that matters in px (>= 24).
// 7 DEPTH: for each solid thing its two tones, its contact shadow and one edge or surface detail.
// 8 EDGES: what could leave the slot in which state, and what stops it."""
EXAMPLE = """A FILLED EXAMPLE of one piece in this form (another kind of thing; take the FORM from it, not its shapes or its looks):
=== thermometer
KINDS["thermometer"] = (function(){
  const names = ["cold", "warm", "hot"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp3 = (s, v) => { s = clamp(s, 0, v.length - 1); const i = Math.floor(s), j = Math.min(i + 1, v.length - 1); return v[i] + (v[j] - v[i]) * (s - i); };
  const geo = p => { const H = p.h * 0.82, W = Math.min(p.w * 0.16, 150), top = p.y - p.h * 0.45, bot = top + H; return { H, W, top, bot, bulb: W * 0.9 }; };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, level = lerp3(p.s, [0.18, 0.55, 0.95]);
      c.save();
      c.fillStyle = "rgba(0,0,0,0.25)"; c.beginPath(); c.ellipse(p.x, g.bot + g.bulb, g.bulb * 1.2, 18, 0, 0, 7); c.fill();   // contact shadow
      c.fillStyle = col.paper; c.beginPath(); c.roundRect(p.x - g.W / 2, g.top, g.W, g.H, g.W / 2); c.fill();                    // glass
      c.beginPath(); c.arc(p.x, g.bot, g.bulb, 0, 7); c.fill();
      const inner = g.W * 0.5, h = (g.H - g.W) * level;
      c.fillStyle = col.second; c.beginPath(); c.roundRect(p.x - inner / 2, g.bot - h, inner, h, inner / 2); c.fill();
      c.beginPath(); c.arc(p.x, g.bot, g.bulb * 0.72, 0, 7); c.fill();
      c.fillStyle = "rgba(255,255,255,0.5)"; c.fillRect(p.x - g.W * 0.36, g.top + g.W * 0.5, g.W * 0.1, g.H * 0.6);          // shine on one side
      c.strokeStyle = col.ink; c.lineWidth = 6;
      for (let i = 1; i <= 8; i++) { const y = g.bot - (g.H - g.W) * i / 9 - g.bulb; c.beginPath(); c.moveTo(p.x + g.W / 2, y); c.lineTo(p.x + g.W / 2 + 40, y); c.stroke(); }
      c.fillStyle = col.paper; c.font = "bold 80px Arial"; c.textAlign = "left"; c.textBaseline = "middle";
      const text = String(p.label || ""), room = p.x + p.w / 2 - (p.x + g.W / 2 + 70), w = c.measureText(text).width;
      if (w > room) c.font = "bold " + Math.max(40, Math.floor(80 * room / w)) + "px Arial";
      c.fillText(text, p.x + g.W / 2 + 70, g.bot - h);
      c.restore();
    },
    box(p) { const g = geo(p); return [p.x - g.bulb * 1.2, g.top, p.x + p.w / 2, g.bot + g.bulb + 18]; },
    report(p) { const g = geo(p); return { state: names[Math.round(clamp(p.s, 0, 2))], anchors: { top: [p.x, g.top] } }; }
  };
})();"""
LEARNED = """
FOUR RULES THAT DECIDE IT:
- Colour: p.col.ink is near black and the ground may be near black. Whatever stands straight on the ground (words, lines, smoke, rope, outlines) is p.col.paper or p.col.accent. p.col.ink is only for words and details on a light fill you painted.
- Words from p are written whole: wrap between words, stagger, or make the letters smaller (never under 40 px). Never the maxWidth argument of fillText, never "...", never a cut inside a word. Test in your head with names three times as long and twice as many items.
- box(p) comes from the same numbers that draw uses, and covers nothing that is not painted.
- Never set c.globalAlpha to a value of its own: multiply it (c.globalAlpha *= a) inside save / restore, so the video can fade the piece."""
def order(way, kind_pieces):
    head = f"You draw {len(kind_pieces)} pieces for a short vertical video. Each is written once and then used by many videos with other inputs.\n\n" + FORM
    body = "\n\n".join(idea(p) for p in kind_pieces)
    if way == "h": return head + "\n" + LEARNED + "\n\n" + EXAMPLE + "\n\nNOW THE PIECES TO WRITE:\n\n" + body + END
    if way == "a": return head + "\n\n" + body + END
    if way == "b": return head + "\n\n" + EXAMPLE + "\n\nNOW THE PIECES TO WRITE:\n\n" + body + END
    if way == "c": return head + "\n\n" + CHECKLIST + "\n\n" + body + END
    if way == "g": return head + "\n\n" + EXAMPLE + "\n\n" + PARTS_TEXT + "\n\nNOW THE PIECES TO WRITE:\n\n" + body + END
    raise ValueError(way)

PARTS_TEXT = """READY PARTS. Before you draw a thing yourself, look here; ask a part by its settings and draw only what is missing. A part that does not suit the piece's style or cannot act is left out.
PARTS.object(c, name, cx, bottom, height) -> [x0,y0,x1,y1] : a ready grey clay 3D picture (a still, cannot move its limbs or open). names: coins, house, door (open), books, globe, man-casual (standing), woman-casual (standing), light-bulb, desk-with-computer, ladder.
PARTS.person(c, o) -> {head, shoulder, hip, hand, hand2, feet} : a flat person who walks, leans, crouches, sits and holds things. o = {x, y: feet line, height, facing: 1 or -1, walk: 0..1 how much the legs stride, phase: stride angle (advance it with x), lean: radians forward, crouch: 0..1, sit: 0..1, hand: [x,y] front hand, hand2: [x,y] back hand, shirt, trousers, trousers2, hair, skin}. It draws no hat, no chair, no props.
PARTS.land(c, x0, y0, x1, y1, colour) : an island-like land with a soft coast."""
