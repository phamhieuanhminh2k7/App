KINDS["loaf"] = (function(){
  const names = ["raw", "risen", "cooling", "sliced"];
  const cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const ease = u => u * u * (3 - 2 * u);
  const mix = (a, b, u) => a + (b - a) * u;
  const hex = (a, b, u) => "rgb(" + [0, 1, 2].map(i => Math.round(mix(parseInt(a.substr(1 + i * 2, 2), 16), parseInt(b.substr(1 + i * 2, 2), 16), u))).join(",") + ")";
  const geo = p => {
    const s = cl(p.s, 0, 3), k = Math.min(p.w / 960, p.h / 1100);
    const rise = ease(cl(s)), out = ease(cl(s - 1)), cut = ease(cl(s - 2));
    const bottom = mix(215, 228, out) - Math.sin(Math.PI * out) * 240;
    const dome = mix(16, 170, rise), cx = mix(0, -160, cut), half = mix(255, 220, cut);
    return { s, k, rise, out, cut, bottom, dome, cx, half, top: bottom - 195 - dome };
  };
  const label = (c, p, k) => {
    const words = String(p.label || "").split(/\s+/).filter(Boolean), min = 40 / k;
    let size = Math.max(72, min), lines, wide;
    for (;;) {
      c.font = "bold " + size + "px Arial"; lines = [];
      words.forEach(w => { const n = lines.length, t = n ? lines[n - 1] + " " + w : w; if (n && c.measureText(t).width <= 900) lines[n - 1] = t; else lines.push(w); });
      wide = Math.max(0, ...lines.map(l => c.measureText(l).width));
      if ((wide <= 900 && lines.length * size * 1.15 <= 230) || size <= min) break;
      size = Math.max(min, size - 2);
    }
    return { size, lines, wide };
  };
  const loafPath = (c, x, half, bottom, dome) => {
    const sh = bottom - 195;
    c.beginPath(); c.moveTo(x - half, bottom);
    c.lineTo(x - half - 15, sh);
    c.bezierCurveTo(x - half - 10, sh - dome * 1.33, x + half + 10, sh - dome * 1.33, x + half + 15, sh);
    c.lineTo(x + half, bottom); c.closePath();
  };
  const slice = (c, crust, crumb) => {
    const path = () => { c.beginPath(); c.moveTo(-72, 0); c.lineTo(-78, -225); c.bezierCurveTo(-110, -335, 110, -335, 78, -225); c.lineTo(72, 0); c.closePath(); };
    path(); c.fillStyle = crumb; c.fill(); c.lineWidth = 18; c.lineJoin = "round"; c.strokeStyle = crust; c.stroke();
    c.fillStyle = "#c99550";
    [[-30, -60], [25, -110], [-20, -180], [35, -220], [10, -40], [-40, -125]].forEach(q => { c.beginPath(); c.ellipse(q[0], q[1], 9, 6, 0.5, 0, 7); c.fill(); });
  };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, t = p.t || 0;
      const crust = hex("#f3e4b4", "#bd7a2c", g.rise), light = hex("#fff2cc", "#e3a94e", g.rise);
      c.save(); c.translate(p.x, p.y); c.scale(g.k, g.k);
      if (g.out > 0) {
        c.save(); c.globalAlpha *= g.out; c.strokeStyle = col.paper; c.lineWidth = 9; c.lineCap = "round";
        c.beginPath(); c.moveTo(-420, 236); c.lineTo(420, 236);
        for (let x = -390; x <= 390; x += 60) { c.moveTo(x, 236); c.lineTo(x, 256); }
        c.moveTo(-420, 256); c.lineTo(420, 256); c.moveTo(-360, 256); c.lineTo(-375, 285); c.moveTo(360, 256); c.lineTo(375, 285);
        c.stroke(); c.restore();
      }
      loafPath(c, g.cx, g.half, g.bottom, g.dome); c.fillStyle = crust; c.fill();
      c.save(); c.clip(); c.fillStyle = light; c.beginPath(); c.ellipse(g.cx - 30, g.bottom - 195 - g.dome * 0.45, g.half * 0.72, g.dome * 0.25 + 4, 0, 0, 7); c.fill(); c.restore();
      if (g.rise > 0) {
        c.save(); c.globalAlpha *= g.rise; c.strokeStyle = "#f2cf85"; c.lineWidth = 14; c.lineCap = "round";
        c.beginPath(); c.moveTo(g.cx - 130, g.bottom - 195 - g.dome * 0.7); c.quadraticCurveTo(g.cx, g.bottom - 195 - g.dome * 0.95, g.cx + 120, g.bottom - 195 - g.dome * 0.65); c.stroke(); c.restore();
      }
      if (g.cut > 0) {
        c.save(); c.globalAlpha *= cl(g.cut * 3);
        c.translate(g.cx + g.half - 30, g.bottom - 4); c.scale(0.55, 0.96); slice(c, crust, "#f7dfa0"); c.restore();
        [[120, -0.1], [300, -0.22]].forEach(q => {
          c.save(); c.globalAlpha *= cl(g.cut * 3);
          c.translate(mix(g.cx + g.half - 40, q[0], g.cut), 226); c.rotate(q[1] * g.cut); slice(c, crust, "#f7dfa0"); c.restore();
        });
      }
      if (g.out < 1) {
        c.save(); c.globalAlpha *= 1 - g.out; c.translate(0, g.out * 40);
        c.fillStyle = "#98a2ad"; c.beginPath(); c.moveTo(-290, 20); c.lineTo(290, 20); c.lineTo(260, 225); c.lineTo(-260, 225); c.closePath(); c.fill();
        c.fillStyle = "#c7cfd8"; c.beginPath(); c.roundRect(-310, 10, 620, 28, 12); c.fill();
        c.fillStyle = "rgba(255,255,255,0.4)"; c.fillRect(-230, 55, 30, 140);
        c.restore();
      }
      if (g.out > 0) {
        c.save(); c.globalAlpha *= g.out * (1 - 0.4 * g.cut); c.strokeStyle = col.paper; c.lineWidth = 11; c.lineCap = "round";
        [-140, 0, 140].forEach((dx, i) => {
          c.beginPath();
          for (let j = 0; j <= 14; j++) { const f = j / 14, x = g.cx + dx + Math.sin(f * 7 - t * 2.5 + i * 2) * 24, y = g.top - 25 - f * 120 * g.out; j ? c.lineTo(x, y) : c.moveTo(x, y); }
          c.stroke();
        });
        c.restore();
      }
      const kn = Math.sin(Math.PI * cl(g.s - 2));
      if (kn > 0.001) {
        c.save(); c.globalAlpha *= cl(kn * 2.5); c.translate(g.cx + g.half + 5, -250 + kn * 300);
        c.fillStyle = "#dfe5ea"; c.beginPath(); c.moveTo(-10, -170); c.lineTo(22, -170); c.lineTo(22, 120); c.lineTo(-10, 80); c.closePath(); c.fill();
        c.fillStyle = col.accent; c.beginPath(); c.roundRect(-18, -270, 48, 110, 16); c.fill();
        c.restore();
      }
      const l = label(c, p, g.k);
      c.fillStyle = col.paper; c.font = "bold " + l.size + "px Arial"; c.textAlign = "center"; c.textBaseline = "middle";
      l.lines.forEach((line, i) => c.fillText(line, 0, 320 + l.size * (0.6 + 1.15 * i)));
      c.restore();
    },
    box(p) {
      const g = geo(p);
      p.ctx;
      const lines = String(p.label || "").trim();
      let x = g.out < 1 ? 310 : 270, y0 = g.top, y1 = 225 + g.out * 40;
      if (g.out > 0) { x = Math.max(x, 425); y0 = Math.min(y0, g.top - 25 - 120 * g.out - 6); y1 = Math.max(y1, 290); }
      const kn = Math.sin(Math.PI * cl(g.s - 2));
      if (kn > 0.001) y0 = Math.min(y0, -520 + kn * 300);
      if (lines) {
        const c = typeof OffscreenCanvas !== "undefined" ? new OffscreenCanvas(1, 1).getContext("2d") : document.createElement("canvas").getContext("2d");
        const l = label(c, p, g.k);
        x = Math.max(x, l.wide / 2); y1 = Math.max(y1, 320 + l.size * (1.1 + 1.15 * (l.lines.length - 1)));
      }
      return [p.x - x * g.k, p.y + y0 * g.k, p.x + x * g.k, p.y + y1 * g.k];
    },
    report(p) { const g = geo(p); return { state: names[Math.round(g.s)], anchors: { top: [p.x + g.cx * g.k, p.y + g.top * g.k], loaf: [p.x + g.cx * g.k, p.y + (g.bottom - 140) * g.k] } }; }
  };
})();
