KINDS["student"] = (function(){
  const names = ["coming", "sitting", "reading", "asleep", "idea"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const sm = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  const mix = (a, b, t) => a + (b - a) * t;
  const mixP = (a, b, t) => [mix(a[0], b[0], t), mix(a[1], b[1], t)];
  const key = (s, v) => { const i = Math.min(Math.floor(s), v.length - 2); return mix(v[i], v[i + 1], sm(s - i)); };
  const geo = p => {
    const s = clamp(p.s, 0, 4), H = Math.min(p.h * 0.55, p.w * 0.62), ground = p.y + p.h * 0.36;
    const chairX = p.x - p.w * 0.12, startX = p.x - p.w * 0.34;
    const x = mix(startX, chairX, sm(s / 0.75));
    return { s, H, ground, chairX, startX, x };
  };
  return {
    draw(c, p) {
      const g = geo(p), { s, H, ground, chairX, x } = g, col = p.col, t = p.t || 0;
      const skin = "#e8b48c", desk = ground - H * 0.42;
      c.save();
      c.fillStyle = "rgba(0,0,0,0.2)"; c.beginPath(); c.ellipse(p.x, ground + 6, p.w * 0.46, 16, 0, 0, 7); c.fill();
      c.fillStyle = col.third;
      c.fillRect(chairX - H * 0.14, ground - H * 0.56, H * 0.035, H * 0.56);
      c.fillRect(chairX - H * 0.14, ground - H * 0.27, H * 0.24, H * 0.04);
      c.fillRect(chairX + H * 0.065, ground - H * 0.27, H * 0.035, H * 0.27);

      const sit = sm((s - 0.65) / 0.35);
      const sleep = sm(1 - Math.abs(s - 3));
      const bx = chairX + H * 0.42;
      const carry = [x + H * 0.15, ground - H * 0.52];
      const onDesk = [bx, desk - H * 0.025];
      const place = sm((s - 0.7) / 0.3);
      const book = mixP(carry, onDesk, place);
      const arms = [chairX + H * 0.31, desk - H * 0.025];
      const readHand = [bx - H * 0.09, desk - H * 0.04];
      const upHand = [chairX + H * 0.22, desk - H * 0.03];
      let hand;
      if (s < 1) hand = [book[0] - H * 0.02, book[1] + H * 0.04];
      else if (s < 2) hand = mixP([bx - H * 0.02, desk + H * 0.015], readHand, sm(s - 1));
      else if (s < 3) hand = mixP(readHand, arms, sm(s - 2));
      else hand = mixP(arms, upHand, sm(s - 3));
      const hand2 = s < 1 ? mixP([x - H * 0.05, ground - H * 0.43], [hand[0] - H * 0.06, hand[1]], place) : [hand[0] - H * 0.06, hand[1]];
      const r = PARTS.person(c, { x, y: ground, height: H, facing: 1, walk: 1 - sm((s - 0.55) / 0.2), phase: (x - g.startX) / (H * 0.11) + 1.57, lean: s < 1 ? 0.04 : key(s, [0.04, 0.04, 0.45, 1.1, -0.02]), crouch: 0, sit, hand, hand2, shirt: col.accent, trousers: col.second, trousers2: col.second, hair: "#4a3326", skin });
      const hx = r.head[0], hy = r.head[1] + sleep * H * 0.02, R = H * 0.085;

      const open = sm((s - 1.2) / 0.7);
      c.fillStyle = col.third; c.fillRect(chairX + H * 0.17, desk, H * 0.55, H * 0.045);
      c.fillRect(chairX + H * 0.2, desk, H * 0.035, H * 0.42); c.fillRect(chairX + H * 0.66, desk, H * 0.035, H * 0.42);
      const lx = chairX + H * 0.65;
      c.fillStyle = "rgba(255,230,140,0.22)"; c.beginPath(); c.moveTo(lx - H * 0.14, desk - H * 0.31); c.lineTo(lx - H * 0.02, desk - H * 0.31); c.lineTo(lx + H * 0.02, desk); c.lineTo(lx - H * 0.24, desk); c.fill();
      c.strokeStyle = col.ink; c.lineWidth = 10; c.lineCap = "round"; c.lineJoin = "round";
      c.beginPath(); c.moveTo(lx, desk); c.lineTo(lx + H * 0.03, desk - H * 0.27); c.lineTo(lx - H * 0.07, desk - H * 0.36); c.stroke();
      c.fillStyle = col.second; c.beginPath(); c.moveTo(lx - H * 0.15, desk - H * 0.3); c.lineTo(lx - H * 0.01, desk - H * 0.3); c.lineTo(lx - H * 0.05, desk - H * 0.39); c.lineTo(lx - H * 0.1, desk - H * 0.39); c.closePath(); c.fill();
      c.fillStyle = col.ink; c.fillRect(lx - H * 0.05, desk - 10, H * 0.1, 10);

      const bw = H * mix(0.11, 0.2, open), bh = H * mix(0.05, 0.075, open);
      c.save(); c.translate(book[0], book[1]); c.rotate(-1.1 * (1 - place));
      c.fillStyle = col.ink; c.beginPath(); c.roundRect(-bw / 2 - 5, -bh / 2 - 5, bw + 10, bh + 10, 6); c.fill();
      c.fillStyle = col.paper; c.fillRect(-bw / 2, -bh / 2, bw, bh);
      c.fillStyle = col.accent; c.globalAlpha = 1 - open; c.fillRect(-bw / 2, -bh / 2, bw, bh); c.globalAlpha = open;
      c.fillStyle = col.ink; c.fillRect(-2, -bh / 2, 4, bh);
      for (let i = 1; i < 4; i++) { c.fillRect(-bw * 0.43, -bh / 2 + i * bh / 4, bw * 0.34, 3); c.fillRect(bw * 0.09, -bh / 2 + i * bh / 4, bw * 0.34, 3); }
      c.restore();

      if (sleep > 0) {
        c.globalAlpha = sleep; c.strokeStyle = col.accent; c.lineWidth = H * 0.06; c.lineCap = "round";
        c.beginPath(); c.moveTo(chairX + H * 0.19, desk - H * 0.025); c.lineTo(chairX + H * 0.4, desk - H * 0.025); c.stroke();
        c.fillStyle = skin; c.beginPath(); c.arc(chairX + H * 0.43, desk - H * 0.025, H * 0.028, 0, 7); c.fill();
        c.strokeStyle = col.ink; c.lineWidth = 5; c.beginPath(); c.arc(hx + R * 0.45, hy, R * 0.22, 0.2, Math.PI - 0.2); c.stroke();
        c.globalAlpha = 1;
      }
      const awake = sm((s - 3.4) / 0.5);
      if (awake > 0) {
        c.fillStyle = "#ffffff"; c.beginPath(); c.ellipse(hx + R * 0.45, hy - R * 0.05, R * 0.2, R * 0.24 * awake, 0, 0, 7); c.fill();
        c.fillStyle = "#1a1a1a"; c.beginPath(); c.ellipse(hx + R * 0.5, hy - R * 0.05, R * 0.1, R * 0.13 * awake, 0, 0, 7); c.fill();
      }

      c.font = "bold 44px Arial"; c.textAlign = "center"; c.textBaseline = "middle";
      let name = String(p.name || "");
      if (c.measureText(name).width > p.w * 0.4) { while (name.length > 1 && c.measureText(name + "…").width > p.w * 0.4) name = name.slice(0, -1); name += "…"; }
      const tw = c.measureText(name).width + 36;
      const tx = clamp(hx, p.x - p.w / 2 + tw / 2, p.x + p.w / 2 - tw / 2), ty = hy - H * 0.19;
      c.fillStyle = col.paper; c.beginPath(); c.roundRect(tx - tw / 2, ty - 32, tw, 64, 20); c.fill();
      c.fillStyle = col.ink; c.fillText(name, tx, ty + 2);

      const z = sm(1 - Math.abs(s - 3) * 1.6);
      if (z > 0) {
        c.globalAlpha = z; c.fillStyle = col.paper;
        for (let i = 0; i < 3; i++) {
          const f = Math.sin(t * 2 + i) * 6;
          c.font = "bold " + (40 + i * 8) + "px Arial";
          c.fillText("z", Math.min(tx + tw / 2 + 24 + i * 34, p.x + p.w / 2 - 30), ty + 30 - i * 48 + f);
        }
        c.globalAlpha = 1;
      }
      const u = clamp((s - 3.35) / 0.65, 0, 1);
      if (u > 0) {
        const k = u + Math.sin(u * Math.PI) * 0.25, br = H * 0.065 * k, by = ty - 32 - H * 0.13;
        c.fillStyle = "#ffd84a"; c.beginPath(); c.arc(tx, by, br, 0, 7); c.fill();
        c.fillStyle = col.ink; c.fillRect(tx - br * 0.45, by + br * 0.9, br * 0.9, br * 0.6);
        c.strokeStyle = "#ffd84a"; c.lineWidth = 8 * k; c.lineCap = "round";
        for (let i = 0; i < 7; i++) { const a = Math.PI * (0.85 + i * 0.217), e = 1 + 0.08 * Math.sin(t * 5); c.beginPath(); c.moveTo(tx + Math.cos(a) * br * 1.35, by + Math.sin(a) * br * 1.35); c.lineTo(tx + Math.cos(a) * br * 1.8 * e, by + Math.sin(a) * br * 1.8 * e); c.stroke(); }
      }
      c.restore();
    },
    box(p) { const g = geo(p); return [Math.max(p.x - p.w / 2, p.x - p.w * 0.46), g.ground - g.H * 1.2, Math.min(p.x + p.w / 2, p.x + p.w * 0.46), g.ground + 22]; },
    report(p) { const g = geo(p); return { state: names[Math.round(g.s)], anchors: { feet: [g.x, g.ground] } }; }
  };
})();
