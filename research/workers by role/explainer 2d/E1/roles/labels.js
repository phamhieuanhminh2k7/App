function draw(g, t) {}

function drawTop(g, t) {
  const LABELS = [
    { s: 3.0,  e: 5.6,  txt: "Handle",     x: 330, y: 430 },
    { s: 6.0,  e: 8.4,  txt: "Tank water", x: 600, y: 680 },
    { s: 8.8,  e: 11.4, txt: "Trap pipe",  x: 720, y: 1230 },
    { s: 14.3, e: 16.8, txt: "Float",      x: 960, y: 760 },
    { s: 17.2, e: 19.6, txt: "Tap closes", x: 600, y: 300 }
  ];

  for (const L of LABELS) {
    const k = ease(t, L.s, L.s + 0.3) * (1 - ease(t, L.e, L.e + 0.3));
    if (k <= 0) continue;
    g.at({ a: k }, g => {
      g.text(L.txt, L.x, L.y, {
        size: 52,
        color: S.col.label,
        plate: S.col.plate
      });
    });
  }
}
