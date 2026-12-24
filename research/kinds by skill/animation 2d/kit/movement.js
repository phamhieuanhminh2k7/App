const { land, glide, squash, drift, alive: breathe, boil, change, slide, wipe, match, inWindow, through, iris, page, split } = (() => {
// MOVEMENT: ready for the kit. Everything here uses only the words of kit.js.
// ---------- the clock: LANDING on a word ----------
/** 0..1, and 90% done when the word begins. land(t, "frost") a thing pops up; land(t, "frost", "ease", .6) it travels there; also "out", "into" */
const LEAD = { pop: .28, spring: .14, out: .54, ease: .76, into: .97, lin: .9 }, TAKES = { pop: .4, spring: .9, out: .4, ease: .6, into: .4, lin: .5 };
function land(t, word, how = "pop", d = TAKES[how]) { const a = (typeof word === "number" ? word : at(word)) - d * LEAD[how]; return { pop: () => pop(t, a, d), spring: () => spring(t, a, d), out: () => out(t, a, a + d), ease: () => ease(t, a, a + d), into: () => into(t, a, a + d), lin: () => lin(t, a, a + d) }[how](); }
/** from place to place WITHOUT stopping at the ones between (keys stops at each): glide(t, [1, [0, 0]], [2, [300, 100]], [3, [900, 0]]) */
function glide(t, ...k) { const n = k.length - 1, A = v => Array.isArray(v) ? v : [v]; if (t <= k[0][0]) return k[0][1]; if (t >= k[n][0]) return k[n][1]; let i = 0; while (t > k[i + 1][0]) i++; const [ta, a] = k[i], [tb, b] = k[i + 1], d = tb - ta, u = (t - ta) / d, P = A(a), Q = A(b);
  const v = (j, c) => { if (j === 0 || j === n) return 0; const s = q => (A(k[q + 1][1])[c] - A(k[q][1])[c]) / (k[q + 1][0] - k[q][0]), l = s(j - 1), r = s(j); return l * r <= 0 ? 0 : 2 * l * r / (l + r); };
  const q = P.map((p, c) => (2 * u ** 3 - 3 * u * u + 1) * p + (u ** 3 - 2 * u * u + u) * d * v(i, c) + (3 * u * u - 2 * u ** 3) * Q[c] + (u ** 3 - u * u) * d * v(i + 1, c)); return Array.isArray(a) ? q : q[0]; }
/** flat for a moment when it hits the ground at second a: g.at({ ..., ...squash(t, a) }). Its 0, 0 must be the point that touches */
function squash(t, a, by = .2, d = .3) { const k = lin(t, a, a + d), v = t < a ? 0 : by * Math.cos(k * Math.PI * 1.5) * (1 - k); return { sx: 1 + v, sy: 1 / (1 + v) }; }
// ---------- life in stillness ----------
/** a slow push towards x, y over the whole scene; by = how much larger at the end (.04 for 4 s). The ground always fills the picture */
function drift(g, t, a, b, o, draw) { const z = 1 + (o.by ?? .04) * lin(t, a, b), x = o.x ?? W / 2, y = o.y ?? 800; g.at({ x: x * (1 - z), y: y * (1 - z), s: z }, draw); }
/** a standing thing breathes and sways a little: g.at({ x, y, ...alive(t, 3) }) with 0, 0 at its foot. The number: another one for every thing */
const alive = (t, n = 0, size = 1) => ({ r: wave(t, 4.2 + rnd(n), 1.2 * size, rnd(n + 9)), sy: 1 + wave(t, 3.1 + rnd(n + 3) * .6, .012 * size, rnd(n + 5)), sx: 1 - wave(t, 3.1 + rnd(n + 3) * .6, .006 * size, rnd(n + 5)) });
/** the ink line trembles as if drawn again 6 times a second: boil(g, g => { ... }) */
function boil(g, o, draw) { if (typeof o === "function") { draw = o; o = {}; } const z = o.size ?? 2.5, step = Math.floor(g.t * (o.fps ?? 6)); let n = 0, was = "";
  const jit = p => { const key = p.map(v => Math.round(v[0]) + "," + Math.round(v[1])).join(); if (key !== was) n++; was = key; return p.map((v, i) => [v[0] + (rnd(n * 31 + i * 7 + step * 131) - .5) * 2 * z, v[1] + (rnd(n * 17 + i * 13 + step * 97 + 5) - .5) * 2 * z]); }, P = Pen.prototype;
  g.shape = (p, q) => P.shape.call(g, jit(p), q); g.line = (p, q = {}) => P.line.call(g, p.length > 60 ? p : jit(p), q);
  g.oval = (x, y, w, h, q = {}) => { if (Math.min(w, h) < 60 || !(q.line ?? LOOK.line)) return P.oval.call(g, x, y, w, h, q); const p = []; for (let i = 0; i < 14; i++) p.push([x + Math.cos(i / 7 * Math.PI) * w / 2, y + Math.sin(i / 7 * Math.PI) * h / 2]); g.shape(p, { ...q, soft: true }); };
  const own = { shape: g.shape, line: g.line, oval: g.oval }, still = () => { delete g.shape; delete g.line; delete g.oval; }; g.face = (...a) => { still(); try { P.face.apply(g, a); } finally { Object.assign(g, own); } };      // a trembling mouth reads as another mood: faces stay calm
  try { draw(g); } finally { still(); delete g.face; } }
// ---------- from scene to scene ----------
/** change(from(3), slide("left"));  written AFTER all scenes. The two scenes that meet at that second stay as they are written */
function change(T, how) { const i = SCENES.findIndex((s, n) => n && Math.abs(s.from - T) < .02); if (i < 1) throw Error(`change(${T.toFixed(2)}): no scene begins there`);
  const A = SCENES[i - 1], B = SCENES[i], a = T - how.before, b = T + how.after, fa = A.draw, fb = B.draw, sa = A.t0 ?? A.from, sb = B.t0 ?? B.from; if (a < A.from || b > B.to) throw Error(`change(${T.toFixed(2)}): the scene is too short for it`);
  A.t0 = sa; B.t0 = sb; A.to = a; B.from = b; A.draw = A.keep ?? ((g, t) => fa(g, t, t - sa)); A.keep = A.draw; B.draw = (g, t) => fb(g, t, t - sb); B.keep = B.draw;
  const whole = f => g => g.inside(c => c.rect(0, 0, W, H), g => f(g, g.t)); const draw = (g, t) => { const n = g.report?.things.length; how.draw(g, lin(t, a, b), whole(A.keep), whole(B.keep)); if (g.report) g.report.things.length = n; };      // both scenes may hold the same names: the check does not follow them here
  SCENES.splice(i, 0, { from: a, to: T, n: A.n, draw, change: true }, { from: T, to: b, n: B.n, draw, change: true }); }
const soft = k => ease(k, 0, 1);
/** the next place lies beside this one. dir = where the CAMERA goes: right, left, down, up. An ink line stands between the places; seam 0 = none, when the ground goes on without a break */
const slide = (dir = "right", d = .7, seam = 12) => ({ before: d / 2, after: d / 2, draw(g, k, A, B) { const e = soft(k), [x, y] = { right: [1, 0], left: [-1, 0], down: [0, 1], up: [0, -1] }[dir]; g.at({ x: -x * e * W, y: -y * e * H }, A); g.at({ x: x * (1 - e) * W, y: y * (1 - e) * H }, B); if (seam) { const X = x > 0 ? W - e * W : e * W, Y = y > 0 ? H - e * H : e * H; g.line(x ? [[X, -20], [X, H + 20]] : [[-20, Y], [W + 20, Y]], { w: seam }); } } });
/** a tall thing crosses and leaves the next scene behind it. w = its width; carry(g) draws it round 0 from y 0 to H, and it must hide the seam */
const wipe = (carry, w = 500, d = .8, dir = 1) => ({ before: d / 2, after: d / 2, draw(g, k, A, B) { const x = mix(-w / 2 - 20, W + w / 2 + 20, dir > 0 ? soft(k) : 1 - soft(k)); A(g); g.inside(c => dir > 0 ? c.rect(0, 0, clamp(x, 0, W), H) : c.rect(clamp(x, 0, W), 0, W, H), B); g.at({ x }, carry); } });
/** a round thing [x, y, r] of this scene becomes a round thing [x, y, r] of the next: the camera goes in, cut, the camera comes out */
const match = (a, b, d = .8) => { const M = [W / 2, 800], least = q => Math.max(M[0] / q[0], (W - M[0]) / (W - q[0]), M[1] / q[1], (H - M[1]) / (H - q[1]), 1.001), R = Math.max(a[2] * least(a), b[2] * least(b));
  const go = (g, q, k, D) => { const S = R / q[2], s = S ** k, c = [0, 1].map(i => Math.abs(S - 1) < .002 ? M[i] : (M[i] - S * q[i]) / (1 - S)); g.at({ x: c[0] * (1 - s), y: c[1] * (1 - s), s }, D); }; return { before: d / 2, after: d / 2, draw(g, k, A, B) { k < .5 ? go(g, a, (2 * k) ** 2, A) : go(g, b, (2 - 2 * k) ** 2, B); } }; };
/** into the small: a round window x, y, r of this scene grows until the next scene fills the picture */
const winSize = (R, F = Math.hypot(W, H) / 2 + 20, e = .2) => { const L = Math.log(R / (W / 2)); return Math.exp(Math.max(Math.min(L, 0), -.5 * (Math.sqrt(L * L + e * e) - L) + e / 2 * (1 - ease(L, 0, Math.log(F / (W / 2)))))); };      // the next scene always covers the window: as wide as it while small, then never under full size
/** the next scene small, for the lens BEFORE the change, so that nothing jumps: g.lens(x, y, r, g => inWindow(g, r, nextScene)) */
function inWindow(g, r, draw) { const z = winSize(r); g.at({ x: -W / 2 * z, y: -H / 2 * z, s: z }, draw); }
const through = (x, y, r, d = .9, ink = "#ffffff") => ({ before: d / 2, after: d / 2, draw(g, k, A, B) { const F = Math.hypot(W, H) / 2 + 20, R = r * (F / r) ** soft(k), s = R / r, q = 1 - (1 - clamp(Math.log(R / r) / Math.log(W / 2 / r))) ** 2, cx = clamp(mix(x, W / 2, q), W - (W - x) * s, x * s), cy = clamp(mix(y, H / 2, q), H - (H - y) * s, y * s), z = winSize(R);
  g.at({ x: cx - x * s, y: cy - y * s, s }, A); g.inside(c => c.arc(cx, cy, R, 0, 7), g => g.at({ x: cx - W / 2 * z, y: cy - H / 2 * z, s: z }, B)); g.circle(cx, cy, R, { fill: null, line: 14 * Math.min(3, s), ink }); } });
/** the picture closes to a round hole at [x, y], a short dark, and opens at another place */
const iris = (a, b = a, d = 1, color = "#141a33") => ({ before: d * .5, after: d * .5, draw(g, k, A, B) { const shut = k < .5, q = shut ? a : b, h = shut ? 1 - ease(k, 0, .44) : ease(k, .56, 1), r = h * Math.hypot(Math.max(q[0], W - q[0]), Math.max(q[1], H - q[1])); (shut ? A : B)(g); const c = g.c; c.save(); c.beginPath(); c.rect(0, 0, W, H); if (r > 1) { c.moveTo(q[0] + r, q[1]); c.arc(q[0], q[1], r, 0, Math.PI * 2, true); } c.fillStyle = color; c.fill("evenodd"); c.restore(); } });
/** the sheet is turned over, from right to left */
const page = (d = .9, paper = "#f4efe2") => ({ before: d / 2, after: d / 2, draw(g, k, A, B) { const e = mix(W + 90, -90, soft(k)), z = 80, w = W - e; B(g); const c = g.c, gr = c.createLinearGradient(e, 0, e + 170, 0); gr.addColorStop(0, "rgba(20,26,60,.38)"); gr.addColorStop(1, "rgba(20,26,60,0)"); c.save(); c.fillStyle = gr; c.beginPath(); c.moveTo(e + z, 0); c.lineTo(e + z + 170, 0); c.lineTo(e - z + 170, H); c.lineTo(e - z, H); c.fill(); c.restore();
  g.inside(c => { c.moveTo(-W, 0); c.lineTo(e + z, 0); c.lineTo(e - z, H); c.lineTo(-W, H); }, A); g.shape([[e + z, -20], [e - z, H + 20], [e - w - z * 3, H + 20], [e - w + z * 3, -20]], { fill: paper, line: 5 }); g.shape([[e + z, -20], [e - z, H + 20], [e - z - 70, H + 20], [e + z - 70, -20]], { fill: "rgba(20,26,60,.10)", line: 0 }); } });
/** two pictures at once. k 0..1 opens it. A keeps the upper (or left) part, B comes in from below (or the right). a, b = the point of each picture that shall stand in the middle of its part */
function split(g, k, A, B, o = {}) { const side = o.side === true, e = o.at ?? (side ? W / 2 : 700), L = side ? W : H, m = side ? e / 2 : e / 2, cut = mix(L, e, k), low = side ? (e + W) / 2 : (e + 1385) / 2, fa = o.a ?? m, fb = o.b ?? low, mv = (v, D) => g => g.at(side ? { x: v } : { y: v }, D);
  g.inside(c => side ? c.rect(0, 0, cut, H) : c.rect(0, 0, W, cut), mv((m - fa) * k, A)); if (k > 0) { g.inside(c => side ? c.rect(cut, 0, W, H) : c.rect(0, cut, W, H), mv(low - fb + cut - e, B)); g.line(side ? [[cut, -20], [cut, H + 20]] : [[-20, cut], [W + 20, cut]], { w: 14, color: o.color || LOOK.ink }); } }
return { land, glide, squash, drift, alive, boil, change, slide, wipe, match, inWindow, through, iris, page, split };
})();
