KINDS["bill"] = (function(){
  const names = ["header", "itemised", "totalled", "stamped"];
  const GAP = 10, LINE = 16, EDGE = GAP + LINE;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ease = v => { v = clamp(v, 0, 1); return v * v * (3 - 2 * v); };
  const mix = (a, b, t) => a + (b - a) * t;
  const stampText = p => String(p.stamp == null ? "" : p.stamp).trim();
  const lum = hex => {
    let h = String(hex).replace("#", "");
    if (h.length === 3) h = h.split("").map(d => d + d).join("");
    const [r, g, b] = [0, 2, 4].map(i => {
      const v = parseInt(h.slice(i, i + 2), 16) / 255;
      return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
    });
    return 0.2126 * r + 0.7152 * g + 0.0722 * b;
  };
  const contrast = (a, b) => (Math.max(lum(a), lum(b)) + 0.05) / (Math.min(lum(a), lum(b)) + 0.05);
  const geo = p => {
    const top = p.y - p.h / 2, pw = Math.min(p.w * 0.8, 740, p.w - 120), bw = Math.min(pw + 90, p.w - 2 * EDGE - 4);
    const sy = top + 68, L = p.h - 96, s = clamp(p.s || 0, 0, 3);
    const full = stampText(p) ? 1 : 0.83;
    let f;
    if (s <= 1) f = mix(0.26, 0.58, ease(s));
    else if (s <= 2) f = mix(0.58, 0.83, ease((s - 1) / 0.4));
    else f = mix(0.83, full, ease((s - 2) / 0.4));
    return { top, pw, bw, sy, L, s, len: L * f };
  };
  const font = n => "bold " + n + "px Arial, Helvetica, sans-serif";
  function fit(c, text, maxW, maxH, start) {
    const words = String(text == null ? "" : text).split(/\s+/).filter(Boolean);
    let size = Math.max(40, Math.floor(start)), lines;
    for (;;) {
      c.font = font(size);
      lines = [];
      let cur = "", wide = false;
      for (const w of words) {
        if (c.measureText(w).width > maxW) wide = true;
        const next = cur ? cur + " " + w : w;
        if (cur && c.measureText(next).width > maxW) { lines.push(cur); cur = w; }
        else cur = next;
      }
      if (cur) lines.push(cur);
      if (size <= 40 || (!wide && lines.length * size * 1.12 <= maxH)) break;
      size = Math.max(40, size - 3);
    }
    return { size, lines, width: Math.max(0, ...lines.map(l => c.measureText(l).width)), height: lines.length * size * 1.12 };
  }
  function write(c, f, x, y) {
    c.font = font(f.size);
    f.lines.forEach((l, i) => c.fillText(l, x, y + (i - (f.lines.length - 1) / 2) * f.size * 1.12));
  }
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, x = p.x, L = g.L, sy = g.sy, pw = g.pw;
      const left = x - pw / 2, right = x + pw / 2, end = sy + g.len;
      const housing = () => { c.beginPath(); c.roundRect(x - g.bw / 2, g.top + 28, g.bw, 74, 18); };
      const paper = () => {
        c.beginPath(); c.moveTo(left, sy); c.lineTo(right, sy); c.lineTo(right, end - 14);
        const n = 12, tw = pw / n;
        for (let i = 0; i < n; i++) c.quadraticCurveTo(right - (i + 0.5) * tw, end + 14, right - (i + 1) * tw, end - 14);
        c.closePath();
      };
      c.save();
      c.lineJoin = "round"; c.lineCap = "round"; c.setLineDash([]);
      for (const [colour, width] of [[col.paper, 2 * EDGE], [col.ground, 2 * GAP]]) {
        c.strokeStyle = colour; c.lineWidth = width;
        for (const shape of [housing, paper]) { shape(); c.stroke(); }
      }
      c.fillStyle = col.third; housing(); c.fill();
      c.fillStyle = col.paper; paper(); c.fill();
      c.fillStyle = col.ink; c.beginPath(); c.roundRect(left - 18, sy - 11, pw + 36, 22, 11); c.fill();

      c.textAlign = "center"; c.textBaseline = "middle";
      const shown = bottom => clamp((g.len - bottom * L) / (L * 0.02), 0, 1);
      const words = (f, at, bottom) => {
        c.save(); c.globalAlpha *= shown(bottom); c.fillStyle = col.ink;
        write(c, f, x, sy + at * L); c.restore();
      };
      const rule = at => {
        if (g.len < at * L + 20) return;
        c.strokeStyle = col.ink; c.lineWidth = 7;
        c.beginPath(); c.moveTo(left + 40, sy + at * L); c.lineTo(right - 40, sy + at * L); c.stroke();
      };
      words(fit(c, p.title, pw - 80, L * 0.18, 84), 0.128, 0.23);
      rule(0.232);

      const items = (Array.isArray(p.lines) ? p.lines : [p.lines]).filter(v => v != null && String(v).trim());
      if (items.length) {
        const row = 0.32 * L / Math.max(2, items.length);
        const size = Math.min(...items.map(v => fit(c, v, pw - 80, row - 10, 62).size));
        const first = 0.405 - (items.length - 1) * row / L / 2;
        items.forEach((v, i) => {
          const at = first + i * row / L;
          words(fit(c, v, pw - 80, row - 10, size), at, at + row / L / 2 - 0.005);
        });
      }
      rule(0.585);

      const t = clamp(g.s - 1, 0, 1);
      const a = ease((t - 0.4) / 0.25);
      if (a > 0) {
        const cy = sy + L * 0.707;
        const f = fit(c, p.total, pw * 0.68, L * 0.13, 140);
        c.save();
        c.globalAlpha *= a;
        c.translate(x, cy - 25 * (1 - a));
        const k = 1 + 0.2 * (1 - a);
        c.scale(k, k);
        c.fillStyle = col.ink; write(c, f, 0, 0);
        c.restore();
        const q = ease((t - 0.66) / 0.34);
        if (q > 0) {
          const rx = Math.min(pw * 0.47, f.width * 0.62 + 45), ry = Math.min(L * 0.1, f.height * 0.6 + 20);
          c.strokeStyle = col.accent; c.lineWidth = 12;
          c.beginPath(); c.ellipse(x, cy, rx, ry, -0.02, -2.5, -2.5 + q * Math.PI * 2.06); c.stroke();
        }
      }

      const word = stampText(p);
      const b = ease((g.s - 2.4) / 0.45);
      if (word && b > 0) {
        const f = fit(c, word.toUpperCase(), pw * 0.56, L * 0.091, 88);
        const hw = f.width / 2 + 34, hh = f.height / 2 + 12;
        c.save();
        c.globalAlpha *= b;
        c.translate(x, sy + L * 0.897);
        c.rotate(-0.075);
        const k = 1 + 0.4 * (1 - b);
        c.scale(k, k);
        c.fillStyle = col.accent; c.strokeStyle = col.ink; c.lineWidth = 8;
        c.beginPath(); c.roundRect(-hw, -hh, 2 * hw, 2 * hh, 16); c.fill(); c.stroke();
        c.fillStyle = contrast(col.ink, col.accent) >= contrast(col.paper, col.accent) ? col.ink : col.paper;
        write(c, f, 0, 0);
        c.restore();
      }
      c.restore();
    },
    box(p) {
      const g = geo(p);
      return [p.x - g.bw / 2 - EDGE, g.top + 28 - EDGE, p.x + g.bw / 2 + EDGE, g.sy + g.len + EDGE];
    },
    report(p) {
      const g = geo(p);
      return { state: names[Math.round(g.s)], anchors: { slot: [p.x, g.sy], total: [p.x, g.sy + g.L * 0.707], stamp: [p.x, g.sy + g.L * 0.897], end: [p.x, g.sy + g.len] } };
    }
  };
})();
