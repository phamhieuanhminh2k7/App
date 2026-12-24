KINDS["bowl"] = (function(){
  const names = ["empty", "mashed", "wet", "batter", "pouring"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, k) => a + (b - a) * k;
  const ease = k => k * k * (3 - 2 * k);
  const track = (s, v) => { const i = Math.floor(s), j = Math.min(i + 1, v.length - 1); return lerp(v[i], v[j], s - i); };
  const mix = (a, b, k) => "rgb(" + a.map((v, i) => Math.round(lerp(v, b[i], k))).join(",") + ")";
  function below(pts, y) {
    const out = [];
    pts.forEach((a, i) => {
      const b = pts[(i + 1) % pts.length];
      if (a[1] >= y) out.push(a);
      if ((a[1] >= y) !== (b[1] >= y)) out.push([a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]), y]);
    });
    return out;
  }
  const area = q => Math.abs(q.reduce((s, a, i) => { const b = q[(i + 1) % q.length]; return s + a[0] * b[1] - b[0] * a[1]; }, 0)) / 2;
  function label(p) {
    const words = String(p.label || "").split(/\s+/).filter(Boolean), width = p.w * 0.94;
    let z = 64, lines;
    for (;; z -= 4) {
      lines = []; let line = "";
      for (const w of words) {
        const t = line ? line + " " + w : w;
        if (line && t.length * z * 0.6 > width) { lines.push(line); line = w; } else line = t;
      }
      if (line) lines.push(line);
      if (z <= 40 || (lines.length * z * 1.1 <= p.h * 0.12 && lines.every(l => l.length * z * 0.6 <= width))) break;
    }
    return { z, lines, top: p.y + p.h * 0.5 - Math.max(p.h * 0.12, lines.length * z * 1.1) };
  }
  function geo(p) {
    const s = clamp(p.s, 0, 4), pour = ease(clamp(s - 3, 0, 1));
    const R = Math.min(p.w * 0.32, p.h * 0.27), D = R * 0.9, ang = pour * 1.0;
    const cx = p.x - R * 0.25 * pour, cy = p.y - p.h * 0.055 - R * 0.15 * pour;
    const rot = (x, y) => [cx + x * Math.cos(ang) - y * Math.sin(ang), cy + x * Math.sin(ang) + y * Math.cos(ang)];
    const pts = [];
    for (let i = 0; i <= 40; i++) { const a = Math.PI * i / 40; pts.push(rot(R * Math.cos(a), D * Math.pow(Math.max(0, Math.sin(a)), 0.8))); }
    const fill = track(s, [0, 0.22, 0.52, 0.84, 0.36]);
    const ys = pts.map(q => q[1]);
    let lo = Math.min(...ys), hi = Math.max(...ys);
    const full = area(pts);
    for (let i = 0; i < 24; i++) { const m = (lo + hi) / 2; if (area(below(pts, m)) > full * fill) lo = m; else hi = m; }
    const lip = pts[0];
    const level = lerp(lo, lip[1] - 4, pour);
    const floor = p.y + p.h * 0.33;
    const flow = ease(clamp((s - 3.4) / 0.6, 0, 1));
    const tools = [];
    const add = (kind, a) => {
      if (a <= 0) return;
      const stir = Math.sin(p.t * 3) * R * 0.07 * a, lift = (1 - a) * R * 0.25;
      tools.push({ kind, a, tip: [cx + R * 0.05 + stir, Math.min(level + R * 0.12, cy + D - R * 0.14) - lift], end: [cx + R * 0.66 + stir * 0.4, cy - R * 0.55 - lift] });
    };
    add("fork", s <= 1 ? clamp(s, 0, 1) : clamp(2 - s, 0, 1));
    add("spoon", s <= 3 ? clamp(s - 2, 0, 1) : clamp(1 - (s - 3) * 2, 0, 1));
    return { s, R, D, cx, cy, pts, level, fill, lip, floor, flow, tools, rot };
  }
  const path = (c, q) => { c.beginPath(); q.forEach((a, i) => i ? c.lineTo(a[0], a[1]) : c.moveTo(a[0], a[1])); };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, R = g.R, s = g.s;
      const yellow = [244, 200, 60], wet = [247, 178, 70], batter = [232, 190, 120];
      const food = s <= 1 ? mix(yellow, yellow, 0) : s <= 2 ? mix(yellow, wet, s - 1) : mix(wet, batter, clamp(s - 2, 0, 1));
      c.save();
      c.fillStyle = "rgba(255,255,255,0.12)"; path(c, g.pts); c.closePath(); c.fill();
      if (g.fill > 0.001) {
        c.save(); path(c, g.pts); c.closePath(); c.clip();
        c.fillStyle = food; c.fillRect(g.cx - R * 2, g.level, R * 4, R * 3);
        const lumps = s <= 1 ? clamp(s, 0, 1) : clamp(1 - (s - 1) * 0.6, 0, 1) * clamp(3 - s, 0, 1);
        if (lumps > 0) for (let i = 0; i < 11; i++) {
          c.beginPath(); c.arc(g.cx - R + i * R * 0.2, g.level + 6, R * (0.07 + 0.035 * ((i * 7) % 3)) * lumps, 0, 7); c.fill();
        }
        const eggs = clamp(1 - Math.abs(s - 2), 0, 1);
        if (eggs > 0) [-0.42, 0.34].forEach((dx, i) => {
          const x = g.cx + dx * R, y = g.level + R * 0.16 + Math.sin(p.t * 2 + i * 2) * 4 - (1 - eggs) * R * 0.2;
          c.save(); c.globalAlpha *= eggs;
          c.fillStyle = "#fff6dc"; c.beginPath(); c.ellipse(x, y, R * 0.2, R * 0.12, 0, 0, 7); c.fill();
          c.fillStyle = "#f59a1b"; c.beginPath(); c.arc(x, y, R * 0.08, 0, 7); c.fill();
          c.restore();
        });
        c.strokeStyle = "rgba(255,255,255,0.55)"; c.lineWidth = 8;
        c.beginPath(); c.moveTo(g.cx - R * 1.5, g.level + 18); c.lineTo(g.cx + R * 1.5, g.level + 18);
        c.save(); c.globalAlpha *= clamp(s - 1, 0, 1); c.stroke(); c.restore();
        c.restore();
      }
      g.tools.forEach(t => {
        const dx = t.end[0] - t.tip[0], dy = t.end[1] - t.tip[1];
        c.save(); c.globalAlpha *= t.a;
        c.translate(t.tip[0], t.tip[1]); c.rotate(Math.atan2(dy, dx));
        const len = Math.hypot(dx, dy);
        c.lineCap = "round"; c.lineJoin = "round";
        for (const [color, w] of [[col.ink, 30], [col.paper, 18]]) {
          c.strokeStyle = color; c.lineWidth = w;
          c.beginPath(); c.moveTo(R * 0.2, 0); c.lineTo(len, 0); c.stroke();
          if (t.kind === "fork") {
            c.lineWidth = w * 0.7;
            for (const y of [-R * 0.09, 0, R * 0.09]) { c.beginPath(); c.moveTo(R * 0.2, 0); c.lineTo(R * 0.12, y); c.lineTo(0, y); c.stroke(); }
          }
        }
        if (t.kind === "spoon") {
          c.fillStyle = col.paper; c.strokeStyle = col.ink; c.lineWidth = 6;
          c.beginPath(); c.ellipse(R * 0.11, 0, R * 0.15, R * 0.1, 0, 0, 7); c.fill(); c.stroke();
        }
        c.restore();
      });
      c.lineCap = "round"; c.lineJoin = "round";
      c.strokeStyle = col.accent; c.lineWidth = 26; path(c, g.pts); c.stroke();
      if (g.flow > 0) {
        const x = g.lip[0], y = g.lip[1], ex = x + R * 0.24, ey = lerp(y, g.floor, g.flow);
        const wob = Math.sin(p.t * 6) * 5;
        c.strokeStyle = food; c.lineWidth = 36 * clamp(g.flow * 4, 0, 1);
        c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(ex + wob, y + 10, ex, ey); c.stroke();
        const pool = clamp((g.flow - 0.7) / 0.3, 0, 1);
        if (pool > 0) { c.fillStyle = food; c.beginPath(); c.ellipse(ex, g.floor, R * 0.34 * pool, 26 * pool, 0, 0, 7); c.fill(); }
      }
      const L = label(p);
      c.fillStyle = col.paper; c.textAlign = "center"; c.textBaseline = "top";
      L.lines.forEach((t, i) => {
        let z = L.z; c.font = "bold " + z + "px Arial";
        const w = c.measureText(t).width;
        if (w > p.w * 0.96) c.font = "bold " + Math.max(40, Math.floor(z * p.w * 0.96 / w)) + "px Arial";
        c.fillText(t, p.x, L.top + i * L.z * 1.1);
      });
      c.restore();
    },
    box(p) {
      const g = geo(p), L = label(p);
      const q = [];
      g.pts.forEach(a => q.push([a[0] - 13, a[1] - 13], [a[0] + 13, a[1] + 13]));
      g.tools.forEach(t => q.push([t.end[0] + 15, t.end[1] - 15]));
      if (g.flow > 0) {
        const ex = g.lip[0] + g.R * 0.24, pool = clamp((g.flow - 0.7) / 0.3, 0, 1);
        const y = lerp(g.lip[1], g.floor, g.flow);
        q.push([ex + 18, y], [ex + g.R * 0.34 * pool, g.floor * pool + y * (1 - pool) + 26 * pool], [ex - g.R * 0.34 * pool, y]);
      }
      L.lines.forEach((t, i) => {
        const half = Math.min(p.w * 0.48, t.length * L.z * 0.28);
        q.push([p.x - half, L.top + i * L.z * 1.1], [p.x + half, L.top + i * L.z * 1.1 + L.z]);
      });
      const xs = q.map(a => a[0]), ys = q.map(a => a[1]);
      return [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)];
    },
    report(p) { const g = geo(p); return { state: names[Math.round(g.s)], anchors: { rim: [g.cx, g.cy], lip: [g.lip[0], g.lip[1]], bottom: g.rot(0, g.D) } }; }
  };
})();
