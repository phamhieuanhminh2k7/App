KINDS["shopping"] = (function(){
  const names = ["blank", "listed", "ticked", "ready"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, k) => a + (b - a) * k;
  const ease = k => k * k * (3 - 2 * k);
  const font = z => "bold " + z + "px Arial";
  function wrap(c, text, width) {
    const out = []; let line = "";
    for (const word of String(text).split(/\s+/).filter(Boolean)) {
      const t = line ? line + " " + word : word;
      if (line && c.measureText(t).width > width) { out.push(line); line = word; } else line = t;
    }
    if (line) out.push(line);
    return out;
  }
  const fits = (c, lines, width) => lines.every(l => c.measureText(l).width <= width);
  function geo(p) {
    const s = clamp(p.s, 0, 3), k = ease(clamp(s - 2, 0, 1));
    const n = (p.items || []).length;
    const top = p.y - p.h / 2 + 10, big = p.h - 20, jarArea = p.h * 0.18, small = big - jarArea;
    const W = lerp(p.w * 0.96, p.w * 0.93, k), H = lerp(big, small, k);
    const jw = Math.min(100, p.w * 0.92 / Math.max(1, n) * 0.82), jh = Math.min(jarArea * 0.78, jw * 1.45);
    return { s, k, n, top, W, H, small, left: p.x - W / 2, minW: p.w * 0.93, jw, jh, jarTop: top + small + (jarArea - jh) / 2 };
  }
  function layout(c, p, g) {
    const items = p.items || [], inner = g.minW - 60;
    let tz = 72, title;
    for (;; tz -= 4) {
      c.font = font(tz); title = wrap(c, p.title || "", inner);
      if (tz <= 40 || (title.length <= 2 && fits(c, title, inner))) break;
    }
    const head = 40 + title.length * tz * 1.1 + 30;
    const room = g.small - head - 20;
    let best = null;
    for (const mode of [0, 1, 2]) {
      for (let z = 56; z >= 40; z -= 2) {
        c.font = font(z);
        const cols = mode === 1 ? 2 : 1, per = Math.ceil(items.length / cols), cw = inner / cols, tw = cw - 78;
        let ok = true;
        const rows = items.map((it, i) => {
          let a, b = [];
          if (mode === 0) {
            a = wrap(c, it[0], tw * 0.6); b = wrap(c, it[1], tw * 0.36);
            ok = ok && fits(c, a, tw * 0.6) && fits(c, b, tw * 0.36);
          } else {
            if (mode === 1) { a = wrap(c, it[0], tw); b = wrap(c, it[1], tw); }
            else a = wrap(c, it[0] + ", " + it[1], tw);
            ok = ok && fits(c, a, tw) && fits(c, b, tw);
          }
          return { a, b, col: Math.floor(i / per), row: i % per, lines: mode === 1 ? a.length + b.length : Math.max(a.length, b.length) };
        });
        const heights = [];
        rows.forEach(r => { heights[r.row] = Math.max(heights[r.row] || 0, r.lines * z * 1.08); });
        const total = heights.reduce((s, h) => s + h + 6, 0);
        best = { mode, z, cw, tw, rows, heights, total, title, tz, head };
        if (ok && total <= room) return best;
      }
    }
    return best;
  }
  const jarX = (p, g, i) => {
    const step = p.w * 0.92 / Math.max(1, g.n), end = p.x - p.w * 0.46 + step * (i + 0.5);
    const k = ease(clamp((g.s - 2) * 1.6 - 0.6 * i / Math.max(1, g.n - 1), 0, 1));
    return { x: lerp(p.x + p.w / 2 - g.jw / 2 - 4, end, k), a: clamp(k * 3, 0, 1) };
  };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, L = layout(c, p, g);
      c.save();
      c.fillStyle = col.paper; c.beginPath(); c.roundRect(g.left, g.top, g.W, g.H, 28); c.fill();
      c.textBaseline = "top"; c.textAlign = "center"; c.fillStyle = col.ink; c.font = font(L.tz);
      L.title.forEach((t, i) => c.fillText(t, p.x, g.top + 40 + i * L.tz * 1.1));
      c.fillRect(g.left + 40, g.top + L.head - 18, g.W - 80, 5);
      const spare = Math.max(0, g.H - L.head - 20 - L.total);
      const gap = Math.min(70, spare / Math.max(1, L.heights.length));
      const ys = []; let y = g.top + L.head;
      L.heights.forEach((h, i) => { ys[i] = y + gap / 2; y += h + 6 + gap; });
      const x0 = p.x - (g.minW - 60) / 2, n = Math.max(1, L.rows.length);
      c.font = font(L.z);
      L.rows.forEach((r, i) => {
        const show = ease(clamp(g.s * n - i, 0, 1));
        if (show <= 0) return;
        const x = x0 + r.col * L.cw + (1 - show) * 20, ty = ys[r.row], lh = L.z * 1.08;
        c.save(); c.globalAlpha *= show;
        c.fillStyle = col.ink; c.strokeStyle = col.ink; c.lineWidth = 4;
        c.strokeRect(x + 4, ty + 4, 38, 38);
        c.textAlign = "left";
        r.a.forEach((t, j) => c.fillText(t, x + 62, ty + j * lh));
        if (L.mode === 0) {
          c.textAlign = "right";
          r.b.forEach((t, j) => c.fillText(t, x + L.cw - 4, ty + j * lh));
        } else r.b.forEach((t, j) => c.fillText(t, x + 62, ty + (r.a.length + j) * lh));
        const tick = clamp((g.s - 1) * n - i, 0, 1);
        if (tick > 0) {
          const a = clamp(tick * 2, 0, 1), b = clamp(tick * 2 - 1, 0, 1);
          c.strokeStyle = col.accent; c.lineWidth = 9; c.lineCap = "round"; c.lineJoin = "round";
          c.beginPath(); c.moveTo(x + 10, ty + 22); c.lineTo(x + 10 + 11 * a, ty + 22 + 14 * a);
          if (b > 0) c.lineTo(x + 21 + 27 * b, ty + 36 - 40 * b);
          c.stroke();
        }
        c.restore();
      });
      if (g.s > 2) {
        const fills = [col.accent, col.second, col.third];
        for (let i = 0; i < g.n; i++) {
          const j = jarX(p, g, i);
          if (j.a <= 0) continue;
          const x = j.x - g.jw / 2, t = g.jarTop + Math.sin(p.t * 2 + i) * 2;
          c.save(); c.globalAlpha *= j.a;
          c.fillStyle = col.paper; c.beginPath(); c.roundRect(x, t + g.jh * 0.18, g.jw, g.jh * 0.82, g.jw * 0.2); c.fill();
          c.fillStyle = fills[i % 3]; c.beginPath(); c.roundRect(x + g.jw * 0.1, t + g.jh * 0.45, g.jw * 0.8, g.jh * 0.48, g.jw * 0.14); c.fill();
          c.fillRect(x + g.jw * 0.12, t, g.jw * 0.76, g.jh * 0.15);
          c.restore();
        }
      }
      c.restore();
    },
    box(p) {
      const g = geo(p); let x0 = g.left, x1 = g.left + g.W, y1 = g.top + g.H;
      for (let i = 0; i < g.n && g.s > 2; i++) {
        const j = jarX(p, g, i);
        if (j.a > 0) { x0 = Math.min(x0, j.x - g.jw / 2); x1 = Math.max(x1, j.x + g.jw / 2); y1 = Math.max(y1, g.jarTop + g.jh); }
      }
      return [x0, g.top, x1, y1];
    },
    report(p) { const g = geo(p); return { state: names[Math.round(g.s)], anchors: { top: [p.x, g.top], bottom: [p.x, g.top + g.H] } }; }
  };
})();
