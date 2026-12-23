const { wide, track, gone, cause, impact, pin, tag, cutaway, dive, stream, pipe, bubble: airBubble, molecule, chain, heat, flame, puffs, bolt, wire, nearest, cells, crystal, tipsOf, hurtBy, level, swing, air, bows, gear, driven } = (() => {
// SHOWING THE UNSEEN: parts for the drawing kit. Every function takes the pen g first; the second of the video comes from g.t.
// The same t always gives the same picture. Lay this file beside video.js as parts.js.

// ---------- helpers ----------
/** a path that is measured once: place(k) -> [x, y, angle], len = its length */
function track(p, soft = true) {
  const q = soft && p.length > 2 ? curve(p) : p, L = [0]; for (let i = 1; i < q.length; i++) L.push(L[i - 1] + Math.hypot(q[i][0] - q[i - 1][0], q[i][1] - q[i - 1][1]));
  const len = L[L.length - 1] || 1, place = k => { const z = clamp(k) * len; let a = 0, b = q.length - 1; while (b - a > 1) { const m = (a + b) >> 1; if (L[m] <= z) a = m; else b = m; } const u = (z - L[a]) / ((L[b] - L[a]) || 1); return [mix(q[a][0], q[b][0], u), mix(q[a][1], q[b][1], u), Math.atan2(q[b][1] - q[a][1], q[b][0] - q[a][0])]; };
  return { q, len, place };
}
/** how far something has gone when its SPEED changes: gone(t, [2, 300], [4, 300], [4.5, 0]) = 300 a second, stops softly between 4 and 4.5.
 *  Never write  t * speed(t) : that jumps backwards when the speed falls. */
function gone(t, ...k) {
  if (t <= k[0][0]) return (t - k[0][0]) * k[0][1]; let s = 0;
  for (let i = 1; i < k.length; i++) { const [a, u] = k[i - 1], [b, v] = k[i], d = Math.min(t, b) - a; s += u * d + (v - u) * d * d / (2 * (b - a || 1)); if (t <= b) return s; }
  const [z, v] = k[k.length - 1]; return s + (t - z) * v;
}
/** A touches B, then B changes. A travels from a and arrives at b. go: A's way 0..1 (fast at the end), hit: a beat at the touch, after: B's change 0..1 (never before the touch) */
const cause = (t, a, b, d = .5) => ({ go: into(t, a, b) * .5 + lin(t, a, b) * .5, hit: bump(t, b, .28), after: out(t, b, b + d) });
/** the burst of short lines where A touches B */
function impact(g, x, y, a, o = {}) { const k = lin(g.t, a, a + (o.long ?? .4)); if (k <= 0 || k >= 1) return; const n = o.n ?? 9, r = o.r ?? 120, e = 1 - (1 - k) ** 3; for (let i = 0; i < n; i++) { const w = (i + .35 * rnd(i + 3)) / n * Math.PI * 2, u = r * (.35 + .65 * e) * (.8 + .4 * rnd(i)), v = r * (.35 + .65 * Math.max(0, e * 1.3 - .45)) * (.8 + .4 * rnd(i)); g.line([[x + Math.cos(w) * v, y + Math.sin(w) * v], [x + Math.cos(w) * u, y + Math.sin(w) * u]], { w: (o.w ?? 12) * (1 - k * .6), color: o.color || "#ffffff" }); } }
const pathOf = (form, soft) => { const p = new Path2D(); if (typeof form === "function") form(p); else trace(p, form, soft); return p; };
const boxOf = f => { const X = f.map(v => v[0]), Y = f.map(v => v[1]); return [Math.min(...X), Math.min(...Y), Math.max(...X), Math.max(...Y)]; };

// ---------- labels that stick ----------
/** inside any group or camera: remember where this spot is on the screen */
function pin(g, id, x, y) { const m = g.c.getTransform(); (g.pins || (g.pins = {}))[id] = [m.a * x + m.c * y + m.e, m.b * x + m.d * y + m.f]; }
/** OUTSIDE the camera: a label with a line to a pin (or to [x, y]). It keeps its size and follows the part. by: [dx, dy] from the part, or at: [x, y] fixed place. k 0..1: line grows, then the label pops */
function tag(g, txt, to, o = {}) {
  const p = Array.isArray(to) ? to : g.pins?.[to], k = o.k ?? 1; if (!p) throw Error(`tag "${txt}": there is no pin "${to}"`); if (k <= 0) return; const q = o.at || [p[0] + o.by[0], p[1] + o.by[1]];
  g.line([p, q], { w: 7, color: o.color || LOOK.ink, draw: ease(k, 0, .5) }); g.circle(...p, 13, { fill: o.dot || "#ffffff", line: 6, ink: o.color || LOOK.ink });
  const s = pop(k, .4, .6); if (s > 0) g.at({ x: q[0], y: q[1], s }, () => g.text(txt, 0, 0, { size: o.size ?? 60, font: "hand", plate: o.plate || "#ffffff", line: 6, color: o.ink || LOOK.ink }));
}

// ---------- cut open ----------
/** A piece of the front goes away and shows the inside; everything round it stays. Draw the whole thing first, then this on top.
 *  hole: points or p => p.arc(...), box: [x0, y0, x1, y1] of the hole (needed for a function), soft; front(g): the skin as it looks over the hole; inside(g): what is behind it;
 *  k: 0 shut, 1 open; how: "peel" (rolls down), "doors" (two wings swing out), "slide" (the piece flies off by `to` [dx, dy]); back: the colour of its other side */
function cutaway(g, o) {
  const c = g.c, p = pathOf(o.hole, o.soft), [x0, y0, x1, y1] = o.box || boxOf(o.hole), k = clamp(o.k), ln = o.line ?? LOOK.line, back = o.back || "#d9a673"; if (k <= 0) { c.save(); c.clip(p); o.front(g); c.restore(); return; }
  c.save(); c.clip(p); o.inside(g); c.translate(-7, -9); c.lineWidth = o.deep ?? 34; c.strokeStyle = "rgba(20,20,58,.30)"; c.stroke(p); c.restore(); g.shapePath(p, { fill: null, line: ln });
  const lid = (clip) => { c.save(); if (clip) { c.beginPath(); c.rect(...clip); c.clip(); } c.save(); c.clip(p); o.front(g); c.restore(); g.shapePath(p, { fill: null, line: ln }); c.restore(); };
  if ((o.how || "peel") === "peel") {
    const y = mix(y0, y1, k), r = mix(12, o.roll ?? 44, Math.sqrt(k)), w = x1 - x0; if (k < 1) lid([x0 - 20, y, w + 40, y1 - y + 20]);
    g.oval((x0 + x1) / 2, y + r * .9, w + 10, r * 1.3, { fill: "rgba(20,20,58,.25)", line: 0 }); g.rect((x0 + x1) / 2, y, w + 26, r * 2, { round: r, fill: [light(back, .35), back, dark(back, .35)], line: ln });
    for (const d of [-1, 1]) { const X = (x0 + x1) / 2 + d * (w / 2 + 13 - r * .55); g.oval(X, y, r * .9, r * 1.55, { fill: dark(back, .12), line: ln * .7 }); g.oval(X, y, r * .38, r * .75, { fill: null, line: ln * .6 }); }
  } else if (o.how === "doors") {
    const m = (x0 + x1) / 2, sx = Math.cos(k * (o.wide ?? 118) * Math.PI / 180); for (const d of [-1, 1]) { const h = d < 0 ? x0 : x1; g.at({ x: h, sx: Math.abs(sx) < .03 ? .03 : sx }, () => g.at({ x: -h }, () => { if (sx > 0) lid(d < 0 ? [x0 - 20, y0 - 20, m - x0 + 20, y1 - y0 + 40] : [m, y0 - 20, x1 - m + 20, y1 - y0 + 40]); else { c.save(); c.beginPath(); c.rect(...(d < 0 ? [x0 - 20, y0 - 20, m - x0 + 20, y1 - y0 + 40] : [m, y0 - 20, x1 - m + 20, y1 - y0 + 40])); c.clip(); g.shapePath(p, { fill: back, line: ln }); c.restore(); } })); }
  } else { const [dx, dy] = o.to || [x1 - x0, 0], a = o.keep ? 1 : 1 - lin(k, .72, 1); g.at({ x: dx * k, y: dy * k, a }, () => g.at({ x: (x0 + x1) / 2, y: (y0 + y1) / 2, r: (o.turn ?? 14) * k }, () => g.at({ x: -(x0 + x1) / 2, y: -(y0 + y1) / 2 }, () => { c.save(); c.translate(-22 * k, 26 * k); c.fillStyle = "rgba(20,20,58,.22)"; c.fill(p); c.restore(); lid(); }))); }
}
Pen.prototype.shapePath = function (p, o = {}) { this._paint(p, o, o.box || [0, 0, W, H]); };

// ---------- from the whole into its inside, and back ----------
/** the ground of a picture that is dived into: wide and high enough for the round window (g.fill of the kit is only 1920 high) */
const wide = (g, colors) => g.rect(W / 2, H / 2, W * 3, H * 1.3, { fill: colors, line: 0 });
/** IMPORTANT for inner: paint x -570 to 1650 and y -150 to 2070, more than the picture, or its edges show in the ring.
 *  k 0: the whole picture `outer(g, k)`; k 1: only the picture `inner(g, k)`; between: a ring at x, y (radius r) grows until it is the picture. No cut, no jump.
 *  Both are drawn as ordinary full pictures of 1080 x 1920. The way back is the same with k from 1 to 0. ring: 0..1 how much of the ring is there before the dive (inside it the inner picture is already seen, tiny) */
function dive(g, { k, x, y, r = 70, outer, inner, ring = 1, color = "#ffffff" }) {
  if (k >= 1) return inner(g, 1); const c = g.c, R = Math.hypot(W, H) / 2 + 12, Z = R / r, z = Z ** k, u = (z - 1) / (Z - 1), px = mix(x, W / 2, u), py = mix(y, H / 2, u), rr = r * z * Math.min(1, k > 0 ? 1 : ring);
  c.save(); c.translate(px, py); c.scale(z, z); c.translate(-x, -y); try { outer(g, k); } finally { c.restore(); } if (rr < 2) return;
  c.save(); c.beginPath(); c.arc(px, py, rr, 0, 7); c.clip(); c.translate(px, py); c.scale(r * z / R, r * z / R); c.translate(-W / 2, -H / 2); try { inner(g, k); } finally { c.restore(); }
  g.circle(px, py, rr, { fill: null, line: 22 + 10 * k, ink: LOOK.ink }); g.circle(px, py, rr, { fill: null, line: 12 + 6 * k, ink: color });
}

// ---------- flows ----------
/** n things travel along a path. moved: points gone so far (t * speed, or gone(...)). draw(g, i, k, angle) draws round 0,0; without it: dots. spread: how far they stray sideways. ends: false = no fading at the ends */
function stream(g, path, o = {}) {
  const T = path.place ? path : track(path, o.soft !== false), n = o.n ?? 12; for (let i = 0; i < n; i++) {
    const k = (((i + (o.even ? 0 : .7 * rnd(i + 11))) / n + (o.moved ?? g.t * 200) / T.len) % 1 + 1) % 1; if (k > (o.upTo ?? 1) || k < (o.since ?? 0)) continue; const [x, y, w] = T.place(k), s = (o.spread ?? 0) * (rnd(i + 40) - .5) * 2 + (o.sway ?? 0) * Math.sin(g.t * 3 + i * 2), a = o.ends === false ? 1 : Math.min(1, k * 14, (1 - k) * 14);
    g.at({ x: x - Math.sin(w) * s, y: y + Math.cos(w) * s, a }, () => o.draw ? o.draw(g, i, k, w) : g.circle(0, 0, (o.size ?? 12) * (.7 + .6 * rnd(i + 70)), { fill: o.color || "#ffffff", line: 0 })); } return T;
}
/** a pipe seen cut along its length, with what flows in it. full 0..1: how far it is filled; moved: points the liquid has gone; bubble: { at: 0..1 of the way, size: 0..1 } blocks it: the liquid ends there */
function pipe(g, path, o = {}) {
  const w = o.w ?? 90, T = path.place ? path : track(path, o.soft !== false), wall = o.wall ?? w * .16, ln = o.line ?? LOOK.line, liquid = o.liquid || "#3d9be9", q = T.q, B = o.bubble && o.bubble.size > .02 ? o.bubble : null, col = o.color || "#b9763f", cap = o.cap || "butt";
  g.line(q, { w: w + 2 * wall + 2 * ln, color: LOOK.ink, cap }); g.line(q, { w: w + 2 * wall, color: col, cap }); g.line(q, { w: w + ln * 1.4, color: LOOK.ink, cap }); g.line(q, { w, color: o.empty || dark(col, .55), cap });
  const full = Math.min(o.full ?? 1, B ? mix(1, B.at, clamp(B.size * 1.6 - .6)) : 1); if (full > 0) { g.line(q, { w, color: liquid, draw: full, cap }); const s = w * .5; g.line(q, { w: w * .09, color: light(liquid, .45), draw: full, dash: [s * 1.6, s * 2.6], move: o.moved ?? g.t * 200, cap: "round" });
    if (w > 60) for (const d of [-1, 1]) { const p = q.map((v, i) => { const a = q[Math.max(0, i - 1)], b = q[Math.min(q.length - 1, i + 1)], L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [v[0] - (b[1] - a[1]) / L * d * w * .29, v[1] + (b[0] - a[0]) / L * d * w * .29]; }); g.line(p, { w: w * .055, color: light(liquid, .28), draw: full, dash: [s, s * 3.7], move: (o.moved ?? g.t * 200) + d * 47, cap: "round" }); } }
  if (B) { const [x, y, a] = T.place(B.at); g.at({ x, y, r: a * 180 / Math.PI }, () => bubble(g, 0, 0, w * .47 * Math.min(1, B.size * 1.2), { long: 1 + .5 * Math.max(0, B.size - .6) })); } return T;
}
function bubble(g, x, y, r, o = {}) { if (r < 1) return; const b = o.still ? 0 : .025 * Math.sin(g.t * 5 + x); g.at({ x, y, sx: (o.long ?? 1) * (1 + b), sy: 1 - b }, () => { g.circle(0, 0, r, { fill: o.fill || "rgba(236,248,255,.88)", line: Math.min(LOOK.line, r * .22), ink: o.ink }); if (r > 9) { g.circle(r * .12, r * .14, r * .72, { fill: "rgba(150,205,240,.35)", line: 0 }); g.oval(-r * .38, -r * .42, r * .42, r * .26, { fill: "#ffffff", line: 0 }); } }); }
/** a water molecule; face: as in g.face */
function molecule(g, x, y, r, o = {}) { g.at({ x, y, r: o.r ?? 0 }, () => { for (const d of [-1, 1]) g.circle(d * r * .78, r * .62, r * .5, { fill: "#f4f8ff", line: LOOK.line, shade: "#cfdcf2" }); g.circle(0, 0, r, { fill: o.fill || "#2f7fe0", line: LOOK.line, shade: true }); g.oval(-r * .4, -r * .5, r * .42, r * .24, { fill: "rgba(255,255,255,.6)", line: 0 }); if (o.face) g.at({ r: -(o.r ?? 0) }, () => g.face(0, r * .08, r * 1.45, o.face)); }); }
/** links in a row along a path that pull each other. moved: points gone (stop it before the snap); snap 0..1: it breaks at `at`, the ends fly apart by `gap`; strain 0..1: the link at the break stretches first; wedge: a thing of this radius stands at the break and pushes the links away; draw(g, i, k, side): one link, side -1 before the break, 1 after it */
function chain(g, path, o) {
  const T = path.place ? path : track(path), n = o.n ?? 9, at = o.at ?? .5, snap = o.snap ?? 0, L = [], pull = (o.gap ?? 240) * snap + (o.strain ?? 0) * 34; for (let i = 0; i < n; i++) L.push([i, (((i / n) + (o.moved ?? 0) / T.len) % 1 + 1) % 1]); L.sort((a, b) => a[1] - b[1]);
  const near = [-1, 1].map(z => Math.min(9e9, ...L.filter(([, k]) => (k < at ? -1 : 1) === z).map(([, k]) => Math.abs(k - at) * T.len)));
  const P = L.map(([i, k]) => { const side = k < at ? -1 : 1, d = Math.abs(k - at) * T.len, q = T.place(k), s = side * (pull * mix(Math.exp(-d / 420), 1, snap) + Math.max(0, (o.wedge ?? 0) - near[side < 0 ? 0 : 1]) * mix(Math.exp(-(d - near[side < 0 ? 0 : 1]) / 700), 1, snap)); return { i, k, side, x: q[0] + Math.cos(q[2]) * s, y: q[1] + Math.sin(q[2]) * s, w: q[2] }; });
  P.forEach((p, j) => { const q = P[j + 1]; if (q && !(snap > 0 && p.side !== q.side)) { g.line([[p.x, p.y], [q.x, q.y]], { w: o.w ?? 22, color: LOOK.ink }); g.line([[p.x, p.y], [q.x, q.y]], { w: (o.w ?? 22) - 13, color: o.color || "#ffd84d" }); } }); for (const p of P) g.at({ x: p.x, y: p.y }, () => o.draw(g, p.i, p.k, p.side)); return P;
}
/** warm air: wavy lines that rise from y over a width w */
function heat(g, x, y, w, h, o = {}) { const n = o.n ?? 6; for (let i = 0; i < n; i++) { const p = (g.t * (o.speed ?? .55) + rnd(i + 2)) % 1, X = x + ((i + .5) / n - .5) * w, Y = y - p * h, L = h * .34, q = []; for (let j = 0; j <= 8; j++) q.push([X + Math.sin(j * .95 + g.t * 4 + i) * (o.wide ?? 16), Y - j / 8 * L]); g.at({ a: Math.sin(Math.PI * p) * (o.a ?? .85) * (o.k ?? 1) }, () => g.line(q, { w: o.w ?? 12, color: o.color || "#ff8a3c", soft: true })); } }
function flame(g, x, y, h, o = {}) { const s = o.seed ?? 0, t = g.t; [[1, "#f4582e", LOOK.line], [.68, "#ffa62b", 0], [.36, "#ffe685", 0]].forEach(([u, fill, line], i) => { const a = h * u, f = Math.sin(t * 9 + s + i) * .08, e = Math.sin(t * 13 + s * 2 + i) * .06; g.shape([[x, y], [x - a * .3, y - a * .1], [x - a * .34, y - a * .4], [x - a * (.17 - f), y - a * .66], [x + a * f * 1.6, y - a * (1 + e)], [x + a * (.2 + f), y - a * .62], [x + a * .34, y - a * .36], [x + a * .28, y - a * .08]], { soft: true, fill, line }); }); }
/** puffs that grow while they travel along a path: steam, smoke */
function puffs(g, path, o = {}) { const r = o.r ?? 40; stream(g, path, { n: 14, ends: false, ...o, draw: (g, i, k) => g.at({ a: Math.min(1, k * 8, (1 - k) * 4) * (o.a ?? .9) }, () => { const z = r * mix(o.start ?? .55, 1.25, k) * (.75 + .5 * rnd(i)); g.circle(0, 0, z, { fill: o.color || "#ffffff", line: 0 }); g.circle(z * .16, z * .2, z * .72, { fill: o.shade || "rgba(170,196,224,.35)", line: 0 }); }) }); }
/** a spark that jumps from a to b; it changes 14 times a second */
function bolt(g, a, b, o = {}) { const f = Math.floor(g.t * 14) + (o.seed ?? 0) * 31, n = o.n ?? 8, d = Math.hypot(b[0] - a[0], b[1] - a[1]), q = []; for (let i = 0; i <= n; i++) { const s = i % n ? (rnd(f * 7 + i) - .5) * d * (o.wild ?? .28) : 0, k = i / n; q.push([mix(a[0], b[0], k) - (b[1] - a[1]) / d * s, mix(a[1], b[1], k) + (b[0] - a[0]) / d * s]); } const w = o.w ?? 12; g.line(q, { w: w * 3, color: "rgba(255,214,60,.35)" }); g.line(q, { w: w * 1.7, color: o.color || "#ffb800" }); g.line(q, { w: w * .7, color: "#fffbe0" }); }
/** a wire with current in it: glowing beads. on 0..1: how far the current has come */
function wire(g, path, o = {}) { const T = path.place ? path : track(path), w = o.w ?? 20; g.line(T.q, { w: w + 14, color: LOOK.ink }); g.line(T.q, { w, color: o.color || "#c9743a" }); const on = o.on ?? 1; if (on > 0) { g.line(T.q, { w: w * .55, color: "#ffd84d", draw: on }); stream(g, T, { n: o.n ?? Math.round(T.len / 130), even: true, moved: o.moved ?? g.t * 700, upTo: on, draw: g => { g.glow(0, 0, w * 3, "#ffe04a", .8); g.circle(0, 0, w * .62, { fill: "#fffce8", line: 5 }); } }); } return T; }

// ---------- living cells ----------
const FIELDS = new Map();
/** which cell stands nearest to a place: nearest({ size, seed }, 540, 800) -> i, for a face or a first victim */
function nearest(o, x, y) { return field(o.x ?? 0, o.y ?? 0, o.w ?? W, o.h ?? H, o.size ?? 220, o.seed ?? 1).reduce((a, b) => Math.hypot(a.x - x, a.y - y) < Math.hypot(b.x - x, b.y - y) ? a : b).i; }
function field(x, y, w, h, size, seed) { const key = [x, y, w, h, size, seed].join(); let F = FIELDS.get(key); if (F) return F; F = []; const nx = Math.ceil(w / size) + 2, ny = Math.ceil(h / (size * .88)) + 2; for (let r = -1; r < ny; r++) for (let c = -1; c < nx; c++) { const n = seed * 997 + r * 61 + c * 7 + 500; F.push({ i: F.length, x: x + (c + .5 * (r & 1) + .25 + .74 * (rnd(n) - .5)) * size, y: y + (r + .5 + .7 * (rnd(n + .37) - .5)) * size * .88, big: (rnd(n + .71) - .4) * size * size * .3, n }); } for (const a of F) a.near = F.filter(b => b !== a && Math.hypot(a.x - b.x, a.y - b.y) < size * 2.5); FIELDS.set(key, F); return F; }
/** living cells that fill a part of the picture without a grid: each has its own size, all lean on each other and move a little.
 *  size: about the width of one; fill, wall (between them), core (the kernel); state(i, x, y): what one cell does: { fill, hurt 0..1 (shrinks, browns), push: [dx, dy], face: {...} } */
function cells(g, o = {}) {
  const { x = 0, y = 0, w = W, h = H, size = 220, seed = 1, gap = size * .045, wall = "#2f7a3f", fill = "#8ccf66", inner = "#4fa84a", core = "#2c7a3a" } = o, c = g.c, t = g.t, F = field(x, y, w, h, size, seed), S = F.map(f => { const s = (o.state && o.state(f.i, f.x, f.y)) || {}, p = s.push || [0, 0]; return { s, x: f.x + Math.sin(t * 1.1 + f.n) * size * .022 + p[0], y: f.y + Math.cos(t * .9 + f.n * 1.7) * size * .022 + p[1] }; });
  g.rect(x + w / 2, y + h / 2, w, h, { fill: wall, line: 0 }); const bg = size * 1.5;
  for (const f of F) { const a = S[f.i]; if (a.x < x - size || a.x > x + w + size || a.y < y - size || a.y > y + h + size) continue; let P = [[a.x - bg, a.y - bg], [a.x + bg, a.y - bg], [a.x + bg, a.y + bg], [a.x - bg, a.y + bg]];
    for (const m of f.near) { const b = S[m.i], dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy) || 1, e = d / 2 + (f.big - m.big) / (2 * d) - gap, u = dx / d, v = dy / d, Q = []; for (let j = 0; j < P.length; j++) { const p = P[j], q = P[(j + 1) % P.length], s = (p[0] - a.x) * u + (p[1] - a.y) * v - e, z = (q[0] - a.x) * u + (q[1] - a.y) * v - e; if (s <= 0) Q.push(p); if (s < 0 !== z < 0) { const k = s / (s - z); Q.push([p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k]); } } P = Q; if (P.length < 3) break; } if (P.length < 3) continue;
    let mx = 0, my = 0; for (const p of P) { mx += p[0] / P.length; my += p[1] / P.length; } const hurt = a.s.hurt || 0, form = k => { const p = new Path2D(), G = P.map(v => [mx + (v[0] - mx) * k, my + (v[1] - my) * k]); G.forEach((v, j) => { const q = G[(j + 1) % G.length], z = G[(j + G.length - 1) % G.length], L = Math.hypot(q[0] - v[0], q[1] - v[1]), M = Math.hypot(z[0] - v[0], z[1] - v[1]), r = Math.min(.5, size * .2 / (L || 1)), s = Math.min(.5, size * .2 / (M || 1)), A = [mix(v[0], z[0], s), mix(v[1], z[1], s)]; if (j) p.lineTo(...A); else p.moveTo(...A); p.quadraticCurveTo(v[0], v[1], mix(v[0], q[0], r), mix(v[1], q[1], r)); }); p.closePath(); return p; };
    const col = tint(a.s.fill || fill, "#b98d4a", hurt), ins = tint(a.s.inner || inner, "#8a5a34", hurt), out = form(1); c.fillStyle = tint(col, "#1d2550", .16); c.fill(out); if (size > 90) { c.lineWidth = Math.min(LOOK.line, size * .035); c.strokeStyle = LOOK.ink; c.stroke(out); } c.fillStyle = col; c.save(); c.translate(-size * .012, -size * .018); c.fill(form(.93)); c.restore();
    c.fillStyle = ins; c.fill(form(.7 - .3 * hurt)); if (size > 90) { for (let j = 0; j < 6; j++) { const q = j / 6 * 6.283 + f.n, r = size * (.2 + .05 * rnd(f.n + j)) * (1 - .4 * hurt); c.fillStyle = light(ins, .22); c.beginPath(); c.ellipse(mx + Math.cos(q + Math.sin(t * .5 + j) * .15) * r, my + Math.sin(q) * r * .9, size * .038, size * .024, q, 0, 7); c.fill(); } }
    if (a.s.face) g.face(mx, my, size * .62, a.s.face); else g.circle(mx + size * .07 * (rnd(f.n + 9) - .5), my + size * .07 * (rnd(f.n + 8) - .5), size * .095, { fill: tint(core, "#5a3a26", hurt), line: 0 }); if (o.after) o.after(g, f.i, mx, my, a.s); }
}

// ---------- ice ----------
/** needles of ice that grow out of one place. dir: degrees (0 right, 90 down), spread: degrees, r: the longest, k 0..1 growth. Gives back the tips [[x, y], ...]: what they reach can change (see hurtBy) */
function crystal(g, x, y, o = {}) {
  const { k = 1, r = 400, n = 7, dir = -90, spread = 120, seed = 1, fat = .15 } = o, tips = [], S = []; for (let j = 0; j < n; j++) { const mid = n > 1 ? j / (n - 1) - .5 : 0, w = (dir + mid * spread + (rnd(seed * 31 + j) - .5) * spread / n) * Math.PI / 180, grow = out(k, .35 * rnd(seed * 17 + j), .65 + .35 * rnd(seed * 17 + j)), L = r * (1 - .75 * Math.abs(mid) * (.5 + rnd(seed * 7 + j))) * (.75 + .25 * rnd(seed + j * 3)) * grow; S.push([L, w]); tips.push([x + Math.cos(w) * L, y + Math.sin(w) * L]); }
  if (!g) return tips; S.sort((a, b) => b[0] - a[0]); for (const [L, w] of S) { if (L < 6) continue; const b = Math.min(L * fat, r * fat * .8); g.at({ x, y, r: w * 180 / Math.PI }, () => { const Q = [[-b * .4, -b * .7], [L * .74, -b * .62], [L, 0], [L * .74, b * .62], [-b * .4, b * .7]]; g.shape(Q, { fill: "#e9f8ff", line: 0 }); g.shape([[-b * .4, b * .1], [L * .7, b * .06], [L, 0], [L * .74, b * .62], [-b * .4, b * .7]], { fill: "#8fcdf2", line: 0 }); g.line([[0, b * .08], [L * .7, b * .06], [L, 0]], { w: 4, color: "#5aa6d8" }); g.shape(Q, { fill: null, line: LOOK.line }); g.line([[L * .12, -b * .36], [L * .5, -b * .33]], { w: 6, color: "#ffffff" }); }); } return tips;
}
/** the same tips without drawing: ask for them BEFORE the cells are drawn */
function tipsOf(o) { return crystal(null, o.x, o.y, o); }
/** 0..1: how far any of these needles has gone into a round thing at x, y with radius r. Work out the tips with k of the same second BEFORE you draw the cells */
function hurtBy(needles, x, y, r) { let m = 0; for (const [a, b] of needles) { const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy) || 1, u = clamp(((x - a[0]) * dx + (y - a[1]) * dy) / L, 0, L), d = Math.hypot(a[0] + dx / L * u - x, a[1] + dy / L * u - y); m = Math.max(m, clamp((r - d) / (r * .5)) * clamp((L - 30) / 90)); } return m; }

// ---------- a level that rises in any shape ----------
/** form: points or p => p.arc(...) (then give box); k 0..1 how full; color; glass: what the empty part looks like; boil 0..1: bubbles */
function level(g, form, o = {}) {
  const p = pathOf(form, o.soft), [x0, y0, x1, y1] = o.box || boxOf(form), c = g.c, col = o.color || "#3d9be9", Y = mix(y1 + 14, y0 - 14, clamp(o.k ?? .5)), A = (o.rough ?? 9) * (1 + 1.6 * (o.boil || 0)), t = g.t, top = (d, v) => { const q = []; for (let x = x0 - 40; x <= x1 + 40; x += 20) q.push([x, Y + d + A * Math.sin(x / 62 + t * v) + A * .5 * Math.sin(x / 27 - t * v * 1.3)]); q.push([x1 + 40, y1 + 60], [x0 - 40, y1 + 60]); return q; };
  if (o.glass !== null) g.shapePath(p, { fill: o.glass || "#eaf4fb", line: 0 }); c.save(); c.clip(p); g.shape(top(-A * 1.3, -2.3), { fill: light(col, .4), line: 0 }); g.shape(top(0, 3), { fill: [col, dark(col, .3)], line: 0 }); g.line(top(0, 3).slice(0, -2), { w: 7, color: light(col, .7) });
  const n = Math.round((o.boil ?? .25) * 40); for (let i = 0; i < n; i++) { const d = (t * (.25 + .5 * (o.boil ?? .2)) * (.7 + .6 * rnd(i)) + rnd(i + 9)) % 1, y = mix(y1, Y, d); if (y > Y + 8) bubble(g, mix(x0, x1, rnd(i + 21)) + 10 * Math.sin(t * 4 + i), y, 6 + 18 * rnd(i + 33) * (.5 + (o.boil || 0) * .5) * (.4 + d * .6)); } if (o.inside) o.inside(g, Y); c.restore(); g.shapePath(p, { fill: null, line: o.line ?? LOOK.line * 1.4 }); return Y;
}

// ---------- waves ----------
/** a line that swings, from a to b; it dies away at both ends. moved: points it has gone */
function swing(g, a, b, o = {}) { const d = Math.hypot(b[0] - a[0], b[1] - a[1]), u = [(b[0] - a[0]) / d, (b[1] - a[1]) / d], n = Math.ceil(d / 10), q = []; for (let i = 0; i <= n; i++) { const s = i / n * d, k = i / n, m = Math.min(1, k * 5, (1 - k) * 5), v = (o.size ?? 60) * m * Math.sin((s - (o.moved ?? g.t * 500)) / (o.long ?? 160) * Math.PI * 2); q.push([a[0] + u[0] * s - u[1] * v, a[1] + u[1] * s + u[0] * v]); } g.line(q, { w: o.w ?? 14, color: o.color, draw: o.draw }); }
/** air that carries a sound: dots crowd and part. The wave goes to the right (r turns it). front: how far it has come, in points; before it the air rests; start: where the mouth is (left of it the air rests) */
function air(g, x, y, w, h, o = {}) { const long = o.long ?? 230, amp = o.size ?? 34, m = o.moved ?? g.t * 420, dx = o.step ?? 44, c = g.c, front = o.front ?? 1e9; g.at({ x, y, r: o.r ?? 0 }, () => { for (const pass of [0, 1]) { c.fillStyle = pass ? o.tight || "#ff8a4c" : o.color || "#5f8fc4"; c.beginPath(); for (let i = 0, X = dx / 2; X < w; X += dx, i++) for (let Y = dx / 2, j = 0; Y < h; Y += dx, j++) { const n = i * 71 + j, bx = X + (rnd(n) - .5) * dx * .7, by = Y + (rnd(n + .5) - .5) * dx * .7 - h / 2, on = clamp((front - bx) / 90) * clamp((bx - (o.start ?? -1e9)) / 60), f = (bx - m) / long * Math.PI * 2, crowd = -Math.cos(f) * on; if ((crowd > .45) !== !!pass) continue; const R = (o.dot ?? 8) * (1 + .35 * Math.max(0, crowd)) * (o.soft === false ? 1 : clamp(Math.min(Y, h - Y) / (h * .22) + .15)), px = bx + amp * Math.sin(f) * on; c.moveTo(px + R, by); c.arc(px, by, R, 0, 7); } c.fill(); } }); }
/** bows that spread from a mouth, a bell, a mast. dir in degrees, open: how wide */
function bows(g, x, y, o = {}) { const n = o.n ?? 4, R = o.r ?? 420, d = (o.dir ?? 0) * Math.PI / 180, w = (o.open ?? 60) * Math.PI / 360; for (let i = 0; i < n; i++) { const k = ((g.t * (o.speed ?? 1.1) + i / n) % 1), q = []; if (g.t - k / (o.speed ?? 1.1) < (o.since ?? -9)) continue; for (let j = 0; j <= 12; j++) { const a = d + mix(-w, w, j / 12); q.push([x + Math.cos(a) * (R * k + 30), y + Math.sin(a) * (R * k + 30)]); } g.at({ a: Math.min(1, (1 - k) * 2.2) }, () => g.line(q, { w: (o.w ?? 16) * (1 - k * .5), color: o.color || "#ff8a4c" })); } }

// ---------- wheels that drive wheels ----------
/** r: the radius where two wheels meet; teeth; turn: degrees. Two wheels fit when r / teeth is the same for both and they stand r1 + r2 apart */
function gear(g, o) { const { x, y, r, teeth = 12, turn = 0, fill = "#f0a63a" } = o, d = r / teeth * 1.9, P = []; for (let i = 0; i < teeth; i++) for (const [a, u] of [[-.29, -.55], [-.15, .5], [.15, .5], [.29, -.55]]) { const w = (i + a) / teeth * Math.PI * 2; P.push([Math.cos(w) * (r + d * u), Math.sin(w) * (r + d * u)]); } g.at({ x, y, r: turn, id: o.id }, () => { g.shape(P, { fill, line: LOOK.line }); g.circle(0, 0, r * .72, { fill: dark(fill, .14), line: LOOK.line * .7 }); const n = o.arms ?? 5; for (let i = 0; i < n; i++) g.at({ r: i / n * 360 }, () => g.rect(r * .38, 0, r * .62, r * .17, { fill, line: LOOK.line * .7 })); g.circle(0, 0, r * .26, { fill: light(fill, .25), line: LOOK.line * .8 }); if (o.on) o.on(g); }); }
/** the turn of wheel b so that its teeth lie in the gaps of wheel a (both as given to gear) */
const driven = (a, b) => { const phi = Math.atan2(b.y - a.y, b.x - a.x) * 180 / Math.PI; return phi + 180 + 180 / (b.teeth ?? 12) - ((a.turn ?? 0) - phi) * (a.teeth ?? 12) / (b.teeth ?? 12); };
return { wide, track, gone, cause, impact, pin, tag, cutaway, dive, stream, pipe, bubble, molecule, chain, heat, flame, puffs, bolt, wire, nearest, cells, crystal, tipsOf, hurtBy, level, swing, air, bows, gear, driven };
})();
