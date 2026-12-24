(function () {
  "use strict";

  var W = 1080, H = 1920, VIEW = 1340, TAU = Math.PI * 2;
  var IDS = ["R1", "R2", "Y1", "Y2", "C"];
  var HELMET = { R1: "#e8332c", R2: "#e8332c", Y1: "#ffd21f", Y2: "#ffd21f", C: "#ffffff" };
  var UP_X = { C: 300, R2: 440, R1: 580, Y1: 720, Y2: 860 };
  var SEAT_X = { Y2: 330, Y1: 570, R1: 790, R2: 890, C: 1040 };
  var TRUCK_OF = { Y2: "truck1", Y1: "truck1", R1: "truck2", R2: "truck2", C: "truck2" };
  var SPOT_X = { Y2: 3180, Y1: 3420, R1: 3530, R2: 3650, C: 4440 };
  var SLIDE = { C: 0, R2: 1, R1: 2, Y1: 3, Y2: 4 };
  var WALK = { C: 1.4, R2: 1.2, R1: 1.1, Y1: 0.9, Y2: 0.55 };
  var AWAY = 1690, HX = 3320;
  var INK = "#17202e";

  function clamp(v) { return v < 0 ? 0 : v > 1 ? 1 : v; }
  function prog(t, a, b) { return clamp((t - a) / (b - a)); }
  function ease(u) { return u * u * (3 - 2 * u); }
  function lerp(a, b, u) { return a + (b - a) * u; }
  function hash(n) { var s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }

  function truckShift(t) {
    if (t < 56.3) return AWAY * ease(prog(t, 22.8, 26.8));
    return AWAY * (1 - ease(prog(t, 56.3, 58.6)));
  }

  function mk(x, y, k, loc, walking) {
    return { x: x, y: y, w: lerp(100, 80, k), h: lerp(200, 100, k), k: k, loc: loc, walking: !!walking };
  }

  function person(id, t) {
    var s = 13.5 + 0.7 * SLIDE[id];
    var u, k, x, D = truckShift(t);
    if (t < s) return mk(UP_X[id], 600, 0, "upstairs");
    if (t < s + 0.5) return mk(lerp(UP_X[id], 130, prog(t, s, s + 0.5)), 600, 0, "upstairs", true);
    if (t < s + 1.1) return mk(130, lerp(600, 1000, prog(t, s + 0.5, s + 1.1)), 0, "pole");
    if (t < s + 1.1 + WALK[id]) {
      u = prog(t, s + 1.1, s + 1.1 + WALK[id]);
      k = ease(prog(u, 0.75, 1));
      return mk(lerp(130, SEAT_X[id], u), lerp(1000, 890, k), k, "moving", true);
    }
    if (t < 28) return mk(SEAT_X[id] + D, 890, 1, TRUCK_OF[id]);
    var post = id === "Y1" ? "hydrant" : "front";
    if (t < 31.2) {
      u = prog(t, 28, 31.2);
      k = 1 - ease(prog(u, 0, 0.25));
      return mk(lerp(SEAT_X[id] + AWAY, SPOT_X[id], u), lerp(1000, 890, k), k, "moving", true);
    }
    if (id === "C" && t >= 46.5 && t < 51.8) {
      if (t < 47.0) return mk(lerp(4440, 4370, prog(t, 46.5, 47)), 1000, 0, "front", true);
      if (t < 48.2) return mk(4370, lerp(1000, 520, prog(t, 47, 48.2)), 0, "moving", true);
      if (t < 48.7) return mk(lerp(4370, 4275, prog(t, 48.2, 48.7)), 520, 0, "roof", true);
      if (t < 49.0) return mk(4275, 520, 0, "roof");
      if (t < 49.5) return mk(lerp(4275, 4370, prog(t, 49, 49.5)), 520, 0, "roof", true);
      if (t < 51.2) return mk(4370, lerp(520, 1000, prog(t, 49.5, 51.2)), 0, "moving", true);
      return mk(lerp(4370, 4440, prog(t, 51.2, 51.8)), 1000, 0, "front", true);
    }
    if (t < 54.8) return mk(SPOT_X[id], 1000, 0, post);
    if (t < 56.2) {
      u = prog(t, 54.8, 56.2);
      k = ease(prog(u, 0.75, 1));
      return mk(lerp(SPOT_X[id], SEAT_X[id] + AWAY, u), lerp(1000, 890, k), k, "moving", true);
    }
    if (t < 58.8) return mk(SEAT_X[id] + D, 890, 1, TRUCK_OF[id]);
    k = 1 - ease(prog(t, 58.8, 59.4));
    x = SEAT_X[id];
    return mk(x, lerp(1000, 890, k), k, t < 59.4 ? "moving" : "station");
  }

  function catState(t) {
    var c = person("C", t);
    if (t < 48.8) return { s: "roof", x: 4200, y: 520, w: 80, h: 85 };
    if (t < 56.2) return { s: "carried", x: c.x - 30 * (1 - c.k), y: c.y - 55 * (1 - c.k), w: lerp(70, 40, c.k), h: lerp(75, 44, c.k) };
    if (t < 59.4) return { s: "truck", x: c.x + 30, y: 890, w: 40, h: 44 };
    return { s: "ground", x: 1145, y: 1000, w: 70, h: 75 };
  }

  function fireSize(t) {
    if (t < 18) return 0;
    if (t < 37.6) return lerp(0.3, 1, ease(prog(t, 18, 30)));
    if (t < 42) return lerp(1, 0.5, prog(t, 37.6, 42));
    if (t < 52) return lerp(0.5, 0.16, prog(t, 42, 52));
    if (t < 54.6) return lerp(0.16, 0.04, prog(t, 52, 54.6));
    return 0;
  }

  function lampOn(t) { return t >= 9.3 && t < 26.8; }
  function hoseJoined(t) { return t >= 35 && t < 54.8; }
  function waterOn(t) { return t >= 37.6 && t < 54.6; }

  function clockText(t) {
    var K = [[0, 1260], [9, 1261], [18, 1264], [27, 1271], [37, 1283], [52, 1325], [56, 1365], [60, 1420]];
    var m = 1260, i;
    for (i = 0; i < K.length - 1; i++) {
      if (t >= K[i][0]) m = lerp(K[i][1], K[i + 1][1], prog(t, K[i][0], K[i + 1][0]));
    }
    m = Math.floor(m);
    var hh = Math.floor(m / 60), mm = m % 60;
    return hh + ":" + (mm < 10 ? "0" : "") + mm;
  }

  var STARTS = [0, 4, 9, 13.5, 18, 22.5, 27.5, 32, 37, 42, 46.5, 52, 56];

  // [world x at screen centre, zoom, screen y of the ground]
  function target(i, t) {
    var c;
    switch (i) {
      case 0: return [600, 0.86 + 0.02 * prog(t, 0, 4), 1190];
      case 1: return [580, 1.55, 1520];
      case 2: return [1080, 3, 2445];
      case 3: return [340, 1.5, 1190];
      case 4: return [600, 0.87, 1190];
      case 5: return [693 + truckShift(t), 1.2, 1130];
      case 6: return [4020, 1.65, 1200];
      case 7: return [3380, 2.8, 1180];
      case 8: return [3685, 1.32, 1180];
      case 9: return [4200, 3, 2289];
      case 10: c = person("C", t); return [c.x - 40, 2.2, 750 + (1130 - c.y) * 2.2];
      case 11: return [4020, 1.65, 1200];
      default: return [600, 0.87, 1190];
    }
  }

  function camera(t) {
    var i = 0, j;
    for (j = 0; j < STARTS.length; j++) if (t >= STARTS[j]) i = j;
    var b = target(i, t);
    var dur = i === 12 ? 1.8 : 1.3;
    if (i > 0 && t < STARTS[i] + dur) {
      var a = target(i - 1, t), u = ease(prog(t, STARTS[i], STARTS[i] + dur));
      return { x: lerp(a[0], b[0], u), s: Math.exp(lerp(Math.log(a[1]), Math.log(b[1]), u)), gy: lerp(a[2], b[2], u) };
    }
    return { x: b[0], s: b[1], gy: b[2] };
  }

  function mapTop(t) {
    var m = ease(prog(t, 18, 19)) * (1 - ease(prog(t, 22.5, 23.3)));
    return lerp(1350, 380, m);
  }

  function rect(g, x, y, w, h, fill, line, lw) {
    g.fillStyle = fill;
    g.fillRect(x, y, w, h);
    if (line) { g.strokeStyle = line; g.lineWidth = lw || 5; g.strokeRect(x, y, w, h); }
  }
  function circle(g, x, y, r, fill, line, lw) {
    g.beginPath(); g.arc(x, y, r, 0, TAU);
    g.fillStyle = fill; g.fill();
    if (line) { g.strokeStyle = line; g.lineWidth = lw || 4; g.stroke(); }
  }
  function poly(g, pts, fill, line, lw) {
    g.beginPath(); g.moveTo(pts[0], pts[1]);
    for (var i = 2; i < pts.length; i += 2) g.lineTo(pts[i], pts[i + 1]);
    g.closePath();
    g.fillStyle = fill; g.fill();
    if (line) { g.strokeStyle = line; g.lineWidth = lw || 5; g.stroke(); }
  }
  function stroke(g, pts, color, lw) {
    g.beginPath(); g.moveTo(pts[0], pts[1]);
    for (var i = 2; i < pts.length; i += 2) g.lineTo(pts[i], pts[i + 1]);
    g.strokeStyle = color; g.lineWidth = lw; g.lineCap = "round"; g.lineJoin = "round"; g.stroke();
  }
  function text(g, s, x, y, size, color) {
    g.font = "bold " + size + "px sans-serif";
    g.textAlign = "center"; g.textBaseline = "middle";
    g.fillStyle = color; g.fillText(s, x, y);
  }

  function drawTown(g) {
    var back = ["#27315c", "#313a6b", "#2b2f58"], i, r, c;
    for (i = -7; i < 28; i++) {
      var x = i * 210, h = 480 + hash(i + 40) * 470;
      rect(g, x, 1000 - h, 195, h, back[(i + 30) % 3], "#1b2245", 5);
      rect(g, x - 6, 1000 - h - 18, 207, 22, "#1b2245");
      for (r = 0; r < Math.floor((h - 100) / 95); r++) {
        for (c = 0; c < 3; c++) {
          rect(g, x + 22 + c * 58, 1000 - h + 35 + r * 95, 36, 48, hash(i * 31 + r * 7 + c) > 0.6 ? "#d9bd6a" : "#1e274e");
        }
      }
    }
    rect(g, -1800, 1000, 7800, 30, "#a9adba", INK, 4);
    rect(g, -1800, 1030, 7800, 700, "#4a5263");
    for (i = -1800; i < 6000; i += 160) rect(g, i, 1085, 90, 12, "#e9e4c9");
    var cols = ["#7d6aa8", "#4f8c8a", "#a8716a"];
    for (i = 0; i < 4; i++) {
      var hx = 1350 + i * 390, hh = 300 + (i % 2) * 90;
      rect(g, hx, 1000 - hh, 270, hh, cols[i % 3], INK);
      poly(g, [hx - 20, 1000 - hh, hx + 135, 1000 - hh - 140, hx + 290, 1000 - hh], "#38304f", INK);
      rect(g, hx + 35, 1040 - hh, 75, 80, "#ffe99a", INK);
      rect(g, hx + 160, 1040 - hh, 75, 80, "#ffe99a", INK);
      rect(g, hx + 100, 870, 75, 130, "#3d2b2b", INK);
    }
  }

  function drawStation(g, t) {
    rect(g, 0, 340, 1200, 660, "#b9473d", INK, 8);
    rect(g, 30, 370, 1140, 230, "#f3d9a4", INK);
    rect(g, 30, 630, 1170, 370, "#8b93a5");
    rect(g, 30, 600, 1140, 30, "#76503a", INK);
    rect(g, 80, 598, 100, 34, "#2a1d18");
    poly(g, [-20, 345, 600, 40, 1220, 345], "#8a3430", INK, 8);
    text(g, "FIRE STATION", 600, 255, 76, "#ffe9b0");
    rect(g, 390, 400, 130, 100, "#27406e", "#76503a", 8);
    rect(g, 660, 400, 130, 100, "#27406e", "#76503a", 8);
    rect(g, 1180, 630, 20, 80, "#d9dde5", INK);
    rect(g, 123, 340, 14, 660, "#dfe6ee", INK, 3);
    circle(g, 130, 340, 16, "#ffd21f", INK);

    var on = lampOn(t) && Math.floor(t * 4) % 2 === 0;
    if (on) {
      circle(g, 1080, 420, 85, "rgba(255,60,40,0.35)");
      for (var i = 0; i < 8; i++) {
        var a = i * TAU / 8 + t * 3;
        stroke(g, [1080 + Math.cos(a) * 52, 420 + Math.sin(a) * 52, 1080 + Math.cos(a) * 78, 420 + Math.sin(a) * 78], "#ff5a36", 8);
      }
    }
    rect(g, 1040, 445, 80, 25, "#3b4252", INK);
    g.beginPath(); g.arc(1080, 445, 40, Math.PI, TAU); g.lineTo(1120, 445); g.closePath();
    g.fillStyle = on ? "#ff3a20" : "#8a2a28"; g.fill();
    g.strokeStyle = INK; g.lineWidth = 5; g.stroke();
    rect(g, 1062, 415, 10, 22, "#ffd9d0");
  }

  function drawTruck(g, x, t, n) {
    rect(g, x, 800, 400, 165, "#df2f2a", INK, 6);
    rect(g, x + 10, 780, 380, 22, "#c8cfda", INK, 4);
    for (var i = 30; i < 380; i += 35) rect(g, x + i, 782, 6, 18, "#6b7486");
    var seats = n === 1 ? [70, 310] : [70, 170, 320];
    for (i = 0; i < seats.length; i++) rect(g, x + seats[i] - 44, 806, 88, 90, "#a9d8ef", INK, 4);
    rect(g, x + 4, 910, 392, 14, "#ffffff");
    if (n === 1) {
      rect(g, x + 135, 825, 100, 70, "#b8241f", INK, 4);
      circle(g, x + 185, 860, 24, "#ffd21f", INK);
    }
    rect(g, x + 380, 925, 26, 30, "#c8cfda", INK, 4);
    circle(g, x + 390, 900, 11, "#fff3a0", INK, 3);
    var reversing = t >= 56.3 && t < 58.6;
    circle(g, x + 10, 900, 11, reversing ? "#ffffff" : "#7a1512", INK, 3);
    var moving = (t > 22.8 && t < 26.8) || reversing;
    var spin = (x / 40) % TAU;
    [75, 320].forEach(function (o) {
      circle(g, x + o, 960, 40, "#20252f", INK);
      circle(g, x + o, 960, 18, "#c8cfda");
      stroke(g, [x + o - Math.cos(spin) * 16, 960 - Math.sin(spin) * 16, x + o + Math.cos(spin) * 16, 960 + Math.sin(spin) * 16], INK, 4);
    });
    if (moving) {
      var back = reversing ? 415 : -15, d = reversing ? 1 : -1;
      for (i = 0; i < 3; i++) stroke(g, [x + back, 830 + i * 50, x + back + d * 45, 830 + i * 50], "#dfe6ee", 7);
    }
    if (t > 22.5 && t < 28) rect(g, x + 180, 758, 45, 22, Math.floor(t * 6) % 2 ? "#3aa0ff" : "#ff4030", INK, 3);
  }

  function drawFF(g, p, id, t) {
    var s = p.w / 100, hh = p.h / s;
    g.save();
    g.translate(p.x, p.y);
    g.scale(s, s);
    var top = -hh, torsoBot = Math.min(0, top + 150);
    var sw = p.walking && p.loc !== "pole" ? Math.sin(t * 14 + SLIDE[id]) * 14 : 0;
    var coat = id === "C" ? "#34508f" : "#c58b35";
    if (torsoBot < 0) {
      stroke(g, [-14, torsoBot, -18 + sw, -9], "#2c3447", 22);
      stroke(g, [14, torsoBot, 18 - sw, -9], "#2c3447", 22);
      rect(g, -34 + sw, -13, 30, 13, INK);
      rect(g, 4 - sw, -13, 30, 13, INK);
    }
    rect(g, -32, top + 82, 64, torsoBot - (top + 82), coat, INK, 4);
    rect(g, -32, top + 110, 64, 10, "#f7f06a");
    var hose = ((id === "R1" || id === "R2") && t >= 35 && t < 54.8) || (id === "Y1" && t >= 32 && t < 35);
    var carry = id === "C" && t >= 48.8 && t < 54.8;
    var alarm = t >= 9.3 && p.loc === "upstairs" && !p.walking;
    if (p.loc === "pole") {
      stroke(g, [-24, top + 92, 0, top + 75], coat, 16);
      stroke(g, [24, top + 92, 0, top + 105], coat, 16);
    } else if (id === "Y1" && hose) {
      stroke(g, [-24, top + 95, -46, top + 130], coat, 16);
      stroke(g, [20, top + 95, -30, top + 138], coat, 16);
    } else if (hose) {
      stroke(g, [-20, top + 95, 28, top + 115], coat, 16);
      stroke(g, [24, top + 95, 46, top + 108], coat, 16);
    } else if (carry) {
      stroke(g, [-28, top + 95, -46, top + 135], coat, 16);
      stroke(g, [28, top + 95, -16, top + 148], coat, 16);
    } else if (alarm) {
      stroke(g, [-28, top + 92, -44, top + 55], coat, 16);
      stroke(g, [28, top + 92, 44, top + 55], coat, 16);
    } else {
      stroke(g, [-30, top + 92, -42, top + 122 - sw / 2], coat, 16);
      stroke(g, [30, top + 92, 42, top + 122 + sw / 2], coat, 16);
    }
    circle(g, 0, top + 55, 29, "#f2bd90", INK);
    var blink = (t + SLIDE[id] * 0.7) % 3.1 < 0.1;
    rect(g, -13, top + 52, 7, blink ? 2 : 9, INK);
    rect(g, 8, top + 52, 7, blink ? 2 : 9, INK);
    if (id === "C") stroke(g, [-12, top + 70, 0, top + 66, 12, top + 70], "#6b4a31", 7);
    else stroke(g, [-9, top + 70, 0, top + 74, 9, top + 70], "#8a3b2b", 4);
    g.beginPath();
    g.arc(0, top + 40, 37, Math.PI, TAU);
    g.closePath();
    g.fillStyle = HELMET[id]; g.fill();
    g.strokeStyle = INK; g.lineWidth = 4; g.stroke();
    rect(g, -44, top + 36, 88, 11, HELMET[id], INK, 3);
    circle(g, 0, top + 22, 8, id === "C" ? "#ffd21f" : "#ffffff", INK, 2);
    g.restore();
  }

  function drawBakery(g, t) {
    rect(g, 3745, 400, 60, 130, "#8c4a32", INK, 5);
    rect(g, 3720, 540, 600, 460, "#f4c778", INK, 7);
    rect(g, 3710, 520, 620, 30, "#8c4a32", INK, 5);
    var scorched = t >= 30;
    [3850, 4010].forEach(function (x) {
      rect(g, x - 60, 670, 120, 130, scorched ? "#3a2a28" : "#8fc6e6", "#7a3f2c", 9);
      if (scorched) circle(g, x, 660, 30, "rgba(60,40,35,0.45)");
    });
    rect(g, 3760, 830, 360, 45, "#7a3f2c", INK, 4);
    text(g, "BAKERY", 3940, 854, 40, "#ffefc4");
    for (var i = 0; i < 6; i++) rect(g, 3760 + i * 60, 875, 60, 25, i % 2 ? "#ffffff" : "#d9534f");
    rect(g, 3780, 900, 180, 85, "#ffe9a8", INK, 4);
    for (i = 0; i < 3; i++) circle(g, 3815 + i * 55, 960, 22, "#c8823c", INK, 3);
    rect(g, 4160, 850, 100, 150, "#7a3f2c", INK, 5);
    circle(g, 4180, 928, 7, "#ffd21f");
    if (t >= 22) {
      rect(g, 4140, 570, 160, 40, "#1f7a4d", "#ffffff", 3);
      text(g, "Mill St", 4220, 591, 28, "#ffffff");
    }
  }

  function flame(g, x, base, w, h, color, sway) {
    g.beginPath();
    g.moveTo(x - w / 2, base);
    g.quadraticCurveTo(x - w * 0.55, base - h * 0.55, x - w * 0.22 + sway, base - h * 0.75);
    g.quadraticCurveTo(x - w * 0.1, base - h * 0.5, x + sway, base - h);
    g.quadraticCurveTo(x + w * 0.12, base - h * 0.55, x + w * 0.28 + sway, base - h * 0.7);
    g.quadraticCurveTo(x + w * 0.56, base - h * 0.4, x + w / 2, base);
    g.closePath();
    g.fillStyle = color; g.fill();
  }

  function drawFire(g, t, f) {
    if (f <= 0) return;
    [3850, 4010].forEach(function (x, i) {
      var fl = 0.9 + 0.1 * Math.sin(t * 11 + i * 2);
      var w = 140 * (0.4 + 0.6 * f), h = 240 * f * fl, sw = Math.sin(t * 7 + i) * 8 * f;
      flame(g, x, 800, w, h, "#e8431f", sw);
      flame(g, x, 800, w * 0.68, h * 0.72, "#ff9a1f", -sw * 0.6);
      flame(g, x, 800, w * 0.36, h * 0.45, "#ffe34a", sw * 0.3);
    });
    for (var i = 0; i < 7; i++) {
      var u = (t * 0.35 + i / 7) % 1;
      circle(g, 3900 + (hash(i) - 0.5) * 180 - u * 100, 560 - u * 330, (18 + u * 45) * (0.3 + 0.7 * f),
        "rgba(150,145,165," + (0.65 * (1 - u)).toFixed(3) + ")");
    }
  }

  function drawHydrant(g, t) {
    var x = HX;
    rect(g, x - 25, 900, 50, 90, "#f26a1b", INK, 4);
    rect(g, x - 35, 982, 70, 18, "#c94d0e", INK, 3);
    g.beginPath(); g.arc(x, 900, 30, Math.PI, TAU); g.closePath();
    g.fillStyle = "#f26a1b"; g.fill(); g.strokeStyle = INK; g.lineWidth = 4; g.stroke();
    rect(g, x - 8, 870, 16, 10, "#ffd21f", INK, 2);
    rect(g, x - 35, 920, 12, 26, "#c94d0e", INK, 3);
    rect(g, x + 23, 920, 12, 26, hoseJoined(t) ? "#ffd21f" : "#c94d0e", INK, 3);
    if (t >= 35 && t < 36) circle(g, x + 35, 933, 15 + 55 * (t - 35), "rgba(255,240,150," + (0.6 * (36 - t)).toFixed(3) + ")");
  }

  function drawHose(g, t) {
    if (t < 32 || t >= 54.8) return;
    var u = ease(prog(t, 33, 35));
    var ex = lerp(HX + 55, HX + 35, u), ey = lerp(928, 933, u);
    var a = SPOT_X.R1, b = SPOT_X.R2;
    var one = [ex, ey, HX + 58, 1018, a + 5, 1018, a + 45, 912];
    var two = [a - 40, 1018, a, 1036, b + 10, 1032, b + 45, 912];
    stroke(g, one, INK, 21);
    stroke(g, two, INK, 21);
    stroke(g, one, "#e6d29a", 14);
    stroke(g, two, "#e6d29a", 14);
    circle(g, ex, ey, 10, "#ffd21f", INK, 3);
  }

  function drawWater(g, t) {
    if (!waterOn(t)) return;
    [[SPOT_X.R1 + 45, 908, 4010, 750], [SPOT_X.R2 + 45, 908, 3850, 750]].forEach(function (a, i) {
      var reach = prog(t, 37.6, 38.1);
      var cx = (a[0] + a[2]) / 2, cy = 520;
      var pts = [], k;
      for (k = 0; k <= 20; k++) {
        var u = k / 20 * reach, v = 1 - u;
        pts.push(v * v * a[0] + 2 * v * u * cx + u * u * a[2], v * v * a[1] + 2 * v * u * cy + u * u * a[3]);
      }
      stroke(g, pts, "#3fa9f5", 17);
      stroke(g, pts, "#bfe9ff", 6);
      for (k = 0; k < 7; k++) {
        var p = (t * 2.3 + k / 7 + i * 0.3) % 1;
        circle(g, a[2] + (hash(k + i * 9) - 0.5) * 90 * p, a[3] + 60 * p - 25 * Math.sin(p * Math.PI), 8 * (1 - p) + 2, "#9fd8ff");
      }
    });
  }

  function drawLadder(g, t) {
    if (t < 46 || t >= 54.8) return;
    var top = lerp(980, 500, prog(t, 46, 46.7));
    stroke(g, [4345, 1000, 4345, top], "#d6dbe3", 10);
    stroke(g, [4395, 1000, 4395, top], "#d6dbe3", 10);
    for (var y = 975; y > top; y -= 45) stroke(g, [4345, y, 4395, y], "#d6dbe3", 8);
  }

  function drawCat(g, t) {
    var c = catState(t);
    g.save();
    g.translate(c.x, c.y);
    g.scale(c.w / 80, c.h / 85);
    var wag = Math.sin(t * 5) * 9;
    stroke(g, [18, -12, 34, -22, 30 + wag * 0.5, -48], "#5b5f6e", 10);
    g.beginPath(); g.ellipse(4, -22, 27, 22, 0, 0, TAU);
    g.fillStyle = "#777c8c"; g.fill(); g.strokeStyle = INK; g.lineWidth = 3; g.stroke();
    poly(g, [-31, -60, -28, -85, -10, -70], "#777c8c", INK, 3);
    poly(g, [1, -70, 18, -85, 22, -60], "#777c8c", INK, 3);
    circle(g, -5, -52, 27, "#8b90a0", INK, 3);
    circle(g, -15, -56, 6, "#d9ff5a"); circle(g, 6, -56, 6, "#d9ff5a");
    rect(g, -16, -60, 3, 9, INK); rect(g, 5, -60, 3, 9, INK);
    poly(g, [-8, -46, -2, -46, -5, -42], "#ff9aa8");
    var meow = c.s === "roof" && t >= 42 && Math.sin(t * 7) > 0;
    if (meow) circle(g, -5, -35, 5, "#8a2a3a");
    stroke(g, [-18, -42, -38, -46], "#ffffff", 2);
    stroke(g, [8, -42, 28, -46], "#ffffff", 2);
    g.restore();
  }

  function drawMap(g, t) {
    var X = 20, Y = mapTop(t), Wm = 1040, Hm = 1730 - Y;
    rect(g, X, Y, Wm, Hm, "#e9dfb8", INK, 9);
    var ys = [Y + Hm * 0.21, Y + Hm * 0.51, Y + Hm * 0.81];
    var road = Math.min(100, Hm * 0.16);
    [[0.5, 0.33], [0.08, 0.64], [0.62, 0.64], [0.82, 0.05]].forEach(function (b) {
      rect(g, X + Wm * b[0], Y + Hm * b[1], 150, Hm * 0.08, "#9fc58a");
    });
    rect(g, X + 5, Y + Hm * 0.93, Wm - 10, Hm * 0.05, "#6fb7e8");
    var vx = X + Wm * 0.3;
    rect(g, vx - 28, ys[0], 56, ys[2] - ys[0], "#8d94a3");
    var names = ["Oak Street", "Mill Street", "River Street"];
    for (var i = 0; i < 3; i++) {
      rect(g, X + 5, ys[i] - road / 2, Wm - 10, road, "#8d94a3");
      text(g, names[i], X + Wm * 0.52, ys[i], 46, "#ffffff");
    }
    rect(g, X + 30, ys[0] - 55, 90, 45, "#df2f2a", INK, 4);
    poly(g, [X + 22, ys[0] - 55, X + 75, ys[0] - 74, X + 128, ys[0] - 55], "#6e2a2a", INK, 3);
    var route = [[X + Wm * 0.12, ys[0]], [vx, ys[0]], [vx, ys[1]], [X + Wm * 0.75, ys[1]]];
    var len = [], total = 0, k;
    for (k = 0; k < 3; k++) {
      len.push(Math.abs(route[k + 1][0] - route[k][0]) + Math.abs(route[k + 1][1] - route[k][1]));
      total += len[k];
    }
    function at(d) {
      var n = 0;
      while (n < 2 && d > len[n]) { d -= len[n]; n++; }
      var u = clamp(d / len[n]);
      return [lerp(route[n][0], route[n + 1][0], u), lerp(route[n][1], route[n + 1][1], u)];
    }
    var q = prog(t, 19.3, 21.8) * total;
    for (var d = 0; d < q && t < 56; d += 36) {
      var p = at(d);
      circle(g, p[0], p[1], 10, "#e8332c", "#ffffff", 3);
    }
    var shift = truckShift(t) / AWAY;
    [0, 1].forEach(function (n) {
      var m = at(shift * total - (n === 0 ? 70 : 0) * shift);
      var x = m[0] + (1 - shift) * (n === 0 ? -35 : 35);
      rect(g, x - 28, m[1] - 18, 56, 36, "#df2f2a", "#ffffff", 4);
    });
    if (t >= 19.5) {
      var bx = X + Wm * 0.82, by = ys[1];
      rect(g, bx - 70, by - 36, 140, 72, "#f4c778", INK, 4);
      text(g, "Bakery", bx, by, 36, INK);
      if (t < 54.6) {
        var z = 1 + 0.12 * Math.sin(t * 8);
        flame(g, bx + 115, by + 36, 64 * z, 105 * z, "#e8431f", 0);
        flame(g, bx + 115, by + 36, 34 * z, 60 * z, "#ffd21f", 0);
      }
    }
  }

  function drawSky(g, t) {
    var gr = g.createLinearGradient(0, 0, 0, H);
    gr.addColorStop(0, "#0d1638");
    gr.addColorStop(1, "#33477d");
    g.fillStyle = gr;
    g.fillRect(0, 0, W, H);
    for (var i = 0; i < 70; i++) {
      circle(g, hash(i) * W, hash(i + 100) * 900, 2 + hash(i + 200) * 3 + Math.sin(t * 2 + i) * 0.7, "#fff6c9");
    }
    circle(g, 150, 190, 70, "#fff1b8");
    circle(g, 180, 170, 62, "#14204a");
  }

  window.render = function (g, t) {
    var cam = camera(t), D = truckShift(t);
    g.save();
    drawSky(g, t);
    g.save();
    g.beginPath(); g.rect(0, 0, W, VIEW); g.clip();
    g.translate(540, cam.gy);
    g.scale(cam.s, cam.s);
    g.translate(-cam.x, -1000);
    drawTown(g);
    drawStation(g, t);
    drawBakery(g, t);
    drawFire(g, t, fireSize(t));
    drawLadder(g, t);
    drawTruck(g, 260 + D, t, 1);
    drawTruck(g, 720 + D, t, 2);
    drawHydrant(g, t);
    drawHose(g, t);
    IDS.forEach(function (id) { drawFF(g, person(id, t), id, t); });
    drawWater(g, t);
    drawCat(g, t);
    g.restore();

    rect(g, 0, VIEW, W, H - VIEW, "#0b1026");
    drawMap(g, t);
    rect(g, 790, 40, 260, 110, "#111a30", "#ffffff", 6);
    text(g, clockText(t), 920, 98, 68, "#8cffb0");
    g.restore();
  };

  window.report = function (t) {
    var cam = camera(t), D = truckShift(t), f = fireSize(t), boxes = {}, crew = {};
    var limit = Math.min(VIEW, mapTop(t));
    function add(name, x, y, w, h) {
      var x0 = (x - cam.x) * cam.s + 540, y0 = (y - 1000) * cam.s + cam.gy;
      var x1 = x0 + w * cam.s, y1 = y0 + h * cam.s;
      x0 = Math.max(0, x0); y0 = Math.max(0, y0);
      x1 = Math.min(W, x1); y1 = Math.min(limit, y1);
      if (x1 - x0 > 1 && y1 - y0 > 1) boxes[name] = [x0, y0, x1 - x0, y1 - y0];
    }
    add("station", 0, 40, 1200, 960);
    add("truck1", 260 + D, 780, 400, 220);
    add("truck2", 720 + D, 780, 400, 220);
    add("pole", 115, 325, 30, 675);
    add("lamp", 1040, 380, 80, 90);
    add("bakery", 3710, 520, 620, 480);
    if (f > 0) add("fire", 3780, 800 - 240 * f, 300, 240 * f);
    add("hydrant", HX - 35, 870, 70, 130);
    if (t >= 32 && t < 54.8) add("hose", HX + 35, 908, SPOT_X.R2 + 45 - HX - 35, 138);
    var c = catState(t);
    add("cat", c.x - c.w / 2, c.y - c.h, c.w, c.h);
    IDS.forEach(function (id) {
      var p = person(id, t);
      add(id, p.x - p.w / 2, p.y - p.h, p.w, p.h);
      crew[id] = p.loc;
    });
    boxes.map = [20, mapTop(t), 1040, 1730 - mapTop(t)];
    return {
      boxes: boxes,
      crew: crew,
      lamp: lampOn(t),
      hose: hoseJoined(t),
      water: waterOn(t),
      fire: f,
      cat: c.s,
      clock: clockText(t)
    };
  };
})();