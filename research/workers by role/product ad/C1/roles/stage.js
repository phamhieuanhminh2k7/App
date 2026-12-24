// STAGE: ground and product placement. Only bg and product are drawn here.
function draw(t, g) {
  const C = S.col;

  g.group("bg", () => {
    g.rect(0, 0, 1080, 1920, { fill: C.CREAM });
  });

  // Default placement from p1 onward (exact values from S.place).
  let x = S.place.x;
  let y = S.place.y;
  let s = S.place.s;

  // Hook: product starts large at the bottom, then shrinks into place during the last 0.4 s of hook.
  const m = S.moment(t);
  if (m.name === "hook") {
    const k = S.ease(t, 2.6, 3.0);            // 0 until 2.6 s, 1 at 3.0 s
    s = S.place.hookS - (S.place.hookS - S.place.s) * k;
    y = 1800 - (1800 - S.place.y) * k;        // hook base 1800 (top at 968), settles at 1620
  }

  g.group("product", () => {
    g.at(x, y, s, () => {
      S.pot(g, S.levelAt(t));
    });
  });
}
