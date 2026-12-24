// THE FLOOR's page: one table of things with a timeline. Pieces only SCHEDULE; this draws, moves and traces.
// DESIGN (given by the piece file): PIECES[name](call, kit), PIECES.always[...], KINDS[name] = {draw(ctx,p,kit), box(p,ctx)->[x0,y0,x1,y1], project(p,pt)->[x,y]}
"use strict";
var PIECES = { always: [] }, KINDS = {};
var FLOOR = (function () {
  const T = new Map(); let order = 0; const FAULTS = [];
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
  const props = (th, t) => { const p = {}; for (const k in th.p) p[k] = value(th.p[k], t); return p; };
  function set(th, k, v, t, d, e) {
    if (!th.p[k]) { th.p[k] = [{ t: -1, v: (k === "a" || k === "scale") ? 1 : v, d: 0, e: "linear" }]; if (t <= th.born) { th.p[k][0].v = v; return; } }
    const L = th.p[k]; L.push({ t, v, d: d || 0, e: e || "inout" }); L.sort((x, y) => x.t - y.t);
  }
  const kit = {
    add(id, kind, p, at, o) {
      at = Math.max(0, at || 0); o = o || {};
      if (!KINDS[kind] && !BUILT[kind]) { FAULTS.push("unknown kind " + kind + " for " + id); return id; }
      const old = T.get(id);
      if (old && old.gone > at) { kit.to(id, p, at, o.dur == null ? 0.5 : o.dur); return id; }
      const th = { id: old ? id + "~" + (order) : id, kind, born: at, gone: 1e9, p: {}, n: order++ };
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
    group: { draw() { }, box: p => [0, 0, 0, 0] }
  };
  function visible(t) {
    const out = [];
    for (const th of T.values()) { if (t < th.born || t > th.gone) continue; const p = props(th, t); if (p.a <= 0.01) continue; out.push({ th, p }); }
    for (const v of out) {                       // a thing pinned to another: its place comes from the parent at this moment
      if (!v.p.pin) continue; const [pid, pt] = v.p.pin, par = T.get(pid); if (!par) continue; const pp = props(par, t), K = KINDS[par.kind];
      const xy = K && K.project ? K.project(pp, pt) : [pp.x || 0, pp.y || 0]; if (!xy) { v.p.a = 0; continue; }
      v.p.x = xy[0] + (v.p.dx || 0); v.p.y = xy[1] + (v.p.dy || 0);
    }
    out.sort((a, b) => (a.p.z - b.p.z) || (a.th.n - b.th.n)); return out.filter(v => v.p.a > 0.01);
  }
  const boxOf = (c, th, p) => {
    const K = KINDS[th.kind] || BUILT[th.kind]; let b = K.box ? K.box(p, c) : [0, 0, 0, 0];
    if (p.scale !== 1) { const cx = (b[0] + b[2]) / 2, cy = (b[1] + b[3]) / 2; b = [cx + (b[0] - cx) * p.scale, cy + (b[1] - cy) * p.scale, cx + (b[2] - cx) * p.scale, cy + (b[3] - cy) * p.scale]; }
    return b;
  };
  function frame(c, t) {
    c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.scale(c.canvas.width / kit.W, c.canvas.height / kit.H);
    c.fillStyle = kit.look.ground || "#101014"; c.fillRect(0, 0, kit.W, kit.H);
    for (const { th, p } of visible(t)) {
      const K = KINDS[th.kind] || BUILT[th.kind]; c.save();
      try {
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
      let b; try { b = boxOf(c, th, p); } catch (e) { continue; }
      b = b.map(Math.round);
      if (th.kind === "text" && textOf(p).trim()) words.push({ id: th.id, txt: textOf(p), b, a: +p.a.toFixed(2), size: Math.round(p.size * p.scale), color: p.color, tag: p.tag || "" });
      else things.push({ id: th.id, kind: th.kind, b, a: +p.a.toFixed(2), sig: th.kind + JSON.stringify(p, (k, v) => typeof v === "number" ? Math.round(v / 3) : k === "data" ? undefined : v).slice(0, 400), tag: p.tag || "" });
    }
    return { t, words, things };
  }
  function start(data, canvas) {
    const c = canvas.getContext("2d"); kit._ctx = c;
    Object.assign(kit, { W: data.frame[0], H: data.frame[1], look: data.look, font: data.font, words: data.words, facts: data.facts, head: data.head, assets: data.assets, rows: data.rows, calls: data.calls, length: data.length });
    const run = (name, fn, call) => { try { fn(call, kit); } catch (e) { FAULTS.push(name + ": " + e.message + " @ " + String(e.stack).split("\n")[1]); } };
    for (const fn of PIECES.always) run("always", (x, k) => fn(k), null);
    for (const call of data.calls) { if (!PIECES[call.name]) { FAULTS.push("no piece for " + call.name); continue; } run(call.n + " " + call.name, PIECES[call.name], call); }
    window.__frame = t => frame(c, t); window.__trace = t => trace(c, t); window.__faults = () => FAULTS;
  }
  return { start, kit };
})();
