// The body of a studio person: the boxes of a Minecraft player with a waist, elbows and knees. A POSE is where the hips are and 13 turns; from it come the 24 matrices the picture is made with.
// Everything in pixels of a player (16 = one block), feet at 0, looking to +z, its left hand at +x.
import { Q0, qmul, qinv, slerp, qrot, add, sub, mul, cross, norm, len, dot, clamp, qfrom, qaxes, qnorm } from "./math.js";
export const J = { hips: 0, chest: 1, head: 2, arm_r: 3, fore_r: 4, arm_l: 5, fore_l: 6, leg_r: 7, shin_r: 8, leg_l: 9, shin_l: 10, hand_r: 11, hand_l: 12 };
export const NJ = 13, POSE = 3 + NJ * 4;                          // numbers of one pose: the place of the hips, then the turns
export const PIV = [[0, 12, 0], [0, 17.5, 0], [0, 24, 0], [-5, 22, 0], [-6, 17.5, 0], [5, 22, 0], [6, 17.5, 0], [-2, 12, 0], [-2, 6, 0], [2, 12, 0], [2, 6, 0], [-6, 13, 0], [6, 13, 0]];
export const UP = [-1, 0, 1, 1, 3, 1, 5, 0, 7, 0, 9, 4, 6];
// the matrices, in this order; the rings are the corners in a bend
export const BONES = ["hips", "waist", "chest", "head", "arm_r", "elbow_r", "fore_r", "arm_l", "elbow_l", "fore_l", "leg_r", "knee_r", "shin_r", "leg_l", "knee_l", "shin_l", "hand_r", "hand_l", "skirt_r", "skirt_l", "hang", "visor", "tail", "root"];
export const B = Object.fromEntries(BONES.map((n, i) => [n, i])), NB = BONES.length, ROW = NB * 3;      // three texels for a matrix
export const rest = () => { const p = new Float32Array(POSE); for (let i = 0; i < NJ; i++) p[3 + i * 4 + 3] = 1; return p; };
export const getq = (p, j) => [p[3 + j * 4], p[4 + j * 4], p[5 + j * 4], p[6 + j * 4]], setq = (p, j, q) => { p[3 + j * 4] = q[0]; p[4 + j * 4] = q[1]; p[5 + j * 4] = q[2]; p[6 + j * 4] = q[3]; };
/** a pose between two; only: the joints that are taken from b (all when left out) */
export function between(a, b, t, out = new Float32Array(POSE), only) { if (t <= 0) { out.set(a); return out; } if (out !== a) out.set(a); if (!only || only.has(0)) for (let i = 0; i < 3; i++) out[i] = a[i] + (b[i] - a[i]) * t; for (let j = 0; j < NJ; j++) if (!only || only.has(j)) setq(out, j, slerp(getq(a, j), getq(b, j), t)); return out; }
/** where every joint is and how it is turned */
export function joints(p) { const R = [], T = []; for (let j = 0; j < NJ; j++) { const q = getq(p, j), u = UP[j]; if (u < 0) { R[j] = q; T[j] = [PIV[0][0] + p[0], PIV[0][1] + p[1], PIV[0][2] + p[2]]; } else { R[j] = qmul(R[u], q); T[j] = add(T[u], qrot(R[u], sub(PIV[j], PIV[u]))); } } return { R, T }; }
/** a point that belongs to a joint when the person stands straight -> where it is now */
export const at = (P, j, v) => add(P.T[j], qrot(P.R[j], sub(v, PIV[j])));
function put(o, i, q, t, piv, sx) { // turn round piv (straight) now at t; sx = [direction, factor] makes it longer in one direction
  const c = [qrot(q, [1, 0, 0]), qrot(q, [0, 1, 0]), qrot(q, [0, 0, 1])];
  if (sx) { const [d, k] = sx, e = add(add(mul(c[0], d[0]), mul(c[1], d[1])), mul(c[2], d[2])); for (let a = 0; a < 3; a++) c[a] = add(c[a], mul(e, d[a] * (k - 1))); }
  const s = sub(t, add(add(mul(c[0], piv[0]), mul(c[1], piv[1])), mul(c[2], piv[2])));
  for (let r = 0; r < 3; r++) { const k = (i * 3 + r) * 4; o[k] = c[0][r]; o[k + 1] = c[1][r]; o[k + 2] = c[2][r]; o[k + 3] = s[r]; }
}
function ring(o, i, a, b, t, piv) { const q = qmul(qinv(a), b), y = qrot(q, [0, 1, 0]), c = clamp(y[1], -1, 1), h = [y[2], 0, -y[0]], l = len(h); put(o, i, qmul(a, slerp(Q0, q, .5)), t, piv, l > .02 ? [norm(cross(mul(h, 1 / l), [0, 1, 0])), Math.min(1 / Math.cos(Math.acos(c) / 2), 1.5)] : null); }
/** the 24 matrices of a pose. extra: {visor: degrees, sway: degrees} */
export function matrices(p, o = new Float32Array(ROW * 4), extra = {}) {
  const { R, T } = joints(p), b = (n, j, piv = PIV[j]) => put(o, B[n], R[j], T[j], piv);
  b("hips", 0); ring(o, B.waist, R[0], R[1], T[1], PIV[1]); b("chest", 1); b("head", 2);
  for (const [s, a, f, h, l, k] of [["_r", 3, 4, 11, 7, 8], ["_l", 5, 6, 12, 9, 10]]) {
    b("arm" + s, a); ring(o, B["elbow" + s], R[a], R[f], T[f], PIV[f]); b("fore" + s, f); b("leg" + s, l); ring(o, B["knee" + s], R[l], R[k], T[k], PIV[k]); b("shin" + s, k);
    put(o, B["hand" + s], R[h], T[h], [0, 0, 0]);                 // what a hand holds has its own 0 in the fist
    const u = slerp(Q0, getq(p, l), .7); put(o, B["skirt" + s], qmul(R[0], u), T[l], PIV[l]);
  }
  put(o, B.hang, qmul(R[0], slerp(Q0, getq(p, 9), .4)), add(T[0], qrot(R[0], [4, .5, 0])), [4, 12.5, 0]);
  const v = extra.visor || 0; if (v) { const q = [Math.sin(v * Math.PI / 360), 0, 0, Math.cos(v * Math.PI / 360)], pv = [0, 29.5, 0]; put(o, B.visor, qmul(R[2], q), at({ R, T }, 2, pv), pv); } else b("visor", 2);
  const g = extra.sway || 0, qg = [Math.sin(g * Math.PI / 360), 0, 0, Math.cos(g * Math.PI / 360)], pt = [0, 30, -4]; put(o, B.tail, qmul(R[2], qg), at({ R, T }, 2, pt), pt);
  put(o, B.root, Q0, [0, 0, 0], [0, 0, 0]); return o;
}
/** bends an arm (side "r" or "l") or a leg so that its end reaches a point; pole: where elbow or knee points to, in the figure's space. mix 0..1 */
export function reach(p, limb, target, pole, k = 1) {
  const [a, f, e] = { arm_r: [3, 4, [-6, 13, 0]], arm_l: [5, 6, [6, 13, 0]], leg_r: [7, 8, [-2, 0, 0]], leg_l: [9, 10, [2, 0, 0]] }[limb], P = joints(p), S = P.T[a], u = a < 7 ? [a === 3 ? -6 : 6, 22, 0] : PIV[a];
  const A = len(sub(PIV[f], u)), C = len(sub(e, PIV[f])), base = at(P, a, u); let d = sub(target, S), l = clamp(len(d), Math.abs(A - C) + .05, A + C - .01); d = norm(d);
  const x = (A * A + l * l - C * C) / (2 * l), h = Math.sqrt(Math.max(0, A * A - x * x)); let n = sub(pole, mul(d, dot(pole, d))); n = len(n) < 1e-4 ? norm(cross(d, [1, 0, 0])) : norm(n);
  const elbow = add(mul(d, x), mul(n, h)), end = mul(d, l), up = P.R[UP[a]], hinge = norm(cross(n, d)), frame = (dir) => { const y = mul(norm(dir), -1), ax = mul(hinge, a < 7 ? -1 : 1), z = norm(cross(ax, y)); return qaxes(norm(cross(y, z)), y, z); };
  const qa = frame(elbow), qf = frame(sub(end, elbow)), la = qmul(qinv(up), qa), lf = qmul(qinv(qa), qf);
  setq(p, a, slerp(getq(p, a), la, k)); setq(p, f, slerp(getq(p, f), lf, k)); return p;
}
