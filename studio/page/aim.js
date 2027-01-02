// The camera found by trying: for a shot the script names only how much of whom is seen; here many places round them are filmed small, measured, and the best one is kept. What a picture is worth is counted, not judged:
// faces of those the shot is about (first of all whoever speaks) free, lit, high enough in the picture and whole; the people behind them; no back or shield before the lens; not the same place as the shot before.
import { D, sub, norm, dot, len, clamp } from "./math.js"; import { item } from "./script.js"; import { SIZES, pick } from "./camera.js";
const NAME = { s: 0, sse: 22.5, se: 45, ese: 67.5, e: 90, ene: 112.5, ne: 135, nne: 157.5, n: 180, nnw: -157.5, nw: -135, wnw: -112.5, w: -90, wsw: -67.5, sw: -45, ssw: -22.5 }, turnOf = d => { d = ((d + 540) % 360) - 180; let best = "s", b = 999; for (const [k, v] of Object.entries(NAME)) { const e = Math.abs(((d - v + 540) % 360) - 180); if (e < b) { b = e; best = k; } } return best; };
const apart = (a, b) => Math.abs(((a - b + 540) % 360) - 180), deg = p => Math.atan2(p[0], p[2]) / D;
/** F the film, frame, onScreen, S: from film.js. shots: numbers, or all whose camera says "auto" -> [{n, was, cam, worth}] */
export async function aim({ film, frame, onScreen, S, shots, all, log = () => {} }) {
  const out = [], keep = [S.w, S.h], V = film.voice, suns = new Map(); S.size(108, 192, { samples: 1 }); let last = null;
  for (const s of film.F.shots) {
    const line = s.cams.find(c => c.w[0] === "cam"), want = line && (shots ? shots.includes(s.n) : all || line.w.includes("auto"));
    const at = [.06, .36, .66, .96].map(u => s.from + (s.to - s.from) * u); if (!want) { if (line) { try { const r = await frame(at[1], { ids: true, step: .7, shot: s }); last = { dir: deg(sub(r.cam.p, r.cam.t)), ext: r.ext, of: pick(line).of }; const L = suns.get(s.scene) || []; L.push({ a: last.dir, k: 1 }); suns.set(s.scene, L); } catch { /* its own fault is told elsewhere */ } } continue; }
    const c0 = pick({ ...line, w: line.w.filter(x => x !== "auto") }), view = +(c0.view || SIZES[c0.size][0]), mm = +c0.mm || 35, far = view > 9, names = (c0.of || "").split("+"); const moves = s.cams.some(c => c !== line && c.w[0] === "to");
    const first = await frame(at[1], { ids: true, step: .7, shot: { ...s, cams: [item(`cam view=${view} of ${c0.of} from s ${mm}mm`), ...s.cams.filter(c => c !== line && c.w[0] === "follow")] } }), sc = first.sc, H = [...sc.heroes.values()];
    const talk = new Map(); if (V) for (const h of H) { let k = 0; for (const t of at) for (const d of [-.15, 0, .15]) if (V.of((h.def?.voice || film.F.who[h.name]?.voice || "").toLowerCase(), t + d)) k++; if (k) talk.set(h.name, k / 12); }
    const about = new Set(names.filter(n => H.some(h => h.name === n))); const old = pick({ ...line, w: line.w.filter(x => x !== "auto") }); let wish = null; { const k = old.side; if (k in NAME) wish = NAME[k] + +(old.turn || 0); else if (isFinite(+k)) wish = +k; }
    const sides = [], heights = far ? (view > 30 ? [view * .32, view * .5] : [3.5, view * .32, view * .5]) : view > 4.2 ? [1.1, 1.9, 2.9] : [1.25, 1.6, 2.05], grow = far ? [1, .62, .42] : [1, 1.22]; for (let a = -180; a < 180; a += far ? 30 : 22.5) sides.push(a);
    let best = null; const worth = async (txt, full) => {
      const shot = { ...s, cams: [item(txt), ...s.cams.filter(c => c !== line)] }; let sum = 0; const why = {}; const T = full ? at : [at[1], at[2]];
      for (const t of T) { let r; try { r = await frame(t, { ids: true, shot, step: full ? .3 : .7 }); } catch { return { v: -99 }; } const ids = {}, N = r.w * r.h; let crowd = 0, low = 0; for (let i = 0, p = 0; i < r.px.length; i += 4, p++) { const id = r.px[i]; if (id) { const q = ids[id] ||= { n: 0, f: 0 }; q.n++; if (r.px[i + 1] > 100) q.f++; } else if (r.px[i + 3] > 200) crowd++; }
        let v = 0; const f = r.cam, b = S.world.get(Math.floor(f.p[0]), Math.floor(f.p[1]), Math.floor(f.p[2])); if (b && !/grass|fern|flower|cobweb|torch|leaf_litter/.test(b)) v -= 3; if (f.p[1] < S.world.floor(f.p[0], f.p[2]) + .1) v -= 2; if (!S.world.open(f.p, [f.t[0], Math.max(f.t[1], S.world.floor(f.t[0], f.t[2]) + .8), f.t[2]])) v -= far ? 4 : 2;
        for (const h of sc.heroes.values()) { const n = h.now; if (!n) continue; const me = about.has(h.name), sp = talk.get(h.name) || 0, w = (me ? 1 : .12) + sp * (me ? 1.6 : far ? .1 : .9), q = ids[h.id], p = onScreen(f.VP, n.eye), px = .5 * r.h / Math.tan(f.fov * D / 2) / Math.max(.1, p[2]) * .47 * (n.s || 1), share = px / r.h; if (p[2] < .25 && me && !far) { v -= 2; continue; }
          if (far) { if (me && q) v += .5; continue; }
          if (!me && q && p[2] > 0) { const big = q.n / N; if (big > .12) v -= 3.2 * (big - .12) * (sp ? .4 : 1) * 3; }
          if (!q) { v -= w * 1.6; continue; } const full_ = px * px, seen = clamp(q.f / Math.max(4, full_ * .62)), x = p[0], y = p[1], half = share * r.h / r.w * .5;
          v += w * 2.1 * Math.min(1, seen * 1.25);                                   // his face, free
          v -= w * 2.4 * clamp((.10 + half * .8 - x) * 5) + w * 2.4 * clamp((x + half * .8 - .90) * 5);      // whole, not at the edge
          v -= w * 2.6 * clamp((y + share * .5 - .545) * 7) + w * 1.5 * clamp((.17 - y + share * .3) * 5);      // above the words, under the sign
          v -= w * 2 * clamp((share - .27) * 6); if (share < .035) v -= w * .5;
           }
        const cr = crowd / N; v += far ? 3.2 * Math.min(.5, cr) * 2 + .5 * clamp(r.people / 500) : 1.1 * Math.min(.35, cr) * 2; if (far && cr > .78) v -= 1.2; if (!far && cr > .55) v -= 1.5;
        sum += v; why.crowd = cr; why.people = r.people; } return { v: sum / T.length, why, shot };
    };
    const text = (a, h, g, m = mm) => { const k = turnOf(a), t = Math.round(((a - NAME[k] + 540) % 360) - 180); return `cam view=${+(view * g).toFixed(2)} of ${c0.of} from ${k}${t ? ` turn=${t}` : ""} h=${+h.toFixed(2)} ${m}mm${far ? "" : ` eyes=${view > 4.2 ? .36 : .385}`}${c0.follow ? " follow" : ""}${c0.still ? " still" : ""}${c0.aim !== undefined && far ? ` aim=${c0.aim}` : ""}`; };
    const extra = a => { let v = 0; if (wish !== null) v -= .35 * clamp(apart(a, wish) / 120); if (last) { const d = apart(a, last.dir), z = view / last.ext; if (last.of === c0.of && d < 28 && z < 1.4 && z > .71) v -= 1.1; } return v; };
    const L = []; for (const a of sides) { const h = heights[far ? 1 : 1], t = text(a, h, 1), w = await worth(t); L.push({ a, h, g: 1, t, v: w.v + extra(a), w }); }
    L.sort((x, y) => y.v - x.v); const M = []; for (const q of L.slice(0, 3)) for (const h of heights) for (const g of grow) { const t = text(q.a, far ? h * (.35 + .65 * g) : h, g), w = h === q.h && g === 1 ? null : await worth(t); M.push(w ? { a: q.a, h, g, t, v: w.v + extra(q.a) - (g !== 1 ? .12 : 0), w } : q); }
    if (!moves && !far) { const own = await worth(line.raw.replace(/\bauto\b ?/, "")); if (own.v > -50) M.push({ a: wish ?? 0, t: line.raw.replace(/\bauto\b ?/, ""), v: own.v + .25, w: own, own: 1 }); }
    M.sort((x, y) => y.v - x.v); for (const q of M.slice(0, 4)) { const w = await worth(q.t, true); q.z = w.v + (q.own ? .25 : extra(q.a)) - (q.g !== 1 ? .12 : 0); q.w = w; } best = M.slice(0, 4).sort((x, y) => y.z - x.z)[0];
    last = { dir: best.a, ext: view * (best.g || 1), of: c0.of }; { const L = suns.get(s.scene) || []; L.push({ a: best.a, k: (far ? .5 : 1) + [...talk.values()].reduce((a, b) => a + b, 0) }); suns.set(s.scene, L); }
    const to = s.cams.find(c => c.w[0] === "to"); let also = null; if (to) { try { const q = pick(to), v2 = +(q.view || SIZES[q.size][0]), far2 = v2 > 9; also = { line: to.line, text: s.to - s.from < 1.7 ? "" : `to view=${v2} of ${q.of} from ${/from (\S+)/.exec(best.t)?.[1] || "s"}${/ turn=\S+/.exec(best.t)?.[0] || ""} h=${far2 ? +(v2 * .32).toFixed(1) : 1.6} ${q.mm}mm ${to.span ? to.span.join("-") : ""}`.trim() }; } catch { also = { line: to.line, text: "" }; } }
    out.push({ also,  n: s.n, line: line.line, was: line.raw, cam: best.t, worth: +best.z.toFixed(2), people: best.w.why?.people, crowd: +(best.w.why?.crowd || 0).toFixed(2) }); log(`shot ${s.n} ${best.t} ${best.z.toFixed(2)}`); sc.cams.clear(); sc.outs?.clear();
  }
  // one sun for a scene, so that it lies on the faces of all its shots: 25 to 70 degrees beside the camera, never before it
  const light = []; for (const [sc, L] of suns) { if (!out.some(o => film.F.shots.find(s => s.n === o.n).scene === sc)) continue; const good = d => d < 25 ? .75 : d < 75 ? 1 : d < 110 ? 1 - (d - 75) / 50 : .3 - (d - 110) / 45; let b = null; for (let az = 0; az < 360; az += 10) { const v = L.reduce((a, x) => a + x.k * good(apart(180 - az, x.a)), 0) - (sc.sun ? .05 * apart(az, +sc.sun.split(",")[0]) / 180 : 0); if (!b || v > b.v) b = { v, az }; } const h = Math.max(9, +(sc.sun?.split(",")[1] || { dawn: 10, golden: 14, morning: 24, noon: 50, dusk: 9 }[sc.light] || 28)); light.push({ line: sc.line, sun: `${b.az},${h}` }); }
  S.size(...keep); return { shots: out, light };
}
