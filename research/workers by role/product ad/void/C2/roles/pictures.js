// Pictures: pic1 (p1), pic2 (p2), pic3 (p3). Flat shapes only, no words, no digits.
// Each picture is drawn for its whole moment, from .from up to (not including) .to.

function momentOf(name) {
  return S.TL.find(m => m.name === name);
}

function inMoment(t, name) {
  const m = momentOf(name);
  return t >= m.from && t < m.to;
}

function draw(t, g) {
  // ---------- p1: 30 day dots that fill with water one by one ----------
  if (inMoment(t, "p1")) {
    const m = momentOf("p1");
    const filled = Math.floor(30 * S.ease(t, m.from + 0.4, m.from + 3.6));
    g.group("pic1", () => {
      // solid base panel so the picture is always clearly on screen
      g.rect(150, 600, 780, 420, { fill: S.col.ink, alpha: 0.08, r: 30 });
      for (let i = 0; i < 30; i++) {
        const c = i % 6;
        const r = Math.floor(i / 6);
        const x = 220 + c * 120;
        const y = 660 + r * 80;
        const on = i < filled;
        g.circle(x, y, 34, { fill: on ? S.col.water : S.col.ink });
      }
    });
  }

  // ---------- p2: enlarged level gauge; the water level rises and settles ----------
  if (inMoment(t, "p2")) {
    const m = momentOf("p2");
    const e = S.ease(t, m.from, m.from + 3.2);
    const L = 0.25 + 0.65 * e;
    const innerH = 380;
    const waterH = innerH * L;
    g.group("pic2", () => {
      g.rect(380, 600, 320, 420, { fill: S.col.ink, r: 20 });
      g.rect(400, 620, 280, 380, { fill: S.col.cream, r: 12 });
      g.rect(400, 1000 - waterH, 280, waterH, { fill: S.col.water });
      g.line(340, 700, 370, 700, { stroke: S.col.ink, width: 8 });
      g.line(340, 800, 370, 800, { stroke: S.col.ink, width: 8 });
      g.line(340, 900, 370, 900, { stroke: S.col.ink, width: 8 });
    });
  }

  // ---------- p3: battery and plug, both crossed out ----------
  if (inMoment(t, "p3")) {
    const m = momentOf("p3");
    const e1 = S.ease(t, m.from, m.from + 1.2);
    const e2 = S.ease(t, m.from + 0.2, m.from + 1.4);
    g.group("pic3", () => {
      // battery
      g.rect(200, 680, 200, 120, { fill: S.col.ink, r: 16 });
      g.rect(400, 710, 20, 60, { fill: S.col.ink });
      // plug
      g.rect(660, 690, 160, 120, { fill: S.col.leaf, r: 20 });
      g.rect(690, 620, 16, 70, { fill: S.col.ink });
      g.rect(754, 620, 16, 70, { fill: S.col.ink });
      // crossing lines
      g.line(180, 660, 180 + 240 * e1, 660 + 160 * e1, { stroke: S.col.terra, width: 16 });
      g.line(640, 600, 640 + 220 * e2, 600 + 240 * e2, { stroke: S.col.terra, width: 16 });
    });
  }
}
