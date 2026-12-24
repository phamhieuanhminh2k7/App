KINDS["bridge"] = (function(){
  const names = ["gap", "pillar", "pillars", "deck", "truck"];
  const cl = (v, a, b) => Math.max(a, Math.min(b, v));
  const DECK = -60, WATER = 140, BED = 340;
  const geo = p => ({ k: Math.min(p.w / 960, p.h / 1100), one: cl(p.s, 0, 1), two: cl(p.s - 1, 0, 1), deck: cl(p.s - 2, 0, 1), truck: cl(p.s - 3, 0, 1) });
  const tag = (p, k) => {
    const text = String(p.label || ""), max = p.w * 0.84;
    let size = Math.max(40, Math.round(80 * k));
    size = Math.max(40, Math.min(size, Math.floor(max / Math.max(1, text.length * 0.62))));
    const w = Math.min(max, text.length * size * 0.62);
    return { text, size, max, w: w + size, h: size * 1.5, y: Math.min(p.y + 455 * k, p.y + p.h / 2 - size * 0.8) };
  };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, t = p.t || 0;
      c.save();
      c.translate(p.x, p.y); c.scale(g.k, g.k);
      const rect = (x, y, w, h, fill) => { c.fillStyle = fill; c.fillRect(x, y, w, h); };
      rect(-330, WATER, 660, BED - WATER, col.second);
      [[0, g.one], [-170, g.two], [170, g.two]].forEach(q => {
        if (q[1] <= 0) return;
        const top = BED - (BED - DECK - 40) * q[1];
        rect(q[0] - 36, top, 72, BED - top, col.paper);
        rect(q[0] + 10, top, 26, BED - top, "rgba(0,0,0,0.2)");
        rect(q[0] - 48, top, 96, Math.min(24, BED - top), col.paper);
        c.strokeStyle = "rgba(0,0,0,0.3)"; c.lineWidth = 4;
        for (let y = top + 55; y < BED; y += 50) { c.beginPath(); c.moveTo(q[0] - 36, y); c.lineTo(q[0] + 36, y); c.stroke(); }
      });
      c.save(); c.globalAlpha = 0.6; rect(-330, WATER + 25, 660, BED - WATER - 25, col.second); c.restore();
      c.strokeStyle = "rgba(255,255,255,0.6)"; c.lineWidth = 7; c.lineCap = "round";
      for (let i = 0; i < 9; i++) {
        const x = -285 + (i % 3) * 230 + (Math.floor(i / 3) % 2) * 60 + 12 * Math.sin(t * 1.5 + i), y = WATER + 30 + Math.floor(i / 3) * 62;
        c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + 25, y - 14, x + 50, y); c.stroke();
      }
      [-480, 330].forEach(x => {
        rect(x, DECK, 150, BED - DECK, col.third);
        rect(x, DECK, 150, 30, col.accent);
        rect(x < 0 ? x + 125 : x, DECK + 30, 25, BED - DECK - 30, "rgba(0,0,0,0.2)");
      });
      if (g.deck > 0) {
        const len = 660 * g.deck;
        rect(-330, DECK, len, 40, col.paper);
        rect(-330, DECK + 26, len, 14, "rgba(0,0,0,0.35)");
        c.strokeStyle = col.paper; c.lineWidth = 8;
        c.beginPath(); c.moveTo(-330, DECK - 40); c.lineTo(-330 + len, DECK - 40);
        for (let x = 0; x <= len; x += 55) { c.moveTo(-330 + x, DECK - 40); c.lineTo(-330 + x, DECK); }
        c.stroke();
      }
      if (g.truck > 0) {
        const x = -380 + 380 * g.truck;
        c.globalAlpha = Math.min(1, g.truck * 4);
        c.translate(x, DECK);
        rect(-90, -130, 115, 100, col.accent);
        c.fillStyle = col.accent; c.beginPath(); c.roundRect(30, -105, 62, 75, [8, 28, 6, 6]); c.fill();
        rect(48, -92, 30, 28, col.paper);
        rect(-90, -42, 182, 18, col.ink);
        [-55, 58].forEach(wx => {
          c.fillStyle = "#222"; c.beginPath(); c.arc(wx, -22, 24, 0, Math.PI * 2); c.fill();
          const a = x / 24;
          c.strokeStyle = "#ddd"; c.lineWidth = 6;
          c.beginPath(); c.moveTo(wx - 11 * Math.cos(a), -22 - 11 * Math.sin(a)); c.lineTo(wx + 11 * Math.cos(a), -22 + 11 * Math.sin(a)); c.stroke();
        });
      }
      c.restore();
      const l = tag(p, g.k);
      if (l.text) {
        c.save();
        c.fillStyle = col.paper; c.beginPath(); c.roundRect(p.x - l.w / 2, l.y - l.h / 2, l.w, l.h, 18); c.fill();
        c.fillStyle = col.ink; c.font = "bold " + l.size + "px Arial"; c.textAlign = "center"; c.textBaseline = "middle";
        c.fillText(l.text, p.x, l.y, l.max);
        c.restore();
      }
    },
    box(p) {
      const g = geo(p), l = tag(p, g.k);
      let top = DECK;
      if (g.one > 0) top = Math.min(top, BED - (BED - DECK - 40) * g.one);
      if (g.deck > 0) top = DECK - 44;
      if (g.truck > 0) top = DECK - 130;
      return [p.x - 480 * g.k, p.y + top * g.k, p.x + 480 * g.k, l.text ? l.y + l.h / 2 : p.y + BED * g.k];
    },
    report(p) {
      const g = geo(p);
      return { state: names[Math.round(cl(p.s, 0, 4))], anchors: { middle: [p.x, p.y + DECK * g.k], left: [p.x - 330 * g.k, p.y + DECK * g.k], right: [p.x + 330 * g.k, p.y + DECK * g.k] } };
    }
  };
})();
