KINDS["skipjar"] = (function(){
  const names = ["row", "crossed", "saving", "filling", "saved"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ramp = (s, a, b) => clamp((s - a) / (b - a), 0, 1);
  const ease = v => v * v * (3 - 2 * v);
  const lerp = (a, b, v) => a + (b - a) * v;
  const track = (s, v) => { const i = Math.floor(clamp(s, 0, v.length - 1)), j = Math.min(i + 1, v.length - 1); return lerp(v[i], v[j], clamp(s - i, 0, 1)); };
  const font = z => "bold " + z + "px Arial";
  const small = text => String(text || "").toLowerCase();
  const rgb = hex => { let h = String(hex).replace("#", ""); if (h.length === 3) h = h.replace(/./g, "$&$&"); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)); };
  const mix = (a, b, v) => { const x = rgb(a), y = rgb(b); return "rgb(" + x.map((n, i) => Math.round(lerp(n, y[i], v))).join(",") + ")"; };
  const cupEdge = z => Math.max(4, z * 0.07);
  const coinEdge = r => Math.max(4, r * 0.22);
  const EDGE = 14;
  const geo = p => {
    const w = p.w, h = p.h, L = p.x - w / 2, T = p.y - h / 2;
    const n = Math.max(1, Math.round(+p.count || 1)), k = clamp(Math.round(+p.skip || 0), 0, n);
    const rows = Math.ceil(n / 8), per = Math.ceil(n / rows);
    const cw = w * 0.94 / per, ch = h * 0.2 / rows, size = Math.min(cw * 0.82, ch * 0.82, 180);
    const cups = [];
    let m = 0;
    for (let i = 0; i < n; i++) {
      const r = Math.floor(i / per), inRow = Math.min(per, n - r * per);
      const skip = Math.floor((i + 1) * k / n) > Math.floor(i * k / n);
      cups.push({ x: p.x + (i - r * per - (inRow - 1) / 2) * cw, y: T + h * 0.12 + ch * (r + 0.5), skip, order: skip ? m++ : -1 });
    }
    const jw = w - 2 * EDGE - 12, jx = p.x;
    const jt = T + h * 0.28, jb = T + h - EDGE - 4;
    const lidH = Math.min(h * 0.045, jw * 0.06);
    const coin = Math.max(12, Math.min(jw * 0.055, h * 0.05));
    return { w, h, L, T, k, cups, size, jw, jx, jt, jb, lidH, coin, rowY: T + h * 0.18, dropY: T + h * 0.09, dueY: jt + (jb - jt) * 0.34, amountY: jt + (jb - jt) * 0.66 };
  };
  const wrap = (c, text, max, room, high) => {
    const words = small(text).split(/\s+/).filter(Boolean);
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
    return { lines, z };
  };
  const write = (c, f, x, y) => { c.font = font(f.z); c.textAlign = "center"; c.textBaseline = "middle"; f.lines.forEach((t, i) => c.fillText(t, x, y + (i - (f.lines.length - 1) / 2) * f.z * 1.1)); };
  const coin = (c, col, x, y, r) => {
    const o = coinEdge(r);
    c.fillStyle = col.accent; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill();
    c.strokeStyle = col.paper; c.lineWidth = o; c.beginPath(); c.arc(x, y, r + o / 2 - 0.5, 0, 7); c.stroke();
    c.strokeStyle = col.ink; c.lineWidth = Math.max(2, r * 0.12); c.beginPath(); c.arc(x, y, r * 0.66, 0, 7); c.stroke();
    c.fillStyle = col.ink; c.fillRect(x - r * 0.08, y - r * 0.35, r * 0.16, r * 0.7);
  };
  const jarPath = (c, g) => {
    const a = g.jx - g.jw / 2, b = g.jx + g.jw / 2, H = g.jb - g.jt, n = g.jw * 0.34, sh = g.jt + H * 0.18, r = g.jw * 0.14;
    c.beginPath(); c.moveTo(g.jx - n, g.jt); c.lineTo(g.jx - n, g.jt + H * 0.05);
    c.quadraticCurveTo(a, g.jt + H * 0.07, a, sh); c.lineTo(a, g.jb - r); c.quadraticCurveTo(a, g.jb, a + r, g.jb);
    c.lineTo(b - r, g.jb); c.quadraticCurveTo(b, g.jb, b, g.jb - r); c.lineTo(b, sh);
    c.quadraticCurveTo(b, g.jt + H * 0.07, g.jx + n, g.jt + H * 0.05); c.lineTo(g.jx + n, g.jt);
    c.closePath();
  };
  const lidPath = (c, g) => { c.beginPath(); c.roundRect(g.jx - g.jw * 0.38, g.jt - g.lidH, g.jw * 0.76, g.lidH, g.lidH * 0.45); };
  const plate = (c, col, g, f, y, grow) => {
    c.font = font(f.z);
    const wide = Math.min(g.jw * 0.9, Math.max(0, ...f.lines.map(t => c.measureText(t).width)) + 60);
    const high = f.lines.length * f.z * 1.1 + 30;
    c.save(); c.translate(g.jx, y); c.scale(grow, grow);
    c.fillStyle = col.paper; c.beginPath(); c.roundRect(-wide / 2, -high / 2, wide, high, 24); c.fill();
    c.fillStyle = col.ink; write(c, f, 0, 0);
    c.restore();
  };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, s = clamp(p.s, 0, 4), t = p.t || 0;
      const level = track(s, [0, 0, 0.24, 0.66, 0.96]);
      const surface = g.jb - (g.jb - g.jt - 30) * level;
      const alpha = a => { c.globalAlpha *= clamp(a, 0, 1); };
      const delay = q => q.order / Math.max(1, g.k);
      c.save();

      const out = ease(ramp(s, 1.08, 1.4));
      if (out < 1) {
        c.save(); alpha(1 - out);
        c.translate(p.x, g.rowY); c.scale(1 - 0.5 * out, 1 - 0.5 * out); c.translate(-p.x, -g.rowY);
        c.fillStyle = col.paper;
        write(c, wrap(c, p.period, Math.min(72, g.h * 0.07), g.w * 0.94, g.h * 0.1), p.x, g.T + g.h * 0.06);
        for (const q of g.cups) {
          const z = g.size;
          const parts = [
            () => { c.beginPath(); c.moveTo(-z * 0.36, -z * 0.33); c.lineTo(z * 0.36, -z * 0.33); c.lineTo(z * 0.26, z * 0.5); c.lineTo(-z * 0.26, z * 0.5); c.closePath(); },
            () => { c.beginPath(); c.roundRect(-z * 0.42, -z * 0.43, z * 0.84, z * 0.11, z * 0.04); },
            () => { c.beginPath(); c.rect(-z * 0.3, -z * 0.5, z * 0.6, z * 0.09); }
          ];
          c.save(); c.translate(q.x, q.y); c.lineJoin = "round";
          c.strokeStyle = col.paper; c.lineWidth = cupEdge(z) * 2;
          for (const part of parts) { part(); c.stroke(); }
          c.fillStyle = col.second;
          for (const part of parts) { part(); c.fill(); }
          c.fillStyle = col.paper; c.beginPath(); c.moveTo(-z * 0.33, -z * 0.08); c.lineTo(z * 0.33, -z * 0.08); c.lineTo(z * 0.29, z * 0.24); c.lineTo(-z * 0.29, z * 0.24); c.closePath(); c.fill();
          if (q.skip) {
            const x = ramp(s, delay(q) * 0.4, delay(q) * 0.4 + 0.6);
            c.strokeStyle = col.accent; c.lineWidth = Math.max(6, z * 0.11); c.lineCap = "round";
            [[-1, ramp(x, 0, 0.5)], [1, ramp(x, 0.5, 1)]].forEach(([d, f]) => {
              if (f <= 0) return;
              c.beginPath(); c.moveTo(d * z * 0.43, -z * 0.43); c.lineTo(d * z * 0.43 * (1 - 2 * f), -z * 0.43 + z * 0.86 * f); c.stroke();
            });
          }
          c.restore();
        }
        c.restore();
      }

      const jar = ease(ramp(s, 1.4, 1.7));
      if (jar > 0) {
        c.save(); alpha(jar);
        c.strokeStyle = col.paper; c.lineWidth = EDGE * 2; c.lineJoin = "round";
        lidPath(c, g); c.stroke(); jarPath(c, g); c.stroke();
        c.fillStyle = col.second; lidPath(c, g); c.fill();
        c.fillStyle = mix(col.ground, col.paper, 0.14); jarPath(c, g); c.fill();
        if (level > 0) {
          c.save(); jarPath(c, g); c.clip();
          c.fillStyle = col.accent; c.fillRect(g.jx - g.jw / 2, surface, g.jw, g.jb - surface);
          const r = g.coin;
          c.strokeStyle = col.ink; c.lineWidth = 3;
          for (let row = 0, y = g.jb - r * 0.5; y > surface; row++, y -= r * 0.75)
            for (let x = g.jx - g.jw / 2 + (row % 2) * r; x < g.jx + g.jw / 2 + r; x += r * 2) {
              c.beginPath(); c.ellipse(x, y, r, r * 0.45, 0, 0, 7); c.stroke();
            }
          c.restore();
        }
        c.restore();
      }

      const stream = ramp(s, 1.7, 2) * (1 - ramp(s, 3.2, 3.6));
      if (stream > 0 && g.k > 0) {
        for (let i = 0; i < 3; i++) {
          const f = (((t * 0.8 + i / 3) % 1) + 1) % 1;
          c.save(); alpha(stream * ramp(f, 0, 0.2) * (1 - ramp(f, 0.85, 1)));
          coin(c, col, g.jx + (i - 1) * g.jw * 0.12, lerp(g.dropY, Math.max(g.jt + 40, surface - g.coin), f * f), g.coin * 0.8);
          c.restore();
        }
      }

      const gap = Math.min(g.coin * 2.3, g.jw * 0.56 / Math.max(1, g.k - 1));
      for (const q of g.cups) {
        if (!q.skip) continue;
        const d = delay(q), born = ramp(s, 1.6 + d * 0.15, 1.75 + d * 0.15);
        if (born <= 0) continue;
        const held = 0.35 + 0.4 * (1 - d);
        const f = s <= 2 ? held * ramp(s, 1.65 + d * 0.15, 2) : lerp(held, 1, ramp(s, 2, 2.6));
        if (f >= 1) continue;
        const y = lerp(g.dropY, Math.max(g.jt + 40, surface - g.coin), f * f);
        c.save(); alpha(born * (1 - ramp(f, 0.92, 1)));
        coin(c, col, g.jx + (q.order - (g.k - 1) / 2) * gap, y, g.coin * (0.6 + 0.4 * born));
        c.restore();
      }

      const H = g.jb - g.jt;
      const due = ramp(s, 2.4, 2.95);
      if (due > 0) {
        c.save(); alpha(due * 2);
        plate(c, col, g, wrap(c, p.deadline, Math.min(64, g.h * 0.058), g.jw * 0.8, H * 0.2), g.dueY, 0.8 + 0.2 * ease(due));
        c.restore();
      }

      const pop = ramp(s, 3.35, 4);
      if (pop > 0) {
        const f = wrap(c, p.total, Math.min(170, g.h * 0.15), g.jw * 0.8, H * 0.26);
        const u = pop - 1, back = 1 + 2.4 * u * u * u + 1.4 * u * u;
        c.save(); alpha(pop * 2.5);
        plate(c, col, g, f, g.amountY, 0.6 + 0.4 * back);
        c.restore();
      }
      c.restore();
    },
    box(p) {
      const g = geo(p), s = clamp(p.s, 0, 4);
      let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
      const add = (a, b, d, e) => { x0 = Math.min(x0, a); y0 = Math.min(y0, b); x1 = Math.max(x1, d); y1 = Math.max(y1, e); };
      const out = ease(ramp(s, 1.08, 1.4));
      if (out < 1) {
        const m = 1 - 0.5 * out;
        const row = (a, b, d, e) => add(p.x + (a - p.x) * m, g.rowY + (b - g.rowY) * m, p.x + (d - p.x) * m, g.rowY + (e - g.rowY) * m);
        const z = Math.max(40, Math.min(72, g.h * 0.07));
        const half = Math.min(g.w * 0.47, String(p.period || "").length * z * 0.3);
        row(p.x - half, g.T + g.h * 0.06 - z / 2, p.x + half, g.T + g.h * 0.06 + z / 2);
        const o = cupEdge(g.size);
        for (const q of g.cups) row(q.x - g.size * 0.42 - o, q.y - g.size * 0.5 - o, q.x + g.size * 0.42 + o, q.y + g.size * 0.5 + o);
      }
      if (s > 1.4) add(g.jx - g.jw / 2 - EDGE, g.jt - g.lidH - EDGE, g.jx + g.jw / 2 + EDGE, g.jb + EDGE);
      if (g.k > 0 && s > 1.6 && s < 3.6) {
        const r = g.coin + coinEdge(g.coin);
        add(g.jx - r, g.dropY - r, g.jx + r, g.dropY + r);
      }
      if (x0 === Infinity) return [p.x, p.y, p.x, p.y];
      return [x0, y0, x1, y1];
    },
    report(p) {
      const g = geo(p);
      return { state: names[Math.round(clamp(p.s, 0, 4))], anchors: { row: [p.x, g.cups[0].y], jar: [g.jx, g.jt], amount: [g.jx, g.amountY] } };
    }
  };
})();
