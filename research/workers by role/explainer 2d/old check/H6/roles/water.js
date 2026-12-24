const WATER = S.col.water;

// Water inside the pipe: a stroke along the pipe's own centre line, as long as the
// fraction k of its length, with the pipe's width, so it never leaves the pipe.
function pipeSub(points, k) {
  const segs = [];
  let total = 0;
  for (let i = 0; i < points.length - 1; i++) {
    const dx = points[i + 1][0] - points[i][0];
    const dy = points[i + 1][1] - points[i][1];
    const len = Math.hypot(dx, dy);
    segs.push(len);
    total += len;
  }
  let target = total * k;
  const out = [points[0]];
  for (let i = 0; i < segs.length; i++) {
    const [x0, y0] = points[i];
    const [x1, y1] = points[i + 1];
    if (target >= segs[i]) {
      out.push([x1, y1]);
      target -= segs[i];
    } else {
      const f = segs[i] > 0 ? target / segs[i] : 0;
      out.push([x0 + (x1 - x0) * f, y0 + (y1 - y0) * f]);
      break;
    }
  }
  return out;
}

function draw(g, t) {
  g.at({ id: "tankwater" }, g => {
    level(g, [[480, 330], [800, 330], [800, 620], [480, 620]], { k: S.tankK(t), color: WATER, shade: false });
  });

  g.at({ id: "bowlwater" }, g => {
    level(g, S.geo.bowl, { k: S.bowlK(t), color: WATER, shade: false });
  });

  g.at({ id: "pipewater" }, g => {
    const k = Math.max(0, Math.min(1, S.pipeK(t)));
    if (k <= 0) return;
    const sub = pipeSub(S.geo.pipe.points, k);
    if (sub.length < 2) return;
    g.line(sub, { w: S.geo.pipe.w, color: WATER, line: 0, shade: false });
  });

  const open = S.tapOpen(t);
  if (t >= 14.0 && t < 19.9 && open > 0) {
    const tap = S.geo.tap;
    const sy = Math.max(S.floatY(t), tap.y + 10);
    g.at({ id: "tapflow" }, g => {
      stream(g, [[tap.x, tap.y + 10], [tap.x, sy]], {
        n: 9,
        moved: t * 300,
        draw: (g, i, k) => g.circle(0, 0, 9, { fill: WATER, line: 0, shade: false })
      });
    });
  }
}
