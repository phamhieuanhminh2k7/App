KINDS["keepjar"] = (function(){
  const names = ["charged", "cancelled", "filling", "kept", "check"];
  const EDGE = 14, GAP = 10, LINE = 24, CROSS = 46;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ramp = (s, a, b) => clamp((s - a) / (b - a), 0, 1);
  const ease = v => v * v * (3 - 2 * v);
  const lerp = (a, b, v) => a + (b - a) * v;
  const font = z => "bold " + z + "px Arial";
  const rgb = hex => { let h = String(hex).replace("#", ""); if (h.length === 3) h = h.replace(/./g, "$&$&"); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)); };
  const mix = (a, b, v) => { const x = rgb(a), y = rgb(b); return "rgb(" + x.map((n, i) => Math.round(lerp(n, y[i], v))).join(",") + ")"; };
  const wrap = (c, text, max, room, high) => {
    const words = String(text == null ? "" : text).split(/\s+/).filter(Boolean);
    let z = Math.max(40, Math.round(max)), lines;
    for (;;) {
      c.font = font(z);
      lines = [];
      for (const word of words) {
        const last = lines.length - 1, joined = last >= 0 ? lines[last] + " " + word : word;
        if (last >= 0 && c.measureText(joined).width <= room) lines[last] = joined; else lines.push(word);
      }
      if (z <= 40 || (lines.every(t => c.measureText(t).width <= room) && lines.length * z * 1.1 <= high)) break;
      z = Math.max(40, z - 4);
    }
    return { lines, z, wide: Math.max(0, ...lines.map(t => c.measureText(t).width)) };
  };
  const write = (c, f, x, y) => {
    c.font = font(f.z); c.textAlign = "center"; c.textBaseline = "middle";
    f.lines.forEach((t, i) => c.fillText(t, x, y + (i - (f.lines.length - 1) / 2) * f.z * 1.1));
  };
  const geo = p => {
    const w = p.w, h = p.h, T = p.y - h / 2, s = clamp(p.s, 0, 4);
    const a = ease(ramp(s, 1.55, 2)), b = ease(ramp(s, 2, 2.6)), d = ease(ramp(s, 3, 3.45));
    const jb = T + h - EDGE - 4;
    const jt = T + h * lerp(lerp(lerp(0.49, 0.38, a), 0.24, b), 0.66, d);
    const H = jb - jt;
    const jw = Math.min(w * lerp(lerp(lerp(0.62, 0.7, a), 0.8, b), 0.48, d), H * 1.4);
    const lidH = Math.min(h * 0.045, jw * 0.07);
    const out = ease(ramp(s, 1.1, 1.55));
    const tag = { x: p.x, y: T + h * 0.22, w: w * 0.86, h: h * 0.36, k: 1 - 0.5 * out, a: 1 - out };
    const land = ramp(s, 0.4, 0.95);
    const cross = { v: land, k: 1 + 0.35 * (1 - ease(land)), hx: tag.w * 0.3, hy: tag.h * 0.36 };
    const level = s <= 2 ? 0.55 * ease(ramp(s, 1.4, 2)) : lerp(0.55, 1, ease(ramp(s, 2, 2.7)));
    const come = ease(ramp(s, 3.4, 3.75));
    const card = { x: p.x, y: T + h * 0.31, w: w * 0.88, h: h * 0.54, k: 0.8 + 0.2 * come, a: come };
    return { w, h, T, s, jx: p.x, jt, jb, H, jw, lidH, tag, cross, level, card };
  };
  const sticker = (c, col, path) => {
    c.lineJoin = "round";
    c.strokeStyle = col.paper; c.lineWidth = 2 * LINE; path(); c.stroke();
    c.strokeStyle = col.ground; c.lineWidth = 2 * GAP; path(); c.stroke();
    c.fillStyle = col.paper; path(); c.fill();
  };
  const jarPath = (c, g) => {
    const a = g.jx - g.jw / 2, b = g.jx + g.jw / 2, H = g.H, n = g.jw * 0.34, sh = g.jt + H * 0.2, r = g.jw * 0.13;
    c.beginPath(); c.moveTo(g.jx - n, g.jt); c.lineTo(g.jx - n, g.jt + H * 0.05);
    c.quadraticCurveTo(a, g.jt + H * 0.08, a, sh); c.lineTo(a, g.jb - r); c.quadraticCurveTo(a, g.jb, a + r, g.jb);
    c.lineTo(b - r, g.jb); c.quadraticCurveTo(b, g.jb, b, g.jb - r); c.lineTo(b, sh);
    c.quadraticCurveTo(b, g.jt + H * 0.08, g.jx + n, g.jt + H * 0.05); c.lineTo(g.jx + n, g.jt);
    c.closePath();
  };
  const lidPath = (c, g) => { c.beginPath(); c.roundRect(g.jx - g.jw * 0.39, g.jt - g.lidH, g.jw * 0.78, g.lidH, g.lidH * 0.4); };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, s = g.s, t = p.t || 0;
      c.save();
      c.setLineDash([]); c.lineCap = "round"; c.lineJoin = "round";

      c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE;
      lidPath(c, g); c.stroke(); jarPath(c, g); c.stroke();
      c.fillStyle = col.second; lidPath(c, g); c.fill();
      c.fillStyle = mix(col.ground, col.paper, 0.14); jarPath(c, g); c.fill();
      if (g.level > 0) {
        c.save(); jarPath(c, g); c.clip();
        const top = g.jb - (g.H * 0.93) * g.level;
        c.fillStyle = col.accent; c.fillRect(g.jx - g.jw / 2, top, g.jw, g.jb - top);
        c.restore();
      }

      const land = ramp(s, 2.5, 3);
      if (land > 0) {
        const f = wrap(c, p.total, Math.min(170, g.jw * 0.19), g.jw * 0.7, g.H * 0.4);
        const wide = Math.min(g.jw * 0.84, f.wide + 56), high = f.lines.length * f.z * 1.1 + 34;
        const k = 1 + 0.15 * (1 - ease(land));
        const path = () => { c.beginPath(); c.roundRect(-wide / 2, -high / 2, wide, high, 24); };
        c.save(); c.globalAlpha *= ramp(land, 0, 0.5);
        c.translate(g.jx, g.jt + g.H * 0.58 - 40 * (1 - ease(land))); c.scale(k, k);
        c.fillStyle = col.paper; path(); c.fill();
        c.strokeStyle = col.ink; c.lineWidth = 6; path(); c.stroke();
        c.fillStyle = col.ink; write(c, f, 0, 0);
        c.restore();
      }

      const tg = g.tag;
      if (tg.a > 0) {
        c.save(); c.globalAlpha *= tg.a;
        c.translate(tg.x, tg.y); c.scale(tg.k, tg.k);
        const x0 = -tg.w / 2, x1 = tg.w / 2, y = tg.h / 2;
        const path = () => {
          c.beginPath(); c.moveTo(x0, 0); c.lineTo(x0 + 90, -y); c.lineTo(x1, -y);
          c.lineTo(x1, y); c.lineTo(x0 + 90, y); c.closePath();
        };
        sticker(c, col, path);
        c.fillStyle = col.ink; c.beginPath(); c.arc(x0 + 80, 0, 18, 0, 7); c.fill();
        const tx = 55, room = tg.w - 210;
        write(c, wrap(c, p.item, Math.min(108, g.h * 0.098), room, tg.h * 0.4), tx, -tg.h * 0.22);
        write(c, wrap(c, p.price, Math.min(128, g.h * 0.116), room, tg.h * 0.4), tx, tg.h * 0.22);

        const x = g.cross;
        if (x.v > 0) {
          c.globalAlpha *= ramp(x.v, 0, 0.5);
          c.scale(x.k, x.k);
          const lines = () => {
            c.beginPath();
            c.moveTo(-x.hx, -x.hy); c.lineTo(x.hx, x.hy);
            c.moveTo(x.hx, -x.hy); c.lineTo(-x.hx, x.hy);
          };
          c.strokeStyle = col.paper; c.lineWidth = CROSS + 24; lines(); c.stroke();
          c.strokeStyle = col.accent; c.lineWidth = CROSS; lines(); c.stroke();
        }
        c.restore();
      }

      const cd = g.card;
      if (cd.a > 0) {
        c.save(); c.globalAlpha *= cd.a;
        c.translate(cd.x, cd.y); c.scale(cd.k, cd.k);
        const cw = cd.w, ch = cd.h, top = -ch / 2;
        const path = () => { c.beginPath(); c.roundRect(-cw / 2, top, cw, ch, 36); };
        sticker(c, col, path);

        const m = ch * 0.07;
        c.save(); c.translate(0, top + ch * 0.14); c.rotate(-0.3);
        c.fillStyle = col.ink; c.beginPath();
        c.arc(0, 0, m, Math.PI * 0.35, Math.PI * 1.65);
        c.bezierCurveTo(-m * 0.55, -m * 0.6, -m * 0.55, m * 0.6, m * 0.454, m * 0.891);
        c.closePath(); c.fill();
        c.restore();

        c.fillStyle = col.ink;
        write(c, wrap(c, p.next, Math.min(96, ch * 0.15), cw - 90, ch * 0.34), 0, top + ch * 0.43);

        const ly = top + ch * 0.76;
        const bars = tall => {
          c.fillStyle = mix(col.paper, col.ink, 0.35);
          [[-0.05, 0.76], [0.06, 0.6]].forEach(([dy, len]) => {
            c.beginPath(); c.roundRect(-cw * 0.39, ly + ch * dy - tall / 2, cw * len, tall, tall / 2); c.fill();
          });
        };
        bars(18);

        const r = ch * 0.12;
        const sweep = ease(ramp(s, 3.65, 4));
        const mx = lerp(-cw * 0.3, cw * 0.22, sweep) + Math.sin(t * 2) * 6;
        const lens = () => { c.beginPath(); c.arc(mx, ly, r, 0, 7); };
        c.save(); lens(); c.clip();
        c.fillStyle = mix(col.paper, col.second, 0.2); c.fillRect(mx - r, ly - r, r * 2, r * 2);
        c.translate(mx, ly); c.scale(1.35, 1.35); c.translate(-mx, -ly);
        bars(20);
        c.restore();
        const handle = () => { c.beginPath(); c.moveTo(mx + r * 0.75, ly + r * 0.75); c.lineTo(mx + r * 1.3, ly + r * 1.3); };
        c.strokeStyle = col.paper; c.lineWidth = 52; handle(); c.stroke();
        c.lineWidth = 44; lens(); c.stroke();
        c.strokeStyle = col.ink; c.lineWidth = 34; handle(); c.stroke();
        c.lineWidth = 20; lens(); c.stroke();
        c.restore();
      }
      c.restore();
    },
    box(p) {
      const g = geo(p);
      let x0 = g.jx - g.jw / 2 - EDGE, y0 = g.jt - g.lidH - EDGE, x1 = g.jx + g.jw / 2 + EDGE, y1 = g.jb + EDGE;
      const add = (x, y, hw, hh) => { x0 = Math.min(x0, x - hw); y0 = Math.min(y0, y - hh); x1 = Math.max(x1, x + hw); y1 = Math.max(y1, y + hh); };
      const tg = g.tag, x = g.cross, cd = g.card;
      if (tg.a > 0) {
        add(tg.x, tg.y, (tg.w / 2 + LINE) * tg.k, (tg.h / 2 + LINE) * tg.k);
        if (x.v > 0) add(tg.x, tg.y, (x.hx * x.k + (CROSS + 24) / 2 * x.k) * tg.k, (x.hy * x.k + (CROSS + 24) / 2 * x.k) * tg.k);
      }
      if (cd.a > 0) add(cd.x, cd.y, (cd.w / 2 + LINE) * cd.k, (cd.h / 2 + LINE) * cd.k);
      return [x0, y0, x1, y1];
    },
    report(p) {
      const g = geo(p);
      return { state: names[Math.round(g.s)], anchors: { tag: [g.tag.x, g.tag.y], jar: [g.jx, g.jt], total: [g.jx, g.jt + g.H * 0.58], card: [g.card.x, g.card.y] } };
    }
  };
})();
