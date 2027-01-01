// Movements. A clip is a row of poses with a name, its length, the second that counts (the blow lands, the foot stamps) and what happens in it.
// It comes from one of two places: measured from real people (motion files in the studio's data), or described here by hand in KEYS: where hips, hands, feet and weapon are at which second. Nobody who films writes either: he picks the name.
import { POSE, NJ, J, PIV, rest, getq, setq, joints, at, reach, matrices, between, ROW } from "./rig.js";
import { qe, qmul, qinv, qaxes, slerp, norm, cross, add, sub, mul, lerp3, clamp, mix, Q0, qrot, len, qfrom } from "./math.js";
export const FPS = 30;
export const UPPER = new Set([J.chest, J.head, J.arm_r, J.fore_r, J.arm_l, J.fore_l, J.hand_r, J.hand_l]), ARMS = new Set([J.arm_r, J.fore_r, J.arm_l, J.fore_l, J.hand_r, J.hand_l]), HEAD = new Set([J.head]);
/* One key of a described movement (pixels of a player, degrees; what is left out stays as in the key before):
   h  hips [aside, up, forward] from standing   ht hips turned [lean forward, twist, aside]   c chest [lean, twist, aside]   hd head [nod, twist, aside]
   r  right fist at [x, y, z] in the figure's space (its left is +x)    a  where the weapon in it points [x, y, z]    ro turn of the weapon round itself    g  the left fist holds the same weapon at this distance along it
   l  left fist at [x, y, z]   la where the thing in the left hand points   ar al  arm by angles [x, y, z, bend of the elbow] in place of r, l
   fr fl  feet at [x, y, z]    lr ll legs by angles [x, y, z, bend of the knee]    er el  where the elbows point    kr kl  where the knees point */
const BASE = { h: [0, 0, 0], ht: [0, 0, 0], c: [0, 0, 0], hd: [0, 0, 0], r: null, a: null, ro: 0, g: null, l: null, la: null, ar: [0, 0, -4, 8], al: [0, 0, 4, 8], fr: [-2, 0, 0], fl: [2, 0, 0], lr: null, ll: null, er: [-.7, -.6, -.6], el: [.7, -.6, -.6], kr: [-.15, 0, 1], kl: [.15, 0, 1], tr: [0, 0, 0], tl: [0, 0, 0] };
/** a described moment becomes a pose */
export function pose(k, p = rest()) {
  p[0] = k.h[0]; p[1] = k.h[1]; p[2] = k.h[2]; setq(p, J.hips, qe(...k.ht)); setq(p, J.chest, qe(...k.c)); setq(p, J.head, qe(...k.hd));
  for (const [s, leg, knee, f, l, kn] of [["r", J.leg_r, J.shin_r, k.fr, k.lr, k.kr], ["l", J.leg_l, J.shin_l, k.fl, k.ll, k.kl]]) { if (l) { setq(p, leg, qe(l[0], l[1], l[2])); setq(p, knee, qe(l[3] || 0)); } else reach(p, "leg_" + s, f, kn); }
  if (k.r) reach(p, "arm_r", k.r, k.er); else { setq(p, J.arm_r, qe(k.ar[0], k.ar[1], k.ar[2])); setq(p, J.fore_r, qe(-(k.ar[3] || 0))); }
  const way = (j, f, a, ro) => { const P = joints(p), z = norm(a); let up = Math.abs(z[1]) > .96 ? [0, 0, z[1] > 0 ? -1 : 1] : [0, 1, 0]; const x = norm(cross(up, z)), y = cross(z, x), q = qmul(qaxes(x, y, z), qe(0, 0, ro || 0)); setq(p, j, qmul(qinv(P.R[f]), q)); };
  if (k.a) way(J.hand_r, J.fore_r, k.a, k.ro); else setq(p, J.hand_r, qe(...k.tr));
  if (k.g !== null && k.g !== undefined) { const P = joints(p); reach(p, "arm_l", add(P.T[J.hand_r], qrot(P.R[J.hand_r], [0, 0, k.g])), k.el); setq(p, J.hand_l, [...Q0]); }
  else if (k.l) reach(p, "arm_l", k.l, k.el); else { setq(p, J.arm_l, qe(k.al[0], k.al[1], k.al[2])); setq(p, J.fore_l, qe(-(k.al[3] || 0))); }
  if (k.la) way(J.hand_l, J.fore_l, k.la, 0); else if (k.g === null || k.g === undefined) setq(p, J.hand_l, qe(...k.tl)); return p;
}
const EASE = { hit: t => t * t * (1.6 * t - .6) + t * t * 0 + (1 - t) * 0 > 0 ? Math.pow(t, 2.4) : 0, out: t => 1 - Math.pow(1 - t, 2.2), in: t => Math.pow(t, 1.9), lin: t => t, snap: t => 1 - Math.pow(1 - t, 4), soft: t => t * t * (3 - 2 * t) };
/** keys [[second, what changes, how it gets there], ...] -> a row of poses */
export function described(keys, { loop = false, breathe = .35 } = {}) {
  let cur = { ...BASE }; const K = keys.map(([t, d, e]) => { cur = { ...cur, ...d }; if (d.ar) cur.r = null; if (d.al) { cur.l = null; cur.g = null; } if (d.l) cur.g = null; if (d.g !== undefined && d.g !== null) cur.l = null; if (d.lr) cur.fr = cur.fr; else if (d.fr) cur.lr = null; if (d.fl) cur.ll = null; return { t, k: cur, e: e || "soft" }; });
  const dur = K.at(-1).t, n = Math.max(2, Math.round(dur * FPS) + 1), data = new Float32Array(n * POSE);
  const poses = K.map(x => pose(x.k));
  for (let i = 0; i < n; i++) { const t = Math.min(dur, i / FPS); let j = 0; while (j < K.length - 2 && t >= K[j + 1].t) j++; const A = K[j], B = K[j + 1], u = EASE[B.e](clamp((t - A.t) / (B.t - A.t || 1))); let p; const same = f => (A.k[f] === null) === (B.k[f] === null);
    if (["r", "a", "g", "l", "lr", "ll", "la"].every(same)) { const k = {}; for (const f in BASE) { const a = A.k[f], b = B.k[f]; k[f] = a === null || a === undefined ? a : typeof a === "number" ? mix(a, b, u) : a.map((v, q) => mix(v, b[q] ?? v, u)); } if (k.a && len(k.a) < .05) k.a = B.k.a; p = pose(k); } else p = between(poses[j], poses[j + 1], u);
    data.set(p, i * POSE); }
  return { n, dur: (n - 1) / FPS, data, loop };
}
export class Moves {
  constructor() { this.all = new Map(); this.rowAt = 1024; this.free = TALL3; }
  add(name, clip, o = {}) { const c = { name, key: 0, speed: 0, events: [], about: "", ...clip, ...o }; this.all.set(name, c); return c; }
  has(n) { return this.all.has(n); }
  get(n) { const c = this.all.get(n); if (!c) { const near = [...this.all.keys()].filter(k => k.includes(n.split("_")[0])).slice(0, 12); throw new Error(`There is no movement "${n}".${near.length ? " Near it: " + near.join(", ") : ""}`); } return c; }
  /** the pose of a clip at a second; a loop goes round */
  sample(c, t, out = new Float32Array(POSE)) { const n = c.n; let f = t * FPS; if (c.loop) { const m = n - 1; f = ((f % m) + m) % m; } else f = clamp(f, 0, n - 1); const i = Math.floor(f), u = f - i, j = Math.min(n - 1, i + 1), d = c.data; const a = d.subarray(i * POSE, (i + 1) * POSE); if (u < .01) { out.set(a); return out; } return between(a, d.subarray(j * POSE, (j + 1) * POSE), u, out); }
  /** for a crowd: the whole clip lies on the graphics card once; gives its first row */
  row(c, stage) { if (c.row !== undefined) return c.row; const m = new Float32Array(c.n * ROW * 4), v = c.visor || 0; for (let i = 0; i < c.n; i++) matrices(c.data.subarray(i * POSE, (i + 1) * POSE), m.subarray(i * ROW * 4, (i + 1) * ROW * 4), { visor: v, sway: Math.sin(i / c.n * 6.283) * 4 }); if (this.rowAt + c.n > this.free) throw new Error("Too many different movements in one film for the graphics card."); stage.rows(this.rowAt, m); c.row = this.rowAt; this.rowAt += c.n; return c.row; }
  /** rows a, b and how much of b, for second t */
  rows(c, t, stage) { const r = this.row(c, stage), n = c.n; let f = t * FPS; if (c.loop) { const m = n - 1; f = ((f % m) + m) % m; } else f = clamp(f, 0, n - 1); const i = Math.floor(f); return [r + i, r + Math.min(n - 1, i + 1), f - i]; }
}
/** a blow that can be read: where the weapon is furthest from the one it hits, it hangs for a moment before it comes down */
export function hang(M, c, d = .2) { const a = Math.max(0, c.key - .5), P = t => joints(M.sample(c, t)).T[J.hand_r], K = P(c.key); let best = c.key - .08, far = -1; for (let t = a; t <= c.key - .05; t += 1 / FPS) { const q = len(sub(P(t), K)); if (q >= far) { far = q; best = t; } } const at_ = Math.round(best * FPS), add_ = Math.round(d * FPS), n = c.n + add_, data = new Float32Array(n * POSE); for (let i = 0; i < n; i++) { const f = i <= at_ - 2 ? i : i <= at_ + add_ ? at_ - 2 + (i - at_ + 2) / (add_ + 2) * 2 : i - add_; data.set(M.sample({ ...c, loop: false }, f / FPS), i * POSE); } return { ...c, n, data, dur: (n - 1) / FPS, key: c.key + d, row: undefined }; }
const TALL3 = 16384 * 3;
/** the same movement with left and right changed */
export function mirror(c) { const d = new Float32Array(c.data.length), M = [0, 1, 2, 5, 6, 3, 4, 9, 10, 7, 8, 12, 11]; for (let i = 0; i < c.n; i++) { const a = i * POSE; d[a] = -c.data[a]; d[a + 1] = c.data[a + 1]; d[a + 2] = c.data[a + 2]; for (let j = 0; j < NJ; j++) { const s = a + 3 + j * 4, t = a + 3 + M[j] * 4; d[t] = c.data[s]; d[t + 1] = -c.data[s + 1]; d[t + 2] = -c.data[s + 2]; d[t + 3] = c.data[s + 3]; } } return { ...c, data: d, row: undefined }; }
