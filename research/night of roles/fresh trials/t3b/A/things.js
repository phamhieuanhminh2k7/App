(function () {
  "use strict";
  var INK = "#10101c", TAU = Math.PI * 2;

  function mod(v) { return ((v % 1) + 1) % 1; }

  function paint(c, fill, lw) {
    if (fill) { c.fillStyle = fill; c.fill(); }
    if (lw !== 0) { c.lineWidth = lw || 4; c.strokeStyle = INK; c.stroke(); }
  }
  function box(c, x, y, w, h, fill, r, lw) {
    r = Math.max(0, Math.min(r || 0, w / 2, h / 2));
    c.beginPath();
    c.moveTo(x + r, y);
    c.arcTo(x + w, y, x + w, y + h, r);
    c.arcTo(x + w, y + h, x, y + h, r);
    c.arcTo(x, y + h, x, y, r);
    c.arcTo(x, y, x + w, y, r);
    c.closePath();
    paint(c, fill, lw);
  }
  function oval(c, x, y, rx, ry, fill, lw) {
    c.beginPath();
    c.ellipse(x, y, rx, ry, 0, 0, TAU);
    paint(c, fill, lw);
  }
  function poly(c, pts, fill, lw) {
    c.beginPath();
    c.moveTo(pts[0], pts[1]);
    for (var i = 2; i < pts.length; i += 2) c.lineTo(pts[i], pts[i + 1]);
    c.closePath();
    paint(c, fill, lw);
  }
  function line(c, pts, col, w) {
    c.beginPath();
    c.moveTo(pts[0], pts[1]);
    for (var i = 2; i < pts.length; i += 2) c.lineTo(pts[i], pts[i + 1]);
    c.strokeStyle = col;
    c.lineWidth = w;
    c.stroke();
  }
  function limb(c, pts, col, w) {
    line(c, pts, INK, w + 4);
    line(c, pts, col, w);
  }
  function label(c, s, x, y, size, col, max) {
    c.font = "bold " + size + "px sans-serif";
    c.textAlign = "center";
    c.textBaseline = "middle";
    c.lineWidth = Math.max(3, size / 6);
    c.strokeStyle = INK;
    c.strokeText(s, x, y, max);
    c.fillStyle = col;
    c.fillText(s, x, y, max);
  }
  function wrap(fn) {
    return function (c) {
      c.save();
      c.lineJoin = "round";
      c.lineCap = "round";
      c.setLineDash([]);
      fn.apply(null, arguments);
      c.restore();
      c.beginPath();
    };
  }

  function station(c) {
    var i, x, y;
    // walls and interiors
    box(c, 2, 130, 896, 648, "#9c3d3a");
    box(c, 30, 145, 840, 235, "#3d4670");
    box(c, 30, 410, 840, 368, "#2c3152");
    for (y = 150; y < 770; y += 26) {
      line(c, [6, y, 26, y], "#6e2a2c", 3);
      line(c, [874, y, 894, y], "#6e2a2c", 3);
    }
    // roof and sign
    poly(c, [3, 145, 450, 3, 897, 145], "#4a2c48");
    line(c, [60, 130, 450, 14, 840, 130], "#754a6e", 6);
    box(c, 285, 65, 330, 62, "#d9292f", 10, 5);
    label(c, "FIRE STATION", 450, 97, 40, "#fff3c4", 305);
    // night window
    box(c, 755, 185, 85, 95, "#111a3c", 8);
    oval(c, 805, 215, 17, 17, "#ffeeb0", 2);
    oval(c, 813, 209, 14, 14, "#111a3c", 0);
    line(c, [797, 185, 797, 280], INK, 4);
    line(c, [755, 232, 840, 232], INK, 4);
    // hanging lights
    [190, 570].forEach(function (lx) {
      line(c, [lx, 147, lx, 180], INK, 4);
      poly(c, [lx - 22, 198, lx - 9, 180, lx + 9, 180, lx + 22, 198], "#e8b84a");
    });
    // beds
    [60, 285, 510].forEach(function (bx) {
      box(c, bx, 298, 16, 80, "#8a5a32", 5);
      box(c, bx + 154, 325, 14, 53, "#8a5a32", 4);
      box(c, bx + 14, 348, 144, 16, "#a66f3d", 3);
      box(c, bx + 16, 328, 138, 22, "#e9e7f2", 7);
      box(c, bx + 20, 313, 40, 19, "#ffffff", 9, 3);
      box(c, bx + 66, 322, 88, 30, "#3f7fc4", 8);
      line(c, [bx + 80, 325, bx + 80, 348], "#8fc0ee", 5);
    });
    // slab with pole hole from x 785 to 835
    box(c, 2, 380, 783, 30, "#b9a58a");
    box(c, 835, 380, 63, 30, "#b9a58a");
    line(c, [787, 381, 787, 409], "#ffd21f", 5);
    line(c, [833, 381, 833, 409], "#ffd21f", 5);
    // bays
    [30, 390].forEach(function (bx) {
      box(c, bx, 440, 330, 338, "#1a1d33", 0, 5);
      for (i = 0; i < 3; i++) box(c, bx + 4, 444 + i * 12, 322, 12, "#8b93ad", 2, 2);
      for (x = bx + 4; x < bx + 320; x += 46) poly(c, [x, 480, x + 23, 480, x + 34, 492, x + 11, 492], "#f2c230", 0);
      line(c, [bx + 40, 772, bx + 75, 700], "#3b4062", 5);
      line(c, [bx + 290, 772, bx + 255, 700], "#3b4062", 5);
    });
    box(c, 360, 410, 30, 368, "#b5524a");
    box(c, 720, 410, 30, 368, "#b5524a");
    // coats and boots beside the pole
    box(c, 752, 520, 30, 8, "#8a5a32", 2, 3);
    poly(c, [757, 528, 777, 528, 782, 600, 753, 600], "#c9a23c", 3);
    line(c, [755, 575, 780, 575], "#eef4a0", 5);
    box(c, 842, 735, 12, 39, "#22222e", 4, 3);
    box(c, 854, 735, 12, 39, "#22222e", 4, 3);
    box(c, 2, 770, 896, 8, "#6b6f86", 0, 3);
  }

  function truck(c, moving, phase) {
    var t = phase || 0, red = "#e0262e", i, a;
    if (moving) {
      for (i = 0; i < 2; i++) {
        a = mod(t * 2 + i / 2);
        oval(c, 8 - a * 2, 142 - a * 12, 3 + a * 3, 3 + a * 3, "#8d91a8", 1.5);
      }
    }
    // low rail
    line(c, [14, 90, 214, 90], INK, 7);
    line(c, [14, 90, 214, 90], "#dfe6f2", 3);
    [16, 82, 148, 212].forEach(function (x) { limb(c, [x, 91, x, 103], "#dfe6f2", 3); });
    // rear body and deck
    box(c, 10, 105, 214, 48, red, 5);
    box(c, 10, 105, 214, 9, "#c4cbdd", 2, 3);
    for (i = 0; i < 3; i++) box(c, 100 + i * 36, 120, 30, 26, "#b91c28", 3, 2.5);
    line(c, [14, 150, 220, 150], "#ffd84a", 4);
    // cab
    c.beginPath();
    c.moveTo(222, 155);
    c.lineTo(222, 40);
    c.quadraticCurveTo(222, 33, 232, 33);
    c.lineTo(287, 33);
    c.quadraticCurveTo(302, 35, 310, 57);
    c.lineTo(321, 92);
    c.quadraticCurveTo(328, 98, 328, 110);
    c.lineTo(328, 155);
    c.closePath();
    paint(c, red);
    poly(c, [263, 43, 286, 43, 298, 56, 310, 90, 263, 90], "#9fdcff", 3);
    box(c, 230, 43, 26, 47, "#9fdcff", 4, 3);
    line(c, [272, 80, 284, 52], "#ffffff", 3);
    line(c, [259, 40, 259, 148], INK, 2.5);
    box(c, 264, 100, 14, 5, "#dfe6f2", 2, 2);
    line(c, [224, 116, 325, 116], "#ffd84a", 6);
    box(c, 316, 124, 11, 14, "#fff3a0", 3, 2.5);
    box(c, 310, 148, 18, 12, "#c4cbdd", 3, 3);
    // light bar
    var on = moving && Math.floor(t * 6) % 2 === 0;
    if (moving) {
      oval(c, on ? 247 : 275, 24, 20, 18, "rgba(255,90,90,0.35)", 0);
      line(c, on ? [230, 17, 218, 10] : [291, 17, 303, 10], on ? "#ff6b6b" : "#6bb6ff", 4);
    }
    box(c, 236, 21, 25, 13, moving && on ? "#ff4a4a" : "#8c2530", 5, 3);
    box(c, 261, 21, 25, 13, moving && !on ? "#58a8ff" : "#27467c", 5, 3);
    // wheels
    [52, 104, 278].forEach(function (x) {
      oval(c, x, 153, 25, 25, "#1d1d28");
      oval(c, x, 153, 13, 13, "#cfd5e4", 3);
      var r = moving ? t * 9 : 0;
      for (var k = 0; k < 3; k++) {
        var q = r + k * TAU / 3;
        line(c, [x, 153, x + Math.cos(q) * 11, 153 + Math.sin(q) * 11], "#596078", 3);
      }
      oval(c, x, 153, 3.5, 3.5, INK, 0);
    });
  }

  function firefighter(c, helmet, pose, phase) {
    var t = phase || 0;
    var coat = "#c89b45", shade = "#a57c34", trousers = "#4a4f73", skin = "#f2b98c", glove = "#3a3044";
    var hc = helmet === "red" ? "#f5232d" : helmet === "yellow" ? "#ffd60a" : "#ffffff";
    var s = Math.sin(t * 8);
    function arm(pts, col) {
      limb(c, pts, col || coat, 9);
      oval(c, pts[pts.length - 2], pts[pts.length - 1], 5.5, 5.5, glove, 2.5);
    }
    function leg(pts, col) {
      limb(c, pts, col || trousers, 11);
      var x = pts[pts.length - 2], y = pts[pts.length - 1];
      box(c, x - 7, y - 4, 18, 10, "#22222e", 4, 2.5);
    }
    var back, front, backLeg, frontLeg;
    if (pose === "walk") {
      backLeg = [-4, -50, -6 - s * 7, -28, -5 - s * 14, -8 - Math.max(0, -Math.cos(t * 8)) * 7];
      frontLeg = [4, -50, 6 + s * 7, -28, 3 + s * 14, -8 - Math.max(0, Math.cos(t * 8)) * 7];
      back = [-7, -80, -12 + s * 9, -64, -8 + s * 16, -53];
      front = [7, -80, 12 - s * 9, -64, 10 - s * 16, -53];
    } else if (pose === "slide") {
      backLeg = [-8, -50, 12, -36, -8, -14];
      frontLeg = [-2, -50, 17, -26, -3, -8];
      back = [-10, -80, 4, -90, 2, -95];
      front = [-4, -78, 12, -68, 1, -70];
    } else if (pose === "hose") {
      backLeg = [-4, -50, -14, -28, -20, -7];
      frontLeg = [4, -50, 13, -30, 14, -7];
      back = [-7, -80, -8, -62, 8, -72];
      front = [6, -80, 12, -67, 22, -74];
    } else if (pose === "climb") {
      var u = Math.sin(t * 6) * 8;
      backLeg = [-5, -50, -16, -34 + u, -10, -15 + u];
      frontLeg = [5, -50, 17, -34 - u, 9, -15 - u];
      back = [-8, -80, -26, -88 + u, -24, -106 + u];
      front = [8, -80, 27, -88 - u, 24, -106 - u];
    } else if (pose === "carry") {
      backLeg = [-4, -50, -9, -28, -10, -7];
      frontLeg = [4, -50, 8, -28, 9, -7];
      back = [-5, -80, 8, -68, 24, -96];
      front = [5, -78, 16, -66, 28, -88];
    } else {
      backLeg = [-6, -50, -8, -28, -9, -7];
      frontLeg = [6, -50, 8, -28, 9, -7];
      back = [-10, -80, -18, -66, -18, -52];
      front = [10, -80, 18, -66, 18, -52];
    }
    var bx = pose === "slide" ? -7 : 0;
    arm(back, shade);
    leg(backLeg, "#3b3f5e");
    leg(frontLeg);
    box(c, bx - 14, -90, 28, 43, coat, 8, 3);
    line(c, [bx - 11, -59, bx + 11, -59], "#eaff70", 5);
    line(c, [bx + 2, -86, bx + 2, -64], INK, 2);
    // head
    oval(c, bx + 1, -101, 15, 14, skin, 3);
    oval(c, bx + 4, -100, 2.2, 3, INK, 0);
    oval(c, bx + 12, -100, 2.2, 3, INK, 0);
    line(c, [bx + 5, -93, bx + 11, -93], INK, 2);
    // helmet
    c.beginPath();
    c.moveTo(bx - 21, -108);
    c.bezierCurveTo(bx - 21, -146, bx + 21, -146, bx + 21, -108);
    c.closePath();
    paint(c, hc, 3.5);
    box(c, bx - 26, -111, 52, 8, hc, 4, 3);
    poly(c, [bx - 4, -128, bx + 8, -128, bx + 6, -116, bx + 2, -113, bx - 2, -116], "#cfd5e4", 2);
    if (pose === "hose") {
      box(c, 6, -80, 18, 10, "#5a6078", 3, 2.5);
      poly(c, [23, -81, 33, -78, 33, -72, 23, -69], "#d9b23c", 2);
    }
    arm(front);
  }

  function pole(c, h) {
    if (!(h > 0)) return;
    box(c, -5, -h, 10, h, "#d6a62e", 2, 2.5);
    line(c, [-1.5, -h + 4, -1.5, -4], "#fff0a8", 2.5);
    var f = Math.min(7, h / 2);
    box(c, -11, -h, 22, f, "#a87b1d", 2, 2);
    box(c, -11, -f, 22, f, "#a87b1d", 2, 2);
  }

  function lamp(c, on, phase) {
    var k = 0.5 + 0.5 * Math.sin((phase || 0) * 10), i, a;
    if (on) {
      var g = c.createRadialGradient(0, -2, 6, 0, -2, 42);
      g.addColorStop(0, "rgba(255,70,50," + (0.6 + 0.35 * k) + ")");
      g.addColorStop(1, "rgba(255,40,40,0)");
      oval(c, 0, -2, 42, 42, g, 0);
      for (i = 0; i < 7; i++) {
        a = Math.PI + i * Math.PI / 6;
        var r = 34 + 7 * k;
        line(c, [Math.cos(a) * 28, Math.sin(a) * 28, Math.cos(a) * r, Math.sin(a) * r], k > 0.5 ? "#ffe066" : "#ff6a4a", 4);
      }
    }
    c.beginPath();
    c.moveTo(-21, 17);
    c.lineTo(-21, -2);
    c.arc(0, -2, 21, Math.PI, TAU);
    c.lineTo(21, 17);
    c.closePath();
    paint(c, on ? (k > 0.5 ? "#ff3b30" : "#d81f26") : "#6a3440");
    line(c, [-12, 6, -12, -4, -5, -13], on ? "#ffd0c8" : "#93606a", 4);
    box(c, -29, 16, 58, 13, "#9aa1b8", 4);
  }

  function bakery(c) {
    var x, i, y;
    box(c, 15, 130, 470, 468, "#d78b58");
    for (y = 165; y < 590; y += 28)
      for (x = 30 + (y % 56 ? 25 : 0); x < 460; x += 60) line(c, [x, y, x + 18, y], "#b86c43", 4);
    box(c, 4, 120, 492, 24, "#7d6a86", 3);
    box(c, 150, 153, 200, 56, "#6b3b2a", 10);
    label(c, "BAKERY", 250, 182, 38, "#ffe7a8", 180);
    [60, 310].forEach(function (wx) {
      box(c, wx, 230, 130, 120, "#ffd66b", 6, 6);
      poly(c, [wx + 4, 234, wx + 38, 234, wx + 18, 290, wx + 4, 320], "#c95f78", 2);
      poly(c, [wx + 126, 234, wx + 92, 234, wx + 112, 290, wx + 126, 320], "#c95f78", 2);
      line(c, [wx + 65, 232, wx + 65, 348], INK, 5);
      line(c, [wx + 2, 288, wx + 128, 288], INK, 5);
      box(c, wx - 6, 348, 142, 13, "#f0d9b5", 3);
    });
    // shop windows with bread
    [40, 320].forEach(function (wx) {
      box(c, wx, 440, 140, 115, "#ffe39a", 6, 5);
      line(c, [wx + 5, 520, wx + 135, 520], "#8a5a32", 7);
      for (i = 0; i < 3; i++) {
        oval(c, wx + 30 + i * 40, 505, 18, 12, "#c97a2e", 3);
        line(c, [wx + 25 + i * 40, 500, wx + 32 + i * 40, 507], "#f4c374", 3);
      }
    });
    box(c, 208, 445, 84, 153, "#3f7a6a", 8, 5);
    box(c, 222, 460, 56, 60, "#ffe39a", 6, 3);
    oval(c, 276, 540, 6, 6, "#ffd84a", 2);
    for (i = 0; i < 10; i++) {
      x = 25 + i * 45;
      var col = i % 2 ? "#fff1dc" : "#e0454f";
      poly(c, [x + 8, 383, x + 37, 383, x + 45, 425, x, 425], col, 3);
      c.beginPath();
      c.arc(x + 22.5, 425, 22.5, 0, Math.PI);
      c.closePath();
      paint(c, col, 3);
    }
  }

  function fire(c, size, phase) {
    if (!(size > 0)) return;
    var s = Math.min(1, size), t = phase || 0, i, a;
    c.scale(s, s);
    var alpha = c.globalAlpha;
    for (i = 0; i < 6; i++) {
      a = mod(t * 0.3 + i / 6);
      c.globalAlpha = alpha * 0.8 * Math.min(1, a * 4, (1 - a) * 2.5);
      oval(c, Math.sin(i * 2.4 + t) * 45 + a * 50, -200 - a * 135, 24 + a * 18, 22 + a * 18, i % 2 ? "#4b4860" : "#625d76", 3);
    }
    c.globalAlpha = alpha;
    var glow = c.createRadialGradient(0, -80, 20, 0, -80, 130);
    glow.addColorStop(0, "rgba(255,150,40,0.55)");
    glow.addColorStop(1, "rgba(255,90,20,0)");
    oval(c, 0, -130, 208, 130, glow, 0);
    function flame(w, h, col, seed, lw) {
      var hs = [0.55, 0.8, 1, 0.72, 0.5], n = hs.length, k;
      c.beginPath();
      c.moveTo(-w * 0.8, -4);
      c.quadraticCurveTo(-w * 1.08, -h * 0.25, -w * 0.9, -h * 0.35);
      for (k = 0; k < n; k++) {
        var f = 0.9 + 0.1 * Math.sin(t * 9 + k * 2.1 + seed);
        var tx = -w * 0.78 + k * w * 0.39 + Math.sin(t * 6 + k * 1.7 + seed) * w * 0.08;
        var ty = -h * hs[k] * f;
        var vx = k < n - 1 ? -w * 0.585 + k * w * 0.39 : w * 0.9;
        var vy = -h * (k < n - 1 ? 0.38 : 0.3);
        c.quadraticCurveTo(tx - w * 0.2, ty * 0.65, tx, ty);
        c.quadraticCurveTo(tx + w * 0.02, ty * 0.65, vx, vy);
      }
      c.quadraticCurveTo(w * 1.08, -h * 0.15, w * 0.8, -4);
      c.quadraticCurveTo(0, 0, -w * 0.8, -4);
      c.closePath();
      paint(c, col, lw);
    }
    flame(198, 300, "#d9261c", 0, 5);
    flame(155, 235, "#ff6a13", 2, 0);
    flame(108, 170, "#ffb21a", 4, 0);
    flame(60, 105, "#fff07a", 1, 0);
  }

  function hydrant(c) {
    var red = "#e12d30", dark = "#a91d28";
    box(c, -29, -13, 54, 11, dark, 3);
    box(c, -19, -82, 38, 71, red, 5);
    box(c, -31, -68, 14, 18, dark, 3);
    box(c, 17, -70, 9, 20, red, 2, 3);
    box(c, 24, -73, 9, 26, dark, 3, 3);
    box(c, -25, -87, 50, 11, dark, 4);
    c.beginPath();
    c.arc(0, -87, 18, Math.PI, TAU);
    c.closePath();
    paint(c, red);
    box(c, -6, -108, 12, 7, dark, 2, 3);
    oval(c, 0, -48, 10, 10, dark, 3);
    line(c, [-11, -74, -11, -22], "#ff8b7c", 5);
  }

  function cat(c, phase) {
    var t = phase || 0, sw = Math.sin(t * 3) * 6, or = "#ff9a26";
    c.beginPath();
    c.moveTo(-22, -13);
    c.bezierCurveTo(-48, -10, -40, -40, -37 + sw, -62);
    c.strokeStyle = INK;
    c.lineWidth = 13;
    c.stroke();
    c.strokeStyle = or;
    c.lineWidth = 7;
    c.stroke();
    oval(c, -8, -24, 24, 21, or, 3);
    line(c, [-22, -38, -16, -29], "#c8620f", 4);
    line(c, [-10, -44, -8, -34], "#c8620f", 4);
    box(c, -3, -18, 12, 16, or, 6, 3);
    box(c, 17, -18, 12, 16, or, 6, 3);
    poly(c, [-4, -60, -2, -87, 17, -73], or, 3);
    poly(c, [21, -73, 41, -87, 42, -60], or, 3);
    poly(c, [1, -67, 2, -79, 11, -72], "#ff8fa0", 0);
    poly(c, [28, -72, 37, -79, 37, -67], "#ff8fa0", 0);
    oval(c, 19, -53, 25, 23, or, 3);
    line(c, [19, -74, 19, -66], "#c8620f", 4);
    oval(c, 19, -43, 11, 8, "#ffe6c2", 0);
    var blink = mod(t / 3.7) > 0.95;
    [9, 29].forEach(function (x) {
      if (blink) line(c, [x - 5, -56, x + 5, -56], INK, 2.5);
      else {
        oval(c, x, -56, 6, 7, "#b6f05a", 2);
        oval(c, x, -56, 2, 5.5, INK, 0);
      }
    });
    poly(c, [16, -47, 22, -47, 19, -43], "#d9486a", 1.5);
    line(c, [14, -39, 19, -42, 24, -39], INK, 2);
    [-1, 1].forEach(function (d) {
      line(c, [19 + d * 9, -44, 19 + d * 28, -48], "#fff4e0", 1.5);
      line(c, [19 + d * 9, -41, 19 + d * 28, -38], "#fff4e0", 1.5);
    });
  }

  function ladder(c, h) {
    if (!(h > 0)) return;
    for (var y = -18; y > -h + 8; y -= 24) box(c, -27, y - 3.5, 54, 7, "#c5ccdc", 2, 2.5);
    [-33, 23].forEach(function (x) {
      box(c, x + 1, -h + 1, 9, Math.max(0, h - 2), "#e3e8f4", Math.min(3, h / 4), 2);
    });
  }

  function mapstrip(c, mill, progress, phase) {
    var t = phase != null ? phase : performance.now() / 1000, i;
    box(c, 2, 2, 1036, 296, "#1f3a44", 16);
    // houses and trees
    [[190, 120], [280, 125], [370, 115], [190, 215], [300, 225], [420, 210], [630, 40], [720, 55], [815, 38],
     [920, 60], [630, 225], [730, 235], [950, 235], [420, 16]].forEach(function (p, n) {
      var hh = p[1] < 30 ? 28 : 40;
      box(c, p[0], p[1], 56, hh, n % 2 ? "#6c6f96" : "#85678a", 4, 3);
      line(c, [p[0] + 5, p[1] + hh / 2, p[0] + 51, p[1] + hh / 2], "#3f3f62", 3);
      box(c, p[0] + 10, p[1] + hh - 13, 8, 7, "#ffd66b", 0, 0);
    });
    [[120, 185], [130, 250], [480, 150], [600, 110], [990, 50], [850, 250], [260, 30]].forEach(function (p) {
      oval(c, p[0], p[1], 17, 17, "#2f7a58", 3);
      oval(c, p[0] - 4, p[1] - 5, 6, 6, "#4aa374", 0);
    });
    var streets = [[40, 70, 540, 70], [540, 22, 540, 278], [540, 170, 1015, 170]];
    streets.forEach(function (s) { line(c, s, INK, 40); });
    streets.forEach(function (s, n) { line(c, s, mill && n === 2 ? "#ffb52e" : "#777d96", 32); });
    c.setLineDash([12, 14]);
    streets.forEach(function (s) { line(c, s, "#c9cde0", 2); });
    c.setLineDash([]);
    label(c, "Oak St", 330, 70, 24, "#ffffff");
    label(c, "Mill St", 690, 170, 24, "#ffffff");
    c.save();
    c.translate(540, 228);
    c.rotate(-Math.PI / 2);
    label(c, "River St", 0, 0, 22, "#ffffff", 95);
    c.restore();
    // station icon
    box(c, 48, 55, 64, 45, "#d9292f", 4, 3);
    poly(c, [42, 57, 80, 33, 118, 57], "#8a1f34", 3);
    box(c, 56, 70, 20, 30, "#e8ebf5", 2, 2);
    box(c, 84, 70, 20, 30, "#e8ebf5", 2, 2);
    label(c, "FIRE STATION", 85, 118, 19, "#fff3c4", 150);
    // bakery icon
    box(c, 828, 150, 64, 48, "#e6a56b", 4, 3);
    box(c, 823, 143, 74, 14, "#7d6a86", 3, 3);
    box(c, 836, 170, 18, 16, "#ffe39a", 2, 2);
    box(c, 866, 170, 16, 28, "#3f7a6a", 2, 2);
    label(c, "BAKERY", 860, 216, 20, "#ffe7a8", 110);
    if (mill) {
      var k = 0.5 + 0.5 * Math.sin(t * 7);
      oval(c, 860, 112, 26 + 10 * k, 26 + 10 * k, "rgba(255,80,30," + (0.25 + 0.3 * k) + ")", 0);
      c.save();
      c.translate(860, 136);
      c.scale(1 + 0.2 * k, 1 + 0.2 * k);
      c.beginPath();
      c.moveTo(0, 0);
      c.bezierCurveTo(-30, -2, -23, -30, -12, -40);
      c.quadraticCurveTo(-11, -28, -6, -25);
      c.quadraticCurveTo(-8, -43, 5, -54);
      c.bezierCurveTo(5, -36, 25, -31, 20, -15);
      c.quadraticCurveTo(17, 0, 0, 0);
      c.closePath();
      paint(c, "#ff4a1f", 3);
      oval(c, 1, -12, 8, 11, "#ffe14a", 0);
      c.restore();
    }
    if (progress != null) {
      var p = Math.max(0, Math.min(1, progress));
      var lead = 55 + p * (460 + 100 + 265 - 55);
      for (i = 1; i >= 0; i--) {
        var d = lead - i * 55, x, y, a = 0;
        if (d <= 460) { x = 80 + d; y = 70; }
        else if (d <= 560) { x = 540; y = 70 + d - 460; a = Math.PI / 2; }
        else { x = 540 + d - 560; y = 170; }
        c.save();
        c.translate(x, y);
        c.rotate(a);
        box(c, -23, -12, 46, 24, "#f0272f", 4, 3);
        box(c, 8, -9, 11, 18, "#9fdcff", 2, 2);
        line(c, [-18, -5, 2, -5], "#e8ebf5", 3);
        line(c, [-18, 5, 2, 5], "#e8ebf5", 3);
        oval(c, 3, 0, 4, 4, Math.floor(t * 6 + i) % 2 ? "#58a8ff" : "#ffe14a", 1.5);
        c.restore();
      }
    }
  }

  window.THINGS = {
    station: wrap(station),
    truck: wrap(truck),
    firefighter: wrap(firefighter),
    pole: wrap(pole),
    lamp: wrap(lamp),
    bakery: wrap(bakery),
    fire: wrap(fire),
    hydrant: wrap(hydrant),
    cat: wrap(cat),
    ladder: wrap(ladder),
    mapstrip: wrap(mapstrip)
  };
})();