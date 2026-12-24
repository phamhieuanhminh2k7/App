// STAGE: ground and product placement. Only bg and product are drawn here.
function draw(t, g) {
  var C = S.col;
  var P = S.place;

  // Ground
  g.group("bg", function () {
    g.rect(0, 0, 1080, 1920, { fill: C.CREAM });
  });

  // Default placement from p1 onward (exact values from S.place).
  var px = P.x;
  var py = P.y;
  var ps = P.s;

  // Hook: product starts large at base y 1800 (scale hookS),
  // then shrinks into place during the last 0.4 s of hook.
  var m = S.moment(t);
  if (m && m.name === "hook") {
    var k = S.ease(t, 2.6, 3.0); // 0 until 2.6 s, 1 at 3.0 s
    ps = P.hookS + (P.s - P.hookS) * k;
    py = 1800 + (P.y - 1800) * k;
    px = P.x;
  }

  var level = S.levelAt(t);

  g.group("product", function () {
    g.at(px, py, ps, function () {
      S.pot(g, level);
    });
  });
}
