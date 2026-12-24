KINDS["oven"] = (function(){
  const names = ["open", "loaded", "baking", "done"];
  const cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const ease = u => u * u * (3 - 2 * u);
  const geo = p => {
    const s = cl(p.s, 0, 3), k = Math.min(p.w / 960, p.h / 1100);
    const open = 1 - ease(cl((s - 0.45) / 0.55)), a = open * Math.acos(-0.5);
    const yh = 240, H = 450, ct = Math.cos(a), spread = 1 + 0.12 * Math.sin(a);
    return { s, k, yh, H, ct, spread, top: yh - H * ct, done: ease(cl(s - 2)) };
  };
  const rr = (c, x, y, w, h, r, fill) => { c.fillStyle = fill; c.beginPath(); c.roundRect(x, y, w, h, r); c.fill(); };
  const fit = (c, text, x, y, size, maxW, min) => {
    c.font = "bold " + size + "px Arial";
    const w = c.measureText(text).width;
    if (w > maxW) c.font = "bold " + Math.max(min, Math.floor(size * maxW / w)) + "px Arial";
    c.fillText(text, x, y);
  };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, s = g.s, t = p.t || 0;
      c.save(); c.translate(p.x, p.y); c.scale(g.k, g.k);
      rr(c, -330, 290, 70, 30, 8, col.paper); rr(c, 260, 290, 70, 30, 8, col.paper);
      rr(c, -400, -420, 800, 720, 40, col.paper);
      rr(c, -355, -385, 330, 135, 18, col.ink); rr(c, 25, -385, 330, 135, 18, col.ink);
      const total = Math.max(0, Number(p.minutes) || 0);
      const left = s <= 1 ? total : s <= 2 ? total * (1 - 0.4 * (s - 1)) : total * 0.6 * (3 - s);
      const sec = Math.ceil(left * 60 - 1e-6);
      const clock = Math.floor(sec / 60) + ":" + String(sec % 60).padStart(2, "0");
      c.fillStyle = col.paper; c.textAlign = "center"; c.textBaseline = "middle";
      fit(c, String(p.degrees) + "°" + String(p.unit || ""), -190, -315, 80, 295, 40 / g.k);
      fit(c, clock, 190, -315, 80, 295, 40 / g.k);
      // cavity
      rr(c, -350, -215, 700, 450, 20, col.ink);
      const heat = ease(cl(s - 1)) * (1 - 0.75 * g.done);
      c.save(); c.globalAlpha *= heat * (0.82 + 0.18 * Math.sin(t * 4));
      const gr = c.createRadialGradient(0, 120, 30, 0, 80, 390);
      gr.addColorStop(0, "#ffd06a"); gr.addColorStop(0.5, "#ff7a1f"); gr.addColorStop(1, "rgba(200,50,0,0.25)");
      rr(c, -350, -215, 700, 450, 20, gr);
      c.strokeStyle = "#ffb347"; c.lineWidth = 12; c.beginPath(); c.moveTo(-300, 200); c.lineTo(300, 200); c.stroke();
      c.restore();
      c.strokeStyle = col.paper; c.lineWidth = 8; c.beginPath(); c.moveTo(-350, 150); c.lineTo(350, 150); c.stroke();
      // tin
      const u = ease(cl(s / 0.55));
      if (u > 0) {
        c.save(); c.globalAlpha *= cl(s * 5);
        c.translate(0, 148 + (1 - u) * 170); const z = 1 + (1 - u) * 0.25; c.scale(z, z);
        const rise = ease(cl(s - 1));
        c.fillStyle = rise > 0.5 ? "#d99a45" : "#f0dca6";
        c.beginPath(); c.ellipse(0, -100, 160, 14 + 66 * rise, 0, Math.PI, 2 * Math.PI); c.fill();
        c.fillStyle = "#9aa3ad"; c.beginPath(); c.moveTo(-180, -102); c.lineTo(180, -102); c.lineTo(155, 0); c.lineTo(-155, 0); c.closePath(); c.fill();
        rr(c, -192, -112, 384, 20, 8, "#c4ccd4");
        c.restore();
      }
      // door
      const P = (x, v) => [x * (1 + (g.spread - 1) * v), g.yh - v * g.H * g.ct];
      const quad = (x, v0, v1) => { [P(-x, v0), P(x, v0), P(x, v1), P(-x, v1)].forEach((q, i) => i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])); c.closePath(); };
      c.fillStyle = col.paper; c.beginPath(); quad(360, 0, 1); quad(270, 0.14, 0.78); c.fill("evenodd");
      c.strokeStyle = col.ink; c.lineWidth = 7; c.lineJoin = "round";
      c.beginPath(); quad(360, 0, 1); c.stroke(); c.beginPath(); quad(270, 0.14, 0.78); c.stroke();
      c.save(); c.globalAlpha *= 0.14; c.fillStyle = "#ffffff"; c.beginPath(); quad(270, 0.14, 0.78); c.fill(); c.restore();
      const hy = P(0, 0.9)[1];
      rr(c, -230, hy - 14, 460, 28, 14, col.accent);
      // steam and bell
      const d = g.done;
      if (d > 0) {
        c.save(); c.globalAlpha *= d; c.strokeStyle = col.paper; c.lineWidth = 10; c.lineCap = "round";
        [-220, -110, 0].forEach((x, i) => {
          c.beginPath();
          for (let j = 0; j <= 12; j++) { const f = j / 12, xx = x + Math.sin(f * 7 + t * 3 + i * 2) * 18 * f, yy = -425 - f * 90 * d; j ? c.lineTo(xx, yy) : c.moveTo(xx, yy); }
          c.stroke();
        });
        c.restore();
        c.save(); c.translate(250, -420 - 48 * d); c.scale(d, d); c.rotate(Math.sin(t * 16) * 0.22);
        c.fillStyle = col.accent; c.beginPath(); c.moveTo(-48, 28); c.quadraticCurveTo(-32, 18, -32, -8); c.bezierCurveTo(-32, -52, 32, -52, 32, -8); c.quadraticCurveTo(32, 18, 48, 28); c.closePath(); c.fill();
        c.beginPath(); c.arc(0, 36, 11, 0, 7); c.fill();
        c.strokeStyle = col.accent; c.lineWidth = 8; c.lineCap = "round";
        c.beginPath(); c.arc(0, -5, 66, -0.45, 0.45); c.stroke(); c.beginPath(); c.arc(0, -5, 66, Math.PI - 0.45, Math.PI + 0.45); c.stroke();
        c.restore();
      }
      c.restore();
    },
    box(p) {
      const g = geo(p), hy = g.yh - 0.9 * g.H * g.ct;
      const x = Math.max(400, 360 * g.spread + 4);
      const y0 = g.done > 0 ? Math.min(-420, -420 - 98 * g.done) : -420;
      const y1 = Math.max(320, g.top + 4, hy + 14);
      return [p.x - x * g.k, p.y + y0 * g.k, p.x + x * g.k, p.y + y1 * g.k];
    },
    report(p) { const g = geo(p); return { state: names[Math.round(g.s)], anchors: { top: [p.x, p.y - 420 * g.k], window: [p.x, p.y + 30 * g.k], timer: [p.x + 190 * g.k, p.y - 315 * g.k] } }; }
  };
})();
