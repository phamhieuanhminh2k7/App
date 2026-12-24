function draw(t, g) {
  var m = S.now(t);
  if (m.name !== "p3") return;

  var p = S.ease(t, 10.0, 12.5);
  var px = 280 + 250 * p;
  var xa = S.ease(t, 12.6, 13.0);

  g.group("pic3", function () {
    // backing panel that fills the picture box for the whole of p3
    g.rect(240, 1060, 600, 500, {fill: S.col.INK, r: 24, alpha: 0.12});

    // floor line under the picture so the scene reads as present throughout
    g.rect(280, 1500, 520, 12, {fill: S.col.INK, r: 6, alpha: 0.5});

    // cord trailing from the plug, back to the left
    g.line(260, 1300, px, 1300, {stroke: S.col.INK, width: 12});

    // plug: body and two prongs pointing right toward the socket
    g.rect(px, 1240, 120, 120, {fill: S.col.INK, r: 14});
    g.rect(px + 120, 1278, 40, 14, {fill: S.col.INK});
    g.rect(px + 120, 1308, 40, 14, {fill: S.col.INK});

    // wall socket, empty, with two holes
    g.rect(740, 1220, 70, 160, {fill: S.col.INK, r: 12});
    g.rect(752, 1232, 46, 136, {fill: S.col.CREAM, r: 8});
    g.rect(762, 1270, 26, 10, {fill: S.col.INK});
    g.rect(762, 1316, 26, 10, {fill: S.col.INK});

    // battery icon, low on the picture
    g.rect(470, 1430, 140, 70, {fill: S.col.INK, r: 10});
    g.rect(610, 1452, 12, 26, {fill: S.col.INK});

    // red cross over the battery: "no battery"
    g.group("cross", function () {
      g.line(440, 1400, 640, 1530, {stroke: S.col.TERRA, width: 14, alpha: xa});
      g.line(640, 1400, 440, 1530, {stroke: S.col.TERRA, width: 14, alpha: xa});
    });
  });
}
