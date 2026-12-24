KINDS["student"] = (function(){
  const names = ["coming", "sitting", "reading", "asleep", "idea"];
  const F = 500, T = 240, R = 80, LEG = 150, ARM = 125, SKIN = "#e6b088", GLOW = "#ffd54a";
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
  const poly = (c, pts, fill, line) => { c.beginPath(); pts.forEach((q, i) => i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])); c.closePath(); paint(c, fill, line); };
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
    const X = tr(s, 0, -330, 0.65, -60), a = tr(s, 0, 1, 0.42, 1, 0.65, 0), sit = tr(s, 0.62, 0, 0.97, 1);
    const ph = 0.3 + 2 * Math.PI * (X + 330) / 300, breath = 2.5 * Math.sin(t * 2);
    const hip = [X, F - mx(300, 210, sit) + breath * (1 - sit)];
    const lean = tr(s, 0, 0.04, 0.62, 0.04, 0.8, 0.26, 1, 0.02, 2, 0.35, 3, 0.78, 3.7, -0.03, 4, 0) + 0.006 * Math.sin(t * 2) * sit;
    const nod = tr(s, 0, 0.03, 0.62, 0.05, 0.8, 0.15, 1, 0.03, 2, 0.65, 3, 0.95, 3.7, -0.05, 4, 0);
    const feet = [0, 1].map(i => {
      const q = ph + i * Math.PI, st = X + a * 75 * Math.cos(q) + (1 - a) * (i ? -34 : 34);
      return [mx(st, X + (i ? 85 : 130), sit), F - 20 - 42 * a * Math.max(0, -Math.sin(q)) - 14 * Math.sin(Math.PI * sit)];
    });
    const sh = [hip[0] + (T - 28) * Math.sin(lean), hip[1] - (T - 28) * Math.cos(lean)];
    const nk = [hip[0] + T * Math.sin(lean), hip[1] - T * Math.cos(lean)], hd = [nk[0] + 86 * Math.sin(nod), nk[1] - 86 * Math.cos(nod)];
    const lay = tr(s, 0.6, 0, 0.98, 1), open = tr(s, 1.15, 0, 1.85, 1);
    const book = m2([X + 105, 70 + breath], [tr(s, 2.2, 160, 2.8, 300), 172], lay);
    const nearB = m2(m2([-45, 45], [-50, 6], lay), [-95, 5], open), farB = m2(m2([50, 35], [10, 8], lay), [92, 2], open);
    const fold = tr(s, 2.25, 0, 2.85, 1, 3.15, 1, 3.65, 0), up = tr(s, 3.35, 0, 3.95, 1);
    const free = tr(s, 3, 0, 3.05, 1);
    const near = m2(m2([book[0] + nearB[0], book[1] + nearB[1]], [85, 186], s > 3 ? 1 : fold), [70, 5 + breath], up);
    const far = m2(m2([book[0] + farB[0], book[1] + farB[1]], [270, 165], s > 3 ? 1 : fold), [150, 178], up);
    return { s, t, X, f: 1, hip, lean, nod, feet, sh, nk, hd, sit, book, lay, open, fold, up, free, hands: [near, far], elbows: [[190, 172], [150, 165]],
      bend: tr(s, 1, 1, 2, 0.6, 3, 0.3, 4, 1), eye: tr(s, 1, 1, 2, 0.6, 2.7, 0, 3.2, 0, 3.6, 1.2, 4, 1.15), lift: tr(s, 2.25, 0, 2.72, 180) };
  };
  const arm = (c, o, i, fill, ink) => {
    const a = [o.sh[0] + (i ? 24 : -24), o.sh[1]], b = reach(a, o.hands[i], 2 * ARM), j = m2(joint(a, b, ARM, o.bend), o.elbows[i], o.fold);
    limb(c, a, j, b, 40, fill, ink);
    if (!i && o.up > 0.02) limb(c, b, b, [b[0] + 4, b[1] - 42 * o.up], 13, SKIN, ink);
    el(c, b[0], b[1], 21, 21, SKIN, ink);
  };
  return {
    draw(c, p) {
      const u = unit(p), o = pose(p), col = p.col, ink = col.ink, s = o.s, t = o.t;
      const shirt = col.accent, shirt2 = mix(col.accent, ink, 0.25), pants = col.third, pants2 = mix(col.third, ink, 0.25);
      const wood = "#b98554", wood2 = "#8f6239", hair = mix(ink, "#7a4322", 0.65);
      c.save(); c.translate(p.x, p.y); c.scale(u, u);
      rr(c, -478, F, 956, 8, 4, mix(col.ground, ink, 0.45));
      el(c, 268, F + 3, 208, 10, "rgba(0,0,0,0.22)"); el(c, -65, F + 3, 88, 9, "rgba(0,0,0,0.22)");
      // chair
      limb(c, [-122, 318], [-122, 318], [-140, 96], 15, wood2, ink);
      rr(c, -152, 92, 28, 112, 12, col.second, ink);
      limb(c, [-118, 325], [-118, 325], [-130, F - 9], 13, wood2, ink); limb(c, [-10, 325], [-10, 325], [0, F - 9], 13, wood2, ink);
      rr(c, -134, 312, 138, 22, 9, col.second, ink);
      // legs, body
      el(c, (o.feet[0][0] + o.feet[1][0]) / 2, F + 3, 95, 10, "rgba(0,0,0,0.25)");
      for (const i of [1, 0]) {
        const h = [o.hip[0] + (i ? 14 : -14) * (1 - o.sit * 0.6), o.hip[1]], a = reach(h, o.feet[i], 2 * LEG);
        limb(c, h, joint(h, a, LEG, -1), a, 50, i ? pants2 : pants, ink);
        rr(c, a[0] - 23, a[1] - 14, 80, 34, [17, 17, 6, 6], mix(ink, col.paper, 0.2), ink);
      }
      c.save(); c.translate(o.hip[0], o.hip[1]); c.rotate(o.lean);
      rr(c, -62, -T, 124, T + 24, [48, 48, 22, 22], shirt, ink);
      rr(c, -57, -T + 48, 22, T - 42, 10, "rgba(0,0,0,0.13)");
      c.fillStyle = mix(col.accent, col.paper, 0.45); c.fillRect(-59, -118, 118, 18); c.fillRect(-59, -82, 118, 18);
      c.restore();
      // desk
      rr(c, 74, 215, 22, F - 215, 4, wood2, ink); rr(c, 440, 215, 22, F - 215, 4, wood2, ink);
      rr(c, 316, 218, 126, 84, 6, wood2, ink); el(c, 379, 260, 10, 10, col.paper, ink);
      poly(c, [[60, 195], [84, 150], [454, 150], [475, 195]], "#cf9c69", ink);
      rr(c, 58, 195, 418, 26, 5, wood, ink);
      // lamp
      c.save(); c.globalAlpha *= 0.28; poly(c, [[322, 44], [420, 44], [456, 166], [215, 166]], GLOW); c.restore();
      el(c, 432, 162, 36, 11, col.second, ink);
      limb(c, [436, 156], [454, 62], [392, -8], 9, col.second, ink);
      el(c, 371, 44, 24, 14, GLOW);
      poly(c, [[346, -14], [396, -14], [430, 44], [312, 44]], col.second, ink);
      // book
      const op = o.open, bh = mx(mx(140, 34, o.lay), 48, op), hw = mx(110, 105, op), sp = o.book[0] - hw / 2 * (1 - op), y0 = o.book[1] - bh / 2, sk = 12 * op;
      const cover = mix(col.second, ink, 0.12);
      poly(c, [[sp, y0 + sk], [sp + hw, y0], [sp + hw, y0 + bh], [sp, y0 + bh + sk * 0.6], [sp - hw * op, y0 + bh], [sp - hw * op, y0]], cover, ink);
      c.fillStyle = "rgba(255,255,255,0.4)"; c.fillRect(sp + 12, y0 + bh * 0.2 + sk, (hw - 40) * (1 - op), Math.max(3, bh * 0.1) * (1 - op));
      c.fillStyle = col.paper; c.fillRect(sp + 4, y0 + bh - 9, (hw - 8) * (1 - op), 6 * (1 - op));
      if (op > 0.01) {
        c.save(); c.globalAlpha *= cl(op * 2, 0, 1);
        for (const d of [1, -1]) {
          const w = hw * (d > 0 ? 1 : op) * d;
          c.beginPath(); c.moveTo(sp, y0 + sk + 4); c.quadraticCurveTo(sp + w * 0.4, y0 - 8, sp + w * 0.94, y0 + 4); c.lineTo(sp + w * 0.94, y0 + bh - 6); c.quadraticCurveTo(sp + w * 0.4, y0 + bh - 16, sp, y0 + bh + sk * 0.3); c.closePath(); paint(c, col.paper);
          c.strokeStyle = mix(col.paper, ink, 0.45); c.lineWidth = 3; c.beginPath();
          for (let k = 0; k < 3; k++) { c.moveTo(sp + w * 0.2, y0 + 14 + k * 9); c.lineTo(sp + w * 0.82, y0 + 11 + k * 9); }
          c.stroke();
        }
        c.strokeStyle = ink; c.lineWidth = 3; c.beginPath(); c.moveTo(sp, y0 + sk + 2); c.lineTo(sp, y0 + bh + sk * 0.5); c.stroke();
        c.restore();
      }
      // arms, then the head on top of them
      limb(c, o.nk, o.nk, o.hd, 34, SKIN, ink);
      arm(c, o, 1, shirt2, ink); arm(c, o, 0, shirt, ink);
      c.save(); c.translate(o.hd[0], o.hd[1]); c.rotate(o.nod);
      const y = 0.5, X = a => R * Math.sin(y + a);
      el(c, -R * 0.95, -22, 32, 32, hair, ink);
      el(c, 0, 0, R, R, SKIN, ink);
      c.beginPath(); c.arc(0, 0, R + 3, Math.PI * 0.78, Math.PI * 1.86); c.quadraticCurveTo(20, -34, -28, -30); c.quadraticCurveTo(-34, 14, -(R + 3) * 0.77, (R + 3) * 0.637); c.closePath(); paint(c, hair, ink);
      el(c, -22, 12, 13, 18, SKIN, ink);
      c.strokeStyle = ink; c.lineCap = "round"; c.lineWidth = 5;
      for (const d of [-0.28, 0.4]) {
        const shut = cl(1 - o.eye * 3, 0, 1);
        if (o.eye > 0.02) el(c, X(d), 2, 7.5, 10.5 * o.eye, ink);
        if (shut > 0) { c.save(); c.globalAlpha *= shut; c.beginPath(); c.moveTo(X(d) - 11, 2); c.quadraticCurveTo(X(d), 12, X(d) + 11, 2); c.stroke(); c.restore(); }
      }
      el(c, X(0.2), 22, 10, 8, mix(SKIN, "#a04a30", 0.35));
      c.beginPath(); c.moveTo(X(-0.2), 43); c.quadraticCurveTo(X(0.05), 43 + mx(3, 15, cl(o.eye, 0, 1)), X(0.3), 43); c.stroke();
      c.restore();
      // sleep letters
      const zw = tr(s, 2.76, 0, 2.98, 1, 3.05, 1, 3.28, 0);
      if (zw > 0.01) {
        const k = Math.max(1, 40 / u / 44);
        c.save(); c.globalAlpha *= zw; c.fillStyle = col.paper; c.textAlign = "center"; c.textBaseline = "middle";
        [[84, -98, 44], [127, -150, 52], [176, -210, 60]].forEach((z, i) => {
          c.font = "bold " + Math.ceil(z[2] * (i ? Math.max(1, k * 44 / z[2]) : k)) + "px Arial";
          c.fillText("z", o.hd[0] + z[0] + 4 * Math.sin(t * 1.6 + i), o.hd[1] + z[1] + 4 * Math.cos(t * 1.6 + i));
        });
        c.restore();
      }
      // idea bulb
      const bw = tr(s, 3.55, 0, 3.88, 1.12, 4, 1);
      if (bw > 0.01) {
        c.save(); c.translate(o.hd[0], o.hd[1] - 178); c.scale(bw, bw);
        c.save(); c.globalAlpha *= 0.22 + 0.05 * Math.sin(t * 5); el(c, 0, -8, 76, 76, GLOW); c.restore();
        c.strokeStyle = GLOW; c.lineWidth = 8; c.lineCap = "round"; c.beginPath();
        for (let i = 0; i < 7; i++) { const g = Math.PI * (1 + i / 6), r1 = 76 + 3 * Math.sin(t * 5); c.moveTo(60 * Math.cos(g), -8 + 60 * Math.sin(g)); c.lineTo(r1 * Math.cos(g), -8 + r1 * Math.sin(g)); }
        c.stroke();
        c.beginPath(); c.arc(0, -8, 44, Math.PI * 0.75, Math.PI * 2.25); c.lineTo(17, 42); c.lineTo(-17, 42); c.closePath(); paint(c, GLOW, ink);
        c.strokeStyle = ink; c.lineWidth = 4; c.beginPath(); c.moveTo(-9, 40); c.lineTo(-15, 0); c.lineTo(-5, 10); c.lineTo(0, 0); c.lineTo(5, 10); c.lineTo(15, 0); c.lineTo(9, 40); c.stroke();
        el(c, -20, -26, 7, 11, "rgba(255,255,255,0.8)");
        rr(c, -19, 42, 38, 24, 6, mix(col.paper, ink, 0.35), ink);
        c.restore();
      }
      tag(c, p, u, o.hd[0], o.hd[1] - 112 - o.lift);
      c.restore();
    },
    box(p) {
      const u = unit(p), o = pose(p), top = Math.max(-550, Math.min(-24, o.hd[1] - 112 - o.lift - tagFs(u) - 28));
      return [p.x - 480 * u, p.y + top * u, p.x + 480 * u, p.y + (F + 16) * u];
    },
    report(p) {
      const u = unit(p), o = pose(p), at = q => [p.x + q[0] * u, p.y + q[1] * u];
      return { state: names[Math.round(o.s)], anchors: { feet: at([(o.feet[0][0] + o.feet[1][0]) / 2, F]), head: at(o.hd), book: at(o.book) } };
    }
  };
})();
