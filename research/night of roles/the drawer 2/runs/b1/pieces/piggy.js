KINDS["piggy"] = (function(){
  const names = ["empty", "coins", "half", "full", "broken"];
  const cl = (v, a, b) => Math.max(a, Math.min(b, v));
  const at = (s, v) => { s = cl(s, 0, v.length - 1); const i = Math.floor(s), j = Math.min(i + 1, v.length - 1); return v[i] + (v[j] - v[i]) * (s - i); };
  const geo = p => {
    const sw = at(p.s, [1, 1, 1, 1.12, 1.08]);
    return { k: Math.min(p.w / 960, p.h / 1100), rx: 300 * sw, ry: 230 * sw, level: at(p.s, [0, 0.18, 0.5, 1.05, 0.12]), fall: cl(1 - Math.abs(p.s - 1), 0, 1), br: cl(p.s - 3, 0, 1) };
  };
  const tag = (p, k) => {
    const text = String(p.label || ""), max = p.w * 0.84;
    let size = Math.max(40, Math.round(80 * k));
    size = Math.max(40, Math.min(size, Math.floor(max / Math.max(1, text.length * 0.62))));
    const w = Math.min(max, text.length * size * 0.62);
    return { text, size, max, w: w + size, h: size * 1.5, y: Math.min(p.y + 465 * k, p.y + p.h / 2 - size * 0.8) };
  };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, t = p.t || 0, rx = g.rx, ry = g.ry;
      c.save();
      c.translate(p.x, p.y); c.scale(g.k, g.k);
      const oval = (x, y, a, b, fill) => { c.fillStyle = fill; c.beginPath(); c.ellipse(x, y, a, b, 0, 0, Math.PI * 2); c.fill(); };
      const coin = (x, y, a, b) => { oval(x, y, a, b, col.accent); c.strokeStyle = "rgba(0,0,0,0.45)"; c.lineWidth = 4; c.stroke(); oval(x, y, a * 0.5, b * 0.5, "rgba(255,255,255,0.3)"); };
      const pig = () => {
        [-180, -80, 80, 180].forEach(x => { c.fillStyle = col.second; c.beginPath(); c.roundRect(x - 36, 160, 72, 135, 20); c.fill(); });
        c.strokeStyle = col.second; c.lineWidth = 16; c.lineCap = "round";
        c.beginPath(); c.moveTo(-rx + 10, -30); c.bezierCurveTo(-rx - 70, -40, -rx - 40, -130, -rx - 15, -75); c.stroke();
        oval(0, 0, rx, ry, col.second);
        c.fillStyle = col.second; c.beginPath(); c.moveTo(rx * 0.45, -ry * 0.75); c.lineTo(rx * 0.72, -ry - 75); c.lineTo(rx * 0.85, -ry * 0.45); c.fill();
        oval(rx - 5, 5, 72, 90, col.second);
        oval(rx + 30, 5, 48, 66, col.second); oval(rx + 30, 5, 48, 66, "rgba(0,0,0,0.12)");
        oval(rx + 20, -16, 10, 16, "rgba(0,0,0,0.55)"); oval(rx + 45, 24, 10, 16, "rgba(0,0,0,0.55)");
        oval(rx * 0.66, -ry * 0.32, 17, 17, "#222");
        oval(-rx * 0.3, -ry * 0.65, rx * 0.3, ry * 0.13, "rgba(255,255,255,0.3)");
        c.fillStyle = "#222"; c.beginPath(); c.roundRect(-65, -ry + 14, 130, 22, 11); c.fill();
        c.save();
        oval(-50, 30, 138, 138, col.paper);
        c.beginPath(); c.arc(-50, 30, 138, 0, Math.PI * 2); c.clip();
        const fillH = 290 * g.level;
        for (let r = 0; r < 10; r++) {
          const q = cl((fillH - r * 29) / 29, 0, 1);
          if (q <= 0) break;
          for (let i = 0; i < 6; i++) coin(-190 + i * 58 + (r % 2) * 28, 153 - r * 29, 33 * q, 19 * q);
        }
        c.restore();
        c.strokeStyle = col.ink; c.lineWidth = 12; c.beginPath(); c.arc(-50, 30, 138, 0, Math.PI * 2); c.stroke();
      };
      oval(0, 298, 340, 30, "rgba(0,0,0,0.22)");
      if (g.br <= 0) pig();
      else {
        const zig = [[105, -420], [105, -240], [155, -160], [100, -80], [160, 10], [105, 100], [150, 180], [110, 330]];
        [-1, 1].forEach(side => {
          c.save();
          c.translate(side * 55 * g.br, 0);
          c.translate(side * 100, 290); c.rotate(side * 0.06 * g.br); c.translate(-side * 100, -290);
          c.beginPath(); c.moveTo(side * 600, -420);
          zig.forEach(z => c.lineTo(z[0], z[1]));
          c.lineTo(side * 600, 330); c.closePath(); c.clip();
          pig();
          c.strokeStyle = "#222"; c.lineWidth = 9; c.beginPath();
          zig.forEach((z, i) => {
            const half = Math.abs(z[1]) <= ry ? rx * Math.sqrt(1 - z[1] * z[1] / (ry * ry)) : 0;
            const x = Math.min(z[0], half);
            if (i > 1 && i < 7) c.lineTo(x, z[1]); else if (i === 1) c.moveTo(Math.min(z[0], half || 105), -ry + 5);
          });
          c.globalAlpha = Math.min(1, g.br * 4); c.stroke();
          c.restore();
        });
        const a = g.br;
        c.save(); c.globalAlpha = Math.min(1, a * 3);
        [[-420, 315], [-355, 345], [-285, 312], [-215, 352], [-140, 322], [-65, 355], [10, 320], [85, 350], [135, 310], [215, 345], [290, 315], [365, 350], [425, 318], [-20, 290]].forEach((f, i) => {
          const sx = 110 + (i % 3) * 12, x = sx + (f[0] - sx) * a, y = 60 + (f[1] - 60) * a * a;
          coin(x, y, 40, 40 - 22 * a);
        });
        c.restore();
      }
      if (g.fall > 0) {
        c.save(); c.globalAlpha = Math.min(1, g.fall * 2);
        for (let i = 0; i < 3; i++) {
          const u = (t * 0.7 + i / 3) % 1;
          coin(Math.sin(i * 2.1) * 14 * (1 - u), -ry - 200 + 190 * u * u, 40, 30);
        }
        c.restore();
      }
      c.restore();
      const l = tag(p, g.k);
      if (l.text) {
        c.save();
        c.fillStyle = col.paper; c.beginPath(); c.roundRect(p.x - l.w / 2, l.y - l.h / 2, l.w, l.h, 18); c.fill();
        c.fillStyle = col.ink; c.font = "bold " + l.size + "px Arial"; c.textAlign = "center"; c.textBaseline = "middle";
        c.fillText(l.text, p.x, l.y, l.max);
        c.restore();
      }
    },
    box(p) {
      const g = geo(p), l = tag(p, g.k), lw = l.text ? l.w / 2 : 0;
      let x0 = -g.rx - 55 - 65 * g.br, x1 = g.rx + 80 + 70 * g.br, top = -g.ry - 75, bot = 328;
      if (g.br > 0) { x0 = Math.min(x0, -465 * g.br); x1 = Math.max(x1, 465 * g.br); bot = 328 + 40 * g.br; }
      if (g.fall > 0) top = Math.min(top, -g.ry - 232);
      return [p.x + Math.min(x0 * g.k, -lw), p.y + top * g.k, p.x + Math.max(x1 * g.k, lw), l.text ? l.y + l.h / 2 : p.y + bot * g.k];
    },
    report(p) {
      const g = geo(p);
      return { state: names[Math.round(cl(p.s, 0, 4))], anchors: { slot: [p.x, p.y - (g.ry - 25) * g.k], window: [p.x - 50 * g.k, p.y + 30 * g.k] } };
    }
  };
})();
