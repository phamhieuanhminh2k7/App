KINDS["cook"] = (function(){
  const names = ["stirring", "going", "taking", "back", "adding"];
  const F = 500, T = 240, R = 80, LEG = 150, ARM = 125, SKIN = "#e6b088";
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
  const rot = (v, a) => [v[0] * Math.cos(a) - v[1] * Math.sin(a), v[0] * Math.sin(a) + v[1] * Math.cos(a)];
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
  const jarOf = p => {                                    // label lines and jar width
    const s = String(p.label || "").trim(), fs = Math.max(40, Math.ceil(40 / unit(p)));
    let lines = [s];
    if (s.length > 7 && s.indexOf(" ") > 0) {
      let best = -1;
      for (let i = 0; i < s.length; i++) if (s[i] === " " && (best < 0 || Math.abs(i - s.length / 2) < Math.abs(best - s.length / 2))) best = i;
      lines = [s.slice(0, best), s.slice(best + 1)];
    }
    return { lines, fs, w: cl(Math.max(...lines.map(l => l.length)) * fs * 0.62 + 36, 110, 200) };
  };
  const TIP = -1.8, OVER = [-265, -90];
  const pose = p => {
    const s = cl(+p.s || 0, 0, 4), t = p.t || 0, J = jarOf(p);
    const X = tr(s, 0.15, -110, 1, 15, 2, 130, 2.2, 130, 3, 15, 4, -110), f = tr(s, 0.05, -1, 0.35, 1, 2.1, 1, 2.5, -1);
    const a = tr(s, 0.15, 0, 0.5, 1, 1.5, 1, 1.95, 0, 2.2, 0, 2.6, 1, 3.5, 1, 3.95, 0);
    const ph = 0.3 + 2 * Math.PI * (s < 2 ? X - 15 : 15 - X) / 300, breath = 2.5 * Math.sin(t * 2);
    const hip = [X, F - 300 + breath], lean = tr(s, 0, -0.06, 0.4, 0.04, 1.4, 0.04, 2, 0.08, 2.5, -0.04, 4, -0.05), nod = tr(s, 0, -0.12, 0.4, 0.02, 1.5, 0.02, 2, -0.08, 2.5, 0, 3.5, 0, 4, -0.1);
    const feet = [0, 1].map(i => { const q = ph + i * Math.PI; return [X + a * 75 * Math.cos(q) * f + (1 - a) * (i ? -34 : 34), F - 20 - 42 * a * Math.max(0, -Math.sin(q))]; });
    const sh = [hip[0] + (T - 28) * Math.sin(lean), hip[1] - (T - 28) * Math.cos(lean)];
    const nk = [hip[0] + T * Math.sin(lean), hip[1] - T * Math.cos(lean)], hd = [nk[0] + 86 * Math.sin(nod), nk[1] - 86 * Math.cos(nod)];
    const hang = i => [sh[0] + (i ? 24 : -24) * f + f * (12 + (i ? 1 : -1) * 60 * a * Math.cos(ph)), sh[1] + 2 * ARM * 0.88];
    const sw = tr(s, 0, 1, 0.25, 0), swirl = [24 * Math.cos(t * 4) * sw, 7 * Math.sin(t * 4) * sw], spoon = [-290 + swirl[0], 0 + swirl[1]];
    const shelf = [262 + J.w / 2, -195], side = [-(J.w / 2 + 6), 0], grab = [shelf[0] + side[0], shelf[1]];
    let hand, jar = shelf, tip = 0;
    if (s <= 2) hand = m2(m2(hang(0), spoon, tr(s, 0.02, 1, 0.35, 0)), grab, tr(s, 1.3, 0, 1.95, 1));
    else {
      const lift = rot([0, 62], TIP), add = [OVER[0] + lift[0], OVER[1] + lift[1]], k = tr(s, 2, 0, 2.5, 1);
      hand = m2(m2(grab, [X + f * 130, 50 + breath], tr(s, 2, 0, 2.6, 1)), add, tr(s, 3.4, 0, 3.9, 1));
      hand = reach([sh[0] - 24 * f, sh[1]], hand, 2 * ARM);
      tip = tr(s, 3.55, 0, 3.97, TIP);
      const g = rot([side[0] * (1 - k), 62 * k], tip); jar = [hand[0] - g[0], hand[1] - g[1]];
    }
    return { s, t, X, f, hip, lean, nod, feet, sh, nk, hd, J, jar, tip, spoon, swirl, hands: [hand, hang(1)], bend: tr(s, 3.5, 1, 4, 0.5) };
  };
  const arm = (c, o, i, fill, ink) => {
    const a = [o.sh[0] + (i ? 24 : -24) * o.f, o.sh[1]], b = reach(a, o.hands[i], 2 * ARM), j = joint(a, b, ARM, o.f * (i ? 1 : o.bend));
    limb(c, a, j, b, 42, fill, ink); el(c, b[0], b[1], 22, 22, SKIN, ink);
  };
  const plainJar = (c, x, base, w, h, fill, col) => {
    rr(c, x - w / 2, base - h, w, h, 12, mix(col.paper, col.ground, 0.15), col.ink);
    rr(c, x - w / 2 + 6, base - h * 0.62, w - 12, h * 0.62 - 6, 8, fill);
    rr(c, x - w / 2 + 3, base - h - 14, w - 6, 18, 5, mix(col.ink, col.paper, 0.3), col.ink);
  };
  return {
    draw(c, p) {
      const u = unit(p), o = pose(p), col = p.col, ink = col.ink, f = o.f, s = o.s, t = o.t, J = o.J;
      const shirt = col.second, shirt2 = mix(col.second, ink, 0.25), pants = col.third, pants2 = mix(col.third, ink, 0.25);
      c.save(); c.translate(p.x, p.y); c.scale(u, u);
      rr(c, -478, F, 956, 8, 4, mix(col.ground, ink, 0.45));
      // shelf
      const wood = "#a9764a", wood2 = "#8a5c38";
      el(c, 362, F + 3, 112, 9, "rgba(0,0,0,0.25)");
      rr(c, 262, -290, 202, F + 280, 0, "rgba(0,0,0,0.16)");
      rr(c, 248, -300, 16, F + 300, 4, wood2, ink); rr(c, 460, -300, 14, F + 300, 4, wood2, ink);
      for (const y of [-300, -130, 80, 290, 460]) rr(c, 248, y, 226, 18, 4, wood, ink);
      if (J.w < 125) plainJar(c, 424, -130, 58, 84, col.accent, col);
      plainJar(c, 306, 80, 70, 110, col.third, col); plainJar(c, 406, 80, 84, 80, col.accent, col);
      plainJar(c, 316, 290, 88, 90, col.second, col); plainJar(c, 418, 290, 64, 120, col.third, col);
      // stove
      const iron = mix(ink, col.paper, 0.28);
      el(c, -350, F + 3, 126, 10, "rgba(0,0,0,0.28)");
      rr(c, -470, 206, 240, F - 206, [12, 12, 4, 4], iron, ink);
      rr(c, -474, 196, 248, 20, 6, mix(ink, col.paper, 0.5), ink);
      for (const x of [-430, -377, -323, -270]) el(c, x, 246, 13, 13, col.paper, ink);
      rr(c, -446, 286, 192, 160, 12, mix(ink, col.paper, 0.12), ink);
      rr(c, -424, 326, 148, 96, 8, mix(col.accent, ink, 0.35)); rr(c, -430, 298, 160, 12, 6, col.paper);
      // spoon, standing in the pot
      const low = [-362 - o.swirl[0] * 0.8, 140];
      limb(c, low, low, [o.spoon[0] + (o.spoon[0] - low[0]) * 0.12, o.spoon[1] + (o.spoon[1] - low[1]) * 0.12], 13, "#c4935c", ink);
      // steam
      const sm = tr(s, 0, 0.4, 0.6, 0.25, 3.5, 0.25, 4, 1);
      c.save(); c.strokeStyle = mix(col.paper, ink, 0.25); c.lineCap = "round"; c.lineWidth = 13;
      for (let i = 0; i < 4; i++) {
        const x0 = -425 + i * 48, H = (120 + 130 * sm) * (i % 2 ? 0.8 : 1);
        for (let k = 0; k < 9; k++) {
          const q = k / 9, q2 = (k + 1) / 9, X = z => x0 + 13 * Math.sin(z * 7 - t * 2.2 + i * 1.7), Y = z => 66 - z * H;
          c.globalAlpha = 0.7 * sm * (1 - q) * (0.75 + 0.25 * Math.sin(q * 6 - t * 3 + i));
          c.beginPath(); c.moveTo(X(q), Y(q)); c.lineTo(X(q2), Y(q2)); c.stroke();
        }
      }
      c.restore();
      // grains
      const gw = tr(s, 3.82, 0, 4, 1);
      if (gw > 0.01) {
        const m = rot([0, -66], TIP), gx = OVER[0] + m[0], gy = OVER[1] + m[1];
        c.save(); c.globalAlpha *= gw;
        for (let i = 0; i < 22; i++) {
          const q = (i / 22 + t * 0.9) % 1, sp = Math.sin(i * 12.9) * (8 + 20 * q);
          c.beginPath(); c.arc(gx - 10 * q + sp, gy + (100 - gy) * q * gw, 6, 0, 7); c.fillStyle = col.paper; c.fill(); c.strokeStyle = ink; c.lineWidth = 1.5; c.stroke();
        }
        c.restore();
      }
      // pot
      rr(c, -462, 108, 30, 22, 8, ink); rr(c, -268, 108, 30, 22, 8, ink);
      rr(c, -440, 84, 180, 114, [6, 6, 30, 30], col.accent, ink);
      rr(c, -428, 104, 18, 70, 9, "rgba(255,255,255,0.35)"); rr(c, -294, 104, 28, 78, 12, "rgba(0,0,0,0.14)");
      rr(c, -448, 76, 196, 18, 8, mix(col.accent, ink, 0.25), ink);
      // cook
      el(c, o.X, F + 3, 100, 11, "rgba(0,0,0,0.28)");
      arm(c, o, 1, shirt2, ink);
      for (const i of [1, 0]) {
        const h = [o.hip[0] + (i ? 14 : -14) * f, o.hip[1]], a = reach(h, o.feet[i], 2 * LEG);
        limb(c, h, joint(h, a, LEG, -f), a, 52, i ? pants2 : pants, ink);
        rr(c, a[0] - 40 + f * 17, a[1] - 14, 80, 34, [17, 17, 6, 6], mix(ink, col.paper, 0.18), ink);
      }
      c.save(); c.translate(o.hip[0], o.hip[1]); c.rotate(o.lean);
      rr(c, -64, -T, 128, T + 24, [48, 48, 22, 22], shirt, ink);
      c.strokeStyle = col.paper; c.lineWidth = 11; c.beginPath(); c.moveTo(-34 + f * 10, -160); c.lineTo(-24 + f * 4, -T + 6); c.moveTo(34 + f * 10, -160); c.lineTo(24 + f * 4, -T + 6); c.stroke();
      rr(c, -46 + f * 10, -168, 92, 100, 10, col.paper, ink);
      rr(c, -68, -78, 136, 168, [8, 8, 24, 24], col.paper, ink);
      rr(c, -63, -70, 22, 148, 10, "rgba(0,0,0,0.10)");
      rr(c, -67, -84, 134, 14, 5, mix(col.paper, ink, 0.3));
      rr(c, -32 + f * 10, -30, 64, 52, [4, 4, 16, 16], mix(col.paper, ink, 0.12), ink);
      c.restore();
      limb(c, o.nk, o.nk, o.hd, 34, SKIN, ink);
      c.save(); c.translate(o.hd[0], o.hd[1]); c.rotate(o.nod);
      const y = f * 0.55, ex = R * Math.cos(y);
      el(c, -ex, 8, 14, 19, SKIN, ink); el(c, ex, 8, 14, 19, SKIN, ink);
      el(c, 0, 0, R, R, SKIN, ink);
      for (const d of [-0.36, 0.36]) el(c, R * Math.sin(y + d), 0, 7, 10, ink);
      el(c, R * Math.sin(y * 1.35), 20, 11, 9, mix(SKIN, "#a04a30", 0.35));
      c.strokeStyle = ink; c.lineWidth = 5; c.lineCap = "round"; c.beginPath();
      c.moveTo(R * Math.sin(y - 0.28), 41); c.quadraticCurveTo(R * Math.sin(y), 56, R * Math.sin(y + 0.28), 41); c.stroke();
      for (const q of [[-42, -142, 32], [42, -142, 32], [0, -150, 36]]) el(c, q[0], q[1], q[2], q[2] * 0.85, col.paper, ink);
      c.beginPath(); c.moveTo(-62, -40); c.lineTo(-62, -138); c.lineTo(62, -138); c.lineTo(62, -40); c.closePath(); c.fillStyle = col.paper; c.fill();
      c.strokeStyle = ink; c.lineWidth = 5; c.beginPath(); c.moveTo(-62, -40); c.lineTo(-62, -128); c.moveTo(62, -40); c.lineTo(62, -128); c.stroke();
      c.strokeStyle = mix(col.paper, ink, 0.25); c.beginPath(); for (const x of [-26, 6, 36]) { c.moveTo(x, -80); c.lineTo(x, -128); } c.stroke();
      rr(c, -67, -70, 134, 32, 8, mix(col.paper, ink, 0.1), ink);
      c.restore();
      // the labelled jar
      c.save(); c.translate(o.jar[0], o.jar[1]); c.rotate(o.tip);
      const w = J.w, lh = J.fs + 2, bh = Math.min(108, lh * J.lines.length + 10);
      rr(c, -w / 2, -52, w, 117, 16, mix(col.paper, col.ground, 0.2), ink);
      const full = tr(s, 3.8, 1, 4, 0.75);
      rr(c, -w / 2 + 6, 59 - 96 * full, w - 12, 96 * full, 10, mix(col.paper, ink, 0.12));
      rr(c, -w / 2 + 8, -65, w - 16, 16, 6, mix(col.paper, ink, 0.35), ink);
      rr(c, -w / 2 + 3, 6 - bh / 2, w - 6, bh, 4, col.paper);
      J.lines.forEach((l, i) => { if (l) put(c, l, 0, 8 + (i - (J.lines.length - 1) / 2) * lh, w - 14, J.fs, J.fs, ink); });
      c.restore();
      arm(c, o, 0, shirt, ink);
      tag(c, p, u, o.hd[0], o.hd[1] - 205);
      c.restore();
    },
    box(p) {
      const u = unit(p), o = pose(p), top = Math.max(-550, Math.min(-304, o.hd[1] - 205 - tagFs(u) - 28));
      return [p.x - 480 * u, p.y + top * u, p.x + 480 * u, p.y + (F + 16) * u];
    },
    report(p) {
      const u = unit(p), o = pose(p), at = q => [p.x + q[0] * u, p.y + q[1] * u];
      return { state: names[Math.round(o.s)], anchors: { feet: at([(o.feet[0][0] + o.feet[1][0]) / 2, F]), head: at(o.hd), jar: at(o.jar), pot: at([-350, 80]) } };
    }
  };
})();
