// THE FLOOR's page: one table of things with a timeline. Pieces only SCHEDULE; this draws, moves and traces.
// DESIGN (given by the piece file): PIECES[name](call, kit), PIECES.always[...], KINDS[name] = {draw(ctx,p,kit), box(p,ctx)->[x0,y0,x1,y1], project(p,pt)->[x,y]}
"use strict";
var PIECES = { always: [] }, KINDS = {};
var FLOOR = (function () {
  const T = new Map(); let order = 0; const FAULTS = []; let CUR = { n: 0, name: "always" };
  const ease = {
    linear: q => q, inout: q => q * q * (3 - 2 * q), out: q => 1 - Math.pow(1 - q, 3), in: q => q * q * q,
    spring: q => 1 - Math.exp(-6 * q) * Math.cos(5 * q) * (1 - q), back: q => 1 + 2.7 * Math.pow(q - 1, 3) + 1.7 * Math.pow(q - 1, 2)
  };
  const hex = s => typeof s === "string" && /^#[0-9a-fA-F]{6}$/.test(s);
  const mix = (a, b, q) => {
    if (typeof a === "number" && typeof b === "number") return a + (b - a) * q;
    if (hex(a) && hex(b)) { const c = i => Math.max(0, Math.min(255, Math.round(parseInt(a.substr(i, 2), 16) + (parseInt(b.substr(i, 2), 16) - parseInt(a.substr(i, 2), 16)) * q))).toString(16).padStart(2, "0"); return "#" + c(1) + c(3) + c(5); }
    if (Array.isArray(a) && Array.isArray(b) && a.length === b.length) return a.map((x, i) => mix(x, b[i], q));
    return q < 0.5 ? a : b;
  };
  function value(tr, t) {                      // tr = segments of one property, sorted by start
    let v = tr[0].v;
    for (let i = 1; i < tr.length; i++) {
      const s = tr[i]; if (s.t > t) break;
      const next = tr[i + 1], until = next && next.t <= t ? next.t : t;   // where this segment was left
      const q = s.d <= 0 ? 1 : Math.min(1, (until - s.t) / s.d);
      v = mix(v, s.v, q >= 1 ? 1 : ease[s.e](q));
    }
    return v;
  }
  const warped = (w, t) => {                        // a note slowed or hurried this stretch of a thing's own time
    const { a, b, f } = w, e = a + (b - a) * f; if (t <= a) return t;
    if (f >= 1) { if (t <= e) return a + (t - a) / f; const z = e + (b - a) * f; return t >= z ? t : b + (z - b) * (t - e) / (z - e); }
    return t <= e ? a + (t - a) / f : t <= b ? b : t;
  };
  const props = (th, t) => { if (th.warp) for (const w of th.warp) t = warped(w, t); const p = {}; for (const k in th.p) p[k] = value(th.p[k], t); return p; };
  function set(th, k, v, t, d, e) {
    if (t > th.born + 0.01) th.events.push({ t: +t.toFixed(2), by: CUR.n, key: k });
    if (!th.p[k]) { th.p[k] = [{ t: -1, v: (k === "a" || k === "scale") ? 1 : v, d: 0, e: "linear" }]; if (t <= th.born) { th.p[k][0].v = v; return; } }
    const L = th.p[k]; L.push({ t, v, d: d || 0, e: e || "inout" }); L.sort((x, y) => x.t - y.t);
  }
  const kit = {
    add(id, kind, p, at, o) {
      at = Math.max(0, at || 0); o = o || {};
      if (!KINDS[kind] && !BUILT[kind]) { FAULTS.push("unknown kind " + kind + " for " + id); return id; }
      const old = T.get(id);
      if (old && old.gone > at) { kit.to(id, p, at, o.dur == null ? 0.5 : o.dur); return id; }
      const th = { id: old ? id + "~" + (order) : id, kind, born: at, gone: 1e9, p: {}, n: order++, owner: CUR, events: [], xf: [], map: null };
      if (old) { T.set(old.id + "~old" + order, old); th.id = id; }
      for (const k in p) th.p[k] = [{ t: -1, v: p[k], d: 0, e: "linear" }];
      if (!th.p.a) th.p.a = [{ t: -1, v: 1, d: 0, e: "linear" }];
      if (!th.p.scale) th.p.scale = [{ t: -1, v: 1, d: 0, e: "linear" }];
      if (!th.p.z) th.p.z = [{ t: -1, v: 0, d: 0, e: "linear" }];
      T.set(id, th);
      const how = o.how || "fade", d = o.dur == null ? 0.3 : o.dur, a = p.a == null ? 1 : p.a;
      if (how === "fade") { th.p.a = [{ t: -1, v: 0, d: 0, e: "linear" }, { t: at, v: a, d, e: "out" }]; }
      if (how === "pop") { th.p.scale = [{ t: -1, v: 0.3, d: 0, e: "linear" }, { t: at, v: p.scale == null ? 1 : p.scale, d: Math.max(d, .35), e: "back" }]; th.p.a = [{ t: -1, v: 0, d: 0, e: "linear" }, { t: at, v: a, d: .15, e: "out" }]; }
      if (how === "drop") { const y = p.y == null ? 0 : p.y; th.p.y = [{ t: -1, v: y - 160, d: 0, e: "linear" }, { t: at, v: y, d: Math.max(d, .45), e: "spring" }]; th.p.a = [{ t: -1, v: 0, d: 0, e: "linear" }, { t: at, v: a, d: .12, e: "out" }]; }
      if (how === "draw") { th.p.part = [{ t: -1, v: 0, d: 0, e: "linear" }, { t: at, v: p.part == null ? 1 : p.part, d: Math.max(d, .5), e: "inout" }]; }
      return id;
    },
    to(id, p, at, dur, e) {
      const th = T.get(id); if (!th) { FAULTS.push("to: no thing " + id); return; }
      at = Math.max(at || 0, 0);
      for (const k in p) set(th, k, p[k], at, dur == null ? 0.5 : dur, e || "inout");
    },
    remove(id, at, dur) { const th = T.get(id); if (!th) return; dur = dur == null ? 0.25 : dur; set(th, "a", 0, at, dur, "linear"); th.gone = Math.min(th.gone, at + dur); },
    has(id, at) { const th = T.get(id); return !!th && (at == null || (th.born <= at && th.gone > at)); },
    get(id, at) { const th = T.get(id); return th ? props(th, at == null ? 1e8 : at) : null; },
    ids(prefix, at) { return [...T.values()].filter(th => th.id.startsWith(prefix) && !th.id.includes("~") && (at == null ? th.gone >= 1e9 : th.born <= at && th.gone > at)).map(th => th.id); },
    fault(s) { FAULTS.push(s); },
    owner(name, n) { CUR = { n: n || 0, name }; },
    measure(text, size, font) { const c = kit._ctx; c.font = size + "px " + (font || kit.font); return c.measureText(String(text)).width; },
    t(i) { const W = kit.words; i = Math.max(0, Math.min(W.length - 1, i | 0)); return W[i].s; },
    end(i) { const W = kit.words; i = Math.max(0, Math.min(W.length - 1, i | 0)); return W[i].e; }
  };
  const font = p => `${p.weight || ""} ${p.size}px ${p.font || kit.font}`;
  const textOf = p => p.num != null ? (p.pre || "") + (p.dec ? p.num.toFixed(p.dec) : String(Math.round(p.num))) + (p.suf || "") : String(p.text == null ? "" : p.text);
  function lines(c, p) {
    const s = textOf(p); c.font = font(p);
    if (!p.maxw || c.measureText(s).width <= p.maxw) return [s];
    const out = []; let cur = "";
    for (const w of s.split(" ")) { const x = cur ? cur + " " + w : w; if (cur && c.measureText(x).width > p.maxw) { out.push(cur); cur = w; } else cur = x; }
    if (cur) out.push(cur); return out;
  }
  const paint = (c, p) => { if (p.fill) { c.fillStyle = p.fill; c.fill(); } if (p.stroke && p.lw !== 0) { c.strokeStyle = p.stroke; c.lineWidth = p.lw || 4; c.setLineDash(p.dash || []); c.stroke(); c.setLineDash([]); } };
  const BUILT = {
    rect: {
      draw(c, p) { c.beginPath(); c.roundRect(p.x, p.y, Math.max(0, p.w), Math.max(0, p.h), Math.min(p.r || 0, Math.abs(p.w) / 2, Math.abs(p.h) / 2)); paint(c, p); },
      box: p => [p.x, p.y, p.x + p.w, p.y + p.h]
    },
    circle: { draw(c, p) { c.beginPath(); c.arc(p.x, p.y, Math.max(0, p.r), 0, 7); paint(c, p); }, box: p => [p.x - p.r, p.y - p.r, p.x + p.r, p.y + p.r] },
    line: {
      draw(c, p) { const q = p.part == null ? 1 : p.part; if (q <= 0) return; c.beginPath(); c.moveTo(p.x, p.y); c.lineTo(p.x + (p.x2 - p.x) * q, p.y + (p.y2 - p.y) * q); c.strokeStyle = p.color || p.stroke; c.lineWidth = p.lw || 6; c.lineCap = "round"; c.setLineDash(p.dash || []); c.stroke(); c.setLineDash([]); },
      box: p => [Math.min(p.x, p.x2), Math.min(p.y, p.y2), Math.max(p.x, p.x2), Math.max(p.y, p.y2)]
    },
    poly: {
      draw(c, p) {
        const P = p.pts || []; const q = p.part == null ? 1 : p.part; if (P.length < 2 || q <= 0) return; c.beginPath(); c.moveTo(P[0][0], P[0][1]);
        const n = (P.length - 1) * q; for (let i = 1; i <= Math.floor(n); i++) c.lineTo(P[i][0], P[i][1]);
        const k = Math.floor(n); if (k < P.length - 1 && n > k) c.lineTo(P[k][0] + (P[k + 1][0] - P[k][0]) * (n - k), P[k][1] + (P[k + 1][1] - P[k][1]) * (n - k));
        if (q >= 1 && !p.open) c.closePath(); c.lineJoin = "round"; paint(c, p);
      },
      box: p => { const P = p.pts || [[0, 0]]; return [Math.min(...P.map(q => q[0])), Math.min(...P.map(q => q[1])), Math.max(...P.map(q => q[0])), Math.max(...P.map(q => q[1]))]; }
    },
    text: {
      draw(c, p) {
        const L = lines(c, p); c.textAlign = p.align || "center"; c.textBaseline = "middle"; c.lineJoin = "round"; const lh = p.size * 1.08;
        L.forEach((s, i) => { const y = p.y + (i - (L.length - 1) / 2) * lh; if (p.outline) { c.strokeStyle = p.outline; c.lineWidth = p.olw || p.size * 0.16; c.strokeText(s, p.x, y); } c.fillStyle = p.color || "#ffffff"; c.fillText(s, p.x, y); });
        if (p.strike > 0) { const b = BUILT.text.box(p, c); c.beginPath(); c.moveTo(b[0] - 10, b[3] - (b[3] - b[1]) * .25); c.lineTo(b[0] - 10 + (b[2] - b[0] + 20) * p.strike, b[1] + (b[3] - b[1]) * .25); c.strokeStyle = p.strikeColor || p.color; c.lineWidth = p.size * .09; c.stroke(); }
      },
      box(p, c) {
        const L = lines(c, p); c.font = font(p); const w = Math.max(...L.map(s => c.measureText(s).width)), h = p.size * (0.74 + 1.08 * (L.length - 1));
        const al = p.align || "center", x0 = al === "center" ? p.x - w / 2 : al === "right" ? p.x - w : p.x; return [x0, p.y - h / 2, x0 + w, p.y + h / 2];
      }
    },
    group: { draw() { }, box: p => [0, 0, 0, 0] },
    shapes: {
      draw(c, p) {
        const L = shapesAt(p), m = p.recolor || {}, col = n => { const h = (p.pal && p.pal[n]) || n; return m[String(h).toLowerCase()] || h; };
        const k = p.size / 1000; c.translate(p.x, p.y); c.scale(k, k); const base = c.globalAlpha;
        for (const q of L) {
          const [type, a, colour, alpha, turn] = q; c.save(); c.globalAlpha = base * alpha; c.fillStyle = c.strokeStyle = col(colour);
          if (type === "r") { const [x, y, w, h, rd] = a; c.translate(x, y); c.rotate(turn * Math.PI / 180); c.beginPath(); c.roundRect(-w / 2, -h / 2, w, h, Math.max(0, Math.min(rd, w / 2, h / 2))); c.fill(); }
          if (type === "c") { c.beginPath(); c.arc(a[0], a[1], Math.max(0, a[2]), 0, 7); c.fill(); }
          if (type === "p") { c.beginPath(); a.forEach((v, i) => i ? c.lineTo(v[0], v[1]) : c.moveTo(v[0], v[1])); c.closePath(); c.fill(); }
          if (type === "l") { c.lineWidth = a[4]; c.lineCap = "round"; c.beginPath(); c.moveTo(a[0], a[1]); c.lineTo(a[2], a[3]); c.stroke(); }
          if (type === "o") { const [x, y, rx, ry, th, start, part] = a; c.lineWidth = th; c.beginPath(); c.ellipse(x, y, rx, ry, turn * Math.PI / 180, start * Math.PI / 180, (start + 360 * part) * Math.PI / 180); c.stroke(); }
          if (type === "t") { c.translate(a[1], a[2]); c.rotate(turn * Math.PI / 180); c.font = a[3] + "px Impact"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(a[0], 0, 0); }
          c.restore();
        }
      },
      box(p) {
        let X0 = 1e9, Y0 = 1e9, X1 = -1e9, Y1 = -1e9; const add = (x, y) => { X0 = Math.min(X0, x); Y0 = Math.min(Y0, y); X1 = Math.max(X1, x); Y1 = Math.max(Y1, y); };
        for (const [type, a, , alpha] of shapesAt(p)) {
          if (alpha < 0.3) continue;
          if (type === "r") { add(a[0] - a[2] / 2, a[1] - a[3] / 2); add(a[0] + a[2] / 2, a[1] + a[3] / 2); }
          if (type === "c") { add(a[0] - a[2], a[1] - a[2]); add(a[0] + a[2], a[1] + a[2]); }
          if (type === "p") a.forEach(v => add(v[0], v[1]));
          if (type === "l") { add(a[0], a[1]); add(a[2], a[3]); }
          if (type === "o") { add(a[0] - a[2], a[1] - a[3]); add(a[0] + a[2], a[1] + a[3]); }
          if (type === "t") { add(a[1] - a[3], a[2] - a[3] / 2); add(a[1] + a[3], a[2] + a[3] / 2); }
        }
        const k = p.size / 1000; return X0 > X1 ? [p.x, p.y, p.x, p.y] : [p.x + X0 * k, p.y + Y0 * k, p.x + X1 * k, p.y + Y1 * k];
      }
    }
  };
  function shapesAt(p) { const F = (kit.assets.drawings || {})[p.set]; if (!F) return []; return F[Math.max(0, Math.min(F.length - 1, Math.round(p.s || 0)))]; }
  function colours(p, th) {
    const seen = new Set(), walk = v => { if (typeof v === "string") { if (hex(v)) seen.add(v.toLowerCase()); } else if (Array.isArray(v)) { if (v.length < 80) v.forEach(walk); } else if (v && typeof v === "object") for (const k in v) if (k !== "recolor" && k !== "data") walk(v[k]); };
    walk(p);
    if (th.kind === "shapes") for (const [, , n, alpha] of shapesAt(p)) { const h = (p.pal && p.pal[n]) || n, m = p.recolor || {}; if (alpha > 0.3) seen.add(String(m[String(h).toLowerCase()] || h).toLowerCase()); }
    return [...seen].slice(0, 80);
  }
  function recolour(v, map, key) {
    if (typeof v === "string") return map[v.toLowerCase()] || v;
    if (Array.isArray(v)) return v.length && typeof v[0] === "number" ? v : v.map(x => recolour(x, map));
    if (v && typeof v === "object" && key !== "data") { const o = {}; for (const k in v) o[k] = recolour(v[k], map, k); if (key === undefined) o.recolor = map; return o; }
    return v;
  }
  // what a note did to a thing's place at this second: {k, cx, cy, dx, dy, a}
  function xform(th, t) {
    if (!th.xf.length) return null;
    let r = { k: 1, cx: 0, cy: 0, dx: 0, dy: 0, a: 1 };
    for (const x of th.xf) {
      if (x.op === "scale") { r.k = x.k; r.cx = x.cx; r.cy = x.cy; }
      if (x.op === "shift") { r.dx += x.dx; r.dy += x.dy; }
      if (x.op === "enter") {
        const q = Math.max(0, Math.min(1, (t - x.at) / x.dur)), m = 1 - ease[x.ease || "out"](q);
        r.dx += m * x.dx; r.dy += m * x.dy; r.a *= t < x.at ? 0 : Math.min(1, q * 4);
      }
    }
    return r;
  }
  function visible(t) {
    const out = [];
    for (const th of T.values()) { if (t < th.born || t > th.gone) continue; const p = props(th, t); if (p.a <= 0.01) continue; out.push({ th, p }); }
    for (const v of out) {                       // a thing pinned to another: its place comes from the parent at this moment
      if (v.th.map) v.p = recolour(v.p, v.th.map);
      if (!v.p.pin) continue; const [pid, pt] = v.p.pin, par = T.get(pid); if (!par) continue; const pp = props(par, t), K = KINDS[par.kind];
      const xy = K && K.project ? K.project(pp, pt) : [pp.x || 0, pp.y || 0]; if (!xy) { v.p.a = 0; continue; }
      v.p.x = xy[0] + (v.p.dx || 0); v.p.y = xy[1] + (v.p.dy || 0);
    }
    for (const v of out) { const x = xform(v.th, t); if (x && x.a < 1) v.p.a *= x.a; }
    out.sort((a, b) => (a.p.z - b.p.z) || (a.th.n - b.th.n)); return out.filter(v => v.p.a > 0.01);
  }
  const boxOf = (c, th, p, t) => {
    const K = KINDS[th.kind] || BUILT[th.kind]; let b = K.box ? K.box(p, c) : [0, 0, 0, 0];
    if (p.scale !== 1) { const cx = (b[0] + b[2]) / 2, cy = (b[1] + b[3]) / 2; b = [cx + (b[0] - cx) * p.scale, cy + (b[1] - cy) * p.scale, cx + (b[2] - cx) * p.scale, cy + (b[3] - cy) * p.scale]; }
    const x = t == null ? null : xform(th, t);
    if (x) b = [x.cx + (b[0] - x.cx) * x.k + x.dx, x.cy + (b[1] - x.cy) * x.k + x.dy, x.cx + (b[2] - x.cx) * x.k + x.dx, x.cy + (b[3] - x.cy) * x.k + x.dy];
    return b;
  };
  function frame(c, t) {
    c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.scale(c.canvas.width / kit.W, c.canvas.height / kit.H);
    c.fillStyle = kit.look.ground || "#101014"; c.fillRect(0, 0, kit.W, kit.H);
    for (const { th, p } of visible(t)) {
      const K = KINDS[th.kind] || BUILT[th.kind]; c.save();
      try {
        const x = xform(th, t); if (x) { c.translate(x.dx, x.dy); if (x.k !== 1) { c.translate(x.cx, x.cy); c.scale(x.k, x.k); c.translate(-x.cx, -x.cy); } }
        c.globalAlpha = Math.min(1, p.a);
        if (p.scale !== 1 || p.rot) { const b = K.box ? K.box(p, c) : [0, 0, kit.W, kit.H], cx = (b[0] + b[2]) / 2, cy = (b[1] + b[3]) / 2; c.translate(cx, cy); if (p.rot) c.rotate(p.rot * Math.PI / 180); c.scale(p.scale, p.scale); c.translate(-cx, -cy); }
        if (p.clip) { c.beginPath(); c.rect(p.clip[0], p.clip[1], p.clip[2], p.clip[3]); c.clip(); }
        K.draw(c, p, kit);
      } catch (e) { const m = th.kind + " " + th.id + ": " + e.message; if (!FAULTS.includes(m)) FAULTS.push(m); }
      c.restore();
    }
    c.restore();
  }
  function trace(c, t) {
    frame(c, t);
    const words = [], things = [];
    for (const { th, p } of visible(t)) {
      let b; try { b = boxOf(c, th, p, t); } catch (e) { continue; }
      b = b.map(Math.round);
      if (th.kind === "text" && textOf(p).trim()) words.push({ id: th.id, col: colours(p, th), txt: textOf(p), b, a: +p.a.toFixed(2), size: Math.round(p.size * p.scale * ((xform(th, t) || { k: 1 }).k)), color: p.color, tag: p.tag || "" });
      else things.push({ id: th.id, kind: th.kind, b, a: +p.a.toFixed(2), col: colours(p, th), sig: th.kind + JSON.stringify(p, (k, v) => typeof v === "number" ? Math.round(v / 3) : k === "data" ? undefined : v).slice(0, 400), tag: p.tag || "" });
    }
    return { t, words, things };
  }
  function start(data, canvas) {
    const c = canvas.getContext("2d"); kit._ctx = c;
    Object.assign(kit, { W: data.frame[0], H: data.frame[1], look: data.look, font: data.font, words: data.words, facts: data.facts, head: data.head, assets: data.assets, rows: data.rows, calls: data.calls, length: data.length });
    const run = (name, fn, call) => { CUR = call ? { n: call.n, name: call.name } : { n: 0, name: "always" }; try { fn(call, kit); } catch (e) { FAULTS.push(name + ": " + e.message + " @ " + String(e.stack).split("\n")[1]); } };
    for (const fn of PIECES.always) run("always", (x, k) => fn(k), null);
    for (const call of data.calls) { if (!PIECES[call.name]) { FAULTS.push("no piece for " + call.name); continue; } run(call.n + " " + call.name, PIECES[call.name], call); }
    for (const f of data.fixes || []) { try { applyFix(f); } catch (e) { FAULTS.push("fix " + f.op + ": " + e.message); } }
    window.__rows = () => [...T.values()].map(th => {
      const end = Math.min(th.gone, data.length), times = []; for (let t = th.born; t <= end + 1e-6; t += 0.25) times.push(t); times.push(Math.max(th.born, end - 0.3));
      let box = null, mid = null, texts = [], cols = new Set(), size = 0, seen = 0, first = null, last = null; const parts = new Map();
      for (const t of times) {
        const v = visible(t).find(x => x.th === th); if (!v) continue;
        let b; try { b = boxOf(c, th, v.p, t); } catch (e) { continue; }
        if (first == null) first = t; last = t; seen++;
        const K = KINDS[th.kind]; if (K && K.parts) for (const q of K.parts(v.p, kit)) { const e = parts.get(q.key) || parts.set(q.key, { key: q.key, name: q.name, colour: q.colour, from: t, to: t }).get(q.key); e.to = t; }
        box = box ? [Math.min(box[0], b[0]), Math.min(box[1], b[1]), Math.max(box[2], b[2]), Math.max(box[3], b[3])] : b.slice();
        if (!mid && t >= th.born + Math.min(1.2, (end - th.born) / 2)) mid = b;
        if (th.kind === "text") { const s = textOf(v.p); if (s.trim() && texts[texts.length - 1] !== s) texts.push(s); size = Math.max(size, v.p.size * v.p.scale); }
        for (const x of colours(v.p, th)) cols.add(x);
      }
      if (!seen) return null;
      return { id: th.id, kind: th.kind, owner: th.owner, born: +th.born.toFixed(2), gone: +end.toFixed(2), first, last, box: box.map(Math.round), mid: (mid || box).map(Math.round), texts, colours: [...cols], size: Math.round(size), events: th.events.slice(0, 40), order: th.n, parts: [...parts.values()] };
    }).filter(Boolean);
    window.__frame = t => frame(c, t); window.__trace = t => trace(c, t); window.__faults = () => FAULTS;
  }
  function applyFix(f) {
    if (f.op === "ground") { kit.look = Object.assign({}, kit.look, { ground: f.colour }); return; }
    if (f.op === "add") { CUR = { n: -1, name: "note" }; kit.add(f.id, f.kind, f.props, f.at, { how: f.how || "fade" }); for (const k of f.keys || []) kit.to(f.id, k.p, k.t, k.d, "inout"); if (f.gone < kit.length) kit.remove(f.id, f.gone - 0.2, 0.2); return; }
    for (const id of f.ids) {
      for (const th of [...T.values()].filter(x => x.id === id)) {
        if (f.op === "scale" || f.op === "shift" || f.op === "enter") th.xf.push(f);
        if (f.op === "recolor") th.map = Object.assign({}, th.map, f.map);
        if (f.op === "warp") (th.warp = th.warp || []).push(f);
        if (f.op === "hide") th.born = th.gone = 1e9;
        if (f.op === "until") { const a = th.p.a; th.p.a = a.filter(s => !(s.v === 0 && s.t >= th.gone - 0.6)); th.gone = f.t; }
        if (f.op === "prop") for (const s of th.p[f.key] || []) s.v = f.colour;
        if (f.op === "text") for (const s of th.p.text || []) s.v = String(s.v).split(new RegExp(f.old.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"), "i")).join(f.text);
        if (f.op === "time") {
          if (f.at == null) { const b = th.born; th.born = Math.max(0, b + f.dt); for (const k in th.p) for (const s of th.p[k]) if (s.t >= 0 && s.t < b + 0.9) s.t = Math.max(0, s.t + f.dt); }
          else for (const k in th.p) { for (const s of th.p[k]) if (s.t >= 0 && Math.abs(s.t - f.at) < 0.3) s.t = Math.max(th.born, s.t + f.dt); th.p[k].sort((a, b) => a.t - b.t); }
        }
        if (f.op === "stretch") for (const k in th.p) { const L = th.p[k]; L.forEach((s, i) => { if (s.d > 0) { s.d = s.d * f.f; const n = L[i + 1]; if (n && s.t + s.d > n.t && f.f > 1) s.d = Math.max(0.05, n.t - s.t); } }); }
        if (f.op === "ease") for (const k in th.p) for (const s of th.p[k]) if (f.from.includes(s.e) && s.d > 0) s.e = f.to;
      }
    }
  }
  return { start, kit };
})();
