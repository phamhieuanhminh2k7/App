```javascript
function frame(t) {
  var items = [];
  function R(thing, id, x, y, w, h, fill, stroke) {
    var o = { id: id, type: "rect", x: x, y: y, w: w, h: h, fill: fill, stroke: stroke || "black" };
    if (thing) o.thing = thing;
    items.push(o);
    return o;
  }
  function C(thing, id, x, y, r, fill, stroke) {
    var o = { id: id, type: "circle", x: x, y: y, r: r, fill: fill, stroke: stroke || fill };
    if (thing) o.thing = thing;
    items.push(o);
  }
  function P(thing, id, pts, fill, stroke) {
    var o = { id: id, type: "poly", pts: pts, fill: fill, stroke: stroke || "black" };
    if (thing) o.thing = thing;
    items.push(o);
  }
  function L(thing, id, pts, width, stroke) {
    var o = { id: id, type: "line", pts: pts, width: width, stroke: stroke };
    if (thing) o.thing = thing;
    items.push(o);
  }
  function T(id, x, y, text, size) {
    items.push({ id: id, type: "text", x: x, y: y, text: text, size: size, fill: "black" });
  }
  function on(a, b) { return t >= a && t < b; }

  // background
  R(null, "bg_sky", -1000, -1000, 3000, 1360, "sky", "sky");
  R(null, "bg_ground", -1000, 360, 3000, 2600, "beige", "beige");

  // hills
  P("hills", "hill_a", [[0, 360], [110, 170], [240, 360]], "green");
  P("hills", "hill_b", [[150, 360], [300, 150], [420, 360]], "darkgreen");
  P("hills", "hill_c", [[80, 360], [220, 250], [340, 360]], "green");

  // rain
  C("rain", "cloud_a", 130, 60, 50, "grey");
  C("rain", "cloud_b", 210, 55, 55, "grey");
  C("rain", "cloud_c", 290, 65, 45, "grey");
  for (var i = 0; i < 12; i++) {
    var rx = 85 + i * 21;
    var ry = 120 + ((t * 80 + i * 37) % 90);
    L("rain", "rain_" + i, [[rx, ry], [rx - 5, ry + 18]], 5, "blue");
  }

  // reservoir
  R("reservoir", "res_basin", 80, 480, 300, 160, "grey");
  R("reservoir", "res_water", 98, 510, 264, 112, "blue");
  L("reservoir", "res_wave", [[115, 540], [160, 530], [205, 540], [250, 530], [295, 540], [345, 530]], 6, "lightblue");

  // treatment works
  R("works", "works_base", 620, 540, 260, 100, "white");
  C("works", "works_tank_a", 685, 535, 55, "lightblue", "black");
  C("works", "works_tank_b", 815, 535, 55, on(13.5, 18.5) && Math.floor(t * 2) % 2 ? "white" : "lightblue", "black");
  R("works", "works_door", 730, 580, 40, 60, "darkgrey");

  // water tower
  R("tower", "tower_tank", 620, 800, 200, 140, "lightblue");
  L("tower", "tower_leg_a", [[645, 940], [630, 1077]], 12, "darkgrey");
  L("tower", "tower_leg_b", [[795, 940], [810, 1077]], 12, "darkgrey");
  L("tower", "tower_pipe", [[720, 940], [720, 1080]], 14, "darkgrey");

  // houses
  var hx = [420, 560, 700];
  for (var h = 0; h < 3; h++) {
    var n = "house" + (h + 1), x = hx[h];
    R(n, n + "_body", x, 1260, 100, 90, "yellow");
    P(n, n + "_roof", [[x, 1260], [x + 50, 1210], [x + 100, 1260]], "red");
    R(n, n + "_window", x + 15, 1275, 30, 30, on(23, 52) ? "blue" : "white");
    R(n, n + "_door", x + 60, 1300, 25, 50, "brown");
  }

  // factory
  R("factory", "fac_body", 80, 1270, 240, 90, "orange");
  P("factory", "fac_roof", [[80, 1270], [80, 1225], [160, 1270], [160, 1225], [240, 1270]], "darkgrey");
  R("factory", "fac_chimney", 260, 1200, 35, 70, "brown");
  R("factory", "fac_door", 180, 1305, 40, 55, "darkgrey");

  // sewage plant
  R("sewage", "sew_base", 420, 1580, 240, 140, "darkgrey");
  C("sewage", "sew_tank_a", 485, 1650, 48, "brown", "black");
  C("sewage", "sew_tank_b", 595, 1650, 48, "lightblue", "black");

  // river
  R("river", "river_bed", 60, 1580, 240, 140, "blue", "navy");
  L("river", "river_wave_a", [[75, 1615], [125, 1600], [175, 1615], [225, 1600], [285, 1615]], 7, "lightblue");
  L("river", "river_wave_b", [[75, 1685], [125, 1670], [175, 1685], [225, 1670], [285, 1685]], 7, "lightblue");

  // branches
  L(null, "branch_h2", [[610, 1170], [610, 1210]], 10, "darkgrey");
  L(null, "branch_h3", [[720, 1170], [750, 1170], [750, 1210]], 10, "darkgrey");
  L(null, "branch_d2", [[610, 1350], [610, 1420], [470, 1420]], 10, "darkgrey");
  L(null, "branch_d3", [[750, 1350], [750, 1420], [610, 1420]], 10, "darkgrey");

  var pipes = [
    ["p_stream", [[220, 360], [220, 480]], on(4.5, 61)],
    ["p_intake", [[380, 560], [620, 560]], on(9, 23) || on(52, 61)],
    ["p_lift", [[720, 640], [720, 800]], on(18.5, 23) || on(52, 61)],
    ["p_houses", [[720, 1080], [720, 1170], [470, 1170], [470, 1210]], on(23, 52)],
    ["p_factory", [[630, 940], [200, 940], [200, 1225]], on(32, 52)],
    ["p_leak", [[420, 940], [420, 1065]], on(37, 52)],
    ["p_drain", [[470, 1350], [470, 1580]], on(42, 52)],
    ["p_waste", [[200, 1360], [200, 1480], [440, 1480], [440, 1580]], on(42, 52)],
    ["p_out", [[420, 1650], [300, 1650]], on(47, 61)]
  ];
  pipes.forEach(function (p) { L(null, p[0], p[1], 12, "darkgrey"); });
  if (t >= 37) C(null, "puddle", 420, 1072, 13, "lightblue");

  pipes.forEach(function (p) {
    if (!p[2]) return;
    var pts = p[1], lens = [], total = 0;
    for (var i = 1; i < pts.length; i++) {
      var d = Math.abs(pts[i][0] - pts[i - 1][0]) + Math.abs(pts[i][1] - pts[i - 1][1]);
      lens.push(d);
      total += d;
    }
    var count = Math.max(3, Math.round(total / 50));
    for (var k = 0; k < count; k++) {
      var s = (t * 90 + k * total / count) % total, j = 0;
      while (j < lens.length - 1 && s > lens[j]) { s -= lens[j]; j++; }
      var f = s / lens[j];
      C(null, "drop-" + p[0] + "-" + k,
        pts[j][0] + (pts[j + 1][0] - pts[j][0]) * f,
        pts[j][1] + (pts[j + 1][1] - pts[j][1]) * f,
        7, p[0] === "p_drain" || p[0] === "p_waste" ? "brown" : "blue");
    }
  });

  // gauges
  function ramp(keys) {
    if (t <= keys[0][0]) return keys[0][1];
    for (var i = 1; i < keys.length; i++) {
      if (t <= keys[i][0]) {
        var a = keys[i - 1], b = keys[i];
        return a[1] + (b[1] - a[1]) * (t - a[0]) / (b[0] - a[0]);
      }
    }
    return keys[keys.length - 1][1];
  }
  R(null, "gauge_res", 25, 480, 35, 160, "blue").level =
    ramp([[4.5, 0.3], [9, 0.6], [23, 0.6], [52, 0.85]]);
  R(null, "gauge_tower", 850, 800, 35, 140, "blue").level =
    ramp([[18.5, 0.3], [23, 0.8], [42, 0.3], [52, 0.15], [56, 0.65], [60, 0.75]]);

  // numbers
  var all = t >= 56.3;
  if (on(10, 13.5) || all) T("lbl_in", 500, 520, "900,000 in", 34);
  if (on(28.5, 32) || all) T("lbl_houses", 565, 1125, "500,000 houses", 34);
  if (on(34.5, 37) || all) T("lbl_factory", 220, 905, "300,000 factory", 34);
  if (on(38, 42) || all) T("lbl_lost", 310, 1010, "100,000 lost", 30);

  // camera: [start, cx, cy, w]
  var cams = [
    [0, 210, 268, 560],
    [4.5, 220, 492, 620],
    [9, 460, 708, 940],
    [13.5, 750, 632, 460],
    [18.5, 750, 948, 560],
    [23, 640, 1164, 600],
    [27.5, 640, 1164, 600],
    [32, 230, 1208, 560],
    [37, 340, 1105, 480],
    [42, 440, 1587, 780],
    [47, 360, 1760, 700],
    [52, 750, 874, 600],
    [56, 460, 1048, 940]
  ];
  var c = 0;
  while (c < cams.length - 1 && t >= cams[c + 1][0]) c++;
  var cur = cams[c], prev = cams[Math.max(0, c - 1)];
  var u = Math.min(1, Math.max(0, (t - cur[0]) / 1));
  u = u * u * (3 - 2 * u);
  return {
    camera: {
      x: prev[1] + (cur[1] - prev[1]) * u,
      y: prev[2] + (cur[2] - prev[2]) * u,
      w: prev[3] + (cur[3] - prev[3]) * u
    },
    items: items
  };
}
```