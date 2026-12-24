function draw(g, t) {
  g.at({ id: "bowlwater" }, g => {
    const B = S.geo.bowl;
    const top = 880, bottom = 1150;
    const clipBelow = (poly, ys) => {
      const out = [];
      for (let i = 0; i < poly.length; i++) {
        const a = poly[i], b = poly[(i + 1) % poly.length];
        const ain = a[1] >= ys, bin = b[1] >= ys;
        if (ain) out.push(a);
        if (ain !== bin) {
          const k = (ys - a[1]) / (b[1] - a[1]);
          out.push([a[0] + (b[0] - a[0]) * k, ys]);
        }
      }
      return out;
    };

    // Water surface from the same rule as level(): y = bottom + 14 - k * (bottom - top + 28)
    const k = S.bowlK(t);
    const ys = bottom + 14 - k * (bottom - top + 28);
    const water = clipBelow(B, ys);
    if (water.length >= 3) {
      g.shape(water, { fill: S.col.water, line: 0, soft: false, shade: false });
    }

    const p = S.pouring(t);
    if (p > 0) {
      // Only the part of the duct that lies inside the bowl, so no water stands outside it.
      g.line([[430, 905], [420, 940]], { w: 54, color: S.col.water, line: 0, soft: false, draw: p });
    }

    const f = S.flowing(t);
    if (f > 0) {
      const off = (t * 220) % 170;
      for (let i = 0; i < 3; i++) {
        const x = 430 + ((off + i * 60) % 170);
        const y = 960 + i * 60;
        g.line([[x, y], [x + 60, y]], { w: 10, color: S.col.water, line: 0, soft: true, draw: f });
      }
    }
  });
}
