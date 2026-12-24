KINDS["steps"] = (function(){
  const names = ["list", "first", "middle", "done"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  function geo(p) {
    const s = clamp(p.s, 0, 3), steps = p.steps || [], n = Math.max(1, steps.length);
    const row = Math.min(190, (p.h - 20) / n), top = p.y - row * n / 2;
    const r = Math.min(44, row * 0.44), left = p.x - p.w / 2 + 10, dotX = left + r + 16;
    const textX = dotX + r + 36, width = p.x + p.w / 2 - 30 - textX;
    let z = 64, wrapped;
    for (;; z -= 2) {
      wrapped = steps.map(name => {
        const out = []; let line = "";
        for (const w of String(name).split(/\s+/).filter(Boolean)) {
          const t = line ? line + " " + w : w;
          if (line && t.length * z * 0.58 > width) { out.push(line); line = w; } else line = t;
        }
        if (line) out.push(line);
        return out;
      });
      if (z <= 40 || wrapped.every(l => l.length * z * 1.08 <= row * 0.92 && l.every(t => t.length * z * 0.58 <= width))) break;
    }
    const mid = Math.floor((n - 1) / 2);
    const pos = s <= 1 ? 0 : s <= 2 ? (s - 1) * mid : mid + (s - 2) * (n - 1 - mid);
    const power = s <= 1 ? s : s <= 2 ? 1 : clamp((3 - s) / 0.3, 0, 1);
    const glow = i => { const v = power * clamp(1 - Math.abs(i - pos), 0, 1); return v < 0.02 ? 0 : v; };
    const tick = i => {
      if (s <= 1) return 0;
      const passed = clamp(pos - i, 0, 1);
      return s <= 2 || i < mid ? passed : Math.max(passed, clamp((s - 2) * (n - mid) - (i - mid), 0, 1));
    };
    const y = i => top + row * (i + 0.5);
    return { s, n, row, top, r, left, dotX, textX, width, z, wrapped, pos, power, glow, tick, y };
  }
  return {
    draw(c, p) {
      const g = geo(p), col = p.col;
      c.save();
      c.lineCap = "round"; c.lineJoin = "round";
      for (let i = 0; i < g.wrapped.length - 1; i++) {
        c.strokeStyle = col.paper; c.lineWidth = 8;
        c.beginPath(); c.moveTo(g.dotX, g.y(i) + g.r); c.lineTo(g.dotX, g.y(i + 1) - g.r); c.stroke();
        const k = g.tick(i);
        if (k > 0) {
          c.strokeStyle = col.accent; c.lineWidth = 12;
          c.beginPath(); c.moveTo(g.dotX, g.y(i) + g.r); c.lineTo(g.dotX, g.y(i) + g.r + (g.row - 2 * g.r) * k); c.stroke();
        }
      }
      g.wrapped.forEach((lines, i) => {
        const y = g.y(i), lit = g.glow(i), k = g.tick(i);
        const quiet = 1 - 0.45 * g.power * (1 - lit) * (1 - k);
        c.save(); c.globalAlpha *= quiet;
        if (lit > 0) {
          c.save(); c.globalAlpha *= lit; c.fillStyle = col.accent;
          c.beginPath(); c.roundRect(g.left, y - g.row * 0.47, p.w - 20, g.row * 0.94, Math.min(32, g.row * 0.3)); c.fill();
          c.restore();
        }
        const pulse = 1 + 0.04 * lit * Math.sin(p.t * 4);
        c.fillStyle = col.paper; c.beginPath(); c.arc(g.dotX, y, g.r * pulse, 0, 7); c.fill();
        if (k > 0) {
          c.save(); c.globalAlpha *= k; c.fillStyle = col.accent; c.beginPath(); c.arc(g.dotX, y, g.r * 0.9, 0, 7); c.fill(); c.restore();
        }
        c.textBaseline = "middle"; c.textAlign = "center";
        if (k < 1) {
          c.save(); c.globalAlpha *= clamp(1 - k * 2, 0, 1); c.fillStyle = col.ink; c.font = "bold 40px Arial";
          c.fillText(String(i + 1), g.dotX, y + 2); c.restore();
        }
        if (k > 0) {
          const a = clamp(k * 2, 0, 1), b = clamp(k * 2 - 1, 0, 1), u = g.r;
          c.strokeStyle = col.ink; c.lineWidth = u * 0.22;
          c.beginPath(); c.moveTo(g.dotX - u * 0.45, y); c.lineTo(g.dotX - u * (0.45 - 0.3 * a), y + u * 0.32 * a);
          if (b > 0) c.lineTo(g.dotX + u * (-0.15 + 0.65 * b), y + u * (0.32 - 0.65 * b));
          c.stroke();
        }
        c.textAlign = "left";
        lines.forEach((t, j) => {
          c.font = "bold " + g.z + "px Arial";
          const w = c.measureText(t).width;
          if (w > g.width) c.font = "bold " + Math.max(40, Math.floor(g.z * g.width / w)) + "px Arial";
          const ty = y + (j - (lines.length - 1) / 2) * g.z * 1.08;
          if (lit < 1) { c.save(); c.globalAlpha *= 1 - lit; c.fillStyle = col.paper; c.fillText(t, g.textX, ty); c.restore(); }
          if (lit > 0) { c.save(); c.globalAlpha *= lit; c.fillStyle = col.ink; c.fillText(t, g.textX, ty); c.restore(); }
        });
        c.restore();
      });
      c.restore();
    },
    box(p) {
      const g = geo(p);
      const longest = Math.max(0, ...g.wrapped.map(l => Math.max(0, ...l.map(t => t.length))));
      const lit = g.wrapped.some((l, i) => g.glow(i) > 0);
      const x1 = lit ? g.left + p.w - 20 : g.textX + Math.min(g.width, longest * g.z * 0.6);
      const half = i => Math.max(g.r, g.wrapped[i] ? g.wrapped[i].length * g.z * 0.54 : 0, g.glow(i) > 0 ? g.row * 0.47 : 0);
      return [lit ? g.left : g.dotX - g.r, g.y(0) - half(0), x1, g.y(g.n - 1) + half(g.n - 1)];
    },
    report(p) {
      const g = geo(p);
      return { state: names[Math.round(g.s)], anchors: { first: [g.dotX, g.y(0)], last: [g.dotX, g.y(g.n - 1)], light: [g.dotX, g.y(g.pos)] } };
    }
  };
})();
