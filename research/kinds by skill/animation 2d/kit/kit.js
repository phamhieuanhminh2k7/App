// The drawing kit for a 2D explainer: one upright picture of 1080 x 1920, drawn anew for every moment t (seconds of the whole video).
// A video is a file video.js that calls scene(from, to, (g, t, s) => ...). Nothing is remembered from picture to picture:
// everything is worked out from t. The same t always gives the same picture.   x to the right, y DOWN, in points of the picture.
"use strict";
const W = 1080, H = 1920, SUB_Y = 1450, SUB_TOP = 1385, SUB_BOTTOM = 1515;      // the band of the subtitles
const LOOK = { ink: "#22304a", line: 7, font: "Segoe UI", hand: "Segoe Print", grain: .05, sub: "#ffffff", subLit: "#ffd84d", subInk: "#1b2438", subSize: 92 };
let TIMES = { words: [], lines: [], length: 10, fps: 30 };
const SCENES = [];
function scene(from, to, draw) { SCENES.push({ from, to, draw, n: SCENES.length + 1 }); }

// ---------- the clock: when a word is said ----------
const bare = w => String(w).toLowerCase().replace(/[^a-z0-9']/g, "");
/** the second a word begins. at("frost") the first one of the video; at("frost", 2) the second one; at("3:frost") the first one in line 3 */
const TWICE = new Set();
function at(word, nth) {
  const asked = nth !== undefined; nth = nth ?? 1;
  let line = 0, m = /^(\d+):(.+)$/.exec(word); if (m) { line = +m[1]; word = m[2]; }
  const hit = TIMES.words.filter(w => (!line || w.line === line) && bare(w.w) === bare(word));
  if (hit.length < nth) throw Error(`at("${m ? m[0] : word}"${nth > 1 ? ", " + nth : ""}): that word is not said${line ? " in line " + line : ""}`);
  if (!asked && !line && hit.length > 1) TWICE.add(`${word}|${hit.map(h => h.line).join(", ")}`); return hit[nth - 1].s;
}
function till(word, nth = 1) { const s = at(word, nth); return TIMES.words.find(w => w.s === s).e; }
/** the first and last second of a line of the script (from 1) */
function line(n) { const l = TIMES.lines[n - 1]; if (!l) throw Error(`there is no line ${n}`); return l; }
const from = n => n <= 1 ? 0 : (line(n - 1).e + line(n).s) / 2;                     // where the picture of a line begins and ends: in the middle of the breath
const to = n => n >= TIMES.lines.length ? TIMES.length : from(n + 1);

// ---------- time into movement: all give 0 before a, 1 after b ----------
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lin = (t, a, b) => b <= a ? +(t >= a) : clamp((t - a) / (b - a));
const ease = (t, a, b) => { const k = lin(t, a, b); return k * k * k * (k * (6 * k - 15) + 10); };   // soft start, soft stop: things that travel
const out = (t, a, b) => 1 - (1 - lin(t, a, b)) ** 3;                                 // fast start: things that arrive
const into = (t, a, b) => lin(t, a, b) ** 3;                                         // fast end: things that leave or fall
const pop = (t, a, d = .4) => { const k = lin(t, a, a + d); if (k <= 0) return 0; const c = 1.9, u = k - 1; return 1 + (c + 1) * u ** 3 + c * u * u; };  // grows a little too far and comes back
const spring = (t, a, d = .9, n = 3) => { const k = lin(t, a, a + d); return k <= 0 ? 0 : k >= 1 ? 1 : 1 - Math.exp(-5.5 * k) * Math.cos(k * n * Math.PI * 2 * .5) * (1 - k); };
const mix = (a, b, k) => Array.isArray(a) ? a.map((v, i) => v + (b[i] - v) * k) : a + (b - a) * k;
/** keys(t, [1, 0], [2, 100], [3, 40]): from value to value, soft at each stop; values are numbers or [x, y] */
function keys(t, ...k) { if (t <= k[0][0]) return k[0][1]; for (let i = 1; i < k.length; i++) if (t <= k[i][0]) return mix(k[i - 1][1], k[i][1], ease(t, k[i - 1][0], k[i][0])); return k[k.length - 1][1]; }
/** a thrown thing: from [x, y] to [x, y] over a hill `high` */
const arc = (a, b, k, high = 200) => [mix(a[0], b[0], k), mix(a[1], b[1], k) - 4 * high * k * (1 - k)];
const wave = (t, every = 2, size = 1, shift = 0) => size * Math.sin((t / every + shift) * Math.PI * 2);
const bump = (t, a, d = .35) => Math.sin(Math.PI * lin(t, a, a + d));                   // 0, up to 1, back to 0: a beat, a squash
const during = (t, a, b, fade = .25) => Math.min(lin(t, a, a + fade), 1 - lin(t, b - fade, b));  // there from a to b, faded at both ends
const rnd = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };     // the same "chance" number for the same n

// ---------- colour ----------
const rgb = c => { if (c.startsWith("rgb")) return c.match(/[\d.]+/g).slice(0, 3).map(Number); let h = c.slice(1); if (h.length === 3) h = [...h].map(x => x + x).join(""); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)); };
const tint = (a, b, k) => { const u = rgb(a), v = rgb(b); return `rgb(${u.map((x, i) => Math.round(x + (v[i] - x) * clamp(k))).join(",")})`; };
const dark = (c, k = .22) => tint(c, "#1d2550", k), light = (c, k = .25) => tint(c, "#ffffff", k);

/** from a cold colour to a warm one through cream (tint would pass through grey-green) */
const warm = (a, b, k) => k < .5 ? tint(a, "#fff3d2", k * 2) : tint("#fff3d2", b, k * 2 - 1);
/** a cold, dull light over a place that is drawn already: outdoors in winter at noon is a bright blue day */
function gloom(g, k = 1) { g.rect(540, 960, 2400, 3000, { fill: [`rgba(96,110,168,${.5 * k})`, `rgba(150,165,210,${.3 * k})`, `rgba(120,130,185,${.16 * k})`], line: 0 }); }

// ---------- the pen ----------
class Pen {
  constructor(c) { this.c = c; this.report = null; this.t = 0; this.subs = true; }
  /** a group: everything drawn inside moves, grows, turns and fades together, round its own 0, 0. id: a name the check follows */
  at(o, draw) {
    const c = this.c; if (typeof o === "function") { draw = o; o = {}; }
    const { x = 0, y = 0, s = 1, sx = 1, sy = 1, r = 0, a = 1, id } = o; if (![x, y, s, sx, sy, r, a].every(Number.isFinite)) throw Error(`a group got a place that is not a number: ${JSON.stringify(o)}`);
    if (a <= .002 || Math.abs(s * sx) < .002 || Math.abs(s * sy) < .002) return;
    c.save(); c.translate(x, y); c.rotate(r * Math.PI / 180); c.scale(s * sx, s * sy); c.globalAlpha *= clamp(a);
    if (id && this.report) { const m = c.getTransform(); this.report.things.push({ id, x: m.e, y: m.f, s: Math.hypot(m.a, m.b), a: c.globalAlpha }); }
    try { draw(this); } finally { c.restore(); }
  }
  /** the camera: x, y of the scene stand in the middle of the picture; zoom 2 = twice as large */
  cam({ x = W / 2, y = H / 2, zoom = 1, r = 0 }, draw) { const c = this.c; c.save(); c.translate(W / 2, H / 2); c.rotate(r * Math.PI / 180); c.scale(zoom, zoom); c.translate(-x, -y); try { draw(this); } finally { c.restore(); } }
  /** only what lies inside a shape is seen. shape: draws a path, e.g. c => c.arc(500, 600, 200, 0, 7) */
  inside(shape, draw) { const c = this.c; c.save(); c.beginPath(); shape(c); c.clip(); try { draw(this); } finally { c.restore(); } }
  _paint(p, o, box) {
    const c = this.c, fill = o.fill === undefined ? "#888888" : o.fill;
    if (fill) { if (Array.isArray(fill)) { const g = c.createLinearGradient(0, box[1], 0, box[3]); fill.forEach((f, i) => g.addColorStop(i / Math.max(1, fill.length - 1), f)); c.fillStyle = g; } else c.fillStyle = fill; c.fill(p); }
    if (fill && o.shade) { c.save(); c.clip(p); c.fillStyle = typeof o.shade === "string" ? o.shade : dark(Array.isArray(fill) ? fill[fill.length - 1] : fill, .2); const w = box[2] - box[0]; c.beginPath(); c.ellipse(box[0] + w * .28, (box[1] + box[3]) / 2 - (box[3] - box[1]) * .12, w * .62, (box[3] - box[1]) * .72, 0, 0, 7); c.rect(box[2] + 99, box[1] - 99, -(w + 198), box[3] - box[1] + 198); c.fill("evenodd"); c.restore(); }
    const lw = o.line === undefined ? LOOK.line : o.line; if (lw) { c.lineWidth = lw; c.strokeStyle = o.ink || LOOK.ink; c.lineJoin = c.lineCap = "round"; c.stroke(p); }
  }
  // Shapes. x, y is always the MIDDLE. {fill: colour, or [top, bottom], or null; line: width of the outline, 0 = none; ink: its colour; shade: true = darker on the right}
  rect(x, y, w, h, o = {}) { if (![x, y, w, h].every(Number.isFinite)) throw Error(`a rect got a number that is none: ${[x, y, w, h]}`); const p = new Path2D(); p.roundRect(x - w / 2, y - h / 2, w, h, Math.max(0, Math.min(o.round ?? 0, Math.abs(w) / 2, Math.abs(h) / 2))); this._paint(p, o, [x - w / 2, y - h / 2, x + w / 2, y + h / 2]); }
  circle(x, y, r, o = {}) { this.oval(x, y, r * 2, r * 2, o); }
  oval(x, y, w, h, o = {}) { if (![x, y, w, h].every(Number.isFinite)) throw Error(`a round thing got a number that is none: ${[x, y, w, h]}`); const p = new Path2D(); p.ellipse(x, y, Math.abs(w / 2), Math.abs(h / 2), 0, 0, Math.PI * 2); this._paint(p, o, [x - w / 2, y - h / 2, x + w / 2, y + h / 2]); }
  /** any shape from points [[x, y], ...]; soft: true rounds it through the points */
  shape(p, o = {}) { const q = new Path2D(), X = p.map(v => v[0]), Y = p.map(v => v[1]); trace(q, p, o.soft, o.open !== true); this._paint(q, o, [Math.min(...X), Math.min(...Y), Math.max(...X), Math.max(...Y)]); }
  /** a line through points. draw: 0..1 = how much of it is drawn already; soft: a curve; dash: [on, off] */
  line(p, o = {}) {
    const c = this.c, k = o.draw ?? 1; if (k <= 0) return; sound(p, "line"); if (Number.isNaN(k)) throw Error("a line got a draw that is not a number"); let q = o.soft ? curve(p) : p; if (k < 1) q = part(q, k);
    c.save(); c.beginPath(); q.forEach((v, i) => i ? c.lineTo(...v) : c.moveTo(...v)); c.lineWidth = o.w ?? LOOK.line; c.strokeStyle = o.color || LOOK.ink; c.lineJoin = "round"; c.lineCap = o.cap || "round"; if (o.dash) { c.setLineDash(o.dash); c.lineDashOffset = -(o.move || 0); } c.stroke(); c.restore(); return q;
  }
  /** an arrow that draws itself. bend: how far it bows to its left side */
  arrow(a, b, o = {}) {
    const k = o.draw ?? 1; if (k <= .02) return; const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy) || 1, n = o.bend ?? 0, w = o.w ?? 12, m = [(a[0] + b[0]) / 2 + dy / L * n, (a[1] + b[1]) / 2 - dx / L * n];
    const q = part(curve([a, m, b]), k), e = q[q.length - 1], f = q[Math.max(0, q.length - 4)], ang = Math.atan2(e[1] - f[1], e[0] - f[0]), z = (o.head ?? w * 3) * Math.min(1, k * 3), col = o.color || LOOK.ink;
    this.line(q, { w, color: col, dash: o.dash, move: o.move }); this.line([[e[0] + z * Math.cos(ang + 2.55), e[1] + z * Math.sin(ang + 2.55)], e, [e[0] + z * Math.cos(ang - 2.55), e[1] + z * Math.sin(ang - 2.55)]], { w, color: col });
  }
  /** words in the picture: a label, a number. plate: colour of a plate behind; font "hand" = handwriting. Several lines with \n */
  text(txt, x, y, o = {}) {
    const c = this.c, size = o.size ?? 60, col = o.color || LOOK.ink; c.save(); c.font = `${o.weight ?? 700} ${size}px "${o.font === "hand" ? LOOK.hand : o.font || LOOK.font}"`; c.textAlign = "center"; c.textBaseline = "middle";
    const L = String(txt).split("\n"), h = size * 1.2, w = Math.max(...L.map(l => c.measureText(l).width)), px = o.plate ? size * .45 : 0, py = o.plate ? size * .22 : 0, x0 = o.align === "left" ? x : o.align === "right" ? x - w : x - w / 2; c.textAlign = "left";
    if (o.plate) { c.beginPath(); c.roundRect(x0 - px, y - h * L.length / 2 - py, w + 2 * px, h * L.length + 2 * py, o.round ?? size * .35); c.fillStyle = o.plate; c.fill(); if (o.line) { c.lineWidth = o.line; c.strokeStyle = o.ink || LOOK.ink; c.stroke(); } }
    if (this.report && !o.quiet) this._told(txt, x0 - px, y - h * L.length / 2 - py, w + 2 * px, h * L.length + 2 * py, size, col, o);
    L.forEach((l, i) => { const lx = o.align === "left" || o.align === "right" ? x0 : x0 + (w - c.measureText(l).width) / 2, ly = y + (i - (L.length - 1) / 2) * h; if (o.edge) { c.lineWidth = o.edgeW ?? size * .2; c.strokeStyle = o.edge; c.lineJoin = "round"; c.strokeText(l, lx, ly); } c.fillStyle = col; c.fillText(l, lx, ly); }); c.restore(); return w;
  }
  _told(txt, x, y, w, h, size, col, o) {
    const c = this.c, m = c.getTransform(), P = [[x, y], [x + w, y], [x, y + h], [x + w, y + h]].map(([a, b]) => [m.a * a + m.c * b + m.e, m.b * a + m.d * b + m.f]), X = P.map(p => p[0]), Y = P.map(p => p[1]), box = [Math.min(...X), Math.min(...Y), Math.max(...X), Math.max(...Y)];
    let under = null; if (!o.plate && !o.edge) { const u = [clamp(box[0], 0, W - 2), clamp(box[1], 0, H - 2)], d = c.getImageData(u[0], u[1], Math.max(1, clamp(box[2], 0, W) - u[0]), Math.max(1, clamp(box[3], 0, H) - u[1])).data, v = []; for (let i = 0; i < d.length; i += 4 * 97) v.push([d[i], d[i + 1], d[i + 2]]); under = v; } else under = [rgb(o.edge || o.plate)];
    const lum = q => { const [r, g, b] = q.map(z => { z /= 255; return z <= .03928 ? z / 12.92 : ((z + .055) / 1.055) ** 2.4; }); return .2126 * r + .7152 * g + .0722 * b; }, a = lum(rgb(col)), R = under.map(q => { const b = lum(q); return (Math.max(a, b) + .05) / (Math.min(a, b) + .05); }).sort((p, q) => p - q);
    this.report.texts.push({ txt: String(txt), box: box.map(Math.round), size: size * Math.hypot(m.a, m.b), contrast: R[Math.floor(R.length * .25)] ?? 9, a: c.globalAlpha, over: !!o.over });
  }
  // ---------- grounds and light ----------
  /** the ground: the colours run from the top to the bottom of the picture, and go on above and below it (for a camera that moves) */
  fill(colors) { const p = new Path2D(); p.rect(-2 * W, -2 * H, 5 * W, 5 * H); this._paint(p, { fill: colors, line: 0 }, [0, 0, W, H]); }
  /** land from y down, with a soft edge. hill: how high its waves are */
  ground(y, color, o = {}) { const p = [], n = o.hill ?? 0, q = o.seed ?? 1; for (let x = -W; x <= 2 * W; x += 60) p.push([x, y - n * (.5 + .5 * Math.sin(x / 230 + q * 2.1)) - n * .4 * Math.sin(x / 97 + q)]); p.push([2 * W, H * 2], [-W, H * 2]); this.shape(p, { fill: color, line: o.line ?? 0, ink: o.ink }); }
  /** the soft dark oval under a thing that stands */
  shadow(x, y, w, o = {}) { this.oval(x, y, w, w * (o.flat ?? .16), { fill: o.color || "rgba(24,30,70,.20)", line: 0 }); }
  glow(x, y, r, color = "#fff3b0", a = .7) { const c = this.c, g = c.createRadialGradient(x, y, 0, x, y, r), q = rgb(color).join(","); g.addColorStop(0, `rgba(${q},${a})`); g.addColorStop(1, `rgba(${q},0)`); c.fillStyle = g; c.fillRect(x - r, y - r, 2 * r, 2 * r); }
  /** everything goes darker except a round window: "look here" */
  spot(x, y, r, a = .5) { const c = this.c; c.save(); c.beginPath(); c.rect(-W, -H, 3 * W, 3 * H); c.moveTo(x + r, y); c.arc(x, y, r, 0, Math.PI * 2, true); c.fillStyle = `rgba(16,22,48,${a})`; c.fill(); c.restore(); }
  /** a round window into something small: draw(g) draws round 0,0 in it. to: [x, y] of the spot it enlarges */
  lens(x, y, r, draw, o = {}) { if (o.to) { const [a, b] = o.to, d = Math.hypot(a - x, b - y) || 1, u = [(b - y) / d, -(a - x) / d], w = o.at ?? 22; this.shape([[a + u[0] * w, b + u[1] * w], [x + u[0] * r, y + u[1] * r], [x - u[0] * r, y - u[1] * r], [a - u[0] * w, b - u[1] * w]], { fill: "rgba(255,255,255,.45)", line: 0 }); this.circle(a, b, w, { fill: null, line: 8, ink: o.ink || "#ffffff" }); }
    this.inside(c => c.arc(x, y, r, 0, 7), () => this.at({ x, y }, draw)); this.circle(x, y, r, { fill: null, line: o.w ?? 16, ink: o.ink || "#ffffff" }); }
  // ---------- faces and figures ----------
  /** a face round x, y; size = about its width. mood: "happy" or ["happy", "scared", 0..1]; look: [-1..1, -1..1]; talk: 0..1 mouth open */
  face(x, y, size, o = {}) {
    let m = o.mood || "calm", M = !Array.isArray(m) ? [m, m, 0] : typeof m[1] === "number" ? ["calm", m[0], m[1]] : m, A = mix(mood(M[0]), mood(M[1] ?? M[0]), clamp(M[2] ?? 1)); const [curveM, open, wide, browA, browY, lid, eye] = A, u = size / 100, ink = o.ink || LOOK.ink, [lx, ly] = o.look || [0, 0];
    const bl = o.blink === false ? 0 : blink(this.t + (o.seed || 0) * 1.7), hgt = 24 * eye * (1 - lid) * (1 - bl); this.at({ x, y, s: u }, () => { for (const d of [-1, 1]) {
      if (hgt > 3) { this.oval(d * 21, -8, 21 * eye, hgt, { fill: "#ffffff", line: 3, ink }); this.inside(c => c.ellipse(d * 21, -8, 10.5 * eye, hgt / 2, 0, 0, 7), () => { this.circle(d * 21 + lx * 5, -8 + ly * 6, 6.4 * Math.min(1, eye), { fill: ink, line: 0 }); this.circle(d * 21 + lx * 5 + 2, -10.5 + ly * 6, 1.9, { fill: "#fff", line: 0 }); }); }
      else this.line([[d * 21 - 10, -8], [d * 21, -5], [d * 21 + 10, -8]], { w: 4, color: ink, soft: true });
      this.line([[d * 21 - d * 12, -29 - browY - browA * .35], [d * 21 + d * 12, -29 - browY + browA * .35]], { w: 5, color: ink }); }
      const op = Math.max(open, (o.talk || 0) * 14), mw = 17 * wide; if (op > 2.5) this.shape([[-mw, 17 - curveM * .2], [0, 17 + curveM * .25 - op * .25], [mw, 17 - curveM * .2], [mw * .55, 17 + op * .8 + curveM * .3], [0, 17 + op + curveM * .35], [-mw * .55, 17 + op * .8 + curveM * .3]], { soft: true, fill: "#7a2238", line: 4, ink });
      else this.line([-1, -.75, -.4, 0, .4, .75, 1].map(v => [mw * v, 18 + curveM * (.6 - v * v)]), { w: 5, color: ink, soft: true });
      if (o.cheeks) for (const d of [-1, 1]) this.oval(d * 35, 9, 15, 9, { fill: o.cheeks === true ? "rgba(255,110,110,.35)" : o.cheeks, line: 0 }); });
  }
  /** a person. x, y = the ground between the feet; h = height. handL, handR: [x, y] where the hand is, in heights from the ground point (x to the right, y UP). 0..1
   *  walk: steps taken so far (a number that grows; 1 = one whole stride of about .55 h); face: as in face(); turn: -1 looks left, 1 right; lean: degrees; sit: 0..1; hold(g): drawn at the right hand */
  person(o) {
    const { x, y, h = 500, skin = "#f2c39b", shirt = "#e8604c", pants = "#33466e", hair = "#5a3524", turn = 0, lean = 0, walk = null, sit = 0, id } = o, ln = o.line ?? LOOK.line, u = h, ph = walk === null ? 0 : walk * Math.PI * 2, d = turn < 0 ? -1 : 1;
    this.at({ x, y, id, r: 0, s: o.s ?? 1, sx: o.sx ?? 1, sy: o.sy ?? 1, a: o.a ?? 1 }, () => {
      const bob = walk === null ? wave(this.t + (o.seed || 0), 3.1, .004) : Math.abs(Math.cos(ph)) * .02 - .01, hip = [0, -(.385 - .2 * sit - bob) * u], limb = (a, b, w, col, bend) => { const q = bone(a, b, w[1] * u, bend); if (ln) this.line(q, { w: w[0] * u + ln * 2, color: LOOK.ink, soft: true }); this.line(q, { w: w[0] * u, color: col, soft: true }); return q[q.length - 1]; };
      const foot = i => { if (walk === null) return [(i ? .085 : -.085) * u + (sit ? d * sit * .2 * u : 0), -.03 * u]; const p = (ph / (2 * Math.PI) + i * .5) % 1; return p < .5 ? [d * mix(.17, -.17, p * 2) * u, -.03 * u] : [d * mix(-.17, .17, ease(p, .5, 1)) * u, -(.03 + .09 * Math.sin((p - .5) * 2 * Math.PI)) * u]; };
      const top = [lean / 60 * .4 * u, hip[1] - .27 * u], sh = [top[0], top[1] + .055 * u], arm = (i, v) => { const q = v || [(i ? .19 : -.19) + (walk === null ? 0 : d * .11 * Math.sin(ph + (i ? Math.PI : 0) + Math.PI / 2)), .33 + (walk === null ? 0 : .03)]; return limb([sh[0] + (i ? .085 : -.085) * u, sh[1]], [q[0] * u, -q[1] * u], [.062, .36], tint(shirt, "#1d2550", i ? .12 : 0), walk !== null && !v ? d : i ? -1 : 1); };
      const shoe = p => { this.oval(p[0] + d * .025 * u * (turn || walk !== null ? 1 : 0), p[1] + .005 * u, .12 * u, .06 * u, { fill: o.shoes || "#2b2f45", line: ln }); };
      const back = turn && turn < 0 ? 1 : 0, order = [back, 1 - back]; if (!o.armsFront) { const e = arm(order[0], order[0] ? o.handR : o.handL); this.circle(...e, .037 * u, { fill: skin, line: ln }); }
      for (const i of [0, 1]) { const f = foot(i); limb([hip[0] + (i ? .055 : -.055) * u, hip[1]], f, [.075, .36], tint(pants, "#1d2550", i ? .15 : 0), d); shoe(f); }
      this.shape([[top[0] - .1 * u, top[1] + .02 * u], [top[0], top[1] - .008 * u], [top[0] + .1 * u, top[1] + .02 * u], [hip[0] + .115 * u, hip[1] + .02 * u], [hip[0], hip[1] + .04 * u], [hip[0] - .115 * u, hip[1] + .02 * u]], { soft: true, fill: shirt, line: ln, shade: true });
      const hd = [top[0] + lean / 60 * .14 * u, top[1] - .155 * u]; this.at({ x: hd[0], y: hd[1], r: lean * .5 + (o.tilt || 0) }, () => {
        if (o.hairBack !== false && o.long) this.oval(0, .05 * u, .37 * u, .42 * u, { fill: hair, line: ln }); this.circle(0, 0, .165 * u, { fill: skin, line: ln, shade: o.shade !== false });
        if (hair) this.shape([[-.168 * u, .01 * u], [-.15 * u, -.12 * u], [0, -.195 * u], [.15 * u, -.12 * u], [.168 * u, .01 * u], [.12 * u, -.075 * u], [.02 * u, -.085 * u], [-.06 * u, -.115 * u], [-.13 * u, -.06 * u]], { soft: true, fill: hair, line: ln });
        const f = { mood: "calm", ...(o.face || {}) }; if (!f.look && turn) f.look = [turn * .8, 0]; this.face(turn * .045 * u, .035 * u, .25 * u, { cheeks: true, seed: o.seed, ...f }); if (o.hat) o.hat(this, .165 * u); });
      const both = o.armsFront ? order : [order[1]]; for (const i of both) { const e = arm(i, i ? o.handR : o.handL); if (o.hold && i === 1) this.at({ x: e[0], y: e[1] }, o.hold); this.circle(...e, .037 * u, { fill: skin, line: ln }); }
    });
  }
  // ---------- small things of the world ----------
  sun(x, y, r, o = {}) { const n = 12; this.glow(x, y, r * 2.6, "#ffe27a", .5); this.at({ x, y, r: this.t * 8 }, () => { for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2; this.line([[Math.cos(a) * r * 1.25, Math.sin(a) * r * 1.25], [Math.cos(a) * r * (i % 2 ? 1.5 : 1.7), Math.sin(a) * r * (i % 2 ? 1.5 : 1.7)]], { w: r * .13, color: o.color || "#ffc93c" }); } }); this.circle(x, y, r, { fill: o.color || "#ffc93c", line: o.line ?? LOOK.line, shade: "#f7a823" }); }
  cloud(x, y, w, o = {}) { const c = this.c, u = w / 200, B = [[-62, 12, 36], [-22, -14, 46], [30, -6, 40], [66, 14, 32]], fill = o.fill || "#ffffff", ln = o.line ?? LOOK.line; const path = e => { c.beginPath(); for (const [a, b, r] of B) { c.moveTo(x + (a + r + e) * u, y + b * u); c.arc(x + a * u, y + b * u, r * u + e, 0, 7); } c.roundRect(x - 92 * u - e, y + 8 * u - e, 186 * u + 2 * e, 40 * u + 2 * e, 20 * u + e); }; if (ln) { path(ln); c.fillStyle = LOOK.ink; c.fill(); } path(0); c.fillStyle = fill; c.fill(); }
  drop(x, y, r, o = {}) { const p = []; for (let i = 0; i <= 24; i++) { const a = i / 24 * Math.PI * 2; p.push([x + Math.sin(a) * r * Math.sin(a / 2) ** 1.4, y - Math.cos(a) * r * 1.25 + r * .1]); } this.shape(p, { fill: "#4aa8ea", line: LOOK.line, shade: true, ...o }); this.oval(x - r * .28, y + r * .35, r * .22, r * .42, { fill: "rgba(255,255,255,.75)", line: 0 }); }
  flake(x, y, r, o = {}) { this.at({ x, y, r: o.turn || 0, a: o.a ?? 1 }, () => { for (let i = 0; i < 6; i++) this.at({ r: i * 60 }, () => { this.line([[0, 0], [0, -r]], { w: o.w ?? r * .14, color: o.color || "#ffffff" }); for (const d of [-1, 1]) this.line([[0, -r * .6], [d * r * .26, -r * .84]], { w: o.w ?? r * .12, color: o.color || "#ffffff" }); }); }); }
  /** falling snow, rain or dust over the whole picture */
  falling(kind = "snow", n = 60, o = {}) { const t = this.t, v = o.speed ?? (kind === "rain" ? 1500 : 170), top = o.top ?? 0, bot = o.bottom ?? H; for (let i = 0; i < n; i++) { const sp = v * (.6 + .8 * rnd(i + 5)), y = top + ((rnd(i) * (bot - top) + t * sp) % (bot - top) + (bot - top)) % (bot - top), x = rnd(i + 99) * W + (kind === "rain" ? 0 : wave(t, 3 + rnd(i + 7) * 3, 26, rnd(i + 3))), z = 4 + rnd(i + 31) * 8; if (kind === "rain") this.line([[x, y], [x - 6, y + 46]], { w: 4, color: o.color || "rgba(120,180,240,.75)" }); else this.circle(x, y, z, { fill: o.color || "rgba(255,255,255,.92)", line: 0 }); } }
  tree(x, y, h, o = {}) {
    const leaf = o.leaf || "#3e9b57", bark = o.bark || "#7a5238", k = o.full ?? 1, sway = o.sway ?? wave(this.t + (o.seed || 0), 4, .8), ln = o.line ?? LOOK.line; this.at({ x, y, id: o.id, a: o.a ?? 1, s: o.s ?? 1, sx: o.sx ?? 1, sy: o.sy ?? 1 }, () => { if (o.shadow !== false) this.shadow(0, 0, h * .62);
      if (o.kind === "pine") { this.rect(0, -h * .1, h * .1, h * .22, { fill: bark, line: ln }); this.at({ y: -h * .16, r: sway }, () => { for (const [b, w, z] of [[0, .3, .34], [-.2, .25, .32], [-.4, .19, .32]]) { const Y = b * h; this.shape([[0, Y - z * h], [w * h, Y], [w * .45 * h, Y - .025 * h], [0, Y + .012 * h], [-w * .45 * h, Y - .025 * h], [-w * h, Y]], { fill: leaf, line: ln, shade: true }); if (o.snow) this.shape([[0, Y - z * h], [w * .55 * h, Y - z * .42 * h], [w * .25 * h, Y - z * .5 * h], [0, Y - z * .36 * h], [-w * .28 * h, Y - z * .5 * h], [-w * .55 * h, Y - z * .42 * h]], { fill: `rgba(255,255,255,${o.snow})`, line: 0 }); } }); }
      else { const tw = h * .085; const B = [[-.3, -.2, .045], [.28, -.24, .045], [-.12, -.42, .05], [.1, -.44, .045], [-.33, -.04, .032], [.34, -.07, .032]], limb = (extra, col) => { for (const [a, b, w] of B) { const q = curve([[0, h * .06], [a * h * .35, b * h * .55], [a * h, b * h]]), n = q.length - 1; q.forEach((v, i) => { if (i) this.line([q[i - 1], v], { w: w * h * (1.25 - i / n) + extra, color: col }); }); for (const [f, z, l] of [[.55, 1, .11], [.75, -1, .1]]) { const e = q[Math.round(n * f)], g = q[Math.round(n * f) - 2], an = Math.atan2(e[1] - g[1], e[0] - g[0]) + z * .7; this.line([e, [e[0] + Math.cos(an) * l * h, e[1] + Math.sin(an) * l * h]], { w: w * h * .3 + extra, color: col }); } } }; 
        this.at({ y: -h * .45, r: sway }, () => limb(ln * 2, LOOK.ink)); this.shape([[-tw * 1.7, 0], [-tw * .9, -h * .1], [-tw * .8, -h * .5], [tw * .8, -h * .5], [tw * .9, -h * .1], [tw * 1.7, 0]], { fill: bark, line: ln, shade: true }); this.at({ y: -h * .45, r: sway }, () => limb(0, bark));
        this.at({ y: -h * .45, r: sway }, () => { if (k > .01) this.at({ a: Math.min(1, k * 1.5), s: .6 + .4 * k, y: -h * .2 }, () => { const p = []; for (let i = 0; i < 9; i++) { const a = i / 9 * Math.PI * 2, r = .31 + (i % 2 ? .012 : -.012); for (const [q, z] of [[-.33, .9], [-.17, 1.03], [.05, 1.07], [.22, 1.0]]) p.push([Math.cos(a + q) * r * z * 1.2 * h, Math.sin(a + q) * r * z * h]); } this.shape(p, { soft: true, fill: leaf, line: ln, shade: true }); for (let i = 0; i < 7; i++) this.oval((rnd(i + 4) - .62) * h * .5, (rnd(i + 17) - .6) * h * .38, h * .07, h * .04, { fill: light(leaf, .22), line: 0 }); }); }); 
        if (o.face) this.face(0, -h * .28, h * .17, { ink: LOOK.ink, seed: o.seed, ...o.face }); }
    });
  }
}
const MOODS = { calm: [3, 0, .8, 0, 0, 0, 1], happy: [14, 0, 1.1, 0, 3, 0, 1], joy: [10, 20, 1.2, 0, 7, .1, 1.05], sad: [-12, 0, .9, 15, 1, .18, 1], worried: [-7, 0, .8, 17, 4, 0, 1.05], scared: [-8, 16, .9, 18, 9, 0, 1.3], shocked: [0, 24, .6, 4, 13, 0, 1.4], angry: [-10, 0, .9, -20, -5, .15, 1], cold: [-3, 9, 1.05, 16, 2, .2, 1], sleepy: [2, 0, .6, 3, -1, .72, 1], proud: [11, 0, .9, -5, 2, .42, 1], think: [-2, 0, .55, 8, 6, .1, 1] };
function mood(m) { if (!MOODS[m]) throw Error(`there is no mood "${m}": ${Object.keys(MOODS).join(", ")}`); return MOODS[m]; }
function blink(t) { const n = Math.floor(t / 3.3), a = n * 3.3 + .4 + rnd(n + 50) * 2.4, d = t - a; return d < 0 || d > .24 ? 0 : d < .08 ? d / .08 : d < .12 ? 1 : 1 - (d - .12) / .12; }
function bone(a, b, L, bend) { let dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy) || .01; if (d > L) { b = [a[0] + dx / d * L, a[1] + dy / d * L]; dx = b[0] - a[0]; dy = b[1] - a[1]; d = L; } const k = Math.sqrt(Math.max(0, L * L - d * d)) / 2; return [a, [(a[0] + b[0]) / 2 - dy / d * k * bend, (a[1] + b[1]) / 2 + dx / d * k * bend], b]; }
function curve(p, n = 14, closed = false) { if (p.length < 3) return p.slice(); const q = [], N = p.length, g = i => closed ? p[(i + N) % N] : p[clamp(i, 0, N - 1)]; for (let i = 0; i < (closed ? N : N - 1); i++) { const [a, b, c, d] = [g(i - 1), g(i), g(i + 1), g(i + 2)]; for (let j = 0; j < n; j++) { const u = j / n; q.push([0, 1].map(k => .5 * (2 * b[k] + (c[k] - a[k]) * u + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * u * u + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * u ** 3))); } } if (!closed) q.push(p[N - 1]); return q; }
const sound = (p, what) => { for (const v of p) if (!Array.isArray(v) || !Number.isFinite(v[0]) || !Number.isFinite(v[1])) throw Error(`a ${what} got a point that is not two numbers: ${JSON.stringify(v)}`); };
function trace(c, p, soft, close = true) { sound(p, "shape"); (soft ? curve(p, 12, close) : p).forEach((v, i) => i ? c.lineTo(...v) : c.moveTo(...v)); if (close) c.closePath(); }
function part(p, k) { const L = [0]; for (let i = 1; i < p.length; i++) L.push(L[i - 1] + Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1])); const z = L[L.length - 1] * k, q = [p[0]]; for (let i = 1; i < p.length; i++) { if (L[i] <= z) q.push(p[i]); else { q.push(mix(p[i - 1], p[i], (z - L[i - 1]) / (L[i] - L[i - 1] || 1))); break; } } return q; }
/** a point on a line of points, k = 0..1 of the way: for things that travel along a path */
function along(p, k, soft = true) { const q = part(soft ? curve(p) : p, clamp(k)); return q[q.length - 1]; }

// ---------- the subtitles: two to four words at a time, the word being said is lit ----------
// ---------- the subtitles, better cut (these two take the place of the kit's) ----------
const WEAK = new Set("a an the of to in on at for by with from as and but or so if is are was were be your my our his her its their this that these those it would will can could not no about because when than into every one two three four five six".split(" "));
function chunks() { if (chunks.is === TIMES) return chunks.was; const out = [], Wd = TIMES.words; let i = 0; while (i < Wd.length) { let j = i; while (j + 1 < Wd.length && Wd[j + 1].line === Wd[i].line && !/[.?!:;]["')]*$/.test(Wd[j].w)) j++;
    const S = Wd.slice(i, j + 1), n = S.length, best = [0], cut = [0]; for (let b = 1; b <= n; b++) { best[b] = 1e9; for (let a = Math.max(0, b - 4); a < b; a++) { const c = S.slice(a, b), len = c.map(w => w.w).join(" ").length, last = c[c.length - 1], end = b === n || /,$/.test(last.w); if (len > 20 && c.length > 1) continue;
        let q = 1 + .012 * (18 - Math.min(18, len)) ** 2; if (c.length === 1 && n > 1 && len < 9) q += 4; if (!end && WEAK.has(bare(last.w))) q += /^(a|an|the|my|your|our|his|her|its|their)$/.test(bare(last.w)) ? 8 : 4; if (last.e - c[0].s < .55) q += 3; for (const w of c.slice(0, -1)) if (/,$/.test(w.w)) q += 4; if (best[a] + q < best[b]) { best[b] = best[a] + q; cut[b] = a; } } }
    const mine = []; for (let b = n; b > 0; b = cut[b]) mine.unshift(S.slice(cut[b], b)); out.push(...mine); i = j + 1; } chunks.is = TIMES; return chunks.was = out; }
/** which piece stands at second t; the first piece of a line comes with its picture, not yet lit */
function chunkAt(t) { const C = chunks(), start = i => { const w = C[i][0], first = !i || C[i - 1][0].line !== w.line; return first && w.line > 1 ? Math.max(from(w.line), w.s - .3) : w.s - .04; }, i = C.findIndex((c, i) => t >= start(i) && t < Math.min(C[i + 1] ? start(i + 1) : 1e9, c[c.length - 1].e + .6)); return i < 0 ? null : C[i]; }
function subtitles(g, t) { const C = chunkAt(t); if (!C) return; const c = g.c, L = LOOK; let size = L.subSize; c.save(); const set = () => { c.font = `800 ${size}px "${L.font}"`; return c.measureText(C.map(w => w.w).join(" ")).width; }; let full = set(); if (full > 960) { size *= 960 / full; full = set(); }
  c.textBaseline = "middle"; c.textAlign = "left"; c.lineJoin = "round"; const X = []; let x = (W - full) / 2; for (const w of C) { X.push(x); x += c.measureText(w.w + " ").width; } c.lineWidth = size * .24; c.strokeStyle = L.subInk; C.forEach((w, n) => c.strokeText(w.w, X[n], SUB_Y)); C.forEach((w, n) => { const lit = t >= w.s - .04 && (n === C.length - 1 || t < C[n + 1].s - .04); c.fillStyle = lit ? L.subLit : L.sub; c.fillText(w.w, X[n], SUB_Y); }); c.restore(); }

// ---------- one picture ----------
let GRAIN = null;
function grain(c) { if (!LOOK.grain) return; if (!GRAIN) { GRAIN = new OffscreenCanvas(540, 960); const g = GRAIN.getContext("2d"), d = g.createImageData(540, 960); for (let i = 0; i < d.data.length; i += 4) { const v = rnd(i / 4) * 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; } g.putImageData(d, 0, 0); } c.save(); c.globalAlpha = LOOK.grain; c.globalCompositeOperation = "overlay"; c.imageSmoothingEnabled = false; c.drawImage(GRAIN, 0, 0, W, H); c.restore(); }
/** draws second t. subs: with subtitles. report: gathers what the check wants to know */
function picture(ctx, t, { subs = true, report = null } = {}) {
  const S = SCENES.filter(s => t >= s.from - 1e-6 && t < s.to - 1e-6), g = new Pen(ctx); g.t = t; g.report = report; ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.fillStyle = "#ff00ff"; ctx.fillRect(0, 0, W, H);
  if (!S.length && SCENES.length && t >= SCENES[SCENES.length - 1].to - 1e-6) S.push(SCENES[SCENES.length - 1]); if (!S.length) throw Error(`no scene at second ${t.toFixed(2)}`);
  for (const s of S) { ctx.save(); try { s.draw(g, t, t - s.from); } catch (e) { e.message = `scene ${s.n} at second ${t.toFixed(2)}: ${e.message}`; throw e; } finally { ctx.restore(); } if (report) report.scene = s.n; } if (report) { const c = chunkAt(t); report.sub = c ? c.map(w => w.w).join(" ") : ""; } grain(ctx); if (subs) subtitles(g, t);
}
