// The camera by picking: how much of somebody is seen, from which side, how high, with which lens. Where it has to stand is worked out here. A move goes from one pick to the next.
import { D, add, sub, mul, norm, len, lerp3, mix, clamp, smoother, cross, noise, rnd } from "./math.js"; import { num, two, Wrong } from "./script.js";
// blocks of the world from the upper to the lower edge, and where the eyes stand (from the top)
export const SIZES = { eyes: [.62, .42], face: [1.0, .40], close: [1.45, .36], chest: [1.95, .33], waist: [2.6, .30], knees: [3.3, .28], full: [4.1, .27], group: [6.5, .33], wide: [13, .40], mass: [34, .36], horizon: [90, .34] };
export const SIDES = { front: 0, "front-left": 40, left: 90, "back-left": 140, back: 180, "back-right": -140, right: -90, "front-right": -40 }, HEIGHTS = { ground: .18, knee: .55, low: .95, eye: null, high: 4.2, tower: 13, sky: 30, top: 1e3 };
export const COMPASS = { n: 180, ne: 135, e: 90, se: 45, s: 0, sw: -45, w: -90, nw: -135 };      // from which side of the world: turn of the camera's place round the subject (yaw, 0 = south)
export const fovOf = mm => 2 * Math.atan(18 / mm) / D;
/** one pick -> what it means. who(name) gives the subject: {p(t) feet, h height, yaw(t), wide} */
export function pick(i) {
  const w = [...i.w], c = { size: "chest", of: null, side: "front", high: "eye", mm: 35, ...i.o, line: i.line }; w.shift(); const names = [];
  for (let k = 0; k < w.length; k++) { const x = w[k]; if (x === "of") { c.of = w[++k]; } else if (x === "over") { c.over = w[++k]; } else if (x === "from") { c.side = w[++k]; } else if (x in SIZES) c.size = x; else if (x in SIDES) c.side = x; else if (x in HEIGHTS) c.high = x; else if (/^\d+mm$/.test(x)) c.mm = parseInt(x); else if (["ease", "even", "fast", "slow", "cut"].includes(x)) c.ease = x; else if (x === "follow" || x === "still" || x === "through" || x === "mirror") c[x] = 1; else if (two(x)) c.place = two(x); else throw new Wrong(`line ${i.line}: the camera does not know "${x}". Sizes: ${Object.keys(SIZES).join(" ")}. Sides: ${Object.keys(SIDES).join(" ")}, or from n/ne/e/.. Heights: ${Object.keys(HEIGHTS).join(" ")}. Lenses: 18mm to 400mm.`); }
  return c;
}
/** where the camera stands and looks for a pick at second t */
export function solve(c, t, who, floor) {
  const s = who(c.of, c.line), fov = c.fov ? +c.fov : fovOf(+c.mm || 35), [ext, eyes] = c.view ? [+c.view, +(c.eyes || .36)] : SIZES[c.size], k = Math.tan(fov * D / 2), far = ext / 2 / k; let f = s.p(t); const yaw = s.yaw(t) / D;
  let eye = s.eye ? s.eye(t) : [f[0], f[1] + s.h * .86, f[2]], turn; const over = c.over && who(c.over, c.line);
  if (over) { const o = over.eye(t), d = norm([o[0] - eye[0], 0, o[2] - eye[2]]), L = Math.hypot(o[0] - eye[0], o[2] - eye[2]), sd = c.mirror ? -1 : 1, back = +(c.back || 1.45), side = +(c.by || .68) * sd, r = [d[2], 0, -d[0]]; let p = [o[0] + d[0] * back + r[0] * side, Math.max(floor(o[0], o[2]) + .3, (c.h !== undefined ? floor(o[0], o[2]) + +c.h : mix(o[1], eye[1], .25) + .2)), o[2] + d[2] * back + r[2] * side]; const q0 = [eye[0], eye[1] + (eyes - .5) * ext, eye[2]], w = len(sub(q0, p)), fv = clamp(2 * Math.atan(ext * .5 / w) / D * 1.12, 15, 62), rt = norm(cross(sub(q0, p), [0, 1, 0])); return { p, t: add(q0, mul(rt, -.13 * ext * 9 / 16 * sd * 1.3)), fov: fv, focus: w, far: w, roll: +c.roll || 0, e: eye, over: true }; }
  else if (c.side in COMPASS) turn = COMPASS[c.side]; else if (c.side in SIDES) turn = yaw + SIDES[c.side]; else if (num(c.side) !== null) turn = +c.side; else { const o = who(c.side, c.line).p(t); turn = Math.atan2(o[0] - f[0], o[2] - f[2]) / D; }
  turn += +(c.turn || 0); const a = turn * D, big = ext > 9; let hy = c.h !== undefined ? +c.h : HEIGHTS[c.high]; if (c.dist) c.dist = +c.dist;
  let d = c.dist || far;
  const aim = big ? [f[0], f[1] + (+c.aim || 1.2), f[2]] : [eye[0], eye[1] + (eyes - .5) * ext * (d / far), eye[2]];
  if (hy === 1e3) return { p: [f[0] + Math.sin(a) * .02 * d, f[1] + d, f[2] + Math.cos(a) * .02 * d], t: [f[0], f[1], f[2]], fov, focus: d, far: d, roll: +c.roll || 0, e: [f[0], f[1], f[2]] };
  const g = f[1]; if (hy === null || hy === undefined) hy = eye[1] - g - (big ? -1.2 : .05); let dy = g + hy - aim[1]; dy = clamp(dy, -d * .9, d * .96); const flat = Math.sqrt(Math.max(.04, d * d - dy * dy)); let p = [aim[0] + Math.sin(a) * flat, aim[1] + dy, aim[2] + Math.cos(a) * flat]; const r = [Math.cos(a), 0, -Math.sin(a)], sh = { left: -.19, right: .19 }[c.place] ?? (num(c.shift || "") ?? 0), off = sh * ext * (d / far) * 9 / 16; p = add(p, mul(r, -off)); const q = add(aim, mul(r, -off));
  const fl = floor(p[0], p[2]) + .16; if (p[1] < fl) p[1] = fl; return { p, t: q, fov, focus: len(sub(eye, p)), far: d, roll: +c.roll || 0, e: big ? aim : eye };
}
/** the same pick, when a wall, a bank or a tree stands between the lens and the one it films: a little round him, a little higher, or nearer with a wider lens, whichever changes least */
export function clear(c, t, who, floor, free) {
  const S = solve(c, t, who, floor); if (!free || c.over || c.h !== undefined || (+c.view || SIZES[c.size][0]) > 9 || free(S.p, S.e)) return S;
  const ext = +c.view || SIZES[c.size][0], far = len(sub(S.t, S.p)); let best = null;
  for (const k of [1, .75, .55, .4]) for (const a of [0, 14, -14, 28, -28, 45, -45]) for (const up of [0, .6, 1.3]) { const cost = (1 - k) * 2.2 + Math.abs(a) / 45 + up * .7; if (best && cost >= best.cost) continue; const fov = k < 1 ? 2 * Math.atan(ext / 2 / (far * k)) / D : c.fov; if (fov > 95) continue; const q = solve({ ...c, ...(k < 1 ? { fov } : {}), turn: +(c.turn || 0) + a, ...(up ? { h: S.p[1] + up - who(c.of, c.line).p(t)[1] } : {}) }, t, who, floor); if (free(q.p, q.e)) best = { cost, q }; }
  return best ? best.q : S;
}
const EASE = { ease: smoother, even: t => t, fast: t => 1 - Math.pow(1 - clamp(t), 3), slow: t => clamp(t) * clamp(t) };
/** all of a shot's camera lines -> a function of the second */
export function camera(shot, who, floor, free) {
  const keys = [], shakes = [], adds = []; for (const i of shot.cams) { const v = i.w[0]; if (v === "cam") keys.unshift({ c: pick(i), a: shot.from, b: shot.from }); else if (v === "to") { const c = pick(i), sp = i.span || [keys.at(-1)?.b ?? shot.from, i.at ?? shot.to]; keys.push({ c, a: sp[0], b: sp[1] }); } else if (v === "follow") continue; else if (v === "shake") shakes.push({ t: i.at ?? shot.from, k: num(i.w[1]) ?? .5, d: num(i.w[2]) ?? .45 }); else adds.push({ v, k: num(i.w[1]) ?? (v === "drift" ? .3 : 1), sp: i.span || [shot.from, shot.to], e: i.w.find(x => x in EASE) || (v === "drift" ? "even" : "ease") }); }
  if (!keys.length) throw new Wrong(`line ${shot.line}: shot ${shot.n} has no camera`); const kept = new Map(), follow = keys.some(k => k.c.follow) || shot.cams.some(i => i.w.includes("follow"));
  // the camera is set up once; from then on it turns with the one it films (and goes along when it follows)
  const at = (k, t) => { const c = k.c; let f = kept.get(c); if (!f) { const w = c.at !== undefined ? +c.at : k.b, sj = who(c.of, c.line); kept.set(c, f = { s: clear(c, w, who, floor, free), b: sj.base || sj.p, w }); f.at = f.b(w); } const n = f.b(t), d = sub(n, f.at), S = f.s; if (c.still || Math.hypot(...d) < .02) return S; const p = follow ? add(S.p, d) : S.p, q = add(S.t, d), e = add(S.e, d); return { ...S, p, t: q, e, focus: len(sub(e, p)) }; };
  return { first: keys[0].c, subject: keys.map(k => k.c.of), at(t) {
    let S = at(keys[0], t); for (let i = 1; i < keys.length; i++) { const k = keys[i]; if (t <= k.a) break; const T = at(k, t), u = EASE[k.c.ease || "ease"]((t - k.a) / Math.max(.01, k.b - k.a)); const dA = sub(S.t, S.p), dB = sub(T.t, T.p), dir = norm(lerp3(norm(dA), norm(dB), u)), L = mix(len(dA), len(dB), u), p = lerp3(S.p, T.p, u); S = { p, t: add(p, mul(dir, L)), fov: mix(S.fov, T.fov, u), focus: mix(S.focus, T.focus, u), far: mix(S.far, T.far, u), roll: mix(S.roll, T.roll, u), e: lerp3(S.e, T.e, u) }; }
    let { p, t: q } = S; const dir = norm(sub(q, p)), right = norm([-dir[2], 0, dir[0]]);
    for (const x of adds) { const u = EASE[x.e]((t - x.sp[0]) / (x.sp[1] - x.sp[0])), d = len(sub(q, p)); if (x.v === "push" || x.v === "pull") { const m = mul(sub(S.e, p), (x.v === "push" ? .28 : -.35) * x.k * u); p = add(p, m); q = add(q, m); } else if (x.v === "slide") { const m = mul(right, x.k * u); p = add(p, m); q = add(q, m); } else if (x.v === "rise") p = [p[0], p[1] + x.k * u, p[2]]; else if (x.v === "orbit") { const a = x.k * u * D, r = sub(p, q); p = [q[0] + r[0] * Math.cos(a) + r[2] * Math.sin(a), p[1], q[2] - r[0] * Math.sin(a) + r[2] * Math.cos(a)]; } else if (x.v === "drift") { const m = x.k * .035 * d; p = add(p, [m * (noise(t * .5, 1, shot.key) - .5) * 2, m * (noise(t * .43, 2, shot.key) - .5) * 1.4, m * (noise(t * .47, 3, shot.key) - .5) * 2]); } }
    let roll = S.roll; for (const x of shakes) { const u = (t - x.t) / x.d; if (u < 0 || u > 1) continue; const k = x.k * Math.pow(1 - u, 2) * .05 * len(sub(q, p)); q = add(q, [k * Math.sin(t * 71) * 1.1, k * Math.sin(t * 93 + 1), k * Math.sin(t * 83 + 2)]); roll += x.k * 1.4 * (1 - u) * (1 - u) * Math.sin(t * 64); }
    const fl = floor(p[0], p[2]) + .14; if (p[1] < fl) p = [p[0], fl, p[2]]; return { ...S, p, t: q, roll, blur: +(keys[0].c.blur ?? -1) }; } };
}
