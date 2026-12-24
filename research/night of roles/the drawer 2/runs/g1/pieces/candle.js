KINDS["candle"] = (function(){
  const names = ["new", "lit", "half", "stub", "out"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const at = (s, v) => { s = clamp(s, 0, v.length - 1); const i = Math.floor(s), j = Math.min(i + 1, v.length - 1); return v[i] + (v[j] - v[i]) * (s - i); };
  const lum = h => { const n = parseInt(String(h).slice(1), 16); return 0.3 * (n >> 16 & 255) + 0.6 * (n >> 8 & 255) + 0.1 * (n & 255); };
  function geo(p) {
    const k = Math.min(p.w / 960, p.h / 1100), H = at(p.s, [600, 600, 300, 90, 90]);
    const text = p.label == null ? "" : String(p.label), fs = Math.max(72, 40 / k);
    const tw = text ? clamp(text.length * fs * 0.62 + 90, 240, 900) : 0, th = fs * 1.4;
    const top = 300 - H, flame = at(p.s, [0, 1, 1, 0.55, 0]), smoke = at(p.s, [0, 0, 0, 0, 1]);
    return { k, H, top, text, fs, tw, th, flame, smoke, pool: at(p.s, [0, 90, 150, 235, 235]), drip: at(p.s, [0, 0.08, 1, 1, 1]) };
  }
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, t = p.t || 0, top = g.top, W = 85;
      const contrast = Math.abs(lum(col.ink) - lum(col.ground)) > Math.abs(lum(col.paper) - lum(col.ground)) ? col.ink : col.paper;
      c.save();
      c.beginPath(); c.rect(p.x - p.w / 2, p.y - p.h / 2, p.w, p.h); c.clip();
      c.translate(p.x, p.y); c.scale(g.k, g.k);
      const oval = (x, y, rx, ry, fill, a) => { c.save(); c.globalAlpha *= a === undefined ? 1 : a; c.fillStyle = fill; c.beginPath(); c.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); c.fill(); c.restore(); };
      oval(0, 358, 300, 34, "#000000", 0.22);
      oval(0, 325, 285, 62, col.second);
      oval(0, 325, 285, 62, "#000000", 0.25);
      oval(0, 308, 285, 58, col.second);
      oval(0, 306, 245, 45, "#000000", 0.15);
      if (g.flame > 0.001) {
        const fy = top - 90, r = 150 * Math.sqrt(g.flame) * (0.96 + 0.04 * Math.sin(t * 9));
        const gr = c.createRadialGradient(0, fy, 0, 0, fy, r);
        gr.addColorStop(0, "rgba(255,200,80,0.75)"); gr.addColorStop(1, "rgba(255,200,80,0)");
        c.fillStyle = gr; c.beginPath(); c.arc(0, fy, r, 0, Math.PI * 2); c.fill();
      }
      if (g.pool > 1) oval(0, 303, g.pool, g.pool * 0.17, col.paper);
      const body = () => { c.beginPath(); c.moveTo(-W, top); c.lineTo(-W, 292); c.quadraticCurveTo(0, 320, W, 292); c.lineTo(W, top); c.closePath(); };
      body(); c.fillStyle = col.paper; c.fill();
      c.strokeStyle = "rgba(0,0,0,0.3)"; c.lineWidth = 5; c.stroke();
      c.fillStyle = "rgba(0,0,0,0.13)"; c.fillRect(W * 0.35, top, W * 0.65, g.H - 8);
      oval(0, top, W, 22, col.paper);
      oval(0, top, W * 0.72, 14, "#000000", 0.12);
      c.beginPath(); c.ellipse(0, top, W, 22, 0, 0, Math.PI * 2); c.stroke();
      if (g.drip > 0.001) {
        const drips = [[-70, 0.75, 17], [-25, 0.35, 13], [48, 0.55, 15], [78, 0.9, 14]];
        for (const d of drips) {
          const y0 = top + 14, len = Math.max(0, (290 - y0) * d[1] * g.drip), r = d[2] * Math.min(1, g.drip * 3);
          c.strokeStyle = col.paper; c.lineCap = "round"; c.lineWidth = r * 1.5;
          c.beginPath(); c.moveTo(d[0], y0); c.lineTo(d[0], y0 + len); c.stroke();
          oval(d[0], y0 + len, r, r * 1.25, col.paper);
          oval(d[0] + r * 0.35, y0 + len, r * 0.3, r * 0.7, "#000000", 0.12);
        }
      }
      c.strokeStyle = "#2b2320"; c.lineWidth = 9; c.lineCap = "round";
      c.beginPath(); c.moveTo(0, top + 2); c.quadraticCurveTo(-2, top - 24, 8, top - 40); c.stroke();
      if (g.flame > 0.001) {
        const f = g.flame, sway = Math.sin(t * 7) * 8 * f, h = 140 * f * (1 + 0.06 * Math.sin(t * 11)), base = top - 30;
        const shape = (w, hh, fill) => { c.fillStyle = fill; c.beginPath(); c.moveTo(sway, base - hh); c.bezierCurveTo(w * 0.4, base - hh * 0.6, w, base - hh * 0.35, w * 0.7, base - hh * 0.08); c.quadraticCurveTo(0, base + hh * 0.14, -w * 0.7, base - hh * 0.08); c.bezierCurveTo(-w, base - hh * 0.35, -w * 0.4, base - hh * 0.6, sway, base - hh); c.fill(); };
        shape(52 * f, h, "#ff9a2e"); shape(30 * f, h * 0.65, "#ffe27a"); shape(13 * f, h * 0.35, "#ffffff");
      }
      if (g.smoke > 0.001) {
        const len = 300 * g.smoke, y0 = top - 44;
        c.globalAlpha = g.smoke * 0.75; c.strokeStyle = contrast; c.lineCap = "round"; c.lineWidth = 12;
        c.beginPath();
        for (let i = 0; i <= 40; i++) { const u = i / 40, x = 8 + Math.sin(u * 8 - t * 2.5) * 55 * u, y = y0 - len * u; if (i) c.lineTo(x, y); else c.moveTo(x, y); }
        c.stroke(); c.globalAlpha = 1;
      }
      if (g.text) {
        c.fillStyle = col.paper; c.beginPath(); c.roundRect(-g.tw / 2, 470 - g.th / 2, g.tw, g.th, 24); c.fill();
        c.strokeStyle = col.ink; c.lineWidth = 5; c.stroke();
        c.fillStyle = col.ink; c.font = "bold " + g.fs + "px Arial"; c.textAlign = "center"; c.textBaseline = "middle";
        c.fillText(g.text, 0, 472, g.tw - 50);
      }
      c.restore();
    },
    box(p) {
      const g = geo(p), x = Math.max(300, g.tw / 2);
      let y0 = g.top - 45;
      if (g.flame > 0.001) y0 = Math.min(y0, g.top - 90 - 150 * Math.sqrt(g.flame));
      if (g.smoke > 0.001) y0 = Math.min(y0, g.top - 50 - 300 * g.smoke);
      const y1 = g.text ? 470 + g.th / 2 : 392;
      return [p.x - x * g.k, Math.max(p.y - p.h / 2, p.y + y0 * g.k), p.x + x * g.k, Math.min(p.y + p.h / 2, p.y + y1 * g.k)];
    },
    report(p) { const g = geo(p); return { state: names[Math.round(clamp(p.s, 0, 4))], anchors: { top: [p.x, p.y + g.top * g.k], base: [p.x, p.y + 325 * g.k] } }; }
  };
})();
