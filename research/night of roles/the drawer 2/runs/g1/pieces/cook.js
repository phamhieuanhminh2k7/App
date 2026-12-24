KINDS["cook"] = (function(){
  const names = ["stirring", "going", "taking", "back", "adding"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const sm = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  const mix = (a, b, t) => a + (b - a) * t;
  const mixP = (a, b, t) => [mix(a[0], b[0], t), mix(a[1], b[1], t)];
  const key = (s, v) => { const i = Math.min(Math.floor(s), v.length - 2); return mix(v[i], v[i + 1], sm(s - i)); };
  const geo = p => {
    const s = clamp(p.s, 0, 4), H = Math.min(p.h * 0.52, p.w * 0.6), ground = p.y + p.h * 0.4;
    const potX = p.x - p.w * 0.3, stoveX = potX + H * 0.31, shelfX = p.x + p.w * 0.29, takeX = shelfX - H * 0.27;
    const x = key(s, [stoveX, (stoveX + takeX) / 2, takeX, stoveX, stoveX]);
    return { s, H, ground, potX, stoveX, shelfX, takeX, x };
  };
  function fit(c, text, max) {
    let t = String(text || "");
    if (c.measureText(t).width > max) { while (t.length > 1 && c.measureText(t + "…").width > max) t = t.slice(0, -1); t += "…"; }
    return t;
  }
  return {
    draw(c, p) {
      const g = geo(p), { s, H, ground, potX, shelfX, takeX, x } = g, col = p.col, t = p.t || 0;
      const skin = "#e8b48c", rim = ground - H * 0.53;
      c.save();
      c.fillStyle = "rgba(0,0,0,0.2)"; c.beginPath(); c.ellipse(p.x, ground + 6, p.w * 0.47, 16, 0, 0, 7); c.fill();
      const sl = shelfX - H * 0.24, sw = Math.min(H * 0.55, p.x + p.w / 2 - sl - 4), plank = ground - H * 0.86;
      c.fillStyle = col.third;
      for (const y of [plank, ground - H * 0.52]) c.fillRect(sl, y, sw, H * 0.035);
      c.fillRect(sl + sw - H * 0.03, ground - H * 1.05, H * 0.03, H * 1.05);
      const small = (jx, y, colr) => { c.fillStyle = colr; c.beginPath(); c.roundRect(jx, y - H * 0.15, H * 0.12, H * 0.15, 12); c.fill(); c.fillStyle = col.ink; c.fillRect(jx + H * 0.015, y - H * 0.175, H * 0.09, H * 0.028); };
      small(sl + sw - H * 0.17, plank, col.second);
      small(sl + H * 0.06, ground - H * 0.52, col.accent);
      small(sl + H * 0.25, ground - H * 0.52, col.second);

      c.font = "bold 42px Arial";
      const label = fit(c, p.label, H * 0.3);
      const jw = Math.max(H * 0.22, c.measureText(label).width + 28), jh = H * 0.24;
      const shelfJar = [takeX + H * 0.23, plank - jh / 2];
      const lifted = [takeX + H * 0.21, plank - jh / 2 - H * 0.045];
      const carried = [g.stoveX - H * 0.2, ground - H * 0.62];
      const pour = [potX + H * 0.17, rim - H * 0.26];
      let jar = shelfJar, tip = 0;
      if (s > 3) { const u = sm(s - 3); jar = mixP(carried, pour, u); tip = -1.35 * sm((s - 3.3) / 0.7); }
      else if (s > 2) { const u = sm(s - 2); jar = [x + mix(lifted[0] - takeX, carried[0] - g.stoveX, u), mix(lifted[1], carried[1], u)]; }
      else if (s > 1.6) jar = mixP(shelfJar, lifted, sm((s - 1.6) / 0.4));

      const facing = s < 0.08 || s > 2.3 ? -1 : 1;
      const walk = Math.max(sm(s / 0.15) * (1 - sm((s - 1.3) / 0.35)), sm((s - 2.15) / 0.2) * (1 - sm((s - 2.85) / 0.15)));
      const stir = [potX + H * 0.11 + Math.sin(t * 4) * H * 0.035, rim - H * 0.1 + Math.cos(t * 4) * H * 0.018];
      const rest = [x + facing * H * 0.1, ground - H * 0.45];
      const grip = [jar[0] + (s > 3 ? H * 0.07 : 0), jar[1] + H * 0.07];
      let hand, hand2 = [x - facing * H * 0.04, ground - H * 0.44];
      if (s < 1) hand = mixP(stir, rest, sm(s / 0.4));
      else if (s < 1.6) hand = mixP(rest, grip, sm((s - 1) / 0.6));
      else hand = grip;
      const r = PARTS.person(c, { x, y: ground, height: H, facing, walk, phase: x / (H * 0.11) + 1.2, lean: 0.08 * (1 - sm(s)) + 0.05 * sm(s - 3), crouch: 0, sit: 0, hand, hand2, shirt: col.accent, trousers: col.ink, trousers2: col.ink, hair: "#4a3326", skin });
      const hx = r.head[0], hy = r.head[1], R = H * 0.085;
      const sx = r.shoulder[0], sy = r.shoulder[1], qx = r.hip[0], qy = r.hip[1], a = H * 0.065;
      c.fillStyle = col.paper; c.beginPath();
      c.moveTo(sx - a * 0.6, sy + H * 0.06); c.lineTo(sx + a * 0.8, sy + H * 0.06); c.lineTo(qx + a * 1.2, qy + H * 0.13); c.lineTo(qx - a * 0.9, qy + H * 0.13); c.closePath(); c.fill();
      c.strokeStyle = "rgba(0,0,0,0.25)"; c.lineWidth = 4; c.stroke();
      c.beginPath(); c.rect(hx - R * 0.75, hy - R * 1.9, R * 1.5, R * 1.3); c.fillStyle = col.paper; c.fill();
      for (const d of [-0.65, 0, 0.65]) { c.beginPath(); c.arc(hx + d * R, hy - R * 1.95, R * 0.55, 0, 7); c.fill(); }
      c.fillRect(hx - R * 0.85, hy - R * 0.9, R * 1.7, R * 0.35);

      const u = sm(s / 0.4);
      const top = mixP(stir, [potX + H * 0.14, rim - H * 0.07], u);
      c.strokeStyle = col.third; c.lineWidth = H * 0.025; c.lineCap = "round";
      c.beginPath(); c.moveTo(top[0], top[1]); c.lineTo(potX + Math.sin(t * 4) * H * 0.05 * (1 - u), rim + H * 0.05); c.stroke();
      c.fillStyle = col.paper; c.fillRect(potX - H * 0.18, ground - H * 0.37, H * 0.36, H * 0.37);
      c.fillStyle = col.ink; c.fillRect(potX - H * 0.19, ground - H * 0.39, H * 0.38, H * 0.04);
      c.beginPath(); c.roundRect(potX - H * 0.12, ground - H * 0.25, H * 0.24, H * 0.17, 10); c.fill();
      c.fillStyle = col.second; c.beginPath(); c.roundRect(potX - H * 0.14, rim, H * 0.28, H * 0.15, [4, 4, 24, 24]); c.fill();
      c.fillStyle = col.ink; c.fillRect(potX - H * 0.16, rim - 5, H * 0.32, 12);

      const pourK = sm((s - 3.6) / 0.4);
      if (pourK > 0) {
        const mx = jar[0] + Math.sin(tip) * jh / 2, my = jar[1] - Math.cos(tip) * jh / 2;
        c.globalAlpha = pourK; c.fillStyle = col.paper;
        for (let i = 0; i < 12; i++) { const f = (i / 12 + t * 1.3) % 1; c.beginPath(); c.arc(mx - H * 0.035 * f + Math.sin(i * 7) * 7, mix(my, rim, f * f), 6, 0, 7); c.fill(); }
        c.strokeStyle = col.paper; c.lineWidth = 10; c.globalAlpha = pourK * 0.65;
        for (let i = 0; i < 3; i++) {
          const bx = potX - H * 0.09 + i * H * 0.07, w = Math.sin(t * 3 + i * 2) * H * 0.035;
          c.beginPath(); c.moveTo(bx, rim - 14); c.bezierCurveTo(bx - H * 0.05 + w, rim - H * 0.09, bx + H * 0.05 - w, rim - H * 0.15, bx + w - H * 0.03, rim - H * 0.25); c.stroke();
        }
        c.globalAlpha = 1;
      }
      c.save(); c.translate(jar[0], jar[1]); c.rotate(tip);
      c.fillStyle = col.paper; c.beginPath(); c.roundRect(-jw / 2, -jh / 2, jw, jh, 18); c.fill();
      c.strokeStyle = col.ink; c.lineWidth = 5; c.stroke();
      c.fillStyle = col.accent; c.fillRect(-jw * 0.38, -jh / 2 - H * 0.03, jw * 0.76, H * 0.035);
      c.fillStyle = col.ink; c.font = "bold 42px Arial"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(label, 0, 4);
      c.restore();
      if (s >= 1.6) { c.fillStyle = skin; c.beginPath(); c.arc(jar[0] + (s > 3 ? H * 0.08 : 0), jar[1] + H * 0.09, H * 0.028, 0, 7); c.fill(); }

      c.font = "bold 44px Arial"; c.textAlign = "center"; c.textBaseline = "middle";
      const name = fit(c, p.name, p.w * 0.4), tw = c.measureText(name).width + 36;
      const tx = clamp(hx, p.x - p.w / 2 + tw / 2, p.x + p.w / 2 - tw / 2), ty = hy - H * 0.32;
      c.fillStyle = col.paper; c.beginPath(); c.roundRect(tx - tw / 2, ty - 32, tw, 64, 20); c.fill();
      c.fillStyle = col.ink; c.fillText(name, tx, ty + 2);
      c.restore();
    },
    box(p) { const g = geo(p); return [Math.max(p.x - p.w / 2, p.x - p.w * 0.47), g.ground - g.H * 1.28, Math.min(p.x + p.w / 2, p.x + p.w * 0.47), g.ground + 22]; },
    report(p) { const g = geo(p); return { state: names[Math.round(g.s)], anchors: { feet: [g.x, g.ground] } }; }
  };
})();
