KINDS["flipcard"] = (function(){
  const names = ["front", "back"];
  const EDGE = 14;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ramp = (s, a, b) => clamp((s - a) / (b - a), 0, 1);
  const ease = v => v * v * (3 - 2 * v);
  const rgb = hex => { let h = String(hex).replace("#", ""); if (h.length === 3) h = h.replace(/./g, "$&$&"); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)); };
  const lum = hex => { const v = rgb(hex); return 0.299 * v[0] + 0.587 * v[1] + 0.114 * v[2]; };
  const mix = (a, b, v) => { const x = rgb(a), y = rgb(b); return "rgb(" + x.map((n, i) => Math.round(n + (y[i] - n) * v)).join(",") + ")"; };
  const em = text => Array.from(text).reduce((n, ch) => n + (/[mwMW@%]/.test(ch) ? 0.95 : /[ilIj.,:;'!| ]/.test(ch) ? 0.34 : /[A-Z]/.test(ch) ? 0.74 : 0.62), 0);
  const wrap = (text, max, room, high) => {
    const words = String(text == null ? "" : text).split(/\s+/).filter(Boolean);
    let z = Math.max(40, Math.round(max)), lines;
    for (;;) {
      lines = [];
      for (const word of words) {
        const last = lines.length - 1, joined = last >= 0 ? lines[last] + " " + word : word;
        if (last >= 0 && em(joined) * z <= room) lines[last] = joined; else lines.push(word);
      }
      if (z <= 40 || (lines.every(t => em(t) * z <= room) && lines.length * z * 1.1 <= high)) break;
      z = Math.max(40, z - 2);
    }
    return { lines, z };
  };
  const write = (c, f, x, y) => {
    c.font = "bold " + f.z + "px Arial"; c.textAlign = "center"; c.textBaseline = "middle";
    f.lines.forEach((t, i) => c.fillText(t, x, y + (i - (f.lines.length - 1) / 2) * f.z * 1.1));
  };

  const geo = p => {
    const s = clamp(p.s, 0, 1);
    const W = Math.min(p.w - 2 * EDGE - 4, (p.h - 2 * EDGE - 4) * 1.586);
    const H = W / 1.586;
    const turn = Math.cos(Math.PI * ease(s));
    const sx = Math.abs(turn);
    const back = turn < 0;
    const wide = Math.max(10, W * sx);
    const top = p.y - H / 2;
    // Lettering keeps its true shape: it fades while the card is still wide enough to hold it.
    const a = ramp(sx, 0.86, 0.98);
    const text = back
      ? wrap(p.rate, H * 0.3, W * 0.84, H * 0.52)
      : wrap(p.amount, H * 0.32, W * 0.84, H * 0.46);
    const ty = top + H * (back ? 0.66 : 0.65);
    return { s, W, H, sx, back, wide, top, a, text, ty };
  };

  return {
    draw(c, p) {
      const g = geo(p), col = p.col;
      const left = p.x - g.wide / 2;
      const k = g.wide / g.W;
      const r = g.H * 0.08;
      const card = () => {
        c.beginPath();
        c.roundRect(left, g.top, g.wide, g.H, Math.min(r, g.wide / 2));
      };
      c.save();
      c.setLineDash([]); c.lineCap = "round"; c.lineJoin = "round";

      c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE; card(); c.stroke();
      c.fillStyle = col.second; card(); c.fill();

      if (g.back) {
        c.save(); card(); c.clip();
        c.fillStyle = col.ink;
        c.fillRect(left, g.top + g.H * 0.11, g.wide, g.H * 0.21);
        c.restore();
      } else {
        const x = left + g.W * 0.09 * k, y = g.top + g.H * 0.13;
        const cw = g.W * 0.16 * k, ch = g.H * 0.21;
        const chip = () => { c.beginPath(); c.roundRect(x, y, cw, ch, Math.min(ch * 0.2, cw / 2)); };
        c.fillStyle = mix(col.accent, col.paper, 0.45); chip(); c.fill();
        c.save(); chip(); c.clip();
        c.strokeStyle = col.ink; c.lineWidth = 5 * k;
        c.beginPath();
        c.moveTo(x, y + ch / 3); c.lineTo(x + cw * 0.34, y + ch / 3);
        c.moveTo(x, y + ch * 2 / 3); c.lineTo(x + cw * 0.34, y + ch * 2 / 3);
        c.moveTo(x + cw * 0.66, y + ch / 3); c.lineTo(x + cw, y + ch / 3);
        c.moveTo(x + cw * 0.66, y + ch * 2 / 3); c.lineTo(x + cw, y + ch * 2 / 3);
        c.moveTo(x + cw * 0.34, y); c.lineTo(x + cw * 0.34, y + ch);
        c.moveTo(x + cw * 0.66, y); c.lineTo(x + cw * 0.66, y + ch);
        c.stroke();
        c.restore();
        c.strokeStyle = col.paper; c.lineWidth = 6 * k; chip(); c.stroke();
      }

      if (g.a > 0) {
        c.save(); c.globalAlpha *= g.a;
        c.fillStyle = lum(col.second) > 130 ? col.ink : col.paper;
        write(c, g.text, p.x, g.ty);
        c.restore();
      }
      c.restore();
    },
    box(p) {
      const g = geo(p);
      return [p.x - g.wide / 2 - EDGE, g.top - EDGE, p.x + g.wide / 2 + EDGE, g.top + g.H + EDGE];
    },
    report(p) {
      const g = geo(p);
      return {
        state: names[Math.round(g.s)],
        anchors: {
          card: [p.x, p.y],
          amount: [p.x, g.top + g.H * 0.65],
          rate: [p.x, g.top + g.H * 0.66]
        }
      };
    }
  };
})();
