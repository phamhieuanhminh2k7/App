(function () {
  var INK = "#1e2c45", PAPER = "#fbf6e9";
  var OVER = { "Watcher": 1, "Thought": 1, "Label": 1, "Mark": 1, "Number tag": 1, "Hand": 1, "Sign": 1 };
  var OWN = { "Cut open": 1, "Route": 1, "Step out": 1, "Split view": 1, "Sheet": 1, "Stand in": 1 };

  function lim(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function drawing(kit, a) { return kit.assets && kit.assets.drawings && kit.assets.drawings[a]; }
  function sizeOf(kit, a) { var d = drawing(kit, a); return d && d.size ? d.size : [400, 400]; }
  function fit(kit, a, w, h) { var s = sizeOf(kit, a); return Math.min(h, w * s[1] / s[0]); }
  function factOf(kit, a) { return (kit.facts || []).filter(function (f) { return f[0] === a; })[0]; }
  function roleOf(kit, a) { var f = factOf(kit, a); return f ? f[2] : ""; }
  function being(kit, a) {
    if (!a || roleOf(kit, a) === "place") return false;
    var d = drawing(kit, a);
    return !!factOf(kit, a) || !!(d && d.face);
  }
  function heroOf(kit) {
    var h = kit.head && kit.head.hero;
    if (being(kit, h)) return h;
    var f = (kit.facts || []).filter(function (r) { return r[2] !== "place"; })[0];
    return f ? f[0] : "hero";
  }
  function targets(kit, call) {
    var list = String(call.target || "").split(/[,;+]/).map(function (s) { return s.trim(); })
      .filter(function (s, i, all) { return being(kit, s) && all.indexOf(s) === i; });
    if (!list.length) { kit.fault("call " + call.n + ": no known being in the target, the hero is shown instead"); list = [heroOf(kit)]; }
    return list;
  }
  function formOf(kit, a, want) {
    var d = drawing(kit, a);
    if (!d || !d.forms) return "";
    return want && d.forms[want] ? want : Object.keys(d.forms)[0];
  }
  function colorOf(kit, a, fallback) {
    var d = drawing(kit, a), parts = d && d.forms ? d.forms[formOf(kit, a)] : [];
    for (var i = 0; i < parts.length; i++) if (parts[i].fill) return parts[i].fill;
    return fallback;
  }
  function timing(kit, call) {
    var t = call.first === 0 ? 0 : Math.max(0, call.t0 - (OVER[call.name] ? 0 : 0.15));
    var end = kit.length, next = null;
    (kit.calls || []).forEach(function (c) {
      var at = c.t0 - 0.15;
      if (c.n !== call.n && !OVER[c.name] && at > t + 0.2 && at < end) { end = at; next = c; }
    });
    var w = (call.settings || {}).act_word; if (w === undefined || w === null) w = call.last;
    var act = lim(kit.t(w), t + 0.3, Math.max(t + 0.3, end - 0.5));
    return { t: t, act: act, end: end, next: next, d: lim(end - act - 0.05, 0.2, 0.5) };
  }
  function ending(kit, T, id) {
    if (T.end >= kit.length - 0.05) return;
    var keep = !T.next ? 0 : T.next.name === "Step inside" ? 1.1 : OWN[T.next.name] ? 0 : 0.18;
    kit.remove(id, T.end + keep, 0.05);
  }
  function thing(kit, T, id, kind, props, at, how) {
    kit.add(id, kind, props, at, { how: how || "none", dur: 0.25 });
    if (props.clock !== undefined) kit.to(id, { clock: kit.length }, at + 0.01, Math.max(0.1, kit.length - at - 0.01), "linear");
    ending(kit, T, id);
    return id;
  }
  function put(kit, T, id, a, o, at) {
    var s = sizeOf(kit, a);
    return thing(kit, T, id, "xbeing", {
      art: a, ratio: s[0] / s[1], x: o.x, y: o.y, h: o.h, mood: o.mood || "calm", z: o.z || 48, gx: o.gx || 0, gy: 0,
      grey: 0, sx: 1, sy: 1, tilt: 0, arms: 0, armL: [-0.18, -0.1], armR: [0.18, -0.1], wig: 0, stiff: 0,
      form: formOf(kit, a, o.mood), wide: 1, clock: at, phase: (o.x % 29) / 10
    }, at, "pop");
  }
  function hop(kit, id, at, d) {
    kit.to(id, { sy: 0.9, sx: 1.08 }, at, d * 0.4, "out");
    kit.to(id, { sy: 1, sx: 1 }, at + d * 0.4, d * 0.6, "back");
  }
  function rows(call) {
    return ((call.row && call.row.labels) || []).map(function (l) {
      return Array.isArray(l) ? { word: l[0], id: l[1], text: l[2] } : l;
    });
  }
  function find(kit, a, at) {
    var covered = kit.ids("qcov", at).length > 0;
    var ids = kit.ids("khol", at).concat(kit.ids("qb", at));
    if (!covered) ids = ids.concat(kit.ids("b_", at), kit.ids("c_", at));
    for (var i = 0; i < ids.length; i++) {
      var p = kit.get(ids[i], at);
      if (p.art === a && p.x > 0 && p.x < 1080) return { id: ids[i], p: p };
    }
    return null;
  }

  function tag(kit, T, key, a, text, at) {
    var look = Math.min(at + 0.4, Math.max(at, T.end - 0.1));
    var f = find(kit, a, look), p;
    if (f) p = f.p;
    else {
      var h = fit(kit, a, 300, 300);
      put(kit, T, "qb" + key + "_named", a, { x: 290, y: 900, h: h, z: 62 }, at);
      p = { x: 290, y: 900, h: h, ratio: sizeOf(kit, a)[0] / sizeOf(kit, a)[1] };
    }
    var px = 58, w = kit.measure(text, px) * 1.12 + 44;
    var half = p.h * (p.ratio || 1) * (p.wide || 1) / 2, top = p.y - p.h;
    var x, y = lim(p.y - p.h * 0.62, 190, 1250), from, to;
    var right = p.x + half + 36 + w <= 1026, left = p.x - half - 36 - w >= 54;
    if (right && (p.x <= 540 || !left)) { x = p.x + half + 36 + w / 2; from = [p.x + half * 0.8, y]; to = [x - w / 2, y]; }
    else if (left) { x = p.x - half - 36 - w / 2; from = [p.x - half * 0.8, y]; to = [x + w / 2, y]; }
    else {
      var above = top - 80 >= 190;
      x = lim(p.x + half * 0.4, 60 + w / 2, 1020 - w / 2);
      y = above ? Math.min(1250, top - 80) : lim(p.y - p.h * 0.1, 190, 1270);
      from = above ? [p.x, top + 12] : [p.x, y - 90];
      to = above ? [x, y + 44] : [x, y - 44];
    }
    var used = kit.ids("lab_r", at).concat(kit.ids("qlab_r", at), kit.ids("qnum_r", at)).map(function (i) { return kit.get(i, at); });
    var tries = 0, step = y > 700 ? -100 : 100;
    while (tries++ < 8 && used.some(function (u) { return Math.abs(u.y + u.h / 2 - y) < 96 && x - w / 2 < u.x + u.w && x + w / 2 > u.x; })) { y += step; to[1] += step; }
    var ids = ["qlab_s" + key, "qlab_r" + key, "qlab_t" + key];
    thing(kit, T, ids[0], "line", { x: from[0], y: from[1], x2: to[0], y2: to[1], color: INK, lw: 6, z: 64 }, at, "fade");
    thing(kit, T, ids[1], "rect", { x: x - w / 2, y: y - 44, w: w, h: 88, r: 22, fill: PAPER, stroke: INK, lw: 6, z: 66 }, at, "pop");
    thing(kit, T, ids[2], "text", { x: x, y: y, text: text, size: px, color: INK, font: "Patrick Hand", align: "center", z: 67 }, at, "fade");
    return ids;
  }
  function rowTags(call, kit, T, tg) {
    rows(call).forEach(function (l, i) {
      if (!l.text) return;
      var at = lim(kit.t(l.word), T.t + 0.1, Math.max(T.t + 0.1, T.end - 0.5));
      tag(kit, T, "k" + call.n + "_" + i, being(kit, l.id) ? l.id : tg[0], l.text, at);
    });
  }

  KINDS_X.khollow = {
    draw: function (ctx, p, kit) {
      var d = drawing(kit, p.art), s = sizeOf(kit, p.art), k = p.h / s[1];
      var foot = d && d.foot ? d.foot[1] : s[1], top = d && d.top ? d.top[1] : 0;
      var path = new Path2D();
      if (d && d.hollow) path = new Path2D(d.hollow);
      else if (d && d.forms) d.forms[formOf(kit, p.art)].forEach(function (q) { if (q.fill) path.addPath(new Path2D(q.d)); });
      else path.ellipse(s[0] / 2, s[1] / 2, s[0] * 0.46, s[1] * 0.48, 0, 0, Math.PI * 2);
      function yOf(v) { return foot - (foot - top) * v; }
      ctx.save();
      ctx.translate(p.x, p.y); ctx.scale(k, k); ctx.translate(-s[0] / 2, -foot);
      ctx.lineJoin = "round"; ctx.lineCap = "round";
      ctx.strokeStyle = INK; ctx.lineWidth = 40 / k; ctx.stroke(path);
      ctx.strokeStyle = PAPER; ctx.lineWidth = 26 / k; ctx.stroke(path);
      ctx.fillStyle = "#d5def0"; ctx.fill(path);
      ctx.save(); ctx.clip(path);
      var ly = yOf(p.level);
      ctx.beginPath(); ctx.moveTo(-s[0], s[1] * 2);
      for (var i = 0; i <= 24; i++) {
        var x = -20 + i * (s[0] + 40) / 24;
        ctx.lineTo(x, ly + Math.sin(i * 0.8 + p.clock * 4) * 9 / k);
      }
      ctx.lineTo(s[0] * 2, s[1] * 2); ctx.closePath();
      ctx.fillStyle = p.color; ctx.fill(); ctx.lineWidth = 7 / k; ctx.strokeStyle = INK; ctx.stroke();
      ctx.restore();
      if (p.mark > 0) {
        ctx.setLineDash([22 / k, 18 / k]);
        ctx.beginPath(); ctx.moveTo(0, yOf(p.mark)); ctx.lineTo(s[0], yOf(p.mark));
        ctx.lineWidth = 16 / k; ctx.strokeStyle = INK; ctx.stroke();
        ctx.lineWidth = 8 / k; ctx.strokeStyle = "#ffffff"; ctx.stroke();
        ctx.setLineDash([]);
      }
      if (p.over > 0.02) {
        for (var j = 0; j < 10; j++) {
          var u = (p.clock * 0.9 + j * 0.137) % 1, side = j % 2 ? 1 : -1;
          ctx.beginPath();
          ctx.arc(s[0] / 2 + side * (s[0] * 0.15 + u * s[0] * 0.36), top + u * u * (foot - top), 18 * p.over / k, 0, Math.PI * 2);
          ctx.fillStyle = p.color; ctx.fill(); ctx.lineWidth = 5 / k; ctx.strokeStyle = INK; ctx.stroke();
        }
      }
      ctx.restore();
      var only = { assets: { drawings: {} } };
      only.assets.drawings[p.art] = { size: s, face: d && d.face ? d.face : [s[0] / 2, s[1] * 0.45, s[0] * 0.4], foot: [s[0] / 2, foot], forms: { x: [] } };
      KINDS_X.xbeing.draw(ctx, { art: p.art, form: "x", x: p.x, y: p.y, h: p.h, mood: p.mood, sx: 1, sy: 1, tilt: 0, arms: 0, wig: 0, stiff: 1, grey: 0, gx: 0, gy: 0, phase: 0.7, clock: p.clock, wide: 1 }, only);
    },
    box: function (p) { var w = p.h * p.ratio; return [p.x - w / 2, p.y - p.h, p.x + w / 2, p.y]; }
  };

  PIECES["Cut open"] = function (call, kit) {
    var T = timing(kit, call), tg = targets(kit, call), s = call.settings || {};
    thing(kit, T, "qcov" + call.n, "qback", { style: "outline", clock: T.t, z: 45 }, T.t);
    var a = tg[0], others = tg.slice(1, 4), words = String(s.act || "") + " " + String(call.idea || "");
    var mode = s.level || (/run.* over|overflow|spill/i.test(words) ? "runs over" : /stops? at|mark/i.test(words) ? "stops at the mark" : /rise|fill|climb|build/i.test(words) ? "rises" : /fall|drop|drain|empt|sink|lose/i.test(words) ? "falls" : "holds");
    var from = 0.5, to = 0.5, mark = 0;
    if (mode === "rises") { from = 0.2; to = 0.7; }
    else if (mode === "falls") { from = 0.7; to = 0.2; }
    else if (/stops/.test(mode)) { from = 0.15; to = 0.65; mark = 0.65; }
    else if (/over/.test(mode)) { from = 0.4; to = 1.08; mark = 0.85; }
    var h = others.length ? fit(kit, a, 600, 900) : fit(kit, a, 820, 950);
    var ratio = sizeOf(kit, a)[0] / sizeOf(kit, a)[1], id = "khol" + call.n;
    thing(kit, T, id, "khollow", { art: a, ratio: ratio, x: others.length ? 390 : 540, y: 1280, h: h, level: from, mark: mark, over: 0, color: colorOf(kit, others[0] || a, "#e9a06a"), mood: s.mood || "calm", clock: T.t, z: 46 }, T.t);
    kit.to(id, { level: to }, T.act, T.d, /stops/.test(mode) ? "back" : "inout");
    kit.to(id, { mood: s.mood_after || s.mood || "calm" }, T.act, 0.2);
    if (/over/.test(mode)) kit.to(id, { over: 1 }, T.act + T.d * 0.7, 0.3);
    others.forEach(function (b, i) {
      var bid = put(kit, T, "qb" + call.n + "_" + i, b, { x: 870, y: 1270 - i * 290, h: fit(kit, b, 230, 250), mood: s.other_mood, gx: -1 }, T.t + 0.15 + i * 0.1);
      kit.to(bid, { mood: s.mood_after || s.other_mood || "calm" }, T.act, 0.2);
      hop(kit, bid, T.act + i * 0.08, 0.4);
    });
    rowTags(call, kit, T, tg);
  };

  function bez(p, u) {
    var v = 1 - u;
    return [v * v * p.x + 2 * v * u * p.cx + u * u * p.x2, v * v * p.y + 2 * v * u * p.cy + u * u * p.y2];
  }
  KINDS_X.kroute = {
    draw: function (ctx, p, kit) {
      if (p.part <= 0.01) return;
      var i, q;
      ctx.save(); ctx.lineCap = "round"; ctx.setLineDash([2, 30]);
      ctx.beginPath(); ctx.moveTo(p.x, p.y);
      for (i = 1; i <= 30; i++) { q = bez(p, p.part * i / 30); ctx.lineTo(q[0], q[1]); }
      ctx.strokeStyle = INK; ctx.lineWidth = 18; ctx.stroke();
      ctx.strokeStyle = PAPER; ctx.lineWidth = 10; ctx.stroke();
      ctx.restore();
      for (var j = 0; j < p.n; j++) {
        var u = (j / p.n + p.clock * 0.32) % 1, scale = 1;
        if (p.fro) { u = 1 - Math.abs(1 - 2 * ((p.clock * 0.3 + j * 0.09) % 1)); if (u > p.part) continue; }
        else if (p.halt > 0) {
          u = Math.max(0.04, p.part - j * 0.14) + Math.sin(p.clock * 9 + j) * 0.008;
        } else if (p.stay && j === 0) u = 0.14;
        else {
          if (u > p.part) continue;
          scale = lim(Math.min(u, 1 - u) * 7, 0.05, 1);
        }
        q = bez(p, u);
        var h = p.hh * scale;
        if (!p.art) {
          ctx.beginPath(); ctx.arc(q[0], q[1], h * 0.2, 0, Math.PI * 2);
          ctx.fillStyle = PAPER; ctx.fill(); ctx.lineWidth = 6; ctx.strokeStyle = INK; ctx.stroke();
          continue;
        }
        KINDS_X.xbeing.draw(ctx, { art: p.art, form: formOf(kit, p.art), x: q[0], y: q[1] + h / 2, h: h, mood: p.mood, sx: 1, sy: 1, tilt: Math.sin(p.clock * 9 + j) * 6, arms: 0, wig: 0, stiff: 0, grey: 0, gx: p.x2 > p.x ? 1 : -1, gy: 0, phase: j, clock: p.clock, wide: 1 }, kit);
      }
    },
    box: function (p) { return [Math.min(p.x, p.x2, p.cx), Math.min(p.y, p.y2, p.cy), Math.max(p.x, p.x2, p.cx), Math.max(p.y, p.y2, p.cy)]; }
  };

  PIECES["Route"] = function (call, kit) {
    var T = timing(kit, call), tg = targets(kit, call), s = call.settings || {};
    var sort = kit.has("place") ? kit.get("place", T.t).to || "well" : "well";
    var art = kit.has("place") ? kit.get("place", T.t).art : "";
    thing(kit, T, "qcov" + call.n, "xplace", { art: art, open: 0, from: sort, to: sort, mix: 1, sweep: 0, clock: T.t, z: 45 }, T.t);
    var fp = being(kit, s.from_part) ? s.from_part : null, tp = being(kit, s.to_part) ? s.to_part : null;
    var runner = tg.filter(function (x) { return roleOf(kit, x) === "crowd"; })[0] || null;
    if (!runner) {
      var parts = [fp, tp].filter(function (x) { return x && (tg.length > 1 || tg.indexOf(x) < 0); });
      runner = parts[0] || (kit.facts || []).filter(function (f) { return f[2] === "crowd" && tg.indexOf(f[0]) < 0; }).map(function (f) { return f[0]; })[0] || null;
    }
    var ends = tg.filter(function (x) { return x !== runner; });
    var a = fp && fp !== runner ? fp : null, b = tp && tp !== runner && tp !== a ? tp : null;
    if (!a) a = ends.filter(function (x) { return x !== b; })[0] || null;
    if (!b) b = ends.filter(function (x) { return x !== a; })[0] || null;
    if (!a) { a = b || heroOf(kit); b = null; }
    if (a === runner) runner = null;
    var extra = ends.filter(function (x) { return x !== a && x !== b; }).slice(0, 3);
    var at = Math.max(T.t + 0.3, T.act - 0.5), way = String(s.way || "");
    var ah = fit(kit, a, b ? 360 : 500, b ? 440 : 520), ax = b ? 260 : 540;
    var ak = put(kit, T, "qb" + call.n + "_a", a, { x: ax, y: 1285, h: ah, mood: s.mood, gx: b ? 1 : 0 }, T.t);
    var bh = 0, bk = null;
    if (b) {
      bh = fit(kit, b, 340, 420);
      bk = put(kit, T, "qb" + call.n + "_b", b, { x: 820, y: 1285, h: bh, mood: s.other_mood, gx: -1 }, T.t + 0.1);
    }
    extra.forEach(function (x, i) {
      put(kit, T, "qb" + call.n + "_e" + i, x, { x: 540 + (i - (extra.length - 1) / 2) * 310, y: 500, h: fit(kit, x, 260, 250), mood: s.other_mood }, T.t + 0.15 + i * 0.1);
    });
    var top = 1285 - ah, mid = 1285 - ah * 0.5, paths;
    if (b) {
      var y1 = top - 50, y2 = 1285 - bh - 50;
      paths = [[ax + 30, y1, 540, Math.min(y1, y2) - 240, 800, y2]];
    } else if (/down/.test(way)) paths = [[180, 320, 420, 340, 440, top + 20], [900, 320, 660, 340, 640, top + 20]];
    else if (/\bin\b/.test(way)) paths = [[120, 420, 300, 500, 420, mid], [960, 420, 780, 500, 660, mid]];
    else if (/out/.test(way)) paths = [[420, mid, 300, 500, 120, 420], [660, mid, 780, 500, 960, 420]];
    else paths = [[440, top + 20, 420, 420, 160, 320], [640, top + 20, 660, 420, 920, 320]];
    var halt = /halfway/.test(s.end || "") ? 1 : 0;
    paths.forEach(function (q, i) {
      var back = /against/.test(way) && i % 2;
      var id = "qroute" + call.n + "_" + i;
      thing(kit, T, id, "kroute", {
        x: back ? q[4] : q[0], y: back ? q[5] : q[1], cx: q[2], cy: q[3], x2: back ? q[0] : q[4], y2: back ? q[1] : q[5],
        part: 0, n: paths.length > 1 ? 3 : 4, hh: 140, art: runner || "", mood: s.mood || "happy",
        halt: halt, stay: /behind/.test(s.end || "") ? 1 : 0, fro: /fro/.test(way) ? 1 : 0, clock: at, z: 52
      }, at);
      kit.to(id, { part: halt ? 0.55 : 1 }, at + 0.02 + i * 0.06, 0.7, "inout");
    });
    kit.to(ak, { mood: s.mood_after || s.mood || "calm" }, T.act, 0.2);
    hop(kit, ak, T.act, T.d);
    if (bk) { kit.to(bk, { mood: s.other_mood || "calm" }, at + 0.6, 0.2); hop(kit, bk, at + 0.65, 0.3); }
    rowTags(call, kit, T, tg);
  };

  var inner = PIECES["Step inside"];
  PIECES["Step inside"] = function (call, kit) {
    var a = targets(kit, call)[0], win = null, k2 = {};
    for (var key in kit) k2[key] = typeof kit[key] === "function" ? kit[key].bind(kit) : kit[key];
    k2.add = function (id, kind, props, at, how) {
      if (kind === "xwin") {
        win = id;
        var f = find(kit, a, at);
        if (f) {
          var p = {}, n;
          for (n in props) p[n] = props[n];
          var d = drawing(kit, a), s = sizeOf(kit, a), k = f.p.h / s[1];
          var foot = d && d.foot ? d.foot[1] : s[1];
          var face = d && d.face ? d.face : [s[0] / 2, s[1] * 0.45, s[0] * 0.5];
          var mouth = f.p.y - (foot - face[1]) * k + face[2] * k * 0.45;
          p.x = f.p.x;
          p.y = Math.min(f.p.y - 15, Math.max(mouth + 60, f.p.y - f.p.h * 0.22));
          if (kit.ids("qcov", at).length) p.z = 62;
          props = p;
        }
      }
      return kit.add(id, kind, props, at, how);
    };
    k2.to = function (id, props, at, dur, ease) {
      if (id === win && props.r >= 1000) props = { r: 2300 };
      return kit.to(id, props, at, dur, ease);
    };
    inner(call, k2);
  };

  PIECES["Label"] = function (call, kit) {
    var T = timing(kit, call), tg = targets(kit, call), s = call.settings || {};
    var list = rows(call).filter(function (l) { return l.text; });
    if (!list.length) { kit.fault("call " + call.n + ": no text was written for the label"); return; }
    list.forEach(function (l, i) {
      var a = being(kit, l.id) ? l.id : tg[0];
      var at = lim(l.word === undefined ? T.act : kit.t(l.word), T.t + 0.1, Math.max(T.t + 0.1, T.end - 0.5));
      var ids = tag(kit, T, "k" + call.n + "_" + i, a, l.text, at);
      if (/goes/.test(s.act || "")) {
        var off = Math.min(Math.max(at + 1, T.act), T.end - 0.25);
        ids.forEach(function (id) { kit.to(id, { a: 0 }, off, 0.2); });
      }
    });
  };
})();