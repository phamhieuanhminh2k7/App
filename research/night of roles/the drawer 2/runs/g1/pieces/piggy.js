KINDS["piggy"] = (function(){
  const names = ["empty", "coins", "half", "full", "broken"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const at = (s, v) => { s = clamp(s, 0, v.length - 1); const i = Math.floor(s), j = Math.min(i + 1, v.length - 1); return v[i] + (v[j] - v[i]) * (s - i); };
  function geo(p) {
    const k = Math.min(p.w / 960, p.h / 1100), s = clamp(p.s, 0, 4);
    const text = p.label == null ? "" : String(p.label), fs = Math.max(72, 40 / k);
    const tw = text ? clamp(text.length * fs * 0.62 + 90, 240, 900) : 0, th = fs * 1.4;
    const sw = at(s, [1, 1, 1.02, 1.14, 1.1]), rx = 290 * sw, ry = 205 * sw, cy = 285 - ry, b = clamp(s - 3, 0, 1);
    return { k, s, text, fs, tw, th, sw, rx, ry, cy, b, split: clamp((b - 0.25) / 0.75, 0, 1), fill: at(s, [0, 0.17, 0.5, 1.05, 0.1]), fall: at(s, [0, 1, 1, 0, 0]) };
  }
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, t = p.t || 0, cx = -20, cy = g.cy, rx = g.rx, ry = g.ry;
      c.save();
      c.beginPath(); c.rect(p.x - p.w / 2, p.y - p.h / 2, p.w, p.h); c.clip();
      c.translate(p.x, p.y); c.scale(g.k, g.k);
      const oval = (x, y, a, b, fill, rot) => { c.fillStyle = fill; c.beginPath(); c.ellipse(x, y, a, b, rot || 0, 0, Math.PI * 2); c.fill(); };
      const coin = (x, y, r, flat, rot) => { if (r < 1) return; oval(x, y, r, r * flat, "#a97c1e", rot); oval(x, y - 3, r, r * flat, "#f2c14e", rot); oval(x, y - 3, r * 0.55, r * flat * 0.55, "#ffdc7c", rot); };
      oval(cx, 335, rx * (1 + 0.15 * g.split), 30, "rgba(0,0,0,0.22)");
      const pig = () => {
        for (const d of [-0.6, -0.3, 0.3, 0.6]) {
          c.fillStyle = col.accent; c.beginPath(); c.roundRect(cx + d * rx - 34, 230, 68, 105, 18); c.fill();
          c.fillStyle = "rgba(0,0,0,0.25)"; c.fillRect(cx + d * rx - 34, 312, 68, 16);
        }
        c.strokeStyle = col.accent; c.lineWidth = 16; c.lineCap = "round";
        c.beginPath(); c.moveTo(cx - rx + 10, cy - 20); c.bezierCurveTo(cx - rx - 65, cy - 20, cx - rx - 40, cy - 100, cx - rx - 12, cy - 60); c.stroke();
        const ear = (x, fill) => { c.fillStyle = fill; c.beginPath(); c.moveTo(x - 50, cy - ry * 0.72); c.quadraticCurveTo(x - 5, cy - ry - 75, x + 25, cy - ry - 50); c.quadraticCurveTo(x + 55, cy - ry * 0.85, x + 45, cy - ry * 0.6); c.closePath(); c.fill(); };
        ear(cx + rx * 0.62, col.accent);
        oval(cx, cy, rx, ry, col.accent);
        oval(cx, cy + ry * 0.55, rx * 0.72, ry * 0.36, "rgba(0,0,0,0.08)");
        oval(cx - rx * 0.4, cy - ry * 0.62, rx * 0.26, ry * 0.13, "rgba(255,255,255,0.35)", -0.45);
        oval(cx + rx - 5, cy + 10, 65, 80, col.accent);
        oval(cx + rx + 12, cy + 10, 46, 62, "rgba(255,255,255,0.22)");
        oval(cx + rx + 1, cy + 10, 10, 18, "rgba(0,0,0,0.5)");
        oval(cx + rx + 31, cy + 10, 10, 18, "rgba(0,0,0,0.5)");
        oval(cx + rx * 0.66, cy - ry * 0.3, 17, 20, "#1d1d22");
        oval(cx + rx * 0.66 - 5, cy - ry * 0.3 - 7, 6, 6, "#ffffff");
        oval(cx - 20, cy - ry + 22, 75, 13, "#2b1d22");
        const wx = cx - 40, wy = cy + 10, r = 130 * g.sw;
        c.save();
        oval(wx, wy, r, r, "#eef4f6");
        c.beginPath(); c.arc(wx, wy, r, 0, Math.PI * 2); c.clip();
        const rows = 11, cols = 6, n = rows * cols;
        for (let i = 0; i < n; i++) {
          const q = clamp(g.fill * n - i, 0, 1);
          if (q <= 0) break;
          const row = Math.floor(i / cols), j = [2, 3, 1, 4, 0, 5][i % cols];
          coin(wx - r + (j + 0.5 + (row % 2 ? 0.2 : -0.2)) * r / 3, wy + r - 14 - row * (2 * r - 10) / (rows - 1), r * 0.21 * q, 0.55, ((i * 7) % 5 - 2) * 0.09);
        }
        c.restore();
        c.strokeStyle = col.paper; c.lineWidth = 18; c.beginPath(); c.arc(wx, wy, r, 0, Math.PI * 2); c.stroke();
        c.strokeStyle = "rgba(255,255,255,0.7)"; c.lineWidth = 10; c.beginPath(); c.arc(wx, wy, r - 28, 3.5, 4.4); c.stroke();
        ear(cx + rx * 0.42, col.accent);
        c.strokeStyle = "rgba(0,0,0,0.3)"; c.lineWidth = 5; c.stroke();
      };
      const zig = [[cx, cy - ry - 4], [cx + 30, cy - ry * 0.65], [cx - 30, cy - ry * 0.35], [cx + 25, cy - 10], [cx - 35, cy + ry * 0.3], [cx + 20, cy + ry * 0.65], [cx - 5, cy + ry + 4]];
      if (g.split <= 0) pig();
      else {
        for (const d of [-1, 1]) {
          c.save();
          c.translate(cx + d * (55 * g.split), 320); c.rotate(d * 0.11 * g.split); c.translate(-cx, -320);
          c.beginPath(); c.moveTo(cx, -600);
          for (const z of zig) c.lineTo(z[0], z[1]);
          c.lineTo(cx, 600); c.lineTo(d * 700, 600); c.lineTo(d * 700, -600); c.closePath(); c.clip();
          pig();
          c.strokeStyle = "#3a2027"; c.lineWidth = 12; c.beginPath();
          zig.forEach((z, i) => { if (i) c.lineTo(z[0], z[1]); else c.moveTo(z[0], z[1]); }); c.stroke();
          c.restore();
        }
      }
      if (g.b > 0 && g.split <= 0) {
        const m = clamp(g.b * 4, 0, 1) * (zig.length - 1);
        c.strokeStyle = "#3a2027"; c.lineWidth = 8; c.lineJoin = "round"; c.beginPath(); c.moveTo(zig[0][0], zig[0][1]);
        for (let i = 1; i < zig.length; i++) { const u = clamp(m - i + 1, 0, 1); if (u > 0) c.lineTo(zig[i - 1][0] + (zig[i][0] - zig[i - 1][0]) * u, zig[i - 1][1] + (zig[i][1] - zig[i - 1][1]) * u); }
        c.stroke();
      }
      if (g.split > 0) {
        for (let i = 0; i < 26; i++) {
          const u = clamp(g.split * 1.6 - (i % 7) * 0.09, 0, 1);
          if (u <= 0) continue;
          const tx = -400 + ((i * 11) % 26) * 31, ty = 325 + (i * 5) % 4 * 17;
          coin(cx + (tx - cx) * u, cy + 60 + (ty - cy - 60) * u * u - Math.sin(u * Math.PI) * 70, 30 * clamp(u * 4, 0, 1), 0.48, ((i % 5) - 2) * 0.12);
        }
      }
      if (g.fall > 0.001) {
        const end = cy - ry + 20;
        c.save();
        c.globalAlpha = g.fall;
        for (let i = 0; i < 3; i++) {
          const u = (t * 0.7 + i / 3 + 0.12) % 1, y = -430 + (end + 430) * u * u;
          c.save(); c.beginPath(); c.rect(-480, -550, 960, end + 550); c.clip();
          coin(cx - 20, y, 40, 0.35 + 0.6 * Math.abs(Math.cos(u * 5 + i)), 0);
          c.restore();
        }
        c.restore();
      }
      if (g.text) {
        c.fillStyle = col.paper; c.beginPath(); c.roundRect(-g.tw / 2, 475 - g.th / 2, g.tw, g.th, 24); c.fill();
        c.strokeStyle = col.ink; c.lineWidth = 5; c.stroke();
        c.fillStyle = col.ink; c.font = "bold " + g.fs + "px Arial"; c.textAlign = "center"; c.textBaseline = "middle";
        c.fillText(g.text, 0, 477, g.tw - 50);
      }
      c.restore();
    },
    box(p) {
      const g = geo(p);
      let x0 = -20 - g.rx - 55 - 85 * g.split, x1 = -20 + g.rx + 62 + 80 * g.split;
      if (g.split > 0) { x0 = Math.min(x0, -430); x1 = Math.max(x1, 405); }
      x0 = Math.min(x0, -g.tw / 2); x1 = Math.max(x1, g.tw / 2);
      const y0 = g.fall > 0.001 ? -470 : g.cy - g.ry - 65;
      const y1 = g.text ? 475 + g.th / 2 : g.split > 0 ? 392 : 365;
      return [Math.max(p.x - p.w / 2, p.x + x0 * g.k), p.y + y0 * g.k, Math.min(p.x + p.w / 2, p.x + x1 * g.k), Math.min(p.y + p.h / 2, p.y + y1 * g.k)];
    },
    report(p) { const g = geo(p); return { state: names[Math.round(g.s)], anchors: { slot: [p.x - 40 * g.k, p.y + (g.cy - g.ry + 22) * g.k], floor: [p.x - 20 * g.k, p.y + 335 * g.k] } }; }
  };
})();
