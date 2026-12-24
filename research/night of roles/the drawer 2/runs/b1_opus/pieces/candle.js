KINDS["candle"] = (function(){
  const names = ["new", "lit", "half", "stub", "out"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, k) => a + (b - a) * k;
  const track = (s, v) => { s = clamp(s, 0, v.length - 1); const i = Math.floor(s), j = Math.min(i + 1, v.length - 1); return lerp(v[i], v[j], s - i); };
  const rgb = h => { h = String(h).replace("#", ""); if (h.length === 3) h = h.replace(/./g, "$&$&"); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16) || 0); };
  const mix = (a, b, k) => { const A = rgb(a), B = rgb(b); return "#" + A.map((v, i) => Math.round(lerp(v, B[i], k)).toString(16).padStart(2, "0")).join(""); };
  const al = (h, a) => "rgba(" + rgb(h).join(",") + "," + a + ")";
  const plate = p => {
    const text = String(p.label == null ? "" : p.label), size = clamp(p.h * 0.065, 44, 76), h = size * 1.4;
    const w = Math.min(p.w * 0.94, Math.max(size * 3, text.length * size * 0.62 + size * 1.2));
    return { text, size, h, w, cy: p.y + p.h / 2 - h / 2 - 4 };
  };
  const drawPlate = (c, p) => {
    const l = plate(p); if (!l.text) return;
    c.fillStyle = "rgba(0,0,0,0.22)"; c.beginPath(); c.roundRect(p.x - l.w / 2, l.cy - l.h / 2 + 4, l.w, l.h, l.h * 0.25); c.fill();
    c.fillStyle = p.col.paper; c.beginPath(); c.roundRect(p.x - l.w / 2, l.cy - l.h / 2, l.w, l.h - 4, l.h * 0.25); c.fill();
    const room = l.w - l.size * 0.7; let size = l.size, text = l.text;
    c.font = "bold " + size + "px Arial";
    const w = c.measureText(text).width;
    if (w > room) { size = Math.max(40, Math.floor(size * room / w)); c.font = "bold " + size + "px Arial"; }
    while (text.length > 2 && c.measureText(text).width > room) text = text.slice(0, -2) + "\u2026";
    c.fillStyle = p.col.ink; c.textAlign = "center"; c.textBaseline = "middle";
    c.fillText(text, p.x, l.cy);
  };
  const BASE = 850;
  const geo = p => {
    const ah = p.h - plate(p).h - 14, u = Math.min(p.w / 960, ah / 980), s = clamp(p.s || 0, 0, 4);
    const h = track(s, [540, 540, 270, 90, 84]);
    return { u, s, ox: p.x, oy: p.y - p.h / 2 + ah - 980 * u, h, top: BASE - h,
      flame: track(s, [0, 1, 0.95, 0.55, 0]), pool: track(s, [0, 0.06, 0.4, 1, 1]), drip: track(s, [0, 0.08, 1, 0.7, 0.7]),
      smoke: clamp((s - 3.35) / 0.65, 0, 1), burnt: clamp(s * 2, 0, 1) };
  };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, t = p.t || 0, top = g.top, f = g.flame;
      const wax = mix(col.paper, "#fff1d0", 0.35), waxDark = mix(wax, "#7a5a3a", 0.38), waxLight = mix(wax, "#ffffff", 0.6);
      const fire = mix(col.accent, "#ff9a1f", 0.6), dish = col.second;
      c.save();
      c.beginPath(); c.rect(p.x - p.w / 2, p.y - p.h / 2, p.w, p.h); c.clip();
      c.save();
      c.translate(g.ox, g.oy); c.scale(g.u, g.u); c.lineCap = "round"; c.lineJoin = "round";
      const glow = a => {
        if (f < 0.01) return;
        const y = top - 90 * f, r = 215 * f, gr = c.createRadialGradient(0, y, 0, 0, y, r);
        gr.addColorStop(0, al(fire, a)); gr.addColorStop(0.45, al(fire, a * 0.4)); gr.addColorStop(1, al(fire, 0));
        c.fillStyle = gr; c.beginPath(); c.arc(0, y, r, 0, 7); c.fill();
      };
      glow(0.6 + 0.05 * Math.sin(t * 6));
      // dish
      c.fillStyle = "rgba(0,0,0,0.28)"; c.beginPath(); c.ellipse(0, 936, 300, 22, 0, 0, 7); c.fill();
      c.strokeStyle = mix(dish, "#000000", 0.2); c.lineWidth = 24; c.beginPath(); c.arc(365, 856, 46, 0, 7); c.stroke();
      const dg = c.createLinearGradient(-330, 0, 330, 0);
      dg.addColorStop(0, mix(dish, "#ffffff", 0.18)); dg.addColorStop(0.4, dish); dg.addColorStop(1, mix(dish, "#000000", 0.38));
      c.fillStyle = dg; c.beginPath(); c.moveTo(-330, BASE); c.bezierCurveTo(-310, 915, -200, 938, -150, 940); c.lineTo(150, 940); c.bezierCurveTo(200, 938, 310, 915, 330, BASE); c.closePath(); c.fill();
      c.fillStyle = mix(dish, "#ffffff", 0.25); c.beginPath(); c.ellipse(0, BASE, 330, 66, 0, 0, 7); c.fill();
      c.fillStyle = mix(dish, "#000000", 0.16); c.beginPath(); c.ellipse(0, BASE + 3, 298, 53, 0, 0, 7); c.fill();
      // pool of wax
      const prx = 96 + 160 * g.pool, pry = 22 + 22 * g.pool;
      c.fillStyle = waxDark; c.beginPath(); c.ellipse(0, BASE + 7 * g.pool, prx, pry, 0, 0, 7); c.fill();
      c.fillStyle = wax; c.beginPath(); c.ellipse(0, BASE, prx, pry, 0, 0, 7); c.fill();
      c.strokeStyle = al("#ffffff", 0.6 * g.pool); c.lineWidth = 5; c.beginPath(); c.ellipse(0, BASE, prx * 0.88, pry * 0.78, 0, 2.5, 3.9); c.stroke();
      // body
      const W = 95, foot = W + 34 * g.pool, bend = Math.min(60, g.h * 0.6);
      const bg = c.createLinearGradient(-foot, 0, foot, 0);
      bg.addColorStop(0, mix(wax, waxDark, 0.35)); bg.addColorStop(0.28, waxLight); bg.addColorStop(0.55, wax); bg.addColorStop(1, waxDark);
      c.fillStyle = bg; c.beginPath(); c.moveTo(-W, top); c.lineTo(-W, BASE - bend); c.quadraticCurveTo(-W, BASE, -foot, BASE);
      c.ellipse(0, BASE, foot, 22 + 6 * g.pool, 0, Math.PI, 0, true);
      c.quadraticCurveTo(W, BASE, W, BASE - bend); c.lineTo(W, top); c.closePath(); c.fill();
      // light through the wax under the flame
      if (f > 0.01) {
        const d = Math.min(g.h, 200), lg = c.createLinearGradient(0, top, 0, top + d);
        lg.addColorStop(0, al(fire, 0.4 * Math.min(1, f * 1.5))); lg.addColorStop(1, al(fire, 0));
        c.fillStyle = lg; c.fillRect(-W, top, W * 2, d);
      }
      // rim and melted hollow
      c.fillStyle = waxLight; c.beginPath(); c.ellipse(0, top, W, 22, 0, 0, 7); c.fill();
      c.fillStyle = mix(waxLight, mix(waxDark, fire, 0.4), 0.25 + 0.4 * g.burnt); c.beginPath(); c.ellipse(0, top + 2, W * (0.5 + 0.28 * g.burnt), 11 + 4 * g.burnt, 0, 0, 7); c.fill();
      // drips
      [[-90, 0.62, 28, 4], [-48, 0.36, 24, 17], [10, 0.55, 26, 20], [54, 0.28, 22, 16], [90, 0.78, 28, 4]].forEach(d => {
        const w = d[2] * Math.min(1, g.drip * 2.5), len = Math.max(w, g.h * d[1] * g.drip); if (w < 1) return;
        const y = top + d[3] - w / 2;
        c.fillStyle = waxDark; c.beginPath(); c.roundRect(d[0] - w / 2 + 3, y + 3, w, len, w / 2); c.fill();
        c.fillStyle = mix(wax, waxLight, 0.5); c.beginPath(); c.roundRect(d[0] - w / 2, y, w, len, w / 2); c.fill();
        c.beginPath(); c.arc(d[0], y + len - w * 0.5, w * 0.62, 0, 7); c.fill();
        c.fillStyle = "rgba(255,255,255,0.75)"; c.beginPath(); c.arc(d[0] - w * 0.18, y + len - w * 0.6, w * 0.14, 0, 7); c.fill();
      });
      // wick
      c.strokeStyle = mix(mix(col.ink, col.paper, 0.55), "#3a2c26", g.burnt * 0.6); c.lineWidth = 9;
      c.beginPath(); c.moveTo(0, top + 3); c.quadraticCurveTo(-2, top - 18, 6 * g.burnt, top - 34); c.stroke();
      // flame
      if (f > 0.01) {
        const sway = (Math.sin(t * 7) * 7 + Math.sin(t * 11.3) * 4) * f, tall = 1 + 0.05 * Math.sin(t * 9.1);
        const tongue = (k, color) => {
          const h = 175 * f * k * tall, w = 44 * f * k, y = top - 12;
          c.fillStyle = color; c.beginPath(); c.moveTo(0, y);
          c.bezierCurveTo(-w * 1.5, y - h * 0.08, -w * 1.15, y - h * 0.5, sway * k, y - h);
          c.bezierCurveTo(w * 1.15, y - h * 0.5, w * 1.5, y - h * 0.08, 0, y); c.fill();
        };
        tongue(1, fire); tongue(0.74, mix(fire, "#ffe27a", 0.7)); tongue(0.45, "#fffbe6");
        glow(0.16);
      }
      // smoke
      if (g.smoke > 0.01) {
        const L = 470 * g.smoke, A = 95 * g.smoke, n = 60, pts = [];
        for (let i = 0; i <= n; i++) { const q = i / n, a = q * 11 - t * 0.9; pts.push([4 + A * q * Math.sin(a), top - 36 - L * q + A * 0.6 * q * Math.cos(a)]); }
        const grey = mix(col.ink, col.paper, 0.6), sg = c.createLinearGradient(0, top - 36, 0, top - 36 - L - A * 0.6);
        sg.addColorStop(0, al(grey, 0.9 * g.smoke)); sg.addColorStop(0.6, al(grey, 0.65 * g.smoke)); sg.addColorStop(1, al(grey, 0.12 * g.smoke));
        const L1 = [], R1 = [];
        pts.forEach((q, i) => {
          const a = pts[Math.max(0, i - 1)], b = pts[Math.min(n, i + 1)], dx = b[0] - a[0], dy = b[1] - a[1], m = Math.hypot(dx, dy) || 1;
          const w = 4 + 11 * Math.sin(Math.PI * Math.min(1, i / n * 0.85 + 0.08));
          L1.push([q[0] - dy / m * w, q[1] + dx / m * w]); R1.unshift([q[0] + dy / m * w, q[1] - dx / m * w]);
        });
        c.fillStyle = sg; c.beginPath(); L1.concat(R1).forEach((q, i) => i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])); c.closePath(); c.fill("nonzero");
      }
      c.restore();
      drawPlate(c, p);
      c.restore();
    },
    box(p) {
      const g = geo(p), l = plate(p);
      let y = g.top - 39;
      if (g.flame > 0.01) y = Math.min(y, g.top - 305 * g.flame);
      if (g.smoke > 0.01) y = Math.min(y, g.top - 36 - 540 * g.smoke);
      const hw = l.text ? l.w / 2 : 0;
      return [Math.min(g.ox - 330 * g.u, p.x - hw), g.oy + Math.max(0, y) * g.u, Math.max(g.ox + 423 * g.u, p.x + hw), l.text ? l.cy + l.h / 2 + 4 : g.oy + 958 * g.u];
    },
    report(p) {
      const g = geo(p), P = (x, y) => [g.ox + x * g.u, g.oy + y * g.u];
      return { state: names[Math.round(g.s)], anchors: { top: P(0, g.top), wick: P(0, g.top - 34), base: P(0, BASE), label: [p.x, plate(p).cy] } };
    }
  };
})();
