// Small numbers work: vectors, turns (quaternions x y z w), matrices (4 x 4, columns first). Angles in degrees where a person writes them.
export const D = Math.PI / 180, clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, mix = (a, b, t) => a + (b - a) * t;
export const smooth = t => (t = clamp(t), t * t * (3 - 2 * t)), smoother = t => (t = clamp(t), t * t * t * (t * (t * 6 - 15) + 10));
export const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]], sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
export const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
export const len = a => Math.hypot(a[0], a[1], a[2]), norm = a => { const l = len(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }, lerp3 = (a, b, t) => [mix(a[0], b[0], t), mix(a[1], b[1], t), mix(a[2], b[2], t)];
/** a number from 0 to 1 that is always the same for the same numbers */
export function rnd(a, b = 0, c = 0) { let h = (a * 374761393 + b * 668265263 + c * 2147483647 + 1274126177) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); h ^= h >>> 16; h = Math.imul(h, 2246822519); return ((h ^ (h >>> 13)) >>> 0) / 4294967296; }
export function noise(x, y, s = 0) { const i = Math.floor(x), j = Math.floor(y), u = smooth(x - i), v = smooth(y - j); return mix(mix(rnd(i, j, s), rnd(i + 1, j, s), u), mix(rnd(i, j + 1, s), rnd(i + 1, j + 1, s), u), v); }
export const fbm = (x, y, s = 0, o = 3) => { let v = 0, a = .5, n = 0; for (let i = 0; i < o; i++) { v += a * noise(x, y, s + i); n += a; a /= 2; x *= 2; y *= 2; } return v / n; };
// ---- turns
export const Q0 = [0, 0, 0, 1];
export const qmul = (a, b) => [a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0], a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2]];
export const qinv = q => [-q[0], -q[1], -q[2], q[3]], qaxis = (x, y, z, deg) => { const h = deg * D / 2, s = Math.sin(h); return [x * s, y * s, z * s, Math.cos(h)]; };
/** first z, then x, then y: the order the cast is written in */
export const qe = (x = 0, y = 0, z = 0) => qmul(qaxis(0, 1, 0, y), qmul(qaxis(1, 0, 0, x), qaxis(0, 0, 1, z)));
export const qnorm = q => { const l = Math.hypot(...q) || 1; return [q[0] / l, q[1] / l, q[2] / l, q[3] / l]; };
export function slerp(a, b, t) { let c = a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3], s = c < 0 ? -1 : 1; c *= s; if (c > .9995) return qnorm([mix(a[0], b[0] * s, t), mix(a[1], b[1] * s, t), mix(a[2], b[2] * s, t), mix(a[3], b[3] * s, t)]); const o = Math.acos(c), k = Math.sin(o), u = Math.sin((1 - t) * o) / k, v = Math.sin(t * o) / k * s; return [a[0] * u + b[0] * v, a[1] * u + b[1] * v, a[2] * u + b[2] * v, a[3] * u + b[3] * v]; }
export const qrot = (q, v) => { const [x, y, z, w] = q, tx = 2 * (y * v[2] - z * v[1]), ty = 2 * (z * v[0] - x * v[2]), tz = 2 * (x * v[1] - y * v[0]); return [v[0] + w * tx + y * tz - z * ty, v[1] + w * ty + z * tx - x * tz, v[2] + w * tz + x * ty - y * tx]; };
/** the shortest turn that brings direction a onto direction b */
export function qfrom(a, b) { a = norm(a); b = norm(b); const c = dot(a, b); if (c > .99999) return [...Q0]; if (c < -.99999) { const k = norm(cross(Math.abs(a[0]) < .9 ? [1, 0, 0] : [0, 1, 0], a)); return [...k, 0]; } const v = cross(a, b); return qnorm([v[0], v[1], v[2], 1 + c]); }
/** the turn whose x y z axes are these three directions */
export function qaxes(x, y, z) { const t = x[0] + y[1] + z[2]; let q; if (t > 0) { const s = Math.sqrt(t + 1) * 2; q = [(y[2] - z[1]) / s, (z[0] - x[2]) / s, (x[1] - y[0]) / s, s / 4]; } else if (x[0] > y[1] && x[0] > z[2]) { const s = Math.sqrt(1 + x[0] - y[1] - z[2]) * 2; q = [s / 4, (y[0] + x[1]) / s, (z[0] + x[2]) / s, (y[2] - z[1]) / s]; } else if (y[1] > z[2]) { const s = Math.sqrt(1 + y[1] - x[0] - z[2]) * 2; q = [(y[0] + x[1]) / s, s / 4, (z[1] + y[2]) / s, (z[0] - x[2]) / s]; } else { const s = Math.sqrt(1 + z[2] - x[0] - y[1]) * 2; q = [(z[0] + x[2]) / s, (z[1] + y[2]) / s, s / 4, (x[1] - y[0]) / s]; } return qnorm(q); }
// ---- matrices
export function perspective(fovy, aspect, near, far) { const f = 1 / Math.tan(fovy * D / 2); return new Float32Array([f / aspect, 0, 0, 0, 0, f, 0, 0, 0, 0, (far + near) / (near - far), -1, 0, 0, 2 * far * near / (near - far), 0]); }
/** a camera at p that looks at t; roll in degrees */
export function lookAt(p, t, roll = 0) { const z = norm(sub(p, t)); let x = norm(cross(Math.abs(z[1]) > .999 ? [0, 0, -1] : [0, 1, 0], z)), y = cross(z, x); if (roll) { const c = Math.cos(roll * D), s = Math.sin(roll * D), x2 = add(mul(x, c), mul(y, s)); y = sub(mul(y, c), mul(x, s)); x = x2; } return new Float32Array([x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -dot(x, p), -dot(y, p), -dot(z, p), 1]); }
export function mat4mul(a, b) { const o = new Float32Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3]; return o; }
/** where a point of the world stands in the picture: x and y from 0 to 1 from the upper left, and how far away (negative: behind the camera) */
export function onScreen(vp, p) { const w = vp[3] * p[0] + vp[7] * p[1] + vp[11] * p[2] + vp[15], x = vp[0] * p[0] + vp[4] * p[1] + vp[8] * p[2] + vp[12], y = vp[1] * p[0] + vp[5] * p[1] + vp[9] * p[2] + vp[13]; return [x / Math.abs(w || 1e-6) / 2 + .5, .5 - y / Math.abs(w || 1e-6) / 2, w]; }
/** the six sides of what the camera sees */
/** a box seen without depth, as the sun sees it */
export function ortho(r, near, far) { return new Float32Array([1 / r, 0, 0, 0, 0, 1 / r, 0, 0, 0, 0, -2 / (far - near), 0, 0, 0, -(far + near) / (far - near), 1]); }
export function frustum(m) { const P = []; for (const [i, s] of [[0, 1], [0, -1], [1, 1], [1, -1], [2, 1], [2, -1]]) { const p = [m[3] + s * m[i], m[7] + s * m[4 + i], m[11] + s * m[8 + i], m[15] + s * m[12 + i]], l = Math.hypot(p[0], p[1], p[2]); P.push(p.map(v => v / l)); } return P; }
export const sees = (F, x, y, z, r) => { for (const p of F) if (p[0] * x + p[1] * y + p[2] * z + p[3] < -r) return false; return true; };
