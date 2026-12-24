var KINDS_X = (typeof KINDS !== "undefined") ? KINDS : (window.KINDS = window.KINDS || {});
(function () {
  var INK = "#1e2c45", PAPER = "#fbf6e9", VOICE = "#ffd83d";
  var cache = {};
  function P(d) { return cache[d] || (cache[d] = new Path2D(d)); }
  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function rgb(h) { return [1, 3, 5].map(function (i) { return parseInt(h.substr(i, 2), 16); }); }
  function mix(a, b, t) {
    if (!a || a.charAt(0) !== "#" || a.length !== 7) return a;
    var x = rgb(a), y = rgb(b);
    return "#" + x.map(function (v, i) { return ("0" + Math.round(v + (y[i] - v) * t).toString(16)).slice(-2); }).join("");
  }
  function greyed(c, g) {
    if (!g || !c || c.length !== 7) return c;
    var v = rgb(c), l = Math.round(v[0] * 0.3 + v[1] * 0.6 + v[2] * 0.1), h = ("0" + l.toString(16)).slice(-2);
    return mix(c, mix("#" + h + h + h, "#8a96a8", 0.4), g);
  }
  function rnd(i) { var x = Math.sin(i * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); }
  function drawingOf(kit, id) { return kit.assets && kit.assets.drawings && kit.assets.drawings[id]; }
  function partsOf(d, form) {
    if (!d || !d.forms) return null;
    return d.forms[form] || d.forms[Object.keys(d.forms)[0]];
  }
  function dot(ctx, x, y, r, fill, lw) {
    ctx.beginPath(); ctx.arc(x, y, Math.max(0, r), 0, Math.PI * 2);
    if (fill) { ctx.fillStyle = fill; ctx.fill(); }
    if (lw) { ctx.lineWidth = lw; ctx.strokeStyle = INK; ctx.stroke(); }
  }
  function stroke(ctx, pts, color, lw) {
    ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]);
    for (var i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]);
    ctx.lineCap = "round"; ctx.lineJoin = "round"; ctx.strokeStyle = color; ctx.lineWidth = lw; ctx.stroke();
  }

  var FACES = {
    calm: [1, 0, "smile"], happy: [1, -0.15, "grin"], proud: [0.55, -0.2, "grin"], worried: [1, 0.35, "wavy"],
    tired: [0.45, 0.2, "flat"], asleep: [0, 0, "flat"], surprised: [1.2, -0.3, "o"], afraid: [1.2, 0.4, "o"],
    "in pain": [0, 0.45, "wavy"], sad: [0.8, 0.4, "frown"], sly: [0.55, -0.35, "smile"], angry: [0.8, -0.45, "frown"]
  };
  function face(ctx, x, y, w, p) {
    var f = FACES[p.mood] || FACES.calm, open = f[0];
    if (((p.clock + p.phase) % 3.1) < 0.13) open = 0;
    var lw = Math.max(3, w * 0.035), er = w * 0.14;
    [-1, 1].forEach(function (s) {
      var ex = x + s * w * 0.23;
      if (open < 0.1) stroke(ctx, [[ex - er, y], [ex, y + er * 0.45], [ex + er, y]], INK, lw);
      else {
        ctx.save(); ctx.translate(ex, y); ctx.scale(1, Math.min(1.15, open));
        dot(ctx, 0, 0, er, "#ffffff", lw * 0.8);
        dot(ctx, p.gx * er * 0.4, p.gy * er * 0.4, er * 0.52, INK);
        ctx.restore();
      }
      stroke(ctx, [[ex - s * er, y - er * 1.55 - f[1] * er], [ex + s * er, y - er * 1.55 + f[1] * er * 0.5]], INK, lw);
      ctx.save(); ctx.globalAlpha *= 0.35; dot(ctx, x + s * w * 0.38, y + w * 0.2, w * 0.08, "#e8707a"); ctx.restore();
    });
    var my = y + w * 0.27, m = w * 0.13;
    ctx.beginPath(); ctx.lineWidth = lw; ctx.strokeStyle = INK; ctx.lineCap = "round";
    if (f[2] === "smile") { ctx.moveTo(x - m, my); ctx.quadraticCurveTo(x, my + m, x + m, my); ctx.stroke(); }
    else if (f[2] === "grin") { ctx.moveTo(x - m * 1.2, my); ctx.quadraticCurveTo(x, my + m * 2.2, x + m * 1.2, my); ctx.closePath(); ctx.fillStyle = "#7a2f3d"; ctx.fill(); ctx.stroke(); }
    else if (f[2] === "o") { dot(ctx, x, my + m * 0.3, m * 0.65, "#7a2f3d", lw); }
    else if (f[2] === "frown") { ctx.moveTo(x - m, my + m * 0.6); ctx.quadraticCurveTo(x, my - m * 0.5, x + m, my + m * 0.6); ctx.stroke(); }
    else if (f[2] === "wavy") stroke(ctx, [[x - m, my + 4], [x - m * 0.4, my - 3], [x + m * 0.3, my + 5], [x + m, my - 2]], INK, lw);
    else stroke(ctx, [[x - m * 0.7, my], [x + m * 0.7, my]], INK, lw);
  }

  function dims(kit, art) { var d = drawingOf(kit, art); return d && d.size ? d.size : [400, 400]; }

  KINDS_X.xbeing = {
    draw: function (ctx, p, kit) {
      var d = drawingOf(kit, p.art), size = dims(kit, p.art), k = p.h / size[1];
      var parts = partsOf(d, p.form) || partsOf(d, p.mood);
      var foot = (d && d.foot) || [size[0] / 2, size[1]];
      var live = 1 - p.stiff, c = p.clock * 2.6 + p.phase * 2;
      var main = "#d9b98a";
      if (parts) for (var j = 0; j < parts.length; j++) if (parts[j].fill) { main = parts[j].fill; break; }
      var x = p.x + Math.sin(p.clock * 38) * p.wig * 10, y = p.y;
      ctx.save();
      ctx.translate(x, y);
      ctx.rotate((p.tilt + Math.sin(c) * 1.6 * live) * Math.PI / 180);
      ctx.scale(p.sx * (1 - 0.014 * Math.sin(c * 1.4) * live), p.sy * (1 + 0.022 * Math.sin(c * 1.4) * live));
      ctx.lineJoin = "round"; ctx.lineCap = "round";
      ctx.save(); ctx.scale(k, k); ctx.translate(-foot[0], -foot[1]);
      if (parts) parts.forEach(function (q) {
        var path = P(q.d);
        if (q.fill) { ctx.fillStyle = greyed(q.fill, p.grey); ctx.fill(path); }
        if (q.line) { ctx.strokeStyle = INK; ctx.lineWidth = clamp((q.lw || 0) * k || 6, 3, 10) / k; ctx.stroke(path); }
      });
      ctx.restore();
      if (!parts) {
        ctx.beginPath(); ctx.ellipse(0, -p.h / 2, p.h * 0.45, p.h / 2, 0, 0, Math.PI * 2);
        ctx.fillStyle = greyed(main, p.grey); ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = 6; ctx.stroke();
      }
      function at(q) { return [(q[0] - foot[0]) * k, (q[1] - foot[1]) * k]; }
      if (p.arms > 0.05) {
        var hands = (d && d.hands) || [[size[0] * 0.12, size[1] * 0.6], [size[0] * 0.88, size[1] * 0.6]];
        hands.forEach(function (q, i) {
          var a = at(q), v = i ? p.armR : p.armL;
          var b = [a[0] + v[0] * p.h * p.arms, a[1] + v[1] * p.h * p.arms + Math.sin(c * 1.7) * 6 * live];
          var w = clamp(p.h * 0.035, 8, 24);
          stroke(ctx, [a, b], INK, w + 10); stroke(ctx, [a, b], greyed(main, p.grey), w);
          dot(ctx, b[0], b[1], w * 0.95, greyed(main, p.grey), 5);
        });
      }
      var fc = d && d.face ? d.face : [size[0] / 2, size[1] * 0.45, size[0] * 0.5];
      var fp = at(fc);
      face(ctx, fp[0], fp[1], fc[2] * k, p);
      if (p.mood === "asleep") {
        var z = (p.clock * 0.7 + p.phase) % 1, zx = fp[0] + fc[2] * k * 0.5 + z * 20, zy = fp[1] - fc[2] * k * 0.4 - z * 50, s = 8 + z * 12;
        stroke(ctx, [[zx, zy], [zx + s, zy], [zx, zy + s], [zx + s, zy + s]], PAPER, 6);
      }
      ctx.restore();
    },
    box: function (p) { var w = p.h * (p.ratio || 1) * p.sx; return [p.x - w / 2, p.y - p.h * p.sy, p.x + w / 2, p.y]; }
  };

  var SORTS = { well: ["#bbdae2", "#41a058"], cold: ["#689fd2", "#e9f3fc"], hot: ["#e9a06a", "#d9b98a"], rest: ["#333e6f", "#27305a"] };
  function paintPlace(ctx, p, kit, sort) {
    var s = SORTS[sort] || SORTS.well, parts = partsOf(drawingOf(kit, p.art));
    ctx.fillStyle = s[0]; ctx.fillRect(0, 0, kit.W, kit.H);
    if (parts) {
      ctx.save(); ctx.translate(0, -110);
      parts.forEach(function (q, i) {
        if (!q.fill) return;
        var t = sort === "well" ? 0 : sort === "rest" ? 0.7 : 0.6;
        ctx.fillStyle = mix(q.fill, i === 0 ? s[0] : mix(s[0], s[1], i / parts.length), t);
        ctx.fill(P(q.d));
      });
      ctx.restore();
      ctx.fillStyle = mix("#8a6244", s[0], sort === "well" ? 0 : 0.45); ctx.fillRect(0, 1805, kit.W, 115);
    } else {
      ctx.fillStyle = mix(s[0], "#ffffff", 0.25);
      for (var i = 0; i < 4; i++) dot(ctx, 120 + i * 300, 1340, 190 + 60 * rnd(i), ctx.fillStyle);
      ctx.fillStyle = s[1]; ctx.fillRect(0, 1310, kit.W, 100);
      ctx.fillStyle = mix("#8a6244", s[0], sort === "well" ? 0 : 0.45); ctx.fillRect(0, 1400, kit.W, 520);
    }
    var t = p.clock, j;
    if (sort === "well") {
      ctx.save(); ctx.globalAlpha *= 0.6;
      for (j = 0; j < 3; j++) {
        var cx = ((rnd(j) * 1300 + t * (14 + j * 5)) % 1400) - 160, cy = 190 + j * 150;
        dot(ctx, cx, cy, 46, "#ffffff"); dot(ctx, cx + 55, cy + 8, 36, "#ffffff"); dot(ctx, cx - 52, cy + 12, 30, "#ffffff");
      }
      ctx.restore();
    } else {
      for (j = 0; j < 26; j++) {
        var px = rnd(j) * 1080, speed = sort === "rest" ? 8 : 130;
        var py = (rnd(j + 40) * 1300 + t * speed * (sort === "hot" ? -1 : 1)) % 1300;
        if (py < 0) py += 1300;
        dot(ctx, px, py, sort === "rest" ? 3 + 2 * Math.abs(Math.sin(t * 2 + j)) : 7, sort === "hot" ? "#fbe3b0" : "#ffffff");
      }
    }
  }
  function ground(ctx, p) {
    for (var i = 0; i < 16; i++) dot(ctx, rnd(i + 3) * 1080, 1560 + rnd(i + 70) * 320, 10 + rnd(i) * 20, "#b39a7e", 4);
    var x = 540 + Math.sin(p.clock * 0.35) * 320, pts = [];
    for (var j = 0; j < 7; j++) pts.push([x + j * 18, 1700 + Math.sin(p.clock * 5 + j) * 8]);
    stroke(ctx, pts, INK, 34); stroke(ctx, pts, "#e79a93", 24);
    dot(ctx, pts[6][0], pts[6][1] - 6, 6, "#ffffff", 3); dot(ctx, pts[6][0] + 1, pts[6][1] - 6, 2.5, INK);
  }
  KINDS_X.xplace = {
    draw: function (ctx, p, kit) {
      if (p.mix < 1) paintPlace(ctx, p, kit, p.from);
      ctx.save();
      if (p.mix < 1) {
        if (p.sweep) {
          var edge = p.mix * 1300 - 100;
          ctx.beginPath(); ctx.moveTo(-10, -10);
          for (var y = -10; y <= 1930; y += 97) ctx.lineTo(edge + 70 * Math.sin(y / 110), y);
          ctx.lineTo(-10, 1930); ctx.closePath(); ctx.clip();
        } else ctx.globalAlpha *= p.mix;
      }
      paintPlace(ctx, p, kit, p.to);
      ctx.restore();
      ground(ctx, p);
    },
    box: function (p, kit) { return [0, 0, 1080, 1920]; }
  };
  KINDS_X.xwin = {
    draw: function (ctx, p, kit) {
      ctx.save(); ctx.beginPath(); ctx.arc(p.x, p.y, Math.max(1, p.r), 0, Math.PI * 2); ctx.clip();
      var base = "#236469";
      if (p.sort === "hot") base = mix(base, "#e9a06a", 0.55);
      else if (p.sort === "cold") base = mix(base, "#689fd2", 0.6);
      else if (p.sort === "rest") base = mix(base, "#333e6f", 0.65);
      ctx.fillStyle = base; ctx.fillRect(0, 0, 1080, 1920);
      var parts = partsOf(drawingOf(kit, p.art));
      if (parts) parts.forEach(function (q) { if (q.fill) { ctx.fillStyle = p.sort === "well" ? q.fill : mix(q.fill, base, 0.45); ctx.fill(P(q.d)); } });
      ctx.globalAlpha *= 0.22;
      for (var i = 0; i < 34; i++) dot(ctx, rnd(i) * 1080 + Math.sin(p.clock + i) * 18, (rnd(i + 9) * 1920 + p.clock * 22) % 1920, 8 + rnd(i + 5) * 26, PAPER);
      ctx.restore();
      ctx.beginPath(); ctx.arc(p.x, p.y, Math.max(1, p.r), 0, Math.PI * 2);
      ctx.lineWidth = 22; ctx.strokeStyle = "#ffffff"; ctx.stroke();
    },
    box: function (p) { return [p.x - p.r, p.y - p.r, p.x + p.r, p.y + p.r]; }
  };
  KINDS_X.xgrain = {
    draw: function (ctx) {
      ctx.save(); ctx.globalAlpha *= 0.07;
      for (var i = 0; i < 900; i++) { ctx.fillStyle = i % 2 ? "#ffffff" : INK; ctx.fillRect(rnd(i) * 1080, rnd(i + 999) * 1920, 3, 3); }
      ctx.restore();
    },
    box: function () { return [0, 0, 1080, 1920]; }
  };
  KINDS_X.xflow = {
    draw: function (ctx, p) {
      var a = [p.x, p.y], b = [p.x2, p.y2], mx = (a[0] + b[0]) / 2 - (b[1] - a[1]) * 0.18, my = (a[1] + b[1]) / 2 + (b[0] - a[0]) * 0.18;
      function at(u) { var v = 1 - u; return [v * v * a[0] + 2 * v * u * mx + u * u * b[0], v * v * a[1] + 2 * v * u * my + u * u * b[1]]; }
      var pts = [];
      for (var i = 0; i <= 30; i++) pts.push(at(i / 30 * p.part));
      if (p.line && p.part > 0.01) { stroke(ctx, pts, INK, 22); stroke(ctx, pts, PAPER, 10); }
      for (var j = 0; j < p.n; j++) {
        var u = (j / p.n + p.clock * 0.55) % 1;
        if (u <= p.part) { var q = at(u); dot(ctx, q[0], q[1], p.br, p.color, 5); }
      }
    },
    box: function (p) { return [Math.min(p.x, p.x2), Math.min(p.y, p.y2), Math.max(p.x, p.x2), Math.max(p.y, p.y2)]; }
  };
  KINDS_X.xlinks = {
    draw: function (ctx, p) {
      var n = p.pts.length, count = p.closed ? n : n - 1;
      for (var i = 0; i < count; i++) {
        var a = p.pts[i], b = p.pts[(i + 1) % n], w = Math.sin(p.clock * 4 + i) * 22 * (1 - p.stiff);
        var m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + w];
        if (p.gap > 0.02 && i === Math.floor(count / 2)) {
          var u = 0.5 - p.gap * 0.35;
          stroke(ctx, [a, [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + 40 * p.gap]], INK, 24);
          stroke(ctx, [b, [b[0] + (a[0] - b[0]) * u, b[1] + (a[1] - b[1]) * u + 40 * p.gap]], INK, 24);
        } else { stroke(ctx, [a, m, b], INK, 24); stroke(ctx, [a, m, b], p.color, 13); dot(ctx, m[0], m[1], 17, p.color, 5); }
      }
    },
    box: function () { return [0, 300, 1080, 1100]; }
  };
  KINDS_X.xhand = {
    draw: function (ctx, p) {
      var x = p.x, y = p.y + Math.sin(p.clock * 6) * 4, skin = "#f2bd95";
      stroke(ctx, [[x + 60, y], [x + 900, y + 120]], INK, 130); stroke(ctx, [[x + 60, y], [x + 900, y + 120]], skin, 116);
      stroke(ctx, [[x + 170, y + 15], [x + 900, y + 120]], "#4b78b5", 122);
      dot(ctx, x + 70, y, 76, skin, 7);
      [[-35, -35], [-55, 5], [-35, 45]].forEach(function (f) {
        stroke(ctx, [[x + 55, y + f[1]], [x + f[0], y + f[1]]], INK, 46); stroke(ctx, [[x + 55, y + f[1]], [x + f[0], y + f[1]]], skin, 33);
      });
      if (p.piece > 0.05) dot(ctx, x - 40, y + 5, 58 * p.piece, p.color, 6);
    },
    box: function (p) { return [p.x - 60, p.y - 90, p.x + 900, p.y + 180]; }
  };

  /* ---------- reading the call ---------- */
  function facts(kit) { return kit.facts || []; }
  function fact(kit, id) { return facts(kit).filter(function (f) { return f[0] === id; })[0]; }
  function role(kit, id) { var f = fact(kit, id); return f ? f[2] : ""; }
  function isBeing(kit, id) { return (!!fact(kit, id) || !!drawingOf(kit, id)) && role(kit, id) !== "place"; }
  function hero(kit) {
    var h = kit.head && kit.head.hero;
    if (h && isBeing(kit, h)) return h;
    var f = facts(kit).filter(function (r) { return r[2] !== "place"; })[0];
    return f ? f[0] : "hero";
  }
  function targets(kit, call) {
    var list = String(call.target || "").split(/[,;+]/).map(function (s) { return s.trim(); }).filter(function (s) { return isBeing(kit, s); });
    if (!list.length) { kit.fault("call " + call.n + ": no known being in the target, the hero is shown instead"); list = [hero(kit)]; }
    return list;
  }
  function places(kit) {
    var all = facts(kit).filter(function (f) { return f[2] === "place"; });
    var inner = all.filter(function (f) { return /inner|inside/i.test(f[0] + " " + f[1]); })[0];
    var main = all.filter(function (f) { return f !== inner; })[0];
    return { main: main ? main[0] : "", inner: inner ? inner[0] : "" };
  }
  function S(call) { return call.settings || {}; }
  function says(call, re) { return re.test(String(S(call).act || "") + " " + String(call.idea || "")); }
  function overlay(c) { return c.name === "Sign" || c.name === "Hand"; }
  function timing(kit, call) {
    var t = call.first === 0 ? 0 : Math.max(0, call.t0 - (overlay(call) ? 0 : 0.15));
    var end = kit.length;
    (kit.calls || []).forEach(function (c) {
      if (c.n !== call.n && !overlay(c) && c.t0 - 0.15 > t + 0.2) end = Math.min(end, c.t0 - 0.15);
    });
    var w = S(call).act_word; if (w === undefined || w === null) w = call.last;
    var act = clamp(kit.t(w), t + 0.5, Math.max(t + 0.3, end - 0.4));
    return { t: t, act: act, end: end, d: clamp(end - act - 0.03, 0.2, 0.5) };
  }

  /* ---------- the stage ---------- */
  function live(kit, id, at) { kit.to(id, { clock: kit.length }, at + 0.01, Math.max(0.1, kit.length - at - 0.01), "linear"); }
  function size(kit, art, maxW, maxH) { var s = dims(kit, art); return Math.min(maxH, maxW * s[1] / s[0]); }
  function harmed(mood) { return /pain|sick|dead|ill/.test(mood || "") ? 0.55 : 0; }
  function put(kit, key, art, o, t) {
    var s = dims(kit, art);
    var p = { art: art, ratio: s[0] / s[1], x: o.x, y: o.y, h: o.h, mood: o.mood || "calm", z: o.z || 20, gx: o.gx || 0, gy: 0, grey: harmed(o.mood), sx: 1, sy: 1, tilt: 0, arms: 0, wig: 0, stiff: 0, form: "" };
    var d = drawingOf(kit, art);
    if (d && d.forms) p.form = d.forms[o.mood] ? o.mood : Object.keys(d.forms)[0];
    if (kit.has(key)) {
      var was = kit.get(key), dist = Math.abs(was.x - p.x) + Math.abs(was.y - p.y) + Math.abs(was.h - p.h);
      delete p.z;
      kit.to(key, p, t, clamp(dist / 900, 0.4, 0.7));
    } else {
      p.armL = [-0.18, -0.1]; p.armR = [0.18, -0.1];
      p.clock = t; p.phase = rnd(key.length * 7 + key.charCodeAt(key.length - 1)) * 3;
      kit.add(key, "xbeing", p, t, { how: o.how || "pop", dur: 0.3 });
      live(kit, key, t);
    }
    return key;
  }
  function clear(kit, t, keep) {
    ["b_", "c_", "x_"].forEach(function (pre) {
      kit.ids(pre).forEach(function (id) { if (!keep || keep.indexOf(id) < 0) kit.remove(id, t, 0.25); });
    });
  }
  function closeInner(kit, t) { if (kit.has("win")) kit.remove("win", t, 0.35); }
  function openInner(kit, t, x, y) {
    if (kit.has("win")) return t;
    var sort = kit.has("place") ? kit.get("place").to : "well";
    kit.add("win", "xwin", { x: x || 540, y: y || 760, r: 30, z: 10, art: places(kit).inner, sort: sort, clock: t }, t, { how: "none" });
    live(kit, "win", t);
    kit.to("win", { x: 540, y: 800, r: 1500 }, t + 0.03, 0.65, "in");
    return t + 0.55;
  }
  function mood(kit, key, m, at) {
    if (!kit.has(key) || !m) return;
    kit.to(key, { mood: m, grey: harmed(m) }, at, 0.2);
  }
  function arms(kit, key, L, R, at, d) { if (kit.has(key)) kit.to(key, { arms: 1, armL: L, armR: R }, at, d || 0.3, "back"); }
  function hop(kit, key, at, d) {
    kit.to(key, { sy: 0.9, sx: 1.08 }, at, d * 0.4, "out");
    kit.to(key, { sy: 1, sx: 1 }, at + d * 0.4, d * 0.6, "back");
  }
  function labels(call, kit, T) {
    var list = (call.row && call.row.labels) || [], used = [];
    list.forEach(function (l, k) {
      var text = l[2]; if (!text) return;
      var at = clamp(kit.t(l[0]), T.t + 0.1, Math.max(T.t + 0.1, T.end - 0.5));
      var px = 58, w = kit.measure(text, px) * 1.12 + 44;
      if (w > 940) { px = Math.max(56, px * 940 / w); w = 960; }
      var x = 540, y = 250, key = "b_" + l[1];
      if (kit.has(key)) { var g = kit.get(key); x = g.x; y = g.y - g.h - 65; }
      x = clamp(x, 60 + w / 2, 1020 - w / 2); y = clamp(y, 200, 1250);
      while (used.some(function (u) { return Math.abs(u - y) < 100; })) y += 105;
      used.push(y);
      var end = Math.max(at + 0.6, T.end);
      var r = "lab_r" + call.n + "_" + k, tx = "lab_t" + call.n + "_" + k;
      kit.add(r, "rect", { x: x - w / 2, y: y - 44, w: w, h: 88, r: 22, fill: PAPER, stroke: INK, lw: 6, z: 60 }, at, { how: "fade", dur: 0.2 });
      kit.add(tx, "text", { x: x, y: y, text: text, size: px, color: INK, font: "Patrick Hand", align: "center", z: 61 }, at, { how: "fade", dur: 0.2 });
      if (end < kit.length - 0.05) { kit.remove(r, end - 0.14, 0.12); kit.remove(tx, end - 0.14, 0.12); }
    });
  }
  function piece(name, fn) {
    PIECES[name] = function (call, kit) { var T = timing(kit, call); fn(call, kit, T, targets(kit, call), S(call)); labels(call, kit, T); };
  }

  /* ---------- always ---------- */
  PIECES.always = PIECES.always || [];
  PIECES.always.push(function (kit) {
    kit.add("place", "xplace", { art: places(kit).main, from: "well", to: "well", mix: 1, sweep: 0, clock: 0, z: 0 }, 0, { how: "none" });
    live(kit, "place", 0);
    kit.add("grain", "xgrain", { z: 90 }, 0, { how: "none" });
    var words = kit.words || [], groups = [], g = [], size0 = 58;
    function width(list, px) { return list.reduce(function (a, w) { return a + kit.measure(w.w, px) * 1.1; }, 0) + (list.length - 1) * px * 0.36; }
    words.forEach(function (w, i) {
      if (g.length && width(g.concat([w]), size0) > 940) { groups.push(g); g = []; }
      g.push(w);
      var next = words[i + 1];
      if (!next || g.length >= 4 || (g.length >= 2 && (/[.,!?;:]$/.test(w.w) || next.s - w.e > 0.2)) || /[.!?]$/.test(w.w)) { groups.push(g); g = []; }
    });
    var starts = groups.map(function (gr, k) {
      if (k === 0) return Math.max(0, gr[0].s - 0.3);
      var prev = groups[k - 1][groups[k - 1].length - 1];
      return Math.max(gr[0].s - 0.3, Math.min(prev.e, gr[0].s), prev.s + 0.08);
    });
    groups.forEach(function (gr, k) {
      var px = size0, total = width(gr, px);
      if (total > 960) { px = px * 960 / total; total = width(gr, px); }
      var x = 540 - total / 2, at = starts[k];
      gr.forEach(function (w, j) {
        var wd = kit.measure(w.w, px) * 1.1, id = "cap" + k + "_" + j;
        kit.add(id, "text", { x: x + wd / 2, y: 1440, text: w.w, size: px, color: "#ffffff", weight: "900", outline: INK, olw: 10, align: "center", z: 100 }, at, { how: "none" });
        kit.to(id, { color: VOICE }, Math.max(at, w.s), 0.01);
        if (j < gr.length - 1) kit.to(id, { color: "#ffffff" }, gr[j + 1].s, 0.01);
        if (k < groups.length - 1) kit.remove(id, starts[k + 1] - 0.02, 0.01);
        x += wd + px * 0.36;
      });
    });
  });

  /* ---------- pieces ---------- */
  piece("Stand", function (call, kit, T, tg, s) {
    closeInner(kit, T.t);
    var a = tg[0], key = "b_" + a, keys = [key];
    if (tg[1]) keys.push("b_" + tg[1]);
    clear(kit, T.t, keys);
    put(kit, key, a, { x: tg[1] ? 370 : 540, y: 1290, h: size(kit, a, tg[1] ? 540 : 760, 800), mood: s.mood }, T.t);
    if (tg[1]) put(kit, keys[1], tg[1], { x: 840, y: 1290, h: size(kit, tg[1], 320, 500), mood: s.other_mood, gx: -1 }, T.t);
    var at = T.act, d = T.d;
    mood(kit, key, s.mood_after, at);
    if (says(call, /\bgo(es)?\b|leave|vanish|gone/)) {
      var h = kit.get(key).h;
      kit.to(key, { x: 1500 }, at, 0.7, "in");
      kit.add("x_empty", "circle", { x: 540, y: 1290 - h / 2, r: h * 0.4, stroke: PAPER, lw: 8, dash: [24, 20], z: 15 }, at + 0.3, { how: "fade" });
      return;
    }
    if (says(call, /arrive|comes/)) { kit.to(key, { sy: 1.1 }, at, d / 2); kit.to(key, { sy: 1 }, at + d / 2, d / 2); }
    else if (says(call, /point/)) arms(kit, key, [-0.12, 0.08], [0.32, -0.18], at, d);
    else if (says(call, /wave/)) { arms(kit, key, [-0.12, 0.08], [0.2, -0.38], at, d * 0.6); arms(kit, key, [-0.12, 0.08], [0.32, -0.24], at + d * 0.6, d * 0.4); }
    else if (says(call, /shrug/)) arms(kit, key, [-0.24, -0.16], [0.24, -0.16], at, d);
    else if (says(call, /fold/)) arms(kit, key, [0.2, 0.04], [-0.2, 0.08], at, d);
    else if (says(call, /think|wonder/)) { arms(kit, key, [-0.1, 0.08], [-0.1, -0.12], at, d); kit.to(key, { tilt: -5 }, at, d); }
    else if (says(call, /reach|stretch/)) { arms(kit, key, [-0.14, -0.4], [0.14, -0.4], at, d); kit.to(key, { sy: 1.14, sx: 0.93 }, at, d, "back"); }
    else if (says(call, /cheer|joy|beam/)) { arms(kit, key, [-0.24, -0.32], [0.24, -0.32], at, d); hop(kit, key, at, d); }
    else hop(kit, key, at, d);
  });

  piece("World turn", function (call, kit, T, tg, s) {
    var sort = s.to, harm = s.harm || (kit.head && kit.head.harm);
    if (!harm) harm = (kit.calls || []).some(function (c) { return /heat|hot\b|fire|burn|oven|rush|haste/i.test(c.idea || ""); }) ? "hot" : "cold";
    if (!sort) sort = says(call, /morning|return|dawn|day\b|recover|back|well again/i) ? "well" : says(call, /night|dark|sleep|evening|dusk|wait/i) ? "rest" : says(call, /heat|hot|fire|burn|cold|freez|ice|storm|harm|trouble|sick|rush/i) ? "harm" : "";
    if (sort === "harm") sort = harm;
    var key = "b_" + tg[0];
    if (!kit.has(key)) {
      closeInner(kit, T.t); clear(kit, T.t, [key]);
      put(kit, key, tg[0], { x: 540, y: 1270, h: size(kit, tg[0], 680, 740), mood: s.mood }, T.t);
    } else mood(kit, key, s.mood, T.t);
    var at = clamp(T.act - 0.35, T.t + 0.05, T.act);
    if (sort) {
      var cur = kit.get("place").to;
      if (cur !== sort) {
        var sweep = s.how ? (s.how === "sweep" ? 1 : 0) : (sort === "rest" || cur === "rest" ? 0 : 1);
        kit.to("place", { from: cur, to: sort, mix: 0, sweep: sweep }, at, 0.01);
        kit.to("place", { mix: 1 }, at + 0.02, 0.6, "linear");
        if (kit.has("win")) kit.to("win", { sort: sort }, at, 0.5);
      }
    }
    mood(kit, key, s.mood_after, T.act);
    hop(kit, key, T.act, T.d);
    if (sort === "cold" || sort === "hot") kit.to(key, { grey: 0.45 }, T.act + 0.21, 0.3);
  });

  piece("Sign", function (call, kit, T, tg, s) {
    var a = (kit.head && isBeing(kit, kit.head.sign)) ? kit.head.sign : tg[0], key = "b_" + a, h0 = hero(kit), hk = "b_" + h0;
    if (hk !== key && kit.has(hk)) {
      var g = kit.get(hk), h = Math.min(g.h, size(kit, h0, 540, 800));
      kit.to(hk, { x: 380, h: h, gx: 1 }, T.t, 0.5);
    }
    var sh = size(kit, a, 300, 640), was = kit.has(key);
    put(kit, key, a, { x: 850, y: 1290, h: sh, z: 19 }, T.t);
    var at = was ? T.act : Math.max(T.t + 0.35, T.act), d = T.d;
    if (says(call, /toppl|falls? over|fall|knock/)) {
      kit.to(key, { tilt: -82, x: 960, mood: "surprised" }, at, Math.max(0.35, d), "in");
    } else if (says(call, /sink|lower|drop/)) kit.to(key, { y: 1290 + sh * 0.45 }, at, 0.6);
    else if (says(call, /rise|grows|higher/)) kit.to(key, { sy: 1.2 }, at, d, "back");
    else hop(kit, key, at, d);
    mood(kit, "b_" + tg[0], s.mood_after, at);
  });

  piece("Hand", function (call, kit, T, tg, s) {
    var key = "b_" + tg[0];
    if (!kit.has(key)) { closeInner(kit, T.t); clear(kit, T.t); put(kit, key, tg[0], { x: 450, y: 1280, h: size(kit, tg[0], 640, 740), mood: s.mood }, T.t); }
    var g = kit.get(key), w = g.h * g.ratio, x = clamp(g.x + w * 0.3, 200, 880), y = clamp(g.y - g.h * 0.55, 350, 1150);
    var parts = partsOf(drawingOf(kit, tg[0]), g.form), color = PAPER;
    if (parts) parts.some(function (q) { if (q.fill) { color = q.fill; return true; } return false; });
    var come = Math.max(T.t, T.act - 0.6), id = "x_hand" + call.n;
    kit.add(id, "xhand", { x: 1250, y: y, piece: 0, color: color, clock: come, z: 40 }, come, { how: "none" });
    live(kit, id, come);
    var at = come + 0.6;
    kit.to(id, { x: x }, come + 0.02, 0.56, "out");
    mood(kit, key, s.mood_after, at);
    if (says(call, /tear|pull|take|pluck|pick/)) {
      kit.to(id, { piece: 1 }, at, 0.1);
      kit.to(key, { sx: 1.1 }, at, 0.15); kit.to(key, { sx: 1 }, at + 0.15, 0.25, "back");
      kit.to(id, { x: x + 230, y: y - 100 }, at + 0.05, 0.45, "out");
    } else {
      if (says(call, /give|feed|offer/)) kit.to(id, { piece: 1 }, come + 0.03, 0.05);
      kit.to(key, { sy: 0.9, sx: 1.07 }, at, 0.15); kit.to(key, { sy: 1, sx: 1 }, at + 0.15, 0.25, "back");
      if (says(call, /give|feed|offer/)) kit.to(id, { piece: 0 }, at, 0.2);
      kit.to(id, { x: x + 90 }, at + 0.15, 0.15); kit.to(id, { x: x }, at + 0.3, 0.15);
      if (T.end - at > 1.2) kit.to(id, { x: 1250 }, at + 0.7, 0.45, "in");
    }
  });

  piece("Beside others", function (call, kit, T, tg, s) {
    closeInner(kit, T.t);
    var list = tg.slice(0, 4), h0 = hero(kit);
    if (list.length < 2) {
      var other = facts(kit).filter(function (f) { return f[0] !== list[0] && (f[2] === "other" || f[0] === h0); })[0];
      if (other) list.push(other[0]);
    }
    var n = list.length, xs = n === 1 ? [540] : n === 2 ? [300, 780] : n === 3 ? [200, 540, 880] : [160, 415, 665, 920];
    var w = n <= 2 ? 420 : n === 3 ? 300 : 225;
    clear(kit, T.t, list.map(function (a) { return "b_" + a; }));
    var join = s.joiner_word !== undefined ? clamp(kit.t(s.joiner_word), T.t, T.act) : T.t;
    list.forEach(function (a, i) {
      var key = put(kit, "b_" + a, a, { x: xs[i], y: 1270, h: size(kit, a, w, 600), mood: i ? s.other_mood : s.mood, gx: i ? -1 : 1 }, i === 1 ? join : T.t);
      var at = T.act + Math.min(i, 2) * 0.08;
      mood(kit, key, i ? (s.other_mood || s.mood_after) : s.mood_after, at);
      if (says(call, /strain|try|push|work|struggl/)) {
        arms(kit, key, [-0.12, -0.25], [0.12, -0.25], at, T.d);
        kit.to(key, { wig: 0.8 }, at, 0.2);
      } else hop(kit, key, at, T.d);
      if (says(call, /small|flat|shrink|weak/)) kit.to(key, { h: kit.get(key).h * 0.85 }, at, T.d);
      if (s.they === "leave" && i) kit.to(key, { x: xs[i] < 540 ? -300 : 1380 }, at, 0.7, "in");
    });
  });

  function scatter(kit, call, art, n, T, at, m) {
    var keys = [], cols = n > 6 ? 4 : 2;
    for (var i = 0; i < n; i++) {
      var row = Math.floor(i / cols), x = (i % cols + 0.5) * 1080 / cols + (row % 2 ? 40 : -40), y = 520 + row * (n > 6 ? 300 : 340);
      var key = i ? "c_" + art + "_" + i : "b_" + art;
      put(kit, key, art, { x: x, y: y, h: size(kit, art, n > 6 ? 190 : 340, 280), mood: m }, at + (i % 5) * 0.05);
      keys.push(key);
    }
    return keys;
  }

  piece("Step inside", function (call, kit, T, tg, s) {
    var a = tg[0], key = "b_" + a, ins = tg.slice(1);
    if (!ins.length) {
      var part = facts(kit).filter(function (f) { return f[0] !== a && (f[2] === "part" || f[2] === "crowd"); })[0];
      ins = [part ? part[0] : a];
    }
    var x = 540, y = 760;
    if (kit.has(key)) { var g = kit.get(key); x = g.x; y = g.y - g.h / 2; }
    else if (!kit.has("win")) { clear(kit, T.t); put(kit, key, a, { x: 540, y: 1180, h: size(kit, a, 640, 700), mood: s.mood }, T.t); }
    var t0 = kit.has("win") ? T.t : T.t + (kit.has(key) ? 0.15 : 0.35);
    var cover = openInner(kit, t0, x, y);
    clear(kit, cover - 0.05);
    var at = cover + 0.25;
    var keys = scatter(kit, call, ins[0], role(kit, ins[0]) === "crowd" ? 12 : 4, T, at, s.other_mood || s.mood);
    var act = Math.max(T.act, at + 0.45);
    keys.forEach(function (k, i) {
      hop(kit, k, act + (i % 4) * 0.07, 0.35);
      if (says(call, /trouble|shak|panic/)) kit.to(k, { wig: 1 }, act, 0.2);
    });
  });

  piece("Pull back", function (call, kit, T, tg, s) {
    var a = tg[0], one = "b_" + a, reverse = /many to one/.test(s.way || "");
    openInner(kit, T.t);
    var cols = 5, rows = 6, keys = [one], i;
    for (i = 1; i < cols * rows; i++) keys.push("c_" + a + "_" + i);
    clear(kit, T.t, keys);
    var cell = size(kit, a, 165, 150);
    var m0 = s.mood || s.other_mood;
    if (!reverse) put(kit, one, a, { x: 540, y: 960, h: size(kit, a, 560, 560), mood: m0, z: 22 }, T.t);
    for (i = 0; i < keys.length; i++) {
      var j = (i + 12) % (cols * rows), c = j % cols, r = Math.floor(j / cols);
      var pos = { x: 118 + c * 211 + (r % 2 ? 25 : -25), y: 330 + r * 185, h: cell, mood: m0 };
      put(kit, keys[i], a, pos, reverse ? T.t : T.t + 0.5 + (i % 7) * 0.07);
    }
    kit.add("x_dots", "xflow", { x: -50, y: 200, x2: 1130, y2: 1280, part: 1, line: 0, n: 90, br: 9, color: PAPER, clock: T.t, z: 16 }, T.t + 0.6, { how: "fade", dur: 0.6 });
    live(kit, "x_dots", T.t + 0.6);
    var at = Math.max(T.act, T.t + 1.0);
    if (reverse) {
      keys.slice(1).forEach(function (k) { kit.remove(k, at, 0.4); });
      kit.to(one, { x: 540, y: 960, h: size(kit, a, 560, 560), mood: s.mood_after || "surprised" }, at, 0.7);
    } else {
      mood(kit, one, s.mood_after || "happy", at); hop(kit, one, at, 0.35);
      keys.slice(1).forEach(function (k, n) { mood(kit, k, s.mood_after || "happy", at + 0.2 + (n % 6) * 0.06); });
    }
  });

  piece("Surround", function (call, kit, T, tg, s) {
    var crowd = tg.filter(function (a) { return role(kit, a) === "crowd"; })[0];
    var one = tg.filter(function (a) { return a !== crowd; })[0] || tg[0];
    var small = crowd || tg.filter(function (a) { return a !== one; })[0];
    if (!small) { var f = facts(kit).filter(function (r) { return r[2] === "crowd" && r[0] !== one; })[0]; small = f ? f[0] : one; }
    openInner(kit, T.t);
    var ok = "b_" + one, keys = [ok], i, n = 6;
    for (i = 0; i < n; i++) keys.push("c_" + small + "_s" + i);
    clear(kit, T.t, keys);
    var oh = size(kit, one, 360, 380);
    put(kit, ok, one, { x: 540, y: 760 + oh / 2, h: oh, mood: s.other_mood }, T.t);
    var spots = [[180, 480], [900, 480], [140, 860], [940, 860], [270, 1240], [810, 1240]];
    var sh = size(kit, small, 220, 230);
    spots.forEach(function (p, k) {
      put(kit, keys[k + 1], small, { x: p[0], y: p[1], h: sh, mood: s.mood, gx: p[0] < 540 ? 1 : -1 }, T.t + 0.05 * k);
    });
    var take = s.they ? s.they === "take" : says(call, /nibbl|eat|take|steal|drain|feed on|munch/);
    var start = s.start_word !== undefined ? clamp(kit.t(s.start_word), T.t + 0.3, T.act) : T.t + 0.4;
    if (s.they !== "go away") spots.forEach(function (p, k) {
      var id = "x_flow" + call.n + "_" + k, a = [p[0], p[1] - sh / 2], b = [540, 760];
      var from = take ? b : a, to = take ? a : b;
      kit.add(id, "xflow", { x: from[0], y: from[1], x2: to[0], y2: to[1], part: 0, line: 0, n: 3, br: 13, color: PAPER, clock: start, z: 25 }, start, { how: "none" });
      live(kit, id, start);
      kit.to(id, { part: 1 }, start + 0.02, 0.5);
    });
    var at = T.act, d = Math.max(0.35, T.d), c = s.one;
    if (!c) c = says(call, /swell|blow|puff|grow|bigger|inflat/) ? "swells" : says(call, /shrink|away|nibbl|eat|smaller|drain/) ? "shrinks" : says(call, /harden|stiff|set\b|firm/) ? "hardens" : says(call, /soft|melt|limp/) ? "softens" : says(call, /recover|heal/) ? "recovers" : "holds";
    if (c === "swells") kit.to(ok, { h: oh * 1.55, y: 760 + oh * 0.775 }, at, d, "back");
    else if (c === "shrinks") kit.to(ok, { h: oh * 0.45, y: 760 + oh * 0.22 }, at, d);
    else if (c === "hardens") kit.to(ok, { stiff: 1, sx: 1.06 }, at, d);
    else if (c === "softens") kit.to(ok, { sy: 0.75, sx: 1.2 }, at, d);
    else if (c === "recovers") kit.to(ok, { grey: 0 }, at, d);
    else hop(kit, ok, at, d);
    keys.slice(1).forEach(function (k, j) {
      mood(kit, k, s.mood_after, at + j * 0.03); hop(kit, k, at + j * 0.05, 0.35);
      if (s.they === "go away") kit.to(k, { x: spots[j][0] < 540 ? -200 : 1280 }, at, 0.7, "in");
    });
  });

  piece("Chain", function (call, kit, T, tg, s) {
    var a = isBeing(kit, s.cause) ? s.cause : tg[0];
    var mid = tg.filter(function (x) { return x !== a; })[0];
    openInner(kit, T.t);
    var spots = mid ? [[540, 400], [880, 630], [880, 1030], [540, 1250], [200, 1030], [200, 630]] : [[-10, 800], [265, 880], [540, 800], [815, 880], [1090, 800]];
    var keys = spots.map(function (p, i) { return i === (mid ? 0 : 2) ? "b_" + a : "c_" + a + "_c" + i; });
    if (mid) keys.push("b_" + mid);
    clear(kit, T.t, keys);
    var h = size(kit, a, mid ? 210 : 230, 250);
    if (mid) { var mh = size(kit, mid, 370, 420); put(kit, "b_" + mid, mid, { x: 540, y: 820 + mh / 2, h: mh, mood: s.other_mood }, T.t); }
    spots.forEach(function (p, i) { put(kit, keys[i], a, { x: p[0], y: p[1], h: h, mood: s.mood }, T.t + 0.05 * i); });
    var breaks = says(call, /break|snap|let go|loses/), joins = says(call, /join|link|hold hands|connect/);
    var id = "x_links" + call.n;
    var pts = spots.map(function (p) { return [p[0], p[1] - h * 0.4]; });
    var parts = partsOf(drawingOf(kit, a)), color = PAPER;
    if (parts) parts.some(function (q) { if (q.fill) { color = q.fill; return true; } return false; });
    var at = T.act, d = Math.max(0.3, T.d);
    kit.add(id, "xlinks", { pts: pts, closed: mid ? 1 : 0, gap: 0, stiff: 0, color: color, clock: T.t, z: 18 }, joins ? Math.max(T.t + 0.4, at - 0.1) : T.t + 0.3, { how: "fade", dur: 0.3 });
    live(kit, id, joins ? Math.max(T.t + 0.4, at - 0.1) : T.t + 0.3);
    keys.slice(0, spots.length).forEach(function (k, i) {
      mood(kit, k, s.mood_after, at + i * 0.03);
      if (says(call, /stiff|set\b|firm|keep|hard|stop/)) kit.to(k, { stiff: 1, sy: 1.05 }, at, d, "back");
      else if (says(call, /run|march|move|flow/)) kit.to(k, { x: spots[i][0] + 90 }, at, Math.max(0.6, T.end - at - 0.05), "linear");
      else hop(kit, k, at + i * 0.05, 0.35);
      if (says(call, /thin|pale|fade/)) kit.to(k, { grey: 0.6, sx: 0.7 }, at, d);
    });
    if (says(call, /stiff|set\b|firm|keep|hard/)) kit.to(id, { stiff: 1 }, at, d);
    if (breaks) kit.to(id, { gap: 1 }, at, d);
    if (says(call, /loose|relax/)) kit.to(id, { gap: 0.4 }, at, d);
    if (mid) mood(kit, "b_" + mid, s.other_mood, at);
  });

  piece("Route", function (call, kit, T, tg, s) {
    closeInner(kit, T.t);
    var a = isBeing(kit, s.from_part) ? s.from_part : tg[0];
    var b = isBeing(kit, s.to_part) ? s.to_part : tg[1];
    var ak = "b_" + a, bk = b && b !== a ? "b_" + b : null;
    clear(kit, T.t, bk ? [ak, bk] : [ak]);
    var ah = size(kit, a, bk ? 410 : 600, bk ? 420 : 640), bh = bk ? size(kit, b, 370, 380) : 0;
    put(kit, ak, a, { x: bk ? 290 : 540, y: bk ? 1260 : 1180, h: ah, mood: s.mood, gx: 1 }, T.t);
    if (bk) put(kit, bk, b, { x: 780, y: 660, h: bh, mood: s.other_mood, gx: -1 }, T.t + 0.1);
    var from = bk ? [370, 1260 - ah * 0.8] : [540, 1180 - ah / 2], to = bk ? [730, 660 - bh * 0.3] : [540, 250];
    var way = s.way || "";
    if (!bk && /down/.test(way)) { from = [540, 220]; to = [540, 1180 - ah / 2]; }
    if (!bk && /across/.test(way)) { from = [60, 1180 - ah / 2]; to = [1020, 1180 - ah / 2]; }
    var id = "x_route" + call.n, at = Math.max(T.t + 0.35, T.act - 0.3);
    kit.add(id, "xflow", { x: from[0], y: from[1], x2: to[0], y2: to[1], part: 0, line: 1, n: 5, br: 24, color: "#dff1f4", clock: at, z: 30 }, at, { how: "none" });
    live(kit, id, at);
    kit.to(id, { part: /halfway/.test(s.end || "") ? 0.5 : 1 }, at + 0.02, 0.55, "inout");
    mood(kit, ak, s.mood_after || s.mood, T.act); hop(kit, ak, T.act, T.d);
    if (bk) { mood(kit, bk, s.other_mood, at + 0.5); hop(kit, bk, at + 0.55, 0.3); }
  });

  piece("Meet", function (call, kit, T, tg, s) {
    closeInner(kit, T.t);
    var a = tg[0], b = tg[1];
    if (!b) b = a !== hero(kit) ? hero(kit) : ((facts(kit).filter(function (f) { return f[2] === "other"; })[0] || [a])[0]);
    var ak = "b_" + a, bk = b === a ? "c_" + a + "_m" : "b_" + b;
    clear(kit, T.t, [ak, bk]);
    var right = s.side === "right", ax = right ? 760 : 300, bx = right ? 290 : 780, dir = bx > ax ? 1 : -1;
    var ah = size(kit, a, 440, 640), bh = size(kit, b, 400, 560);
    put(kit, ak, a, { x: ax, y: 1260, h: ah, mood: s.mood, gx: dir }, T.t);
    put(kit, bk, b, { x: bx, y: 1260, h: bh, mood: s.other_mood, gx: -dir }, T.t);
    var at = T.act, d = Math.max(0.35, T.d);
    mood(kit, ak, s.mood_after, at);
    var L = [dir < 0 ? -0.34 : -0.08, -0.08], R = [dir > 0 ? 0.34 : 0.08, -0.08];
    if (says(call, /swallow|gulp|engulf|devour/)) {
      kit.to(ak, { sy: 1.15, sx: 1.1 }, at - 0.15, 0.15);
      kit.to(bk, { x: ax, y: 1260 - ah * 0.25, h: bh * 0.15, mood: "afraid" }, at, d, "in");
      kit.remove(bk, at + d, 0.15);
      kit.to(ak, { sy: 1, sx: 1 }, at + d, 0.3, "back");
      return;
    }
    if (says(call, /push|shov|press|poke|hit/)) {
      arms(kit, ak, L, R, at - 0.2, 0.2);
      kit.to(ak, { x: ax + dir * 110 }, at, d, "back");
      kit.to(bk, { x: bx + dir * 60, tilt: dir * 10, sx: 0.9 }, at + 0.1, d, "back");
    } else if (says(call, /loses|lets go|slip|release/)) {
      arms(kit, ak, L, R, T.t + 0.3, 0.2);
      kit.to(ak, { x: ax - dir * 40, arms: 0.4 }, at, d); kit.to(bk, { x: bx + dir * 60 }, at, d);
    } else if (says(call, /block|stop|refus/)) {
      arms(kit, ak, L, R, at, d); kit.to(bk, { x: bx - dir * 100 }, at, d * 0.5); kit.to(bk, { x: bx }, at + d * 0.5, d * 0.5, "back");
    } else if (says(call, /lets? .*(pass|through)/)) kit.to(bk, { x: ax - dir * 60 }, at, 0.8);
    else if (says(call, /give|take|hand|grab/)) {
      var take = says(call, /take|grab/), id = "x_gift" + call.n;
      arms(kit, ak, L, R, at - 0.15, 0.2);
      kit.add(id, "circle", { x: take ? bx : ax, y: 1260 - ah * 0.45, r: 40, fill: PAPER, stroke: INK, lw: 6, z: 30 }, at, { how: "pop" });
      kit.to(id, { x: take ? ax : bx }, at + 0.1, 0.5); hop(kit, bk, at + 0.5, 0.3);
    } else if (says(call, /follow|chase/)) { kit.to(bk, { x: bx + dir * 90 }, at, d); kit.to(ak, { x: ax + dir * 150 }, at + 0.15, d); }
    else if (says(call, /watch|look|stare/)) { kit.to(ak, { tilt: dir * 7 }, at, d); hop(kit, bk, at, d); }
    else {
      arms(kit, ak, L, R, at - 0.1, d);
      kit.to(ak, { x: ax + dir * 90 }, at, d); kit.to(bk, { x: bx - dir * 40 }, at, d);
      if (says(call, /stretch/)) kit.to(ak, { sx: 1.18, sy: 0.92 }, at, d, "back");
      hop(kit, bk, at + d, 0.3);
    }
  });

  piece("Grow", function (call, kit, T, tg, s) {
    closeInner(kit, T.t);
    var a = tg[0], b = tg[1] || (kit.head && isBeing(kit, kit.head.sign) && kit.head.sign !== a ? kit.head.sign : null);
    var ak = "b_" + a, bk = b && b !== a ? "b_" + b : null;
    clear(kit, T.t, bk ? [ak, bk] : [ak]);
    var h0 = size(kit, a, 460, 560), x = bk ? 390 : 540;
    put(kit, ak, a, { x: x, y: 1280, h: h0, mood: s.mood, gx: 1 }, T.t);
    if (bk) put(kit, bk, b, { x: 880, y: 1280, h: size(kit, b, 270, 620), mood: s.other_mood, gx: -1, z: 19 }, T.t);
    var at = T.act - 0.25, d = Math.max(0.4, T.d), big = size(kit, a, bk ? 730 : 900, Math.min(1050, h0 * 1.6));
    at = Math.max(at, T.t + 0.5);
    mood(kit, ak, s.mood_after, at + 0.2);
    if (says(call, /shrink|smaller|deflat|wither/)) kit.to(ak, { h: h0 * 0.55 }, at, d);
    else if (says(call, /burst|pop|explod/)) {
      kit.to(ak, { h: big, wig: 1 }, at, d * 0.6); kit.to(ak, { h: h0 * 0.3, wig: 0 }, at + d * 0.6, d * 0.5, "out");
    } else if (says(call, /back to|normal/)) kit.to(ak, { h: h0, sx: 1, sy: 1 }, at, d);
    else {
      kit.to(ak, { h: big }, at, d, "back");
      if (bk) { kit.to(bk, { x: 950, tilt: 9, mood: s.other_mood || "surprised" }, at + 0.15, d); }
    }
  });
})();