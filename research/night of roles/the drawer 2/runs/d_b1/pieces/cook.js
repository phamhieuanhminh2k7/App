KINDS["cook"] = (function(){
  const names = ["stirring", "going", "taking", "back", "adding"], G = 420, SKIN = "#e8b48c";
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const mix = (a, b, t) => a + (b - a) * t;
  const key = (s, v) => { const i = Math.floor(s), j = Math.min(i + 1, v.length - 1), f = s - i, e = f * f * (3 - 2 * f); return mix(v[i], v[j], e); };
  function ik(a, b, l1, l2, k) {
    const dx = b[0] - a[0], dy = b[1] - a[1], r = Math.hypot(dx, dy) || 1, d = clamp(r, Math.abs(l1 - l2) + 1, l1 + l2 - 0.01), ux = dx / r, uy = dy / r;
    const q = (l1 * l1 - l2 * l2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, l1 * l1 - q * q));
    return [[a[0] + ux * q - uy * h * k, a[1] + uy * q + ux * h * k], [a[0] + ux * d, a[1] + uy * d]];
  }
  function limb(c, pts, w, colour) {
    c.strokeStyle = colour; c.lineWidth = w; c.lineCap = "round"; c.lineJoin = "round";
    c.beginPath(); c.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) c.lineTo(pts[i][0], pts[i][1]); c.stroke();
  }
  const dot = (c, x, y, r, f) => { c.fillStyle = f; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); };
  const rr = (c, x, y, w, h, r, f) => { c.fillStyle = f; c.beginPath(); c.roundRect(x, y, w, h, r); c.fill(); };
  // generous width of bold Arial, in font sizes, so the text is never squeezed
  const em = ch => /[ijlI.,:;'!| ]/.test(ch) ? 0.34 : /[frt()\-]/.test(ch) ? 0.39 : /[mM]/.test(ch) ? 0.89 : /[wW@%]/.test(ch) ? 0.95 : /[A-Z]/.test(ch) ? 0.73 : /[\x20-\x7e\u00c0-\u024f]/.test(ch) ? 0.61 : 1;
  const wide = s => Array.from(s).reduce((a, ch) => a + em(ch), 0);
  function label(text, u) {
    const lf = Math.max(44, 40 / u), max = 256, lines = [];
    let line = "";
    String(text || "").split(/\s+/).filter(Boolean).forEach(word => {
      const joined = line ? line + " " + word : word;
      if (wide(joined) * lf <= max) { line = joined; return; }
      if (line) lines.push(line);
      line = "";
      for (const ch of Array.from(word)) {
        if (line && wide(line + ch + "-") * lf > max) { lines.push(line + "-"); line = ""; }
        line += ch;
      }
    });
    if (line) lines.push(line);
    const tw = Math.max(0, ...lines.map(l => wide(l) * lf));
    const ph = Math.max(1, lines.length) * lf + 20, pw = Math.max(152, tw + 20), jw = Math.max(170, pw + 14);
    return { lf, lines, pw, ph, jw, top: Math.max(72, ph / 2 + 8), bot: Math.max(85, ph / 2 + 28) };
  }
  function geo(p) {
    const s = clamp(p.s || 0, 0, 4), t = p.t || 0, u = Math.min(p.w / 960, p.h / 1100);
    const x = key(s, [-120, 30, 170, -30, -70]), dir = key(s, [-1, 1, 1, -1, -1]), walk = key(s, [0, 1, 0, 1, 0]);
    const hipY = G - 305 - walk * 4 * Math.sin(t * 6), ph = x / 48 + 0.6;
    const feet = [-1, 1].map(n => {
      const a = ph + (n > 0 ? 0 : Math.PI);
      return [x + mix(n * 34, dir * 85 * Math.sin(a), walk), G - 14 - walk * Math.max(0, Math.cos(a)) * 50];
    });
    const hip = [x, hipY], sh = [x, hipY - 240], head = [x + dir * 6, hipY - 332];
    const half = p.w / 2 / u, lab = label(p.label, u);
    const jx = clamp(key(s, [345, 345, 345, -180, -215]), -half + lab.jw / 2 + 4, half - lab.jw / 2 - 4);
    const jy = key(s, [G - 695, G - 695, G - 695, G - 465, G - 485]);
    const ja = key(s, [0, 0, 0, 0, -1.9]);
    const stir = [-290 + 26 * Math.cos(t * 5), G - 420 + 9 * Math.sin(t * 5)];
    const rest = [x - 30 - dir * 40 * walk, hipY - 20], restN = [x + 30 + dir * 45 * walk, hipY - 20];
    const hold = jy + lab.bot;
    const hk = [
      [[x - 20, hipY - 30], stir],
      [rest, restN],
      [rest, [jx - 70, hold]],
      [[jx + 40, hold + 10], [jx + 75, hold]],
      [[x - 20, hipY - 30], [jx + 75, hold]]
    ];
    const hands = [0, 1].map(i => [0, 1].map(j => key(s, hk.map(h => h[i][j]))));
    const fs = Math.max(46, 40 / u), name = String(p.name || "");
    const tw = Math.min(name.length * fs * 0.62 + 36, half * 1.2);
    const tag = [clamp(head[0], -half + tw / 2 + 4, half - tw / 2 - 4), head[1] - 235, tw, fs + 20];
    return { s, t, u, x, dir, hip, sh, head, feet, hands, lab, jx, jy, ja, stir, fs, name, tag };
  }
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, d = g.dir, t = g.t, lab = g.lab;
      const stirring = clamp(1 - g.s, 0, 1), add = clamp((g.s - 3.4) / 0.6, 0, 1);
      c.save();
      c.beginPath(); c.rect(p.x - p.w / 2, p.y - p.h / 2, p.w, p.h); c.clip();
      c.translate(p.x, p.y); c.scale(g.u, g.u);
      rr(c, -450, G, 900, 14, 7, "rgba(0,0,0,0.22)");
      rr(c, 225, G - 610, 230, 24, 6, col.third);
      rr(c, 225, G - 350, 230, 24, 6, col.third);
      [[245, col.accent], [350, col.second]].forEach(j => {
        rr(c, j[0], G - 460, 86, 110, 18, col.paper);
        rr(c, j[0] + 12, G - 420, 62, 58, 10, j[1]);
        rr(c, j[0] + 10, G - 480, 66, 24, 6, col.ink);
      });
      rr(c, -430, G - 230, 250, 230, 12, col.paper);
      rr(c, -405, G - 170, 200, 130, 10, col.third);
      [-380, -320, -260].forEach(x => dot(c, x, G - 200, 13, col.ink));
      const sx = g.stir[0], rest = 1 - stirring;
      limb(c, [[mix(sx, -370, rest), mix(g.stir[1], G - 390, rest)], [mix(sx - 15, -320, rest), G - 270]], 18, col.paper);
      rr(c, -400, G - 335, 200, 105, 16, col.ink);
      rr(c, -415, G - 345, 230, 24, 12, col.third);
      c.lineCap = "round";
      for (let i = 0; i < 3; i++) {
        const f = (t * 0.45 + i / 3) % 1, x = -365 + i * 65, y = G - 370 - f * (90 + 120 * add);
        c.globalAlpha = (0.25 + 0.65 * add) * Math.sin(f * Math.PI);
        c.strokeStyle = col.paper; c.lineWidth = 12 + 8 * add;
        c.beginPath(); c.moveTo(x, y); c.bezierCurveTo(x + 30, y - 20, x - 30, y - 45, x, y - 70); c.stroke();
      }
      c.globalAlpha = 1;
      c.fillStyle = "rgba(0,0,0,0.22)"; c.beginPath(); c.ellipse(g.x, G + 6, 105, 16, 0, 0, 7); c.fill();
      const arm = i => {
        const a = ik(g.sh, g.hands[i], 116, 114, d);
        limb(c, [g.sh, a[0], a[1]], 44, col.accent); dot(c, a[1][0], a[1][1], 27, SKIN);
      };
      const leg = i => {
        const a = ik(g.hip, g.feet[i], 160, 155, -d);
        limb(c, [g.hip, a[0], a[1]], 56, col.third);
        rr(c, a[1][0] - 34 + d * 16, a[1][1] - 16, 68, 32, 15, col.ink);
      };
      arm(0); leg(0); leg(1);
      limb(c, [g.hip, g.sh], 122, col.accent);
      rr(c, g.x - 50 + d * 14, g.sh[1] + 50, 100, 250, 22, col.paper);
      const h = g.head;
      dot(c, h[0], h[1], 80, SKIN);
      dot(c, h[0] + d * 38, h[1] - 6, 9, col.ink);
      c.strokeStyle = col.ink; c.lineWidth = 6; c.beginPath(); c.arc(h[0] + d * 36, h[1] + 24, 18, 0.3, 2.6); c.stroke();
      rr(c, h[0] - 58, h[1] - 135, 116, 80, 10, col.paper);
      [-48, 0, 48].forEach(o => dot(c, h[0] + o, h[1] - 135, 44, col.paper));
      rr(c, h[0] - 62, h[1] - 72, 124, 22, 8, col.second);
      c.save();
      c.translate(g.jx, g.jy); c.rotate(g.ja);
      const w2 = lab.jw / 2, high = lab.top + Math.max(85, lab.ph / 2 + 12);
      rr(c, -w2, -lab.top, lab.jw, high, 26, col.paper);
      c.strokeStyle = col.ink; c.lineWidth = 6; c.beginPath(); c.roundRect(-w2, -lab.top, lab.jw, high, 26); c.stroke();
      rr(c, -58, -lab.top - 24, 116, 28, 8, col.third);
      c.restore();
      arm(1);
      rr(c, g.jx - lab.pw / 2, g.jy - lab.ph / 2, lab.pw, lab.ph, 10, col.second);
      rr(c, g.jx - lab.pw / 2 + 6, g.jy - lab.ph / 2 + 6, lab.pw - 12, lab.ph - 12, 6, col.paper);
      c.fillStyle = col.ink; c.font = "bold " + lab.lf + "px Arial"; c.textAlign = "center"; c.textBaseline = "middle";
      lab.lines.forEach((line, i) => c.fillText(line, g.jx, g.jy + 2 + (i - (lab.lines.length - 1) / 2) * lab.lf));
      if (add > 0) {
        const reach = lab.top + 24;
        const mx = g.jx + Math.sin(g.ja) * reach, my = g.jy - Math.cos(g.ja) * reach;
        c.globalAlpha = add;
        for (let i = 0; i < 12; i++) {
          const f = (t * 1.3 + i / 12) % 1;
          dot(c, mx - f * 26 + ((i * 7) % 5 - 2) * 7, mix(my, G - 340, f * f), 8, col.paper);
        }
        c.globalAlpha = 1;
      }
      const q = g.tag;
      rr(c, q[0] - q[2] / 2, q[1] - q[3] / 2, q[2], q[3], 16, col.paper);
      c.fillStyle = col.ink; c.font = "bold " + g.fs + "px Arial";
      c.fillText(g.name, q[0], q[1] + 2, q[2] - 24);
      c.restore();
    },
    box(p) {
      const g = geo(p), q = g.tag, jh = g.lab.jw / 2 + 3;
      const x0 = Math.min(-450, q[0] - q[2] / 2, g.jx - jh), x1 = Math.max(456, q[0] + q[2] / 2, g.jx + jh);
      const y0 = Math.min(G - 695 - g.lab.top - 27, q[1] - q[3] / 2), y1 = G + 24;
      return [Math.max(p.x - p.w / 2, p.x + x0 * g.u), Math.max(p.y - p.h / 2, p.y + y0 * g.u), Math.min(p.x + p.w / 2, p.x + x1 * g.u), Math.min(p.y + p.h / 2, p.y + y1 * g.u)];
    },
    report(p) { const g = geo(p); return { state: names[Math.round(g.s)], anchors: { feet: [p.x + g.u * (g.feet[0][0] + g.feet[1][0]) / 2, p.y + g.u * G] } }; }
  };
})();
