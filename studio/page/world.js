// The place a scene plays in. It is a description (ground, hills, woods, things); blocks exist only once a camera looks at them: the net is made in pieces of 16 x 16 and only for pieces in view.
import { rnd, noise, fbm, clamp, mix, smooth, D } from "./math.js";
const N = 16, SIDES = { down: [0, -1, 0], up: [0, 1, 0], north: [0, 0, -1], south: [0, 0, 1], west: [-1, 0, 0], east: [1, 0, 0] }, SHADE = { down: .5, up: 1, north: .8, south: .8, west: .6, east: .6 };
const hex = s => [1, 3, 5].map(i => parseInt(s.slice(i, i + 2), 16));
// GROUNDS: which blocks lie on top, by a number between 0 and 1 that wanders over the land
// wet earth: the browns of the game darker and less orange, its black mud a little lighter, so that they belong together
const DAMP = [.68, .70, .75], WET = { dirt: DAMP, coarse_dirt: DAMP, rooted_dirt: DAMP, packed_mud: [.70, .71, .74], dirt_path: DAMP, podzol: DAMP, mud: [1.22, 1.12, 1.0] };
export const GROUNDS = {
  mud: { tone: WET, mix: [["coarse_dirt", .34], ["dirt", .56], ["coarse_dirt", .78], ["rooted_dirt", .92], ["dirt", 1]], patch: ["mud", .36], under: "dirt", rough: .16, tuft: ["short_grass", .016], grass: "#8c8a4a", leaves: ["#c9772a", "#b5542a", "#d9a441", "#8a8a3a", "#a3702c"] },
  field: { mix: [["dirt", .3], ["coarse_dirt", .7], ["rooted_dirt", .84], ["dirt", 1]], patch: ["mud", .25], under: "dirt", rough: .10, tuft: ["short_grass", .03], furrows: true, grass: "#8c8a4a", leaves: ["#c9772a", "#b5542a", "#d9a441", "#8a8a3a", "#a3702c"] },
  grass: { mix: [["grass_block", .78], ["coarse_dirt", .84], ["grass_block", 1]], under: "dirt", rough: .12, tuft: ["short_grass", .22], flowers: ["poppy", "dandelion", "azure_bluet", "cornflower"], grass: "#7fb24f", leaves: ["#5f9a34", "#6fa83c", "#4f8a2e"] },
  dry: { mix: [["grass_block", .5], ["coarse_dirt", .68], ["grass_block", .9], ["gravel", 1]], under: "dirt", rough: .2, tuft: ["short_grass", .18], grass: "#b9a955", leaves: ["#8f9a3c", "#a39a44", "#7c8a34"] },
  sand: { mix: [["sand", .9], ["sandstone", .93], ["sand", 1]], under: "sandstone", rough: .35, tuft: ["dead_bush", .004], grass: "#bfb755", leaves: ["#8f9a3c"] },
  snow: { mix: [["snow_block", .9], ["powder_snow", 1]], under: "dirt", rough: .25, tuft: ["dead_bush", .003], grass: "#80b497", leaves: ["#3f6a4a", "#35604a"] },
  rock: { mix: [["stone", .4], ["andesite", .55], ["gravel", .7], ["cobblestone", .8], ["stone", 1]], under: "stone", rough: .5, tuft: ["short_grass", .02], grass: "#8fa35a", leaves: ["#5f7a34"] },
  ash: { mix: [["coarse_dirt", .3], ["mud", .55], ["gravel", .68], ["soul_soil", .84], ["gray_concrete_powder", 1]], under: "dirt", rough: .3, tuft: ["dead_bush", .01], grass: "#77704a", leaves: ["#5a5036"] },
  street: { mix: [["cobblestone", .55], ["stone_bricks", .7], ["andesite", .82], ["gravel", 1]], under: "stone", rough: 0, tuft: null, grass: "#7fb24f", leaves: ["#5f9a34"] },
};
export class World {
  constructor(pack, card) { this.pack = pack; this.card = card; this.clear(); this.index = {}; pack.layers.forEach((n, i) => this.index[n.replace("block/", "")] = i); this.cubes = {}; }
  clear() { for (const c of this.made?.values?.() || []) c && this.card.g.deleteVertexArray(c.vao); this.made = new Map(); this.edits = new Map(); this.shapes = []; this.ground = GROUNDS.grass; this.name = "grass"; this.seed = 1; this.edge = 400; this.count = 0; this.marks = {}; this.growers = []; this.grown = new Set(); this.floors = new Map(); this.bare = null; }
  /** something that puts blocks only where they are needed: fn(cx, cz) is asked once for every piece that comes near a camera */
  grow(fn) { this.growers.push(fn); }
  ensure(cx, cz, r) { if (!this.growers.length) return; for (let a = cx - r; a <= cx + r; a++) for (let b = cz - r; b <= cz + r; b++) { const k = a * 65536 + b; if (this.grown.has(k)) continue; this.grown.add(k); for (const f of this.growers) f(a, b); } }
  /** blocks put by hand: "oak_log", or with a state "oak_stairs[facing=east]" */
  put(x, y, z, b) { x = Math.round(x); y = Math.round(y); z = Math.round(z); const k = (x >> 4) + "," + (z >> 4); let m = this.edits.get(k); if (!m) this.edits.set(k, m = new Map()); m.set(((y + 64) << 8) | ((z & 15) << 4) | (x & 15), b); }
  get(x, y, z) { const m = this.edits.get((x >> 4) + "," + (z >> 4)); return m && m.get(((y + 64) << 8) | ((z & 15) << 4) | (x & 15)); }
  /** height of the land (in eighths of a block) and the block on top */
  land(x, z) {
    const g = this.ground, s = this.seed; let h = g.rough ? (fbm(x / 23, z / 23, s, 3) - .5) * 2 * g.rough * 2.2 + (noise(x / 5, z / 5, s + 7) - .5) * g.rough : 0, top = null, wet = 0; const k = clamp((fbm(x / 11, z / 11, s + 11, 3) * .62 + rnd(x, z, s) * .38) * 1.5 - .25, 0, .999);
    if (g.furrows) { const f = (((g.turn ? x : z) % 3) + 3) % 3; h += f === 0 ? -.16 : .03; }
    const small = h; this.h0 = small; for (const f of this.shapes) { const r = f(x, z, h, k); if (r) { h = r.h ?? h; if (r.top) top = r.top; if (r.wet) wet = r.wet; } }
    if (!top && g.patch && fbm(x / 9, z / 9, s + 21, 2) + (rnd(x, z, s + 2) - .5) * .05 < g.patch[1]) top = g.patch[0];
    if (!top) for (const [b, t] of g.mix) if (k < t) { top = b; break; }
    return { h: Math.round(h * 8) / 8, top, wet, k };
  }
  /** where a foot stands: the land made a little smoother, so that nobody jumps over a step of an eighth */
  floor(x, z) { const i = Math.floor(x - .5), j = Math.floor(z - .5), u = x - .5 - i, v = z - .5 - j, c = (a, b) => this.cell(a, b); return mix(mix(c(i, j), c(i + 1, j), u), mix(c(i, j + 1), c(i + 1, j + 1), u), v); }
  cell(x, z) { const k = x + "," + z; let v = this.floors?.get(k); if (v === undefined) { this.ensure(x >> 4, z >> 4, 1); v = this.land(x, z).h; for (let y = Math.ceil(v) + 3; y >= Math.ceil(v); y--) { const b = this.get(x, y, z); if (b && this.solid(b)) { v = y + 1; break; } } if (this.floors.size > 4e5) this.floors.clear(); this.floors.set(k, v); } return v; }
  model(b) { let m = this.cubes[b]; if (m) return m; const [n, st] = b.replace("]", "").split("["), S = this.pack.states[n], want = Object.fromEntries((st || "").split(",").filter(Boolean).map(p => p.split("="))); let list = [];
    if (S?.v) { const ks = Object.keys(S.v), score = k => k.split(",").reduce((a, p) => { const [x, y] = p.split("="); return a + (want[x] === undefined ? ((y === "false" || y === "0" || y === "none" || y === "bottom" || y === "y" || y === "straight" || y === "lower") ? .1 : 0) : want[x] === y ? 10 : -10); }, 0); const k = ks.sort((a, b) => score(b) - score(a))[0]; list = [S.v[k]]; } else if (S?.m) list = S.m.filter(p => !p.when || Object.entries(p.when).every(([a, c]) => want[a] !== undefined && String(c).split("|").includes(want[a]))).map(p => p.a); else if (this.pack.shapes[n]) list = [[{ model: n }]];
    if (!list.length) throw new Error(`There is no block "${n}" in the textures.`);
    const first = this.pack.shapes[list[0]?.[0]?.model], full = list.length === 1 && first && first.e[0].a.every(v => v === 0) && first.e[0].b.every(v => v === 16), lay = full ? Object.fromEntries(Object.entries(first.e[0].f).map(([s, f]) => [s, f])) : null, clear = lay && Object.values(lay).some(f => this.pack.clear[f[0]]);
    return this.cubes[b] = { list, full, lay, clear, solid: full && !clear, leaves: /leaves/.test(n), plant: first && !full && first.e.some(e => e.r), turnable: /^(mud|dirt|sand|grass_block|stone|coarse_dirt|podzol|gravel|snow_block|soul_soil|rooted_dirt|packed_mud|netherrack|red_sand)$/.test(n) };
  }
  /** nothing stands between a lens and a face */
  open(p, e) { const L = Math.hypot(e[0] - p[0], e[1] - p[1], e[2] - p[2]), n = Math.ceil(L / .2); for (let i = 0; i <= n; i++) { const u = i / n; if (L * (1 - u) < .5) break; const x = p[0] + (e[0] - p[0]) * u, y = p[1] + (e[1] - p[1]) * u, z = p[2] + (e[2] - p[2]) * u, X = Math.floor(x), Z = Math.floor(z); this.ensure(X >> 4, Z >> 4, 1); if (y < this.land(X, Z).h) return false; const b = this.get(X, Math.floor(y), Z); if (b && (this.solid(b) || this.model(b).leaves)) return false; } return true; }
  solid(b) { return this.model(b).solid; }
  /** one piece of 16 x 16: its corners */
  piece(cx, cz) {
    this.ensure(cx, cz, 2);
    const X = cx * N, Z = cz * N, P = 2, W = N + 2 * P, H = [], E = []; let lo = 1e9, hi = -1e9; for (let z = -P; z < N + P; z++) for (let x = -P; x < N + P; x++) { const l = this.land(X + x, Z + z); H.push(l); if (l.h < lo) lo = l.h; if (l.h > hi) hi = l.h; }
    const L = (x, z) => H[(z + P) * W + x + P], R = 14; const near = []; for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) { const m = this.edits.get((cx + a) + "," + (cz + b)); if (m) for (const [k, v] of m) { const x = a * N + (k & 15), y = (k >> 8) - 64, z = b * N + ((k >> 4) & 15); near.push([x, y, z, v]); if (x >= -P && z >= -P && x < N + P && z < N + P) { if (y > hi) hi = y; if (y < lo) lo = y; } } }
    // ---- light of the sky: 1 in the open; under something it falls by a fifteenth with each step from the open, as in the game
    let skyAt = () => 1, isSolid = () => false, lampAt = () => 0;
    if (near.length) {
      const S = 3 * N, y0 = Math.floor(lo) - 2, hh = Math.ceil(hi) + 3 - y0, V = new Uint8Array(S * S * hh), G = new Float32Array(S * S * hh), Lp = new Float32Array(S * S * hh), id = (x, y, z) => ((z + N) * S + x + N) * hh + y - y0; for (const [x, y, z, b] of near) if (y >= y0 && y < y0 + hh) { const m = this.model(b); V[id(x, y, z)] = m.solid ? 2 : m.leaves ? 1 : 0; if (/torch|lantern|campfire|fire|glowstone/.test(b) && !/unlit/.test(b)) Lp[id(x, y, z)] = 14; }
      const gh = new Float32Array(S * S); for (let z = -N; z < 2 * N; z++) for (let x = -N; x < 2 * N; x++) gh[(z + N) * S + x + N] = x >= -P && z >= -P && x < N + P && z < N + P ? L(x, z).h : this.cell(X + x, Z + z);
      let q = []; const lq = []; for (let z = -N; z < 2 * N; z++) for (let x = -N; x < 2 * N; x++) { let l = 15; const g = gh[(z + N) * S + x + N]; for (let y = y0 + hh - 1; y >= y0; y--) { const i = id(x, y, z); if (V[i] === 2 || y + .5 < g) { l = 0; if (y + .5 < g) V[i] = 2; continue; } if (V[i] === 1) l = Math.max(0, l - 1); G[i] = l; if (l > 1) q.push(x, y, z); if (Lp[i]) lq.push(x, y, z); } }
      for (const [Q, F] of [[q, G], [lq, Lp]]) for (let n = 0; n < Q.length; n += 3) { const x = Q[n], y = Q[n + 1], z = Q[n + 2], l = F[id(x, y, z)] - 1; if (l <= 1) continue; for (const s in SIDES) { const d = SIDES[s], a = x + d[0], b = y + d[1], c = z + d[2]; if (a < -N || c < -N || a >= 2 * N || c >= 2 * N || b < y0 || b >= y0 + hh) continue; const i = id(a, b, c); if (V[i] === 2 || F[i] >= l) continue; F[i] = l; Q.push(a, b, c); } }
      const inn = (x, y, z) => x >= -N && z >= -N && x < 2 * N && z < 2 * N && y >= y0 && y < y0 + hh; skyAt = (x, y, z) => inn(x, y, z) ? G[id(x, y, z)] / 15 : y >= y0 ? 1 : 0; lampAt = (x, y, z) => inn(x, y, z) ? Lp[id(x, y, z)] / 15 : 0; isSolid = (x, y, z) => inn(x, y, z) && V[id(x, y, z)] === 2;
    }
    const v = [], ix = [], gt = hex(this.ground.grass), water = []; let count = 0;
    const quad = (p, uv, layer, tint, li, e, sway = 0) => { const i = v.length / 15; for (let k = 0; k < 4; k++) v.push(X + p[k][0], p[k][1], Z + p[k][2], uv[k][0], uv[k][1], layer, tint[0] / 255, tint[1] / 255, tint[2] / 255, li[k][0], li[k][1], li[k][2], sway, e[k][0], e[k][1]); (li[0][0] * (li[0][1] + .3) + li[3][0] * (li[3][1] + .3) >= li[1][0] * (li[1][1] + .3) + li[2][0] * (li[2][1] + .3)) ? ix.push(i, i + 1, i + 3, i, i + 3, i + 2) : ix.push(i, i + 1, i + 2, i + 1, i + 3, i + 2); };
    const SQ = [[0, 0], [0, 1], [1, 0], [1, 1]], turned = (uv, n) => { for (let i = 0; i < n; i++) uv = uv.map(([a, b]) => [b, 1 - a]); return uv; }, gtint = b => b === "grass_block" ? gt : [255, 255, 255];
    // ---- the land
    for (let z = 0; z < N; z++) for (let x = 0; x < N; x++) {
      const c = L(x, z), m = this.model(c.top), y = c.h; const under = Math.ceil(y) - y < .01 && isSolid(x, Math.ceil(y), z) && this.get(X + x, Math.ceil(y), Z + z); count++;      // a block stands on it: no top, but its sides
      const o = (a, b) => { const d = L(a, b).h - y; let k = d > .9 ? 1 : d > .05 ? d * .8 + .1 : 0; if (near.length && isSolid(a, Math.ceil(y + .01), b)) k = 1; return k; }, lf = m.lay?.up || [this.index.dirt, null, 0, 0], yi = Math.ceil(y + .01), T = [255, 255, 255].map((a, i) => lf[3] ? gt[i] : a), br = .93 + rnd(X + x, Z + z, 5) * .1, tone = this.ground.tone?.[c.top] || [1, 1, 1], tint = T.map((a, i) => a * br * tone[i]);
      const li = SQ.map(([a, b]) => { const dx = a ? 1 : -1, dz = b ? 1 : -1, s1 = o(x + dx, z), s2 = o(x, z + dz), s3 = Math.max(o(x + dx, z + dz), s1 * s2); return [1 - (s1 + s2 + s3) * .2, near.length ? (skyAt(x, yi, z) + skyAt(x + dx, yi, z) + skyAt(x, yi, z + dz) + skyAt(x + dx, yi, z + dz)) / 4 : 1, near.length ? lampAt(x, yi, z) : 0]; });
      if (c.wet) { const wy = y + c.wet; water.push([X + x, wy, Z + z]); const w = this.index.water_still; if (w !== undefined) quad(SQ.map(([a, b]) => [x + a, wy, z + b]), SQ.map(([a, b]) => [a, b]), w, this.ground.water || [136, 134, 126], li.map(q => [1, q[1], q[2]]), SQ, 2); }
      if (!under) quad(SQ.map(([a, b]) => [x + a, y, z + b]), turned(SQ.map(([a, b]) => [a, b]), m.turnable ? Math.floor(rnd(X + x, Z + z, 3) * 4) : 0), lf[0], tint, li, SQ, c.top === "mud" ? 3 : 0);
      for (const [dx, dz, s] of [[0, -1, "north"], [0, 1, "south"], [-1, 0, "west"], [1, 0, "east"]]) { const l = L(x + dx, z + dz).h; if (l >= y) continue; let t = y, n = 0; while (t > l + 1e-4) { const b = Math.max(l, Math.ceil(t - 1 - 1e-6)), low = n > 0, sm = low ? this.model(this.ground.under) : m, f = (sm.lay?.[s]) || [this.index.dirt], h = t - b, hz = { north: [[1, 0], [0, 0]], south: [[0, 1], [1, 1]], west: [[0, 0], [0, 1]], east: [[1, 1], [1, 0]] }[s], sk = near.length ? skyAt(x + dx, Math.max(Math.floor(b), Math.ceil(l + .01)), z + dz) : 1, a = SHADE[s], dk = Math.max(.55, 1 - (y - b) * .12); quad([[x + hz[0][0], t, z + hz[0][1]], [x + hz[0][0], b, z + hz[0][1]], [x + hz[1][0], t, z + hz[1][1]], [x + hz[1][0], b, z + hz[1][1]]], [[0, 0], [0, h], [1, 0], [1, h]], f[0], (this.ground.tone?.[low ? this.ground.under : c.top] || (!low && c.top === "grass_block" ? [.60, .60, .62] : [1, 1, 1])).map(q => q * 255), [[a, sk, 0], [a * dk, sk, 0], [a, sk, 0], [a * dk, sk, 0]], [[0, 0], [0, 1], [1, 0], [1, 1]]); t = b; n++; } }
      const g = this.ground; if (g.tuft && !c.wet && !this.get(X + x, yi, Z + z) && c.top !== "dirt_path" && !this.bare?.(X + x, Z + z)) { const r = rnd(X + x, Z + z, 31), cl = noise((X + x) / 7, (Z + z) / 7, 9); if (r < g.tuft[1] * cl * 2) this.shape(g.flowers && r < .02 * cl ? g.flowers[Math.floor(rnd(X + x, Z + z, 33) * g.flowers.length)] : g.tuft[0], x, y, z, X, Z, quad, [1, 1, 0], gt, 1); }
    }
    // ---- blocks put by hand
    const mine = this.edits.get(cx + "," + cz); if (mine) for (const [k, b] of mine) {
      const x = k & 15, y = (k >> 8) - 64, z = (k >> 4) & 15, m = this.model(b); count++;
      if (!m.full) { this.shape(b, x, y, z, X, Z, quad, [1, skyAt(x, y, z), lampAt(x, y, z)], gt, 0); continue; }
      const ls = this.ground.leaves, lt = m.leaves && !/cherry|azalea|poplar/.test(b) ? hex(ls[Math.floor(noise((X + x) / 5 + 40, (Z + z) / 5, 77) * ls.length * .999)]) : gt;
      for (const s in SIDES) { const d = SIDES[s], a = x + d[0], bb = y + d[1], c = z + d[2], nb = this.get(X + a, bb, Z + c); if (nb && (this.solid(nb) || (m.leaves && rnd(a + X, bb, c + Z) < .35 && this.model(nb).leaves))) continue; if (!nb && a >= -P && c >= -P && a < N + P && c < N + P && L(a, c).h >= bb + 1) continue; const f = m.lay[s]; if (!f) continue;
        const u = { up: [[0, 0], [0, 1], [1, 0], [1, 1]].map(([i, j]) => [x + i, y + 1, z + j]), down: [[0, 1], [0, 0], [1, 1], [1, 0]].map(([i, j]) => [x + i, y, z + j]), north: [[1, 1], [1, 0], [0, 1], [0, 0]].map(([i, j]) => [x + i, y + j, z]), south: [[0, 1], [0, 0], [1, 1], [1, 0]].map(([i, j]) => [x + i, y + j, z + 1]), west: [[0, 1], [0, 0], [1, 1], [1, 0]].map(([i, j]) => [x, y + j, z + i]), east: [[1, 1], [1, 0], [0, 1], [0, 0]].map(([i, j]) => [x + 1, y + j, z + i]) }[s];
        const li = u.map(p => { let n = 0, sk = 0, lp = 0, q = 0; const ax = d[0] ? 0 : d[1] ? 1 : 2, o = [0, 1, 2].filter(i => i !== ax), r = [p[0] - x, p[1] - y, p[2] - z].map(w => w > .5 ? 1 : -1); for (const i of [0, r[o[0]]]) for (const j of [0, r[o[1]]]) { const w = [a, bb, c]; w[o[0]] += i; w[o[1]] += j; if (isSolid(...w)) n++; else { sk += skyAt(...w); lp += lampAt(...w); q++; } } return [SHADE[s] * (1 - n * .2), q ? sk / q : 0, q ? lp / q : 0]; });
        quad(u, [[0, 0], [0, 1], [1, 0], [1, 1]], f[0], f[3] ? lt : [255, 255, 255], li, [[0, 0], [0, 1], [1, 0], [1, 1]], m.leaves ? 1 : 0); }
    }
    return { v, ix, lo: lo - 1, hi: hi + 2, count, water };
  }
  /** any shape of the pack that is no full block: stairs, fences, flowers, a torch */
  shape(b, x, y, z, X, Z, quad, li, gt, loose) {
    const m = this.model(b), jx = loose ? (rnd(X + x, Z + z, 51) - .5) * .5 : 0, jz = loose ? (rnd(X + x, Z + z, 52) - .5) * .5 : 0;
    for (const alts of m.list) { const a = alts[Math.floor(rnd(X + x, y, Z + z) * alts.length)], sh = this.pack.shapes[a.model]; if (!sh) continue; const ry = (a.y || 0) * D, rx = (a.x || 0) * D;
      for (const e of sh.e) { const [x0, y0, z0] = e.a, [x1, y1, z1] = e.b, C = { up: [[x0, y1, z0], [x0, y1, z1], [x1, y1, z0], [x1, y1, z1]], down: [[x0, y0, z1], [x0, y0, z0], [x1, y0, z1], [x1, y0, z0]], north: [[x1, y1, z0], [x1, y0, z0], [x0, y1, z0], [x0, y0, z0]], south: [[x0, y1, z1], [x0, y0, z1], [x1, y1, z1], [x1, y0, z1]], west: [[x0, y1, z0], [x0, y0, z0], [x0, y1, z1], [x0, y0, z1]], east: [[x1, y1, z1], [x1, y0, z1], [x1, y1, z0], [x1, y0, z0]] };
        const du = { up: [x0, z0, x1, z1], down: [x0, 16 - z1, x1, 16 - z0], north: [16 - x1, 16 - y1, 16 - x0, 16 - y0], south: [x0, 16 - y1, x1, 16 - y0], west: [z0, 16 - y1, z1, 16 - y0], east: [16 - z1, 16 - y1, 16 - z0, 16 - y0] };
        for (const s in e.f) { const f = e.f[s], u = f[1] || du[s]; let uv = [[u[0], u[1]], [u[0], u[3]], [u[2], u[1]], [u[2], u[3]]].map(([p, q]) => [p / 16, q / 16]); for (let i = 0; i < (f[2] || 0) / 90; i++) uv = [uv[1], uv[3], uv[0], uv[2]];
          const pts = C[s].map(p => { let [px, py, pz] = p; if (e.r) { const o = e.r.origin, an = e.r.angle * D, c = Math.cos(an), sn = Math.sin(an), k = e.r.rescale ? 1 / Math.cos(an) : 1; let dx = px - o[0], dy = py - o[1], dz = pz - o[2]; if (e.r.axis === "y") [dx, dz] = [(c * dx + sn * dz) * k, (-sn * dx + c * dz) * k]; else if (e.r.axis === "x") [dy, dz] = [(c * dy - sn * dz) * k, (sn * dy + c * dz) * k]; else [dx, dy] = [(c * dx - sn * dy) * k, (sn * dx + c * dy) * k]; px = o[0] + dx; py = o[1] + dy; pz = o[2] + dz; }
            px -= 8; py -= 8; pz -= 8; if (rx) [py, pz] = [Math.cos(rx) * py + Math.sin(rx) * pz, -Math.sin(rx) * py + Math.cos(rx) * pz]; if (ry) [px, pz] = [Math.cos(ry) * px - Math.sin(ry) * pz, Math.sin(ry) * px + Math.cos(ry) * pz]; return [x + jx + (px + 8) / 16, y + (py + 8) / 16, z + jz + (pz + 8) / 16]; });
          const sd = m.plant || e.flat ? 1 : SHADE[s]; quad(pts, uv, f[0], f[3] ? gt : [255, 255, 255], [0, 1, 2, 3].map(() => [li[0] * sd, li[1], li[2]]), [[0, 0], [0, 1], [1, 0], [1, 1]], loose ? 1 : 0); } } }
  }
  /** the pieces a camera sees, made when they are missing */
  seen(test, cam, far) { const out = [], r = Math.ceil(far / N), cx = Math.floor(cam[0] / N), cz = Math.floor(cam[2] / N); for (let a = cx - r; a <= cx + r; a++) for (let b = cz - r; b <= cz + r; b++) { if (Math.max(Math.abs(a * N + 8), Math.abs(b * N + 8)) > this.edge) continue; const dx = a * N + 8 - cam[0], dz = b * N + 8 - cam[2]; if (Math.hypot(dx, dz) > far + 12 || !test(a * N + 8, 6, b * N + 8, 20)) continue; const k = a + "," + b; let p = this.made.get(k); if (!p) { p = this.upload(this.piece(a, b)); p.x = a * N + 8; p.z = b * N + 8; this.made.set(k, p); this.count += p.count; } if (p.n) out.push(p); } return out; }
  upload(p) { const g = this.card.g; if (!p.ix.length) return { n: 0, count: p.count, water: p.water }; const b = this.card.buffer(new Float32Array(p.v)), S = 60, vao = this.card.shape([[b, [[0, 3, g.FLOAT, false, S, 0], [1, 3, g.FLOAT, false, S, 12], [2, 3, g.FLOAT, false, S, 24], [3, 4, g.FLOAT, false, S, 36], [4, 2, g.FLOAT, false, S, 52]]]], new Uint32Array(p.ix)); return { vao, n: p.ix.length, count: p.count, water: p.water }; }
}
