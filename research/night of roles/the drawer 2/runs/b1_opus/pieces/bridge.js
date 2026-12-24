KINDS["bridge"] = (function(){
  const names = ["gap", "pillar", "pillars", "deck", "truck"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, k) => a + (b - a) * k;
  const smooth = k => { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); };
  const rgb = h => { h = String(h).replace("#", ""); if (h.length === 3) h = h.replace(/./g, "$&$&"); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16) || 0); };
  const mix = (a, b, k) => { const A = rgb(a), B = rgb(b); return "#" + A.map((v, i) => Math.round(lerp(v, B[i], k)).toString(16).padStart(2, "0")).join(""); };
  const al = (h, a) => "rgba(" + rgb(h).join(",") + "," + a + ")";
  const plate = p => {
    const text = String(p.label == null ? "" : p.label), size = clamp(p.h * 0.065, 44, 76), h = size * 1.4;
    const w = Math.min(p.w * 0.94, Math.max(size * 3, text.length * size * 0.62 + size * 1.2));
    return { text, size, h, w, cy: p.y + p.h / 2 - h / 2 - 4 };
  };
  const drawPlate = (c, p) => {
    const l = plate(p); if (!l.text) return;
    c.fillStyle = "rgba(0,0,0,0.22)"; c.beginPath(); c.roundRect(p.x - l.w / 2, l.cy - l.h / 2 + 4, l.w, l.h, 12); c.fill();
    c.fillStyle = p.col.paper; c.beginPath(); c.roundRect(p.x - l.w / 2, l.cy - l.h / 2, l.w, l.h - 4, 12); c.fill();
    const room = l.w - l.size * 0.7; let size = l.size, text = l.text;
    c.font = "bold " + size + "px Arial";
    const w = c.measureText(text).width;
    if (w > room) { size = Math.max(40, Math.floor(size * room / w)); c.font = "bold " + size + "px Arial"; }
    while (text.length > 2 && c.measureText(text).width > room) text = text.slice(0, -2) + "\u2026";
    c.fillStyle = p.col.ink; c.textAlign = "center"; c.textBaseline = "middle";
    c.fillText(text, p.x, l.cy);
  };
  const ROAD = 400, UNDER = 446, WATER = 700, BED = 900, GAP = 300, END = 345;
  const geo = p => {
    const ah = p.h - plate(p).h - 14, u = Math.min(p.w / 960, ah / 980), s = clamp(p.s || 0, 0, 4), hw = p.w / 2 / u;
    const drive = clamp(s - 3, 0, 1);
    return { u, s, hw, ox: p.x, oy: p.y - p.h / 2 + ah - 980 * u,
      pillars: [[-170, smooth((s - 1) / 0.75)], [0, smooth(s)], [170, smooth((s - 1.25) / 0.75)]],
      deck: smooth(s - 2), truck: lerp(-hw - 200, 0, 1 - Math.pow(1 - drive, 2)), drive };
  };
  const pillar = (c, x, k, stone) => {
    if (k <= 0) return;
    const top = lerp(BED, UNDER, k), dark = mix(stone, "#000000", 0.32), light = mix(stone, "#ffffff", 0.3);
    c.save(); c.beginPath(); c.rect(x - 70, top, 140, BED - top); c.clip();
    c.fillStyle = stone; c.fillRect(x - 42, top + 28, 84, BED - top);
    c.fillStyle = light; c.fillRect(x - 42, top + 28, 14, BED - top);
    c.fillStyle = dark; c.fillRect(x + 20, top + 28, 22, BED - top);
    c.strokeStyle = al("#000000", 0.28); c.lineWidth = 4;
    for (let i = 1; i < 10; i++) {
      const y = top + 28 + i * 44, jx = x + (i % 2 ? -12 : 12);
      c.beginPath(); c.moveTo(x - 42, y); c.lineTo(x + 42, y); c.moveTo(jx, y - 44); c.lineTo(jx, y); c.stroke();
    }
    c.fillStyle = al("#000000", 0.25); c.fillRect(x - 42, top + 28, 84, 10);
    c.fillStyle = light; c.beginPath(); c.roundRect(x - 58, top, 116, 30, 5); c.fill();
    c.fillStyle = dark; c.fillRect(x - 56, top + 22, 112, 8);
    c.restore();
  };
  const surface = (c, t, shift) => {
    c.beginPath(); c.moveTo(-GAP - 10, BED + 5);
    for (let x = -GAP - 10; x <= GAP + 10; x += 10) c.lineTo(x, WATER + shift + Math.sin(x * 0.035 + t * 1.6 + shift) * 7);
    c.lineTo(GAP + 10, BED + 5); c.closePath();
  };
  const tree = (c, x, h, green, t) => {
    c.fillStyle = "#6b4a34"; c.fillRect(x - 9, ROAD - 60, 18, 62);
    for (let i = 0; i < 3; i++) {
      const y = ROAD - 45 - i * h * 0.25, w = 72 - i * 15, sw = Math.sin(t * 1.1 + x) * 2 * (i + 1), tip = y - h * 0.4;
      c.fillStyle = mix(green, "#ffffff", i * 0.06); c.beginPath(); c.moveTo(x - w, y); c.lineTo(x + sw, tip); c.lineTo(x + w, y); c.closePath(); c.fill();
      c.fillStyle = "rgba(0,0,0,0.18)"; c.beginPath(); c.moveTo(x + w * 0.15, y); c.lineTo(x + sw, tip); c.lineTo(x + w, y); c.closePath(); c.fill();
    }
  };
  const truck = (c, x, t, col) => {
    const bob = Math.sin(t * 18) * 1.4, dark = "#2a2c33", cab = mix(col.accent, "#ffffff", 0.12);
    c.save(); c.translate(x, ROAD);
    c.fillStyle = "rgba(0,0,0,0.3)"; c.beginPath(); c.ellipse(0, 3, 165, 8, 0, 0, 7); c.fill();
    c.save(); c.translate(0, bob);
    c.fillStyle = dark; c.fillRect(-160, -52, 318, 20);
    c.fillStyle = col.paper; c.beginPath(); c.roundRect(-165, -200, 222, 152, 8); c.fill();
    c.fillStyle = col.accent; c.fillRect(-165, -140, 222, 34);
    c.fillStyle = "rgba(0,0,0,0.13)"; c.fillRect(-165, -72, 222, 24);
    c.strokeStyle = "rgba(0,0,0,0.16)"; c.lineWidth = 4;
    for (let i = 1; i < 5; i++) { c.beginPath(); c.moveTo(-165 + i * 44.4, -196); c.lineTo(-165 + i * 44.4, -50); c.stroke(); }
    c.fillStyle = cab; c.beginPath(); c.moveTo(66, -42); c.lineTo(66, -152); c.quadraticCurveTo(66, -160, 74, -160); c.lineTo(116, -160); c.quadraticCurveTo(124, -160, 128, -152); c.lineTo(146, -104); c.lineTo(160, -96); c.quadraticCurveTo(166, -92, 166, -84); c.lineTo(166, -42); c.closePath(); c.fill();
    c.fillStyle = "#cfe8f2"; c.beginPath(); c.moveTo(82, -144); c.lineTo(114, -144); c.lineTo(131, -102); c.lineTo(82, -102); c.closePath(); c.fill();
    c.fillStyle = "rgba(255,255,255,0.7)"; c.beginPath(); c.moveTo(90, -144); c.lineTo(100, -144); c.lineTo(92, -102); c.lineTo(82, -102); c.closePath(); c.fill();
    c.fillStyle = "#ffe08a"; c.beginPath(); c.roundRect(154, -78, 12, 18, 4); c.fill();
    c.fillStyle = dark; c.fillRect(150, -50, 20, 12);
    c.restore();
    [-108, -30, 108].forEach(wx => {
      c.save(); c.translate(wx, -32); c.rotate(x / 32);
      c.fillStyle = "#1c1d22"; c.beginPath(); c.arc(0, 0, 32, 0, 7); c.fill();
      c.fillStyle = "#c9ccd2"; c.beginPath(); c.arc(0, 0, 16, 0, 7); c.fill();
      c.fillStyle = "#5a5d66"; for (let i = 0; i < 4; i++) { c.beginPath(); c.arc(Math.cos(i * 1.571) * 9, Math.sin(i * 1.571) * 9, 3, 0, 7); c.fill(); }
      c.restore();
    });
    c.restore();
  };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, t = p.t || 0, hw = g.hw;
      const water = mix(col.second, "#2f86c8", 0.65), earth = mix(col.third, "#8a6a4a", 0.7), green = mix(col.third, "#4f9150", 0.65);
      const stone = mix(col.paper, "#8d8f96", 0.65), asphalt = "#3b3d45";
      c.save();
      c.beginPath(); c.rect(p.x - p.w / 2, p.y - p.h / 2, p.w, p.h); c.clip();
      c.save();
      c.translate(g.ox, g.oy); c.scale(g.u, g.u); c.lineCap = "butt"; c.lineJoin = "round";
      // water behind, pillars, water in front
      c.fillStyle = mix(water, "#ffffff", 0.22); surface(c, t + 2, -8); c.fill();
      g.pillars.forEach(q => pillar(c, q[0], q[1], stone));
      const wg = c.createLinearGradient(0, WATER, 0, BED);
      wg.addColorStop(0, al(water, 0.72)); wg.addColorStop(1, al(mix(water, "#000000", 0.35), 0.93));
      c.fillStyle = wg; surface(c, t, 4); c.fill();
      c.lineCap = "round"; c.lineWidth = 5;
      for (let i = 0; i < 7; i++) {
        const x = -215 + (i * 157) % 430 + Math.sin(t * 0.8 + i) * 12, y = WATER + 36 + i * 22;
        c.strokeStyle = "rgba(255,255,255," + (0.42 - i * 0.045) + ")";
        c.beginPath(); c.moveTo(x - 30, y); c.quadraticCurveTo(x - 15, y - 9, x, y); c.quadraticCurveTo(x + 15, y + 9, x + 30, y); c.stroke();
      }
      g.pillars.forEach(q => {
        const a = clamp((q[1] - 0.4) * 5, 0, 1); if (a <= 0) return;
        c.strokeStyle = "rgba(255,255,255," + 0.7 * a + ")"; c.lineWidth = 5;
        c.beginPath(); c.ellipse(q[0], WATER + 8, 54 + Math.sin(t * 2 + q[0]) * 3, 9, 0, 0.1, 3.04); c.stroke();
      });
      // trees, then the two banks joined by the river bed
      const tx = (GAP + hw) / 2 + 5;
      tree(c, -tx, 245, green, t); tree(c, tx, 205, mix(green, "#000000", 0.1), t);
      const eg = c.createLinearGradient(0, ROAD, 0, 960);
      eg.addColorStop(0, mix(earth, "#ffffff", 0.12)); eg.addColorStop(1, mix(earth, "#000000", 0.35));
      c.fillStyle = eg; c.beginPath(); c.moveTo(-hw, ROAD);
      [[-GAP, ROAD], [-288, 540], [-270, 640], [-262, 760], [-240, BED], [240, BED], [262, 760], [270, 640], [288, 540], [GAP, ROAD], [hw, ROAD]].forEach(q => c.lineTo(q[0], q[1]));
      c.lineTo(hw, 930); c.quadraticCurveTo(hw, 960, hw - 30, 960); c.lineTo(-hw + 30, 960); c.quadraticCurveTo(-hw, 960, -hw, 930); c.closePath(); c.fill();
      c.lineWidth = 6; c.strokeStyle = "rgba(0,0,0,0.14)";
      [-1, 1].forEach(d => {
        [520, 620, 730, 830].forEach((y, i) => { c.beginPath(); c.moveTo(d * (hw - 24), y); c.quadraticCurveTo(d * (hw + GAP) / 2, y + (i % 2 ? 22 : -18), d * (GAP - 2 + (i % 2) * 14), y + 10); c.stroke(); });
        c.fillStyle = "rgba(255,255,255,0.16)";
        [[60, 575], [120, 680], [45, 780], [105, 875]].forEach(q => { c.beginPath(); c.ellipse(d * (GAP + q[0]), q[1], 17, 11, 0.2, 0, 7); c.fill(); });
        // grass lip and road
        const a = Math.min(d * hw, d * GAP), w = hw - GAP;
        c.fillStyle = green; c.fillRect(a, ROAD, w, 32);
        for (let x = 12; x < w - 6; x += 24) { c.beginPath(); c.arc(a + x, ROAD + 32, 11, 0, 7); c.fill(); }
        c.fillStyle = asphalt; c.fillRect(a, ROAD, w, 13);
      });
      // deck, sliding out of the left bank
      if (g.deck > 0) {
        const e = lerp(-END, END, g.deck), len = e + END, wood = mix(col.accent, stone, 0.55);
        c.save(); c.beginPath(); c.rect(-END, ROAD - 70, len, 130); c.clip();
        c.strokeStyle = mix(col.paper, "#8d8f96", 0.25); c.lineWidth = 8;
        for (let x = e - 6; x > -END - 60; x -= 62) { c.beginPath(); c.moveTo(x, ROAD); c.lineTo(x, ROAD - 52); c.stroke(); }
        c.beginPath(); c.moveTo(-END, ROAD - 50); c.lineTo(e, ROAD - 50); c.moveTo(-END, ROAD - 26); c.lineTo(e, ROAD - 26); c.stroke();
        c.fillStyle = wood; c.fillRect(-END, ROAD, len, UNDER - ROAD);
        c.fillStyle = mix(wood, "#000000", 0.35); c.fillRect(-END, UNDER - 11, len, 11);
        c.strokeStyle = "rgba(0,0,0,0.25)"; c.lineWidth = 4;
        for (let x = e - 37; x > -END; x -= 62) { c.beginPath(); c.moveTo(x, ROAD + 12); c.lineTo(x, UNDER); c.stroke(); }
        c.fillStyle = asphalt; c.fillRect(-END, ROAD, len, 13);
        c.restore();
      }
      if (g.drive > 0) truck(c, g.truck, t, col);
      c.restore();
      drawPlate(c, p);
      c.restore();
    },
    box(p) {
      const g = geo(p), l = plate(p);
      return [p.x - p.w / 2, g.oy + 134 * g.u, p.x + p.w / 2, l.text ? l.cy + l.h / 2 + 4 : g.oy + 960 * g.u];
    },
    report(p) {
      const g = geo(p), P = (x, y) => [g.ox + x * g.u, g.oy + y * g.u];
      const anchors = { leftBank: P(-GAP, ROAD), rightBank: P(GAP, ROAD), middle: P(0, ROAD), water: P(0, WATER), label: [p.x, plate(p).cy] };
      if (g.drive > 0 && g.truck > -g.hw) anchors.truck = P(g.truck, ROAD - 100);
      return { state: names[Math.round(g.s)], anchors };
    }
  };
})();
