KINDS["piggy"] = (function(){
  const names = ["empty", "coins", "half", "full", "broken"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, k) => a + (b - a) * k;
  const smooth = k => { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); };
  const track = (s, v) => { s = clamp(s, 0, v.length - 1); const i = Math.floor(s), j = Math.min(i + 1, v.length - 1); return lerp(v[i], v[j], s - i); };
  const rgb = h => { h = String(h).replace("#", ""); if (h.length === 3) h = h.replace(/./g, "$&$&"); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16) || 0); };
  const mix = (a, b, k) => { const A = rgb(a), B = rgb(b); return "#" + A.map((v, i) => Math.round(lerp(v, B[i], k)).toString(16).padStart(2, "0")).join(""); };
  const plate = p => {
    const text = String(p.label == null ? "" : p.label), size = clamp(p.h * 0.065, 44, 76), h = size * 1.4;
    const w = Math.min(p.w * 0.94, Math.max(size * 3, text.length * size * 0.62 + size * 1.2));
    return { text, size, h, w, cy: p.y + p.h / 2 - h / 2 - 4 };
  };
  const drawPlate = (c, p) => {
    const l = plate(p); if (!l.text) return;
    c.fillStyle = "rgba(0,0,0,0.22)"; c.beginPath(); c.roundRect(p.x - l.w / 2, l.cy - l.h / 2 + 4, l.w, l.h, l.h / 2); c.fill();
    c.fillStyle = p.col.paper; c.beginPath(); c.roundRect(p.x - l.w / 2, l.cy - l.h / 2, l.w, l.h - 4, l.h / 2); c.fill();
    const room = l.w - l.size * 0.8; let size = l.size, text = l.text;
    c.font = "bold " + size + "px Arial";
    const w = c.measureText(text).width;
    if (w > room) { size = Math.max(40, Math.floor(size * room / w)); c.font = "bold " + size + "px Arial"; }
    while (text.length > 2 && c.measureText(text).width > room) text = text.slice(0, -2) + "\u2026";
    c.fillStyle = p.col.ink; c.textAlign = "center"; c.textBaseline = "middle";
    c.fillText(text, p.x, l.cy);
  };
  const FLOOR = 870, WIN = { x: -45, y: 550, r: 130 }, SLOT = { x: -20, y: 320 };
  const CRACK = [[-20, 180], [-50, 340], [0, 420], [-62, 510], [4, 605], [-52, 695], [-6, 790], [-20, 960]];
  // resting places of the coins seen through the window, lowest first
  const REST = (function(){
    const out = [];
    for (let r = 0; r < 8; r++) for (let i = -3; i <= 3; i++) {
      const x = i * 50 + (r % 2 ? 25 : 0) + ((i * 7 + r * 5 + 40) % 5 - 2) * 3, y = 112 - r * 36 + ((i * 3 + r * 11 + 30) % 4) * 3;
      if (Math.hypot(x, y) < WIN.r + 14) out.push([x, y]);
    }
    return out;
  })();
  const geo = p => {
    const ah = p.h - plate(p).h - 14, u = Math.min(p.w / 960, ah / 980), s = clamp(p.s || 0, 0, 4);
    const b = smooth(track(s, [0, 0, 0.2, 1, 1])), k = clamp(s - 3, 0, 1), sx = 1 + 0.1 * b, sy = 1 + 0.07 * b;
    return { u, s, b, k, sx, sy, ox: p.x, oy: p.y - p.h / 2 + ah - 980 * u,
      level: track(s, [0, 0.17, 0.5, 1, 1]), stream: track(s, [0, 1, 0.7, 0, 0]),
      crack: clamp(k / 0.35, 0, 1), sep: smooth((k - 0.3) / 0.7),
      slotX: SLOT.x * sx, slotY: FLOOR - (FLOOR - SLOT.y) * sy };
  };
  const coin = (c, x, y, rx, ry, gold) => {
    if (rx < 0.5 || ry < 0.5) return;
    const d = 3 + 5 * (1 - ry / rx);
    c.fillStyle = mix(gold, "#5a3000", 0.5); c.beginPath(); c.ellipse(x, y + d, rx, ry, 0, 0, 7); c.fill();
    c.fillStyle = gold; c.beginPath(); c.ellipse(x, y, rx, ry, 0, 0, 7); c.fill();
    c.strokeStyle = mix(gold, "#5a3000", 0.32); c.lineWidth = Math.max(1.5, rx * 0.09); c.beginPath(); c.ellipse(x, y, rx * 0.68, ry * 0.68, 0, 0, 7); c.stroke();
    c.strokeStyle = "rgba(255,255,255,0.7)"; c.beginPath(); c.ellipse(x, y, rx * 0.85, ry * 0.85, 0, 3.4, 4.5); c.stroke();
  };
  const pig = (c, g, skin, gold) => {
    const dark = mix(skin, "#5a1f2c", 0.32), light = mix(skin, "#ffffff", 0.4), deep = mix(skin, "#3a1019", 0.7);
    c.save(); c.translate(0, FLOOR); c.scale(g.sx, g.sy); c.translate(0, -FLOOR); c.lineCap = "round"; c.lineJoin = "round";
    c.strokeStyle = dark; c.lineWidth = 14; c.beginPath(); c.moveTo(-255, 520); c.quadraticCurveTo(-300, 530, -320, 492); c.arc(-298, 482, 24, 2.8, 7.4); c.stroke();
    c.fillStyle = dark; [-85, 178].forEach(x => { c.beginPath(); c.roundRect(x - 36, 690, 72, FLOOR - 698, 20); c.fill(); });
    c.fillStyle = mix(skin, dark, 0.3); [-160, 105].forEach(x => { c.beginPath(); c.roundRect(x - 39, 680, 78, FLOOR - 680, 20); c.fill(); });
    c.fillStyle = deep; [-160, 105].forEach(x => { c.beginPath(); c.roundRect(x - 39, FLOOR - 22, 78, 22, [4, 4, 16, 16]); c.fill(); });
    const bg = c.createRadialGradient(-90, 410, 30, 0, 540, 330);
    bg.addColorStop(0, light); bg.addColorStop(0.45, skin); bg.addColorStop(1, dark);
    c.fillStyle = bg; c.beginPath(); c.ellipse(0, 540, 270, 230, 0, 0, 7); c.fill();
    // head
    const hg = c.createRadialGradient(180, 420, 10, 205, 480, 150);
    hg.addColorStop(0, light); hg.addColorStop(0.5, skin); hg.addColorStop(1, mix(skin, dark, 0.55));
    c.fillStyle = hg; c.beginPath(); c.arc(205, 485, 130, 0, 7); c.fill();
    c.fillStyle = dark; c.beginPath(); c.moveTo(112, 395); c.quadraticCurveTo(110, 310, 150, 288); c.quadraticCurveTo(205, 312, 212, 365); c.closePath(); c.fill();
    c.fillStyle = skin; c.beginPath(); c.moveTo(130, 380); c.quadraticCurveTo(130, 330, 152, 312); c.quadraticCurveTo(186, 330, 192, 362); c.closePath(); c.fill();
    c.fillStyle = mix(skin, "#ffffff", 0.18); c.beginPath(); c.roundRect(292, 448, 60, 104, 26); c.fill();
    c.fillStyle = deep; [482, 518].forEach(y => { c.beginPath(); c.ellipse(330, y, 7, 11, 0, 0, 7); c.fill(); });
    c.fillStyle = "#2a1418"; c.beginPath(); c.arc(240, 438, 15, 0, 7); c.fill();
    c.fillStyle = "#ffffff"; c.beginPath(); c.arc(235, 432, 5, 0, 7); c.fill();
    c.strokeStyle = deep; c.lineWidth = 7; c.beginPath(); c.arc(262, 540, 34, 0.5, 2.3); c.stroke();
    c.fillStyle = "rgba(255,90,110," + (0.18 + 0.3 * g.b) + ")"; c.beginPath(); c.ellipse(196, 520, 30, 21, 0, 0, 7); c.fill();
    // slot
    c.fillStyle = light; c.beginPath(); c.ellipse(SLOT.x, SLOT.y + 3, 68, 16, 0, 0, 7); c.fill();
    c.fillStyle = "#2a1015"; c.beginPath(); c.ellipse(SLOT.x, SLOT.y, 56, 9, 0, 0, 7); c.fill();
    // window
    c.fillStyle = dark; c.beginPath(); c.arc(WIN.x, WIN.y, WIN.r + 16, 0, 7); c.fill();
    c.save(); c.beginPath(); c.arc(WIN.x, WIN.y, WIN.r, 0, 7); c.clip();
    c.fillStyle = mix(skin, "#1c0a10", 0.82); c.fillRect(WIN.x - WIN.r, WIN.y - WIN.r, WIN.r * 2, WIN.r * 2);
    const n = g.level * (REST.length + 2);
    REST.forEach((q, j) => {
      const f = clamp((n - j) / 2, 0, 1); if (f <= 0) return;
      coin(c, WIN.x + q[0], lerp(WIN.y - WIN.r - 40, WIN.y + q[1], f * f) + 175 * g.sep, 32, 30, gold);
    });
    c.fillStyle = "rgba(0,0,0,0.22)"; c.beginPath(); c.arc(WIN.x, WIN.y, WIN.r + 2, 0, 7); c.arc(WIN.x + 7, WIN.y + 12, WIN.r, 0, 7, true); c.fill();
    c.restore();
    c.strokeStyle = "rgba(255,255,255,0.55)"; c.lineWidth = 11; c.beginPath(); c.arc(WIN.x, WIN.y, WIN.r - 20, 3.5, 4.4); c.stroke();
    c.strokeStyle = light; c.lineWidth = 6; c.beginPath(); c.arc(WIN.x, WIN.y, WIN.r + 14, 2.9, 5.2); c.stroke();
    // crack, running down from the slot
    if (g.crack > 0) {
      const pts = CRACK.slice(1, 7), run = g.crack * (pts.length - 1);
      c.beginPath(); c.moveTo(SLOT.x, SLOT.y); c.lineTo(pts[0][0], pts[0][1]);
      for (let i = 1; i < pts.length; i++) {
        const f = clamp(run - i + 1, 0, 1); if (f <= 0) break;
        c.lineTo(lerp(pts[i - 1][0], pts[i][0], f), lerp(pts[i - 1][1], pts[i][1], f));
      }
      const a = Math.min(1, g.crack * 4);
      c.strokeStyle = g.sep > 0 ? mix("#2a1015", light, Math.min(1, g.sep * 3)) : "#2a1015";
      c.globalAlpha *= a; c.lineWidth = 9 + 13 * g.sep; c.stroke();
    }
    c.restore();
  };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, t = p.t || 0;
      const skin = mix(col.accent, "#f08fa0", 0.55), gold = mix(col.second, "#f2b632", 0.75);
      c.save();
      c.beginPath(); c.rect(p.x - p.w / 2, p.y - p.h / 2, p.w, p.h); c.clip();
      c.save();
      c.translate(g.ox, g.oy); c.scale(g.u, g.u);
      c.fillStyle = "rgba(0,0,0,0.26)"; c.beginPath(); c.ellipse(0, FLOOR + 4, 270 * g.sx + 90 * g.sep, 24 + 14 * g.sep, 0, 0, 7); c.fill();
      // heap that falls out between the halves
      if (g.sep > 0) {
        [6, 5, 4, 3, 2].forEach((n, r) => {
          for (let i = 0; i < n; i++) {
            const q = smooth(g.sep * 1.5 - 0.08 * r - 0.02 * i), x = (i - (n - 1) / 2) * 58 + (r * 13 + i * 7) % 11 - 5;
            coin(c, x * lerp(0.5, 1, q), lerp(600 - r * 12, 888 - r * 32, q), 38, lerp(34, 21, q), gold);
          }
        });
      }
      if (g.sep <= 0) pig(c, g, skin, gold);
      else [-1, 1].forEach(d => {
        c.save();
        c.translate(d * 170 + d * 20 * g.sep, FLOOR); c.rotate(d * 0.15 * g.sep); c.translate(-d * 170, -FLOOR);
        c.beginPath(); c.moveTo(d * 700, 100);
        CRACK.forEach(q => c.lineTo(q[0] * g.sx, FLOOR - (FLOOR - q[1]) * g.sy));
        c.lineTo(d * 700, 1000); c.closePath(); c.clip();
        pig(c, g, skin, gold);
        c.restore();
      });
      // coins going in at the slot
      const stuck = smooth((g.s - 2.3) / 0.6), sink = clamp(g.k / 0.3, 0, 1);
      if (g.stream > 0 || (stuck > 0 && sink < 1)) {
        c.save(); c.beginPath(); c.rect(-480, 0, 960, g.slotY); c.clip();
        for (let i = 0; i < 3; i++) {
          const v = g.s * 2.4 + t * 0.35 + 0.7 + i / 3, q = v - Math.floor(v), a = clamp(g.stream * 3 - i, 0, 1) * clamp(q * 8, 0, 1);
          if (a <= 0) continue;
          c.globalAlpha = a;
          coin(c, g.slotX + Math.sin(i * 2.1 + q * 5) * 14 * (1 - q), lerp(48, g.slotY + 46, Math.pow(q, 1.3)), 38, 38, gold);
        }
        if (stuck > 0 && sink < 1) { c.globalAlpha = clamp(stuck * 6, 0, 1); coin(c, g.slotX, lerp(48, g.slotY - 8, stuck) + 56 * sink, 38, 38, gold); }
        c.restore();
      }
      // coins and shards rolling out on the floor
      if (g.sep > 0) {
        for (let i = 0; i < 15; i++) {
          const o = (i * 7) % 15, q = smooth(g.sep * 1.6 - 0.04 * o), grow = clamp(q * 5, 0, 1);
          const x = -420 + i * 60 + (i * 17) % 21 - 10, y = 902 + (i * 23) % 44;
          coin(c, lerp(0, x, q), lerp(740, y, q * q), 38 * grow, lerp(36, 16, q) * grow, gold);
        }
        [[-250, 890, 26, 0.4], [285, 896, 30, 1.3], [60, 938, 22, 2.2]].forEach(d => {
          const q = smooth(g.sep * 1.3), r = d[2] * clamp(q * 4, 0, 1);
          c.save(); c.translate(lerp(-20, d[0], q), lerp(560, d[1], q * q)); c.rotate(d[3] + q * 4);
          c.fillStyle = mix(skin, "#5a1f2c", 0.2); c.beginPath(); c.moveTo(-r, r * 0.5); c.lineTo(r * 0.1, -r * 0.8); c.lineTo(r, r * 0.6); c.closePath(); c.fill();
          c.restore();
        });
      }
      c.restore();
      drawPlate(c, p);
      c.restore();
    },
    box(p) {
      const g = geo(p), l = plate(p), hw = l.text ? l.w / 2 : 0;
      const left = lerp(-330 * g.sx, -468, g.sep), right = lerp(352 * g.sx, 468, g.sep);
      let top = FLOOR - (FLOOR - 288) * g.sy;
      if (g.stream > 0) top = 10;
      else if (g.k < 0.3) top = Math.min(top, g.slotY - 48);
      return [Math.min(g.ox + left * g.u, p.x - hw), g.oy + top * g.u, Math.max(g.ox + right * g.u, p.x + hw), l.text ? l.cy + l.h / 2 + 4 : g.oy + (g.sep > 0 ? 972 : 900) * g.u];
    },
    report(p) {
      const g = geo(p), P = (x, y) => [g.ox + x * g.u, g.oy + y * g.u];
      return { state: names[Math.round(g.s)], anchors: { slot: P(g.slotX, g.slotY), window: P(WIN.x * g.sx, FLOOR - (FLOOR - WIN.y) * g.sy), floor: P(0, FLOOR), label: [p.x, plate(p).cy] } };
    }
  };
})();
