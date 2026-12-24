KINDS["thing"] = (function(){
  const names = ["plain", "priced", "spent", "verdict"];
  const EDGE = 16, TILT = 0.05;
  // half width, top and bottom at rest, highest point in any state (drawing units)
  const DIMS = {
    cup: { hw: 31, top: -52, bot: 46, all: -52 },
    car: { hw: 50, top: -40, bot: 38, all: -48 },
    box: { hw: 46, top: -35, bot: 46, all: -65 },
    phone: { hw: 27, top: -50, bot: 48, all: -50 },
    dumbbell: { hw: 49, top: -46, bot: 46, all: -46 },
    bag: { hw: 45, top: -44, bot: 46, all: -44 }
  };
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ramp = (s, a, b) => clamp((s - a) / (b - a), 0, 1);
  const ease = v => v * v * (3 - 2 * v);
  const lerp = (a, b, v) => a + (b - a) * v;
  const rgb = hex => { let h = String(hex).replace("#", ""); if (h.length === 3) h = h.replace(/./g, "$&$&"); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)); };
  const mix = (a, b, v) => { const x = rgb(a), y = rgb(b); return "#" + x.map((n, i) => Math.round(lerp(n, y[i], v)).toString(16).padStart(2, "0")).join(""); };
  const em = text => Array.from(text).reduce((n, ch) => n + (/[mwMW@%]/.test(ch) ? 0.95 : /[ilIj.,:;'!| ]/.test(ch) ? 0.34 : /[A-Z]/.test(ch) ? 0.76 : 0.63), 0);
  const wrap = (text, max, room, high) => {
    const words = String(text == null ? "" : text).split(/\s+/).filter(Boolean);
    let z = Math.max(40, Math.round(max)), lines;
    for (;;) {
      lines = [];
      for (const word of words) {
        const last = lines.length - 1, joined = last >= 0 ? lines[last] + " " + word : word;
        if (last >= 0 && em(joined) * z <= room) lines[last] = joined; else lines.push(word);
      }
      if (z <= 40 || (lines.every(t => em(t) * z <= room) && lines.length * z * 1.1 <= high)) break;
      z = Math.max(40, z - 2);
    }
    return { lines, z, wide: Math.max(0, ...lines.map(t => em(t) * z)), high: lines.length * z * 1.1 };
  };
  const oneLine = (text, max, room, high) => {
    const line = String(text == null ? "" : text).split(/\s+/).filter(Boolean).join(" ");
    const z = Math.floor(Math.min(max, room / Math.max(0.1, em(line))));
    if (line && z >= 40) return { lines: [line], z, wide: em(line) * z, high: z * 1.1 };
    return wrap(line, max, room, high);
  };
  const write = (c, f, x, y) => {
    c.font = "bold " + f.z + "px Arial"; c.textAlign = "center"; c.textBaseline = "middle";
    f.lines.forEach((t, i) => c.fillText(t, x, y + (i - (f.lines.length - 1) / 2) * f.z * 1.1));
  };
  const rr = (x, y, w, h, r) => {
    r = Math.max(0, Math.min(r, w / 2, h / 2));
    const out = [];
    [[x + w - r, y + r, -1], [x + w - r, y + h - r, 0], [x + r, y + h - r, 1], [x + r, y + r, 2]].forEach(k => {
      for (let i = 0; i <= 5; i++) {
        const a = (k[2] + i / 5) * Math.PI / 2;
        out.push([k[0] + r * Math.cos(a), k[1] + r * Math.sin(a)]);
      }
    });
    return out;
  };
  const oval = (x, y, rx, ry) => Array.from({ length: 28 }, (_, i) => [x + rx * Math.cos(i / 28 * Math.PI * 2), y + ry * Math.sin(i / 28 * Math.PI * 2)]);
  const spin = (pts, ox, oy, a) => pts.map(q => [ox + (q[0] - ox) * Math.cos(a) - (q[1] - oy) * Math.sin(a), oy + (q[0] - ox) * Math.sin(a) + (q[1] - oy) * Math.cos(a)]);
  const move = (pts, dx, dy) => pts.map(q => [q[0] + dx, q[1] + dy]);

  const shapes = (kind, d, t, col) => {
    const out = [];
    const add = (pts, fill, o) => out.push(Object.assign({ pts, fill, edge: true, a: 1, sw: 0 }, o || {}));
    const flat = { edge: false };
    let tie = [34, -6];
    if (kind === "cup") {
      const half = y => lerp(29, 21, (y + 30) / 76);
      add([[-29, -30], [29, -30], [21, 46], [-21, 46]], col.second);
      add([[-half(-20) + 5, -20], [half(-20) - 5, -20], [half(38) - 5, 38], [-half(38) + 5, 38]], col.paper, flat);
      const level = 0.9 * (1 - d);
      if (level > 0.005) {
        const y = 38 - 58 * level;
        add([[-half(y) + 5, y], [half(y) - 5, y], [half(38) - 5, 38], [-half(38) + 5, 38]], mix(col.accent, col.ink, 0.55), flat);
      }
      add(rr(-31, -34, 62, 7, 3), col.paper);
      const lid = 1 - ramp(d, 0, 0.6);
      if (lid > 0) {
        add(move(rr(-31, -39, 62, 8, 3), 0, -6 * (1 - lid)), col.accent, { a: lid });
        add(move(rr(-23, -45, 46, 8, 3), 0, -6 * (1 - lid)), col.accent, { a: lid });
        for (const x of [-10, 10]) {
          const pts = [];
          for (let j = 0; j <= 8; j++) pts.push([x + Math.sin(j * 0.8 - t * 2.5 + x) * 2, -48 - j * 0.5 + 1]);
          add(pts, col.paper, { edge: false, sw: 2.4, a: lid });
        }
      }
      tie = [27, -24];
    } else if (kind === "car") {
      const tilt = q => spin(q, -29, 24, 0.08 * d);
      add(tilt([[-48, 22], [-48, -34], [-42, -40], [8, -40], [24, -12], [47, lerp(-7, -3, d)], [50, lerp(-1, 1, d)], [50, 22]]), col.accent);
      add(tilt([[27, -4], [27, -12], [33, -12], [33, -16], [41, -16], [41, -11], [46, -11], [46, -3]]), col.ink, { a: ramp(d, 0, 0.2) });
      add(tilt(spin([[24, -12], [47, -7], [50, -1], [50, 1], [25, -6]], 24, -10, -0.8 * d)), col.accent);
      add(tilt([[-41, -33], [-19, -33], [-19, -13], [-41, -13]]), col.third, flat);
      add(tilt([[-12, -33], [4, -33], [16, -13], [-12, -13]]), col.third, flat);
      add(tilt(rr(-8, -4, 11, 4, 2)), col.paper, flat);
      for (const w of [[-29, 24, 14, 14], [28, 24 + 3 * d, 14 + d, 14 - 3 * d]]) {
        add(oval(w[0], w[1], w[2], w[3]), col.ink);
        add(oval(w[0], w[1], w[2] * 0.45, w[3] * 0.45), col.paper, flat);
      }
      if (d > 0) for (let i = 0; i < 3; i++) {
        const v = (((t * 0.22 + i / 3) % 1) + 1) % 1, r = (3 + 3 * v) * d;
        add(oval(35 + Math.sin(v * 5 + i) * 3 + v * 4, -20 - v * 22, r, r), col.paper, { edge: false, a: d * Math.min(1, v * 6, (1 - v) * 2.5) });
      }
      tie = [46, 8];
    } else if (kind === "phone") {
      add(rr(-27, -50, 54, 98, 9), col.second);
      add(rr(-22, -41, 44, 80, 4), mix(col.third, col.ink, d), flat);
      add(rr(-8, -47, 16, 3, 1.5), col.ink, flat);
      const a = 1 - ramp(d, 0.75, 1);
      if (a > 0) {
        add(rr(-4, -23, 8, 6, 1), col.paper, { edge: false, a });
        add(rr(-12, -19, 24, 38, 3), col.paper, { edge: false, a });
        add(rr(-9, -16, 18, 32, 1), col.ink, { edge: false, a });
        const fill = 30 * (1 - ramp(d, 0, 0.75));
        if (fill > 0.2) add(rr(-8, 15 - fill, 16, fill, 1), col.accent, { edge: false, a });
      }
      tie = [25, -26];
    } else if (kind === "dumbbell") {
      const grey = v => mix(v, "#77777a", 0.85 * d);
      const bob = q => move(q, 0, Math.sin(t * 2.2) * 2 * (1 - d));
      add(bob(rr(-32, -7, 64, 14, 3)), grey(col.third));
      for (const m of [-1, 1]) {
        add(bob(rr(m * 32 - 7, -44, 14, 88, 5)), grey(col.accent));
        add(bob(rr(m * 44 - 5, -31, 10, 62, 4)), grey(col.second));
      }
      tie = [45, -20];
    } else if (kind === "bag") {
      const top = -18 + 14 * d;
      add([[-34, top], [34, top + 4 * d], [40 + 5 * d, 46], [-40 - 5 * d, 46]], col.accent);
      add([[-34, top], [34, top + 4 * d], [34.6, top + 8 + 4 * d], [-34.6, top + 8]], col.second, flat);
      const arc = [];
      for (let i = 0; i <= 16; i++) {
        const a = Math.PI + i / 16 * Math.PI;
        arc.push([18 * Math.cos(a), top + 3 + 29 * Math.sin(a)]);
      }
      add(spin(arc, -18, top + 3, 1.05 * d), col.third, { sw: 5 });
      if (d > 0) add([[7, top + 2], [14, top + 3], [10, top + 16], [17, top + 22], [8, top + 38], [10, top + 24], [3, top + 18]], col.ink, { edge: false, a: d });
      tie = [33, 4];
    } else {
      if (d > 0) add([[-34, -27], [34, -27], [27, -39], [-27, -39]], col.ink, { a: ramp(d, 0, 0.4) });
      add(rr(-34, -28, 68, 74, 3), col.third);
      add(rr(-7, -28, 14, 26, 1), col.second, { edge: false, a: 1 - d });
      add(rr(-26, 22, 28, 13, 2), col.paper, flat);
      for (const m of [-1, 1]) {
        add(spin(rr(m < 0 ? -34 : 0, -35, 34, 8, 1), m * 34, -30, m * 1.75 * d), mix(col.third, col.paper, 0.2));
      }
      tie = [32, 0];
    }
    return { out, tie };
  };

  const geo = p => {
    const w = p.w, h = p.h, T = p.y - h / 2, s = clamp(p.s, 0, 3), t = p.t || 0;
    const key = String(p.kind || "").toLowerCase();
    const kind = Object.prototype.hasOwnProperty.call(DIMS, key) ? key : "box";
    const D = DIMS[kind];
    const u0 = Math.min((w - 2 * EDGE - 8) / (2 * D.hw), h * 0.7 / (D.bot - D.top));
    const u1 = Math.min(w * 0.7 / 100, h * 0.54 / (D.bot - D.all));
    const settle = ease(ramp(s, 0, 0.5)), rise = ease(ramp(s, 2.05, 2.45));
    const u = lerp(u0, u1, settle);
    const cx = p.x - w * 0.08 * settle;
    const cy0 = p.y - (D.top + D.bot) / 2 * u0;
    const cy1 = T + h * lerp(0.45, 0.5, rise) - (D.all + D.bot) / 2 * u1;
    const cy = lerp(cy0, cy1, settle);
    const thing = shapes(kind, ease(ramp(s, 1.15, 1.95)), t, p.col);
    const px = q => [cx + q[0] * u, cy + q[1] * u];
    const list = thing.out.filter(o => o.a > 0.001).map(o => Object.assign({}, o, { pts: o.pts.map(px), sw: o.sw * u }));

    const price = oneLine(p.price, Math.min(84, h * 0.075), w * 0.5 - 44, h * 0.2);
    const tw = Math.min(w * 0.8, Math.max(w * 0.36, price.wide + 44));
    const th = Math.max(h * 0.17, price.high + 86);
    const L = h * 0.07, ty = Math.min(T + h * 0.4, T + h * 0.72 - th);
    const tx = p.x + w / 2 - tw / 2 - 22 - 0.16 * (L + th);
    const come = ramp(s, 0.15, 0.95), go = ease(ramp(s, 2.05, 2.45));
    const e = ease(come);
    // one line swings; several lines stay level so they never cross
    const level = price.lines.length > 1;
    const swing = level ? 0 : 1.05 * (1 - e) - 0.14 * Math.sin(come * Math.PI) + Math.sin(t * 1.8) * 0.018 * e + 0.45 * go;
    const lift = -h * 0.08 * go - (level ? h * 0.12 * (1 - e) : 0);
    const turn = pts => move(spin(pts, tx, ty - L, swing), 0, lift);
    const x0 = tx - tw / 2, x1 = tx + tw / 2;
    const shape = turn([[x0 + 44, ty], [x1 - 44, ty], [x1, ty + 46], [x1, ty + th], [x0, ty + th], [x0, ty + 46]]);
    const hole = turn([[tx, ty + 28]])[0];
    const start = px(thing.tie);
    const tag = { a: ramp(come, 0, 0.35) * (1 - go), pts: shape, hole, start, mid: [(start[0] + hole[0]) / 2 + 20, Math.min(start[1], hole[1]) - 20], f: price, x: tx, y: ty + 46 + (th - 46) / 2, pivot: [tx, ty - L], swing, lift };

    const words = ramp(s, 0.45, 0.95);
    const day = { f: wrap(p.day, Math.min(80, h * 0.072), w * 0.92, h * 0.13), x: p.x, y: T + h * 0.095, a: words };
    const note = { f: wrap(p.note, Math.min(70, h * 0.063), w * 0.92, h * 0.12), x: p.x, y: T + h * 0.91, a: words * (1 - ramp(s, 2.1, 2.45)) };

    // the verdict sign stays in the lower third
    const v = ramp(s, 2.46, 2.96);
    const vf = wrap(p.verdict, Math.min(124, h * 0.11), w * 0.82 - 80, h * 0.14);
    const bw = Math.min(w * 0.82, vf.wide + 90), bh = vf.high + 44;
    const reach = ((bh / 2 + EDGE) + (bw / 2 + EDGE) * Math.sin(TILT)) * 1.1;
    const banner = { f: vf, w: bw, h: bh, x: p.x, y: Math.min(T + h - reach - 2, T + h * 0.69 + reach), k: 1 + 0.1 * (1 - ease(v)), a: vf.lines.length ? ramp(v, 0, 0.55) : 0 };
    return { s, u, cx, cy, list, tag, day, note, banner };
  };

  const trace = (c, pts, open) => {
    c.beginPath();
    pts.forEach((q, i) => i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]));
    if (!open) c.closePath();
  };
  const bannerPts = b => {
    const hw = (b.w / 2 + EDGE) * b.k, hh = (b.h / 2 + EDGE) * b.k;
    return spin([[b.x - hw, b.y - hh], [b.x + hw, b.y - hh], [b.x + hw, b.y + hh], [b.x - hw, b.y + hh]], b.x, b.y, -TILT);
  };

  return {
    draw(c, p) {
      const g = geo(p), col = p.col;
      c.save();
      c.setLineDash([]); c.lineJoin = "round"; c.lineCap = "round";

      for (const o of g.list) {
        if (!o.edge) continue;
        c.save(); c.globalAlpha *= o.a;
        c.strokeStyle = col.paper; c.lineWidth = o.sw + 2 * EDGE;
        trace(c, o.pts, o.sw > 0); c.stroke();
        c.restore();
      }
      for (const o of g.list) {
        c.save(); c.globalAlpha *= o.a;
        trace(c, o.pts, o.sw > 0);
        if (o.sw > 0) { c.strokeStyle = o.fill; c.lineWidth = o.sw; c.stroke(); }
        else { c.fillStyle = o.fill; c.fill(); }
        c.restore();
      }

      for (const f of [[g.day, col.accent], [g.note, col.paper]]) {
        const d = f[0];
        if (d.a <= 0 || !d.f.lines.length) continue;
        c.save(); c.globalAlpha *= d.a;
        c.fillStyle = f[1]; write(c, d.f, d.x, d.y);
        c.restore();
      }

      const tg = g.tag;
      if (tg.a > 0) {
        c.save(); c.globalAlpha *= tg.a;
        c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE; trace(c, tg.pts); c.stroke();
        c.fillStyle = col.paper; trace(c, tg.pts); c.fill();
        c.fillStyle = col.ink; c.beginPath(); c.arc(tg.hole[0], tg.hole[1], 12, 0, Math.PI * 2); c.fill();
        c.strokeStyle = col.accent; c.lineWidth = 8;
        c.beginPath(); c.moveTo(tg.start[0], tg.start[1]); c.quadraticCurveTo(tg.mid[0], tg.mid[1], tg.hole[0], tg.hole[1]); c.stroke();
        c.translate(0, tg.lift);
        c.translate(tg.pivot[0], tg.pivot[1]); c.rotate(tg.swing); c.translate(-tg.pivot[0], -tg.pivot[1]);
        c.fillStyle = col.ink; write(c, tg.f, tg.x, tg.y);
        c.restore();
      }

      const b = g.banner;
      if (b.a > 0) {
        c.save(); c.globalAlpha *= b.a;
        c.translate(b.x, b.y); c.rotate(-TILT); c.scale(b.k, b.k);
        const path = () => { c.beginPath(); c.roundRect(-b.w / 2, -b.h / 2, b.w, b.h, 24); };
        c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE; path(); c.stroke();
        c.fillStyle = col.paper; path(); c.fill();
        c.strokeStyle = col.accent; c.lineWidth = 10;
        c.beginPath(); c.roundRect(-b.w / 2 + 8, -b.h / 2 + 8, b.w - 16, b.h - 16, 18); c.stroke();
        c.fillStyle = col.ink; write(c, b.f, 0, 0);
        c.restore();
      }
      c.restore();
    },
    box(p) {
      const g = geo(p);
      let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
      const add = (pts, m) => pts.forEach(q => { x0 = Math.min(x0, q[0] - m); y0 = Math.min(y0, q[1] - m); x1 = Math.max(x1, q[0] + m); y1 = Math.max(y1, q[1] + m); });
      for (const o of g.list) add(o.pts, o.sw / 2 + (o.edge ? EDGE : 0));
      for (const d of [g.day, g.note]) {
        if (d.a > 0 && d.f.lines.length) add([[d.x - d.f.wide / 2, d.y - d.f.high / 2], [d.x + d.f.wide / 2, d.y + d.f.high / 2]], 0);
      }
      if (g.tag.a > 0) {
        add(g.tag.pts, EDGE);
        add([g.tag.start, g.tag.mid, g.tag.hole], 4);
      }
      if (g.banner.a > 0) add(bannerPts(g.banner), 0);
      return [x0, y0, x1, y1];
    },
    report(p) {
      const g = geo(p);
      return { state: names[Math.round(g.s)], anchors: { thing: [g.cx, g.cy], tag: [g.tag.x, g.tag.y], verdict: [g.banner.x, g.banner.y] } };
    }
  };
})();
