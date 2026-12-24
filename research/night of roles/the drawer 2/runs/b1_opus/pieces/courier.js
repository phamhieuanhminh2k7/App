KINDS["courier"] = (function(){
  const names = ["walking", "door", "down", "knock", "leaving"];
  const F = 500, T = 260, R = 86, LEG = 160, ARM = 130, SKIN = "#e6b088";
  const cl = (v, a, b) => Math.max(a, Math.min(b, v)), mx = (a, b, t) => a + (b - a) * t;
  const m2 = (a, b, t) => [mx(a[0], b[0], t), mx(a[1], b[1], t)];
  const tr = (s, ...k) => {
    if (s <= k[0]) return k[1];
    for (let i = 2; i < k.length; i += 2) if (s <= k[i]) { let t = (s - k[i - 2]) / (k[i] - k[i - 2]); t = t * t * (3 - 2 * t); return mx(k[i - 1], k[i + 1], t); }
    return k[k.length - 1];
  };
  const rgb = h => { h = String(h).replace("#", ""); if (h.length === 3) h = h.replace(/./g, "$&$&"); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16) || 0); };
  const mix = (a, b, t) => { const A = rgb(a), B = rgb(b); return "rgb(" + A.map((v, i) => Math.round(mx(v, B[i], t))).join(",") + ")"; };
  const paint = (c, fill, line) => { c.fillStyle = fill; c.fill(); if (line) { c.strokeStyle = line; c.lineWidth = 5; c.stroke(); } };
  const rr = (c, x, y, w, h, r, fill, line) => { c.beginPath(); c.roundRect(x, y, w, h, r); paint(c, fill, line); };
  const el = (c, x, y, a, b, fill, line) => { c.beginPath(); c.ellipse(x, y, a, b, 0, 0, Math.PI * 2); paint(c, fill, line); };
  const limb = (c, a, j, b, w, fill, line) => {
    c.lineCap = "round"; c.lineJoin = "round";
    for (const [W, k] of [[w + 9, line], [w, fill]]) { c.strokeStyle = k; c.lineWidth = W; c.beginPath(); c.moveTo(a[0], a[1]); c.lineTo(j[0], j[1]); c.lineTo(b[0], b[1]); c.stroke(); }
  };
  const reach = (a, b, L) => { const d = Math.hypot(b[0] - a[0], b[1] - a[1]); return d <= L ? b : m2(a, b, L / d); };
  const joint = (a, b, l, d) => {
    const dx = b[0] - a[0], dy = b[1] - a[1], D = Math.max(1, Math.hypot(dx, dy)), h = Math.sqrt(Math.max(0, l * l - D * D / 4)) * d;
    return [a[0] + dx / 2 - dy / D * h, a[1] + dy / 2 + dx / D * h];
  };
  const unit = p => Math.min(p.w / 960, p.h / 1100);
  const put = (c, s, x, y, room, fs, min, col) => {
    s = String(s); let f = fs;
    const set = () => { c.font = "bold " + f + "px Arial"; return c.measureText(s).width; };
    let w = set();
    if (w > room) { f = Math.max(min, Math.floor(fs * room / w)); w = set(); }
    let b = s; while (w > room && b.length > 1) { b = b.slice(0, -1); s = b.trim() + "\u2026"; w = set(); }
    c.fillStyle = col; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(s, x, y);
  };
  const tagFs = u => Math.max(54, Math.ceil(40 / u));
  const tag = (c, p, u, hx, bottom) => {
    const s = String(p.name || ""); if (!s) return;
    const fs = tagFs(u), h = fs + 24, w = cl(s.length * fs * 0.62 + 44, 120, 460), x = cl(hx, w / 2 - 474, 474 - w / 2), px = cl(hx, x - w / 2 + 30, x + w / 2 - 30);
    c.beginPath(); c.moveTo(px - 16, bottom - 4); c.lineTo(px + 16, bottom - 4); c.lineTo(px, bottom + 15); c.closePath(); paint(c, p.col.paper);
    rr(c, x - w / 2, bottom - h, w, h, 18, p.col.paper);
    put(c, s, x, bottom - h / 2 + 3, w - 28, fs, Math.ceil(40 / u), p.col.ink);
  };
  const pose = p => {
    const s = cl(+p.s || 0, 0, 4), t = p.t || 0;
    const X = tr(s, 0, -270, 1, 50, 3.2, 50, 4, -270), f = tr(s, 3.05, 1, 3.4, -1), a = tr(s, 0, 1, 0.7, 1, 1, 0, 3.15, 0, 3.45, 1);
    const ph = 0.3 + 2 * Math.PI * (s < 2 ? X + 270 : 50 - X) / 320, breath = 2.5 * Math.sin(t * 2);
    const hip = [X + tr(s, 1, 0, 2, -50, 3, 0), F - tr(s, 1, 325, 2, 175, 3, 325) + breath];
    const lean = tr(s, 0, 0.05, 1, 0, 2, 0.85, 3, 0.04, 3.2, 0, 3.5, -0.05), nod = tr(s, 0, 0.03, 1, 0, 2, 0.7, 3, 0, 3.5, -0.03);
    const feet = [0, 1].map(i => { const q = ph + i * Math.PI; return [X + a * 80 * Math.cos(q) * f + (1 - a) * (i ? -34 : 34), F - 20 - 42 * a * Math.max(0, -Math.sin(q))]; });
    const sh = [hip[0] + (T - 28) * Math.sin(lean), hip[1] - (T - 28) * Math.cos(lean)];
    const nk = [hip[0] + T * Math.sin(lean), hip[1] - T * Math.cos(lean)], hd = [nk[0] + 92 * Math.sin(nod), nk[1] - 92 * Math.cos(nod)];
    const box = m2([X + 120, 65 + breath], [225, F - 62], tr(s, 1.05, 0, 1.95, 1)), k = tr(s, 1, 0, 1.9, 1);
    const hang = i => [sh[0] + (i ? 24 : -24) * f + f * (12 + (i ? 1 : -1) * 60 * a * Math.cos(ph)), sh[1] + 2 * ARM * 0.88];
    const hold = [m2([0, 58], [-66, -28], k), m2([70, 10], [66, -28], k)].map(o => [box[0] + o[0], box[1] + o[1]]);
    const hw = tr(s, 2.05, 1, 2.5, 0), fw = tr(s, 2.35, 0, 2.95, 1, 3.05, 1, 3.45, 0), kw = tr(s, 2.75, 0, 3, 1, 3.2, 0);
    const fist = [268 - 14 * kw * Math.max(0, Math.sin(t * 9)), -110];
    const hands = [m2(m2(hang(0), hold[0], hw), fist, fw), m2(hang(1), hold[1], hw)];
    return { s, t, X, f, hip, lean, nod, feet, sh, nk, hd, box, hands, kw };
  };
  const arm = (c, o, i, fill, ink) => {
    const a = [o.sh[0] + (i ? 24 : -24) * o.f, o.sh[1]], b = reach(a, o.hands[i], 2 * ARM), j = joint(a, b, ARM, o.f);
    limb(c, a, j, b, 42, fill, ink); el(c, b[0], b[1], 23, 23, SKIN, ink);
  };
  return {
    draw(c, p) {
      const u = unit(p), o = pose(p), col = p.col, ink = col.ink, f = o.f;
      const dark = mix(col.accent, ink, 0.25), pants = col.third, pants2 = mix(col.third, ink, 0.25);
      c.save(); c.translate(p.x, p.y); c.scale(u, u);
      rr(c, -478, F, 956, 8, 4, mix(col.ground, ink, 0.45));
      // door
      rr(c, 222, -500, 250, F + 500, [16, 16, 0, 0], col.paper, ink);
      rr(c, 244, -478, 206, F + 478, [8, 8, 0, 0], col.second, ink);
      const panel = mix(col.second, ink, 0.18);
      rr(c, 272, -440, 150, 250, 10, panel); rr(c, 272, 150, 150, 270, 10, panel);
      c.fillStyle = "rgba(255,255,255,0.18)"; c.fillRect(272, -440, 10, 250); c.fillRect(272, 150, 10, 270);
      el(c, 420, 50, 17, 17, col.paper, ink);
      rr(c, 212, F - 12, 264, 12, 3, mix(col.paper, ink, 0.35));
      // ground shadows
      const near = cl((o.box[1] - 65) / 373, 0, 1);
      el(c, o.box[0], F + 3, 60 + 25 * near, 9, "rgba(0,0,0," + (0.08 + 0.22 * near) + ")");
      el(c, o.X, F + 3, 105, 11, "rgba(0,0,0,0.28)");
      // courier
      arm(c, o, 1, dark, ink);
      for (const i of [1, 0]) {
        const h = [o.hip[0] + (i ? 14 : -14) * f, o.hip[1]], a = reach(h, o.feet[i], 2 * LEG);
        limb(c, h, joint(h, a, LEG, -f), a, 54, i ? pants2 : pants, ink);
        rr(c, a[0] - 42 + f * 18, a[1] - 14, 84, 34, [17, 17, 6, 6], mix(ink, col.paper, 0.18), ink);
      }
      c.save(); c.translate(o.hip[0], o.hip[1]); c.rotate(o.lean);
      rr(c, -66, -T, 132, T + 24, [50, 50, 22, 22], col.accent, ink);
      rr(c, -61, -T + 50, 22, T - 44, 10, "rgba(0,0,0,0.13)");
      rr(c, -64, 4, 128, 16, 4, ink);
      rr(c, -20 + f * 28, -T + 92, 42, 36, 5, dark);
      c.restore();
      limb(c, o.nk, o.nk, o.hd, 36, SKIN, ink);
      c.save(); c.translate(o.hd[0], o.hd[1]); c.rotate(o.nod);
      const y = f * 0.55, ex = R * Math.cos(y);
      el(c, -ex, 8, 15, 20, SKIN, ink); el(c, ex, 8, 15, 20, SKIN, ink);
      el(c, 0, 0, R, R, SKIN, ink);
      for (const d of [-0.36, 0.36]) el(c, R * Math.sin(y + d), 2, 7, 10, ink);
      el(c, R * Math.sin(y * 1.35), 22, 11, 9, mix(SKIN, "#a04a30", 0.35));
      c.strokeStyle = ink; c.lineWidth = 5; c.lineCap = "round"; c.beginPath();
      c.moveTo(R * Math.sin(y - 0.28), 44); c.quadraticCurveTo(R * Math.sin(y), 58, R * Math.sin(y + 0.28), 44); c.stroke();
      c.beginPath(); c.ellipse(0, -R * 0.36, R * 1.02, R * 0.78, 0, Math.PI, Math.PI * 2); c.closePath(); paint(c, col.accent, ink);
      el(c, f * R * 0.55, -R * 0.36, R * 0.78, R * 0.15, dark, ink);
      el(c, f * R * 0.42, -R * 0.75, 17, 15, col.paper);
      c.restore();
      // parcel
      const bx = o.box[0], by = o.box[1];
      rr(c, bx - 70, by - 60, 140, 120, 6, "#c99a62", ink);
      c.fillStyle = "rgba(0,0,0,0.13)"; c.fillRect(bx - 67, by - 57, 20, 114);
      c.fillStyle = "#ead3a6"; c.fillRect(bx - 13, by - 57, 26, 114);
      rr(c, bx + 24, by + 12, 34, 26, 3, col.paper);
      arm(c, o, 0, col.accent, ink);
      // knock marks
      if (o.kw > 0.01) {
        c.save(); c.globalAlpha *= o.kw; c.strokeStyle = col.paper; c.lineWidth = 9; c.lineCap = "round";
        for (const g of [-1.75, -1.05, -0.35, 0.35, 1.05]) {
          const r0 = 40, r1 = 40 + 32 * o.kw * (1 + 0.15 * Math.sin(o.t * 9));
          c.beginPath(); c.moveTo(270 + r0 * Math.cos(g), -110 + r0 * Math.sin(g)); c.lineTo(270 + r1 * Math.cos(g), -110 + r1 * Math.sin(g)); c.stroke();
        }
        c.restore();
      }
      tag(c, p, u, o.hd[0], o.hd[1] - 126);
      c.restore();
    },
    box(p) {
      const u = unit(p), o = pose(p), top = Math.max(-550, Math.min(-504, o.hd[1] - 126 - tagFs(u) - 28));
      return [p.x - 480 * u, p.y + top * u, p.x + 480 * u, p.y + (F + 16) * u];
    },
    report(p) {
      const u = unit(p), o = pose(p), at = q => [p.x + q[0] * u, p.y + q[1] * u];
      return { state: names[Math.round(o.s)], anchors: { feet: at([(o.feet[0][0] + o.feet[1][0]) / 2, F]), head: at(o.hd), parcel: at(o.box) } };
    }
  };
})();
