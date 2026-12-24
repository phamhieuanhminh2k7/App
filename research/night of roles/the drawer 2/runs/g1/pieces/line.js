KINDS["line"] = (function(){
  const names = ["axes", "half", "full", "marked"];
  const cl = v => Math.max(0, Math.min(1, v));
  const ease = t => t * t * (3 - 2 * t);
  const rgb = h => { let s = String(h).replace("#", ""); if (s.length === 3) s = s.replace(/./g, "$&$&"); return [0, 2, 4].map(i => parseInt(s.slice(i, i + 2), 16)); };
  const lum = h => { const a = rgb(h); return a[0] * 0.3 + a[1] * 0.59 + a[2] * 0.11; };
  const fore = col => Math.abs(lum(col.ink) - lum(col.ground)) > Math.abs(lum(col.paper) - lum(col.ground)) ? col.ink : col.paper;
  const font = s => "bold " + s + "px Arial";
  const geo = p => {
    const pts = (p.points || []).map(d => [Number(d[0]), Number(d[1]) || 0]).sort((a, b) => a[0] - b[0]);
    const L = p.x - p.w / 2, T = p.y - p.h / 2;
    const first = pts[0] || [0, 0], last = pts[pts.length - 1] || first;
    let text = String(p.unit || "") + last[1];
    if (last[1] < 0) text = "-" + String(p.unit || "") + Math.abs(last[1]);
    if (text.length > 9) {
      const a = Math.abs(last[1]), k = a >= 1e9 ? [1e9, "B"] : a >= 1e6 ? [1e6, "M"] : a >= 1e3 ? [1e3, "k"] : [1, ""];
      text = (last[1] < 0 ? "-" : "") + String(p.unit || "") + Number((a / k[0]).toPrecision(3)) + k[1];
    }
    const margin = Math.max(90, Math.min(p.w * 0.32, text.length * 42 + 60));
    const x0 = L + 80, x1 = L + p.w - margin, yTop = T + 160, yBot = T + p.h - 120;
    const lo = Math.min(0, ...pts.map(d => d[1])), hi = Math.max(0, ...pts.map(d => d[1]));
    const X = yr => x0 + (x1 - x0) * (yr - first[0]) / ((last[0] - first[0]) || 1);
    const Y = v => yBot - (yBot - yTop) * (v - lo) / ((hi - lo) || 1);
    const prog = 0.5 * ease(cl(p.s)) + 0.5 * ease(cl(p.s - 1));
    return { pts, L, T, first, last, text, x0, x1, yTop, yBot, X, Y, prog };
  };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, fg = fore(col), m = cl(p.s - 2);
      c.save();
      c.strokeStyle = fg; c.lineWidth = 7; c.lineCap = "round"; c.lineJoin = "round";
      c.beginPath(); c.moveTo(g.x0, g.T + 90); c.lineTo(g.x0, g.yBot); c.lineTo(g.x1 + 30, g.yBot); c.stroke();
      c.fillStyle = fg; c.font = font(50); c.textAlign = "center"; c.textBaseline = "middle";
      for (const d of [g.first, g.last]) {
        const x = g.X(d[0]);
        c.beginPath(); c.moveTo(x, g.yBot); c.lineTo(x, g.yBot + 18); c.stroke();
        c.fillText(String(d[0]), x, g.yBot + 62);
      }
      if (g.prog > 0.001 && g.pts.length > 1) {
        const end = g.first[0] + (g.last[0] - g.first[0]) * g.prog;
        let tip = [g.X(g.first[0]), g.Y(g.first[1])];
        c.strokeStyle = col.accent; c.lineWidth = 14;
        c.beginPath(); c.moveTo(tip[0], tip[1]);
        for (let i = 1; i < g.pts.length; i++) {
          const a = g.pts[i - 1], b = g.pts[i];
          const f = cl((end - a[0]) / ((b[0] - a[0]) || 1));
          tip = [g.X(a[0] + (b[0] - a[0]) * f), g.Y(a[1] + (b[1] - a[1]) * f)];
          c.lineTo(tip[0], tip[1]);
          if (f < 1) break;
        }
        c.stroke();
        c.globalAlpha = 1 - cl(m * 3);
        c.fillStyle = col.accent; c.beginPath(); c.arc(tip[0], tip[1], 12, 0, Math.PI * 2); c.fill();
        c.globalAlpha = 1;
      }
      if (m > 0.001) {
        const x = g.X(g.last[0]), y = g.Y(g.last[1]), fall = 120 * (1 - ease(m));
        const r = 30 * cl(m * 2.5) * (1 + 0.05 * Math.sin((p.t || 0) * 3));
        c.fillStyle = col.accent; c.beginPath(); c.arc(x, y - fall, r, 0, Math.PI * 2); c.fill();
        c.strokeStyle = fg; c.lineWidth = 6; c.stroke();
        const room = g.L + p.w - (x + 45) - 4;
        c.textAlign = "left"; c.fillStyle = fg; c.font = font(84);
        const w = c.measureText(g.text).width;
        const size = Math.max(40, Math.min(84, Math.floor(84 * room / w)));
        c.font = font(size);
        const tw = c.measureText(g.text).width;
        c.globalAlpha = ease(cl((m - 0.3) / 0.7));
        if (tw <= room) c.fillText(g.text, x + 45, y);
        else { c.textAlign = "right"; c.fillText(g.text, g.L + p.w - 4, y - 70); }
      }
      c.restore();
    },
    box(p) {
      const g = geo(p), m = cl(p.s - 2);
      let top = g.T + 86, right = Math.max(g.x1 + 34, g.x1 + 60);
      if (m > 0) {
        top = Math.min(top, g.Y(g.last[1]) - 120 * (1 - ease(m)) - 34);
        right = Math.max(right, Math.min(g.L + p.w, g.x1 + 45 + g.text.length * 50));
      }
      return [g.x0 - 60, top, right, g.yBot + 88];
    },
    report(p) {
      const g = geo(p);
      return { state: names[Math.round(Math.max(0, Math.min(3, p.s)))], anchors: { last: [g.X(g.last[0]), g.Y(g.last[1])], origin: [g.x0, g.yBot] } };
    }
  };
})();
