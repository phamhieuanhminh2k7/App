PIECES.always.push(function(kit){
  const A = kit.assets.video, W = kit.W, H = kit.H;
  const end = s => s.b + 1 < kit.words.length ? kit.t(s.b + 1) : kit.length;
  kit.owner("words voice", 1);
  A.screens.forEach((s, n) => {
    const t0 = n ? kit.t(s.a) : 0, t1 = end(s);
    kit.owner("background", 0);
    kit.add("ground_" + (n + 1), "rect", {x: 0, y: 0, w: W, h: H, fill: s.groundHex, z: -10}, t0, {how: "none"}); kit.remove("ground_" + (n + 1), t1, 0.02);
    kit.owner("words voice", n + 1);
    const [x0, y0, x1, y1] = s.zone, zw = x1 - x0, zh = y1 - y0;
    const texts = s.lines.map(l => l.words.map(w => kit.words[w.i].w.toUpperCase()).join(" "));
    const size = Math.min(230, zh / (texts.length * 1.12), ...texts.map(x => zw / kit.measure(x, 100) * 100));
    s.lines.forEach((l, j) => {
      const y = y0 + zh / 2 + (j - (texts.length - 1) / 2) * size * 1.12; let x = x0 + zw / 2 - kit.measure(texts[j], size) / 2;
      l.words.forEach(w => {
        const txt = kit.words[w.i].w.toUpperCase(), wd = kit.measure(txt, size), id = "word" + (n + 1) + "_" + w.i;
        kit.add(id, "text", {x: x, y: y, align: "left", text: txt, size: size, color: w.key ? s.accent : (l.colour || s.ink), z: 5}, Math.max(t0, kit.t(w.i) - 0.05), {how: "pop", dur: 0.2});
        kit.remove(id, t1, 0.02); x += wd + kit.measure(" ", size);
      });
    });
  });
  A.things.forEach(th => {
    kit.owner(th.seat, th.n);
    kit.add(th.id, th.kind, Object.assign({}, th.props), th.born, {how: th.how || "none", dur: 0.3});
    (th.keys || []).forEach(k => kit.to(th.id, k.p, k.t, k.d, k.e || "linear"));
    if (th.gone < kit.length - 0.05) kit.remove(th.id, th.gone - (th.fade || 0.02), th.fade || 0.02);
  });
});
