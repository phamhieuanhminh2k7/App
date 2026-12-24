KINDS["courier"] = (function(){
  const names = ["walking", "door", "down", "knock", "leaving"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const sm = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  const mix = (a, b, t) => a + (b - a) * t;
  const key = (s, v) => { const i = Math.min(Math.floor(s), v.length - 2); return mix(v[i], v[i + 1], sm(s - i)); };
  const geo = p => {
    const s = clamp(p.s, 0, 4), H = Math.min(p.h * 0.54, p.w * 0.62), ground = p.y + p.h * 0.38;
    const doorL = p.x + p.w * 0.47 - H * 0.46, startX = p.x - p.w * 0.29, atX = doorL - H * 0.2;
    const x = key(s, [startX, atX, atX, atX, startX]);
    return { s, H, ground, doorL, atX, x };
  };
  function tag(c, p, x, y) {
    c.font = "bold 44px Arial"; c.textAlign = "center"; c.textBaseline = "middle";
    let t = String(p.name || "");
    if (c.measureText(t).width > p.w * 0.4) { while (t.length > 1 && c.measureText(t + "…").width > p.w * 0.4) t = t.slice(0, -1); t += "…"; }
    const w = c.measureText(t).width + 36;
    x = clamp(x, p.x - p.w / 2 + w / 2, p.x + p.w / 2 - w / 2);
    c.fillStyle = p.col.paper; c.beginPath(); c.roundRect(x - w / 2, y - 32, w, 64, 20); c.fill();
    c.fillStyle = p.col.ink; c.fillText(t, x, y + 2);
  }
  return {
    draw(c, p) {
      const g = geo(p), { s, H, ground, doorL, atX, x } = g, col = p.col, t = p.t || 0;
      const skin = "#e8b48c", S = H * 0.22;
      c.save();
      c.fillStyle = "rgba(0,0,0,0.2)"; c.beginPath(); c.ellipse(p.x, ground + 6, p.w * 0.47, 16, 0, 0, 7); c.fill();
      const dw = H * 0.46, dh = H * 1.08;
      c.fillStyle = col.paper; c.fillRect(doorL - 14, ground - dh - 14, dw + 14, dh + 14);
      c.fillStyle = col.second; c.fillRect(doorL, ground - dh, dw - 14, dh);
      c.strokeStyle = "rgba(0,0,0,0.22)"; c.lineWidth = 7;
      c.strokeRect(doorL + dw * 0.14, ground - dh * 0.9, dw * 0.66, dh * 0.34);
      c.strokeRect(doorL + dw * 0.14, ground - dh * 0.44, dw * 0.66, dh * 0.34);
      c.fillStyle = col.ink; c.beginPath(); c.arc(doorL + dw * 0.82, ground - dh * 0.49, H * 0.022, 0, 7); c.fill();

      const walk = s < 1 ? 1 - sm((s - 0.8) / 0.2) : s > 3 ? sm((s - 3) / 0.2) : 0;
      const facing = s > 3.08 ? -1 : 1;
      const down = sm(s - 1);
      const cx = s < 1 ? x + H * 0.19 : mix(atX + H * 0.19, atX + H * 0.25, down);
      const cy = mix(ground - H * 0.52, ground - S * 0.45, down);
      const hold = [cx + S * 0.38, cy + S * 0.15], hold2 = [cx - S * 0.38, cy + S * 0.3];
      const jab = Math.abs(Math.sin(t * 9)) * H * 0.035;
      const fist = [doorL + H * 0.035 - jab, ground - H * 0.63];
      const low = [x - H * 0.03, ground - H * 0.42];
      const rest = [x + facing * H * 0.1, ground - H * 0.43];
      let hand = hold, hand2 = hold2;
      if (s > 2) {
        const a = sm(s - 2), b = sm(s - 3);
        const h1 = [mix(hold[0], fist[0], a), mix(hold[1], fist[1], a)];
        const h2 = [mix(hold2[0], low[0], a), mix(hold2[1], low[1], a)];
        hand = s > 3 ? [mix(fist[0], rest[0], b), mix(fist[1], rest[1], b)] : h1;
        hand2 = s > 3 ? [mix(low[0], x - facing * H * 0.08, b), low[1]] : h2;
      }
      const parcel = () => {
        c.fillStyle = col.third; c.beginPath(); c.roundRect(cx - S / 2, cy - S * 0.45, S, S * 0.9, 8); c.fill();
        c.fillStyle = col.paper; c.fillRect(cx - S * 0.07, cy - S * 0.45, S * 0.14, S * 0.9);
        c.strokeStyle = col.ink; c.lineWidth = 5; c.beginPath(); c.roundRect(cx - S / 2, cy - S * 0.45, S, S * 0.9, 8); c.stroke();
      };
      if (s >= 2) parcel();
      const r = PARTS.person(c, { x, y: ground, height: H, facing, walk, phase: (x - g.atX) / (H * 0.11) + 1.57, lean: key(s, [0.06, 0, 0.55, 0.04, 0.08]), crouch: key(s, [0, 0, 0.75, 0, 0]), sit: 0, hand, hand2, shirt: col.accent, trousers: col.ink, trousers2: col.ink, hair: "#4a3326", skin });
      const hx = r.head[0], hy = r.head[1], R = H * 0.085;
      c.fillStyle = col.third; c.beginPath(); c.arc(hx, hy - R * 0.35, R * 1.05, Math.PI, Math.PI * 2); c.fill();
      c.beginPath(); c.roundRect(facing > 0 ? hx : hx - R * 1.6, hy - R * 0.5, R * 1.6, R * 0.3, R * 0.15); c.fill();
      if (s < 2) {
        parcel();
        c.fillStyle = skin;
        for (const h of [r.hand, r.hand2]) { c.beginPath(); c.arc(h[0], h[1], H * 0.028, 0, 7); c.fill(); }
      }
      const k = clamp(1 - Math.abs(s - 3) * 2.5, 0, 1);
      if (k > 0) {
        c.globalAlpha = k; c.strokeStyle = col.ink; c.lineWidth = 8; c.lineCap = "round";
        const mx = doorL + H * 0.09, my = ground - H * 0.63, e = 1 + 0.15 * Math.sin(t * 9);
        for (const a of [-0.7, 0, 0.7]) { c.beginPath(); c.moveTo(mx + Math.cos(a) * H * 0.04 * e, my + Math.sin(a) * H * 0.04 * e); c.lineTo(mx + Math.cos(a) * H * 0.11 * e, my + Math.sin(a) * H * 0.11 * e); c.stroke(); }
        c.globalAlpha = 1;
      }
      tag(c, p, hx, hy - H * 0.22);
      c.restore();
    },
    box(p) { const g = geo(p); return [Math.max(p.x - p.w / 2, Math.min(p.x - p.w * 0.47, g.x - g.H * 0.3)), g.ground - g.H * 1.18, p.x + p.w * 0.47, g.ground + 22]; },
    report(p) { const g = geo(p); return { state: names[Math.round(g.s)], anchors: { feet: [g.x, g.ground] } }; }
  };
})();
