const SAM_SKIN = "#f7cba7", SAM_HAIR = "#4a2b1c", SAM_SHIRT = "#1f9d99", SAM_PANTS = "#27355f";
const TUG_RED = "#ee6a5b", CORD = "#ff8a70", FUR = "#54331f", SKIN_TOP = "#f6b793", SKIN_DEEP = "#d9848f", HAIR_INK = "#3d2417";

function k01(v) { return Math.max(0, Math.min(1, v || 0)); }

function furBlob(g, cx, cy, rx, ry, spike, n, fill, shade) {
  const p = [];
  for (let i = 0; i < n * 2; i++) {
    const a = i / (n * 2) * Math.PI * 2, e = i % 2 ? spike * (.7 + rnd(i + 3) * .6) : 0;
    p.push([cx + Math.cos(a) * (rx + e), cy + Math.sin(a) * (ry + e) + (i % 2 ? spike * .25 : 0)]);
  }
  g.shape(p, { fill: fill || FUR, shade: shade !== false });
}

/* sam's head: x, y = middle of the face, r = half the width of the head */
function samHead(g, x, y, r, o = {}) {
  const turn = o.turn || 0, lift = k01(o.tuft), dx = turn * r * .2;
  g.at({ x, y, r: o.a || 0 }, g => {
    g.circle(0, -r * .14, r * 1.04, { fill: SAM_HAIR });
    g.circle(-r * .96 + dx * .3, r * .1, r * .2, { fill: SAM_SKIN });
    g.circle(r * .96 + dx * .3, r * .1, r * .2, { fill: SAM_SKIN });
    g.oval(0, r * .06, r * 1.9, r * 2.04, { fill: SAM_SKIN, shade: true });
    g.shape([[-r * .98, -r * .1], [-r * .9, -r * .8], [-r * .3, -r * 1.14], [r * .5, -r * 1.08], [r * .96, -r * .6], [r * .98, -r * .1], [r * .7, -r * .55], [r * .35, -r * .42], [r * .12, -r * .68], [-r * .28, -r * .46], [-r * .45, -r * .66], [-r * .76, -r * .42]], { fill: SAM_HAIR });
    const up = r * (.3 * lift);
    g.shape([[-r * .35, -r * 1.02], [-r * .42, -r * 1.42 - up], [-r * .08, -r * 1.2 - up * .4], [r * .1, -r * 1.56 - up], [r * .24, -r * 1.2 - up * .4], [r * .6, -r * 1.36 - up], [r * .4, -r * 1.02]], { fill: SAM_HAIR });
    g.face(dx, r * .14, r * 1.5, o.face || { mood: "calm" });
    g.line([[dx - r * .02, r * .2], [dx + r * .08, r * .34], [dx - r * .04, r * .37]], { w: Math.max(3, r * .035), color: "#c98a68", soft: true });
  });
}

function samFinger(g, x, y, s, a) {
  g.at({ x, y, s, r: a || 0, id: "samfinger" }, g => {
    g.rect(0, 260, 120, 340, { fill: SAM_SKIN, round: 50, shade: true });
    g.rect(-30, -90, 72, 230, { fill: SAM_SKIN, round: 36 });
    g.rect(0, 60, 190, 170, { fill: SAM_SKIN, round: 70, shade: true });
    g.line([[0, 20], [85, 30]], { w: 7, color: "#c98a68" });
    g.line([[5, 70], [90, 75]], { w: 7, color: "#c98a68" });
    g.line([[-85, 80], [-10, 45], [30, 75]], { w: 36, color: SAM_SKIN, soft: true });
  });
}

/* forearm, elbow right, hand left; also the body of the chick (dress 0..1). Round 0,0 = middle of the arm, 900 wide */
function crom(p, n) {
  const out = [];
  for (let i = 0; i < p.length - 1; i++) {
    const a = p[Math.max(0, i - 1)], b = p[i], c = p[i + 1], e = p[Math.min(p.length - 1, i + 2)];
    for (let j = 0; j < n; j++) {
      const u = j / n;
      out.push([0, 1].map(q => .5 * (2 * b[q] + (c[q] - a[q]) * u + (2 * a[q] - 5 * b[q] + 4 * c[q] - e[q]) * u * u + (3 * b[q] - a[q] - 3 * c[q] + e[q]) * u * u * u)));
    }
  }
  out.push(p[p.length - 1]);
  return out;
}

/* how far the fist has turned into the bird's head */
function headTurn(d) { return k01((d - .2) / .65); }

const SAM_HAND = [[-308, -60], [-328, -74], [-352, -102], [-386, -124], [-409, -121], [-414, -105], [-399, -89], [-377, -73], [-374, -62], [-396, -66], [-440, -68], [-482, -63], [-496, -50], [-483, -38], [-445, -35], [-418, -31], [-448, -28], [-497, -27], [-512, -15], [-498, -3], [-450, -3], [-418, 0], [-448, 3], [-492, 5], [-504, 18], [-490, 30], [-448, 31], [-418, 33], [-445, 36], [-472, 40], [-483, 50], [-470, 61], [-430, 63], [-390, 67], [-350, 65], [-320, 58]];

function armDraw(g, t, o) {
  const d = k01(o.dress), b = k01(o.bumps), skinc = tint(SAM_SKIN, "#fbe6d2", d), hk = headTurn(d);
  const m = (p, q) => [mix(p[0], q[0], d), mix(p[1], q[1], d)];
  const armTop = [[-290, -55], [-180, -68], [-40, -90], [100, -112], [240, -114], [360, -96], [450, -90]];
  const armBot = [[450, 95], [340, 110], [210, 112], [60, 92], [-80, 70], [-200, 55], [-290, 52]];
  const birdTop = [[-300, -225], [-200, -140], [-80, -240], [80, -300], [250, -270], [380, -170], [450, -90]];
  const birdBot = [[450, 95], [370, 225], [230, 295], [50, 300], [-120, 250], [-250, 110], [-350, -70]];
  const top = armTop.map((p, i) => m(p, birdTop[i])), bot = armBot.map((p, i) => m(p, birdBot[i]));
  const ext = o.ext === undefined ? 0 : o.ext, rear = k01((d - .7) / .3);
  const topC = crom(top, 10), botC = crom(bot, 8);
  const yAt = x => {
    for (let i = 1; i < topC.length; i++) if (x <= topC[i][0]) {
      const p = topC[i - 1], q = topC[i];
      return mix(p[1], q[1], k01((x - p[0]) / (q[0] - p[0] || 1)));
    }
    return topC[topC.length - 1][1];
  };
  const edge = u => { const f = u * (top.length - 1), i = Math.min(top.length - 2, Math.floor(f)); return mix(top[i][0], top[i + 1][0], f - i); };
  const n = 12, bumps = [];
  for (let i = 0; i < n; i++) {
    const x = edge(.97 - i / (n - 1) * .92);
    bumps.push({ x, y: yAt(x), k: k01(b * (n + 1) - i) });
  }
  const raised = x => [x, yAt(x) - bumps.reduce((v, e) => Math.max(v, e.k * 17 * Math.sqrt(Math.max(0, 1 - Math.pow((x - e.x) / 24, 2)))), 0)];
  const upper = [];
  for (let x = 450; x > top[0][0] + 4; x -= 4) upper.push(raised(x));
  const off = [(top[0][0] + bot[6][0]) / 2 + 290, (top[0][1] + bot[6][1]) / 2 + 1.5];
  const hand = SAM_HAND.map((p, i) => {
    const a = (-50 - i / (SAM_HAND.length - 1) * 220) * Math.PI / 180;
    return [mix(p[0] + off[0], -340 + Math.cos(a) * 92, hk), mix(p[1] + off[1], -190 + Math.sin(a) * 92, hk)];
  });
  const cap = ext > 0 ? [[mix(460 + ext, 455, rear), mix(-90, 2, rear)], [mix(460 + ext, 455, rear), mix(95, 2, rear)]] : [[mix(478, 455, d), 2]];
  g.shape(upper.concat(crom([top[0]].concat(hand, [bot[6]]), 4), botC.slice().reverse(), cap.slice().reverse()), { fill: skinc, shade: true });
  if (hk < .5) g.at({ x: off[0], y: off[1], a: 1 - hk * 2 }, g => {
    for (const p of [[-418, -31], [-418, 0], [-418, 33]]) g.line([p, [p[0] + 28, p[1] + 1]], { w: 6, color: "#c98a68" });
  });
  const tips = [];
  bumps.forEach(e => {
    const k = e.k, base = [e.x, e.y - 16 * k];
    const tip = [e.x + mix(42, 14, k), e.y + mix(-10, -76, k)];
    if (d < .5) g.line([base, [mix(base[0], tip[0], .4) - 5 * k, mix(base[1], tip[1], .55)], tip], { w: 4 + 2 * k, color: HAIR_INK, soft: true });
    tips.push(tip);
  });
  for (let i = 0; i < 26; i++) {
    const k = k01(b * 27 - i), px = 390 - i * 25, py = -55 + rnd(i + 11) * 120 + d * (rnd(i + 40) - .5) * 220;
    const r = Math.max(k * 11, d * 9);
    if (r > 1) { g.circle(px, py, r, { fill: tint(skinc, "#ffffff", .25), line: 0 }); g.line([[px - r, py + r * .5], [px, py + r], [px + r, py + r * .5]], { w: 4, color: "#c98a68", soft: true }); }
  }
  return tips;
}

/* sam. part "body" (default): x,y = feet, h. "head": x,y = middle of face, h = height of head. "arm": x,y = middle, w. "finger": x,y = fist. */
function sam(g, t, o = {}) {
  const part = o.part || "body";
  if (part === "arm") {
    const x = o.x === undefined ? 540 : o.x, y = o.y === undefined ? 850 : o.y, s = (o.w || 900) / 900, a = (o.a || 0) * Math.PI / 180;
    let tips = [];
    g.at({ x, y, s, r: o.a || 0, id: o.id || "samarm" }, g => { tips = armDraw(g, t, { bumps: o.bumps, ext: o.ext }); });
    return { tips: tips.map(p => [x + s * (p[0] * Math.cos(a) - p[1] * Math.sin(a)), y + s * (p[0] * Math.sin(a) + p[1] * Math.cos(a))]) };
  }
  if (part === "finger") { samFinger(g, o.x === undefined ? 850 : o.x, o.y === undefined ? 1100 : o.y, o.s || 1, o.a); return; }
  if (part === "head") {
    const x = o.x === undefined ? 540 : o.x, y = o.y === undefined ? 700 : o.y, h = o.h || 500, r = h / 2.4;
    g.at({ x, y, id: o.id || "sam" }, g => {
      if (o.shoulders) {
        g.rect(0, r * 1.05, r * .6, r * .6, { fill: SAM_SKIN });
        g.shape([[-r * 1.6, r * 2.2], [-r * 1.3, r * 1.4], [-r * .4, r * 1.14], [0, r * 1.34], [r * .4, r * 1.14], [r * 1.3, r * 1.4], [r * 1.6, r * 2.2]], { fill: SAM_SHIRT, soft: true, shade: true });
      }
      samHead(g, 0, 0, r, o);
      if (o.phones) {
        g.line([[-r * 1.1, 0], [-r * .95, -r * 1.05], [0, -r * 1.42], [r * .95, -r * 1.05], [r * 1.1, 0]], { w: r * .14, color: "#2a2d3a", soft: true });
        for (const s of [-1, 1]) g.rect(s * r * 1.1, r * .1, r * .38, r * .72, { fill: "#e8604c", round: r * .17, shade: true });
      }
    });
    return;
  }
  const x = o.x === undefined ? 540 : o.x, y = o.y === undefined ? 1310 : o.y, h = o.h || 800;
  const fur = k01(o.fur);
  if (fur > .95) { gran(g, t, { id: o.id || "sam", x, y, h, face: o.face, wild: false }); return; }
  const m = { id: o.id || "sam", x, y, h, shirt: SAM_SHIRT, pants: SAM_PANTS, skin: SAM_SKIN, hair: SAM_HAIR, face: o.face || { mood: "calm" }, do: o.do || [],
    hat: o.hat || ((g, w) => g.shape([[-w * .24, w * .04], [-w * .3, -w * .24], [-w * .08, -w * .1], [w * .04, -w * .34], [w * .14, -w * .1], [w * .34, -w * .22], [w * .22, w * .04]], { fill: SAM_HAIR })) };
  for (const key of ["go", "turn", "hold", "scarf", "coat", "pack", "glasses"]) if (o[key] !== undefined) m[key] = o[key];
  man(g, m);
  /* raised arms go behind the head: the head is painted once more over them, from a second sam with his hands on his hips */
  const cx = o.go === undefined ? x : o.go.x;
  const thinking = o.face && [].concat(o.face.mood)[0] === "think";
  if (m.do.length && !o.armsFront && !thinking && typeof cx === "number") {
    g.inside(c => c.arc(cx, y - h * .815, h * .175, 0, 7), g => man(g, Object.assign({}, m, { id: m.id + "head", do: m.do.concat([hips(1)]) })));
  }
  if (o.fur !== undefined && fur > 0) {
    const gone = 1 - fur;
    for (let i = 0; i < 34; i++) {
      const bx = (rnd(i + 5) - .5) * h * .34, by = -h * (.08 + .7 * rnd(i + 60)), a = Math.atan2(by + h * .45, bx);
      furBlob(g, x + bx + Math.cos(a) * gone * 1500, y + by + Math.sin(a) * gone * 1500, h * .045, h * .045, h * .025, 8, FUR, false);
    }
  }
}

/* the hair muscle. x,y = feet; h = feet to raised hands */
function tug(g, t, o = {}) {
  const x = o.x === undefined ? 540 : o.x, y = o.y === undefined ? 1310 : o.y, h = o.h || 700, pull = k01(o.pull);
  const H = o.exact ? h : h * (1 - .28 * pull), W = o.w || h * .36 * (1 + .65 * pull), r = o.r || 0;
  const show = o.show === undefined ? 1 : k01(o.show), face = o.face || { mood: "happy" };
  const hush = k01(o.hush), sal = k01(o.salute), flex = k01(o.flex), thick = Math.max(8, h * .06), hand = thick * .72;
  const grip = o.grip === undefined ? W * .32 : o.grip;
  g.at({ x, y, r, id: o.id || "tug" }, g => {
    const fy = -H * .54, fw = Math.min(W * .84, H * .42);
    if (show < 1) g.oval(0, fy, W * 1.15, H * .46, { fill: "#4a1f2e", line: 0 });
    if (show > 0) g.at({ a: show }, g => {
      for (const s of [-1, 1]) {
        const leg = [[s * W * .22, -H * .22], [s * W * .3, -H * .09], [s * W * .14, -hand * .4]];
        g.line(leg, { w: thick + 12, color: "#22304a", soft: true });
        g.line(leg, { w: thick, color: TUG_RED, soft: true });
        g.oval(s * W * .15, -hand * .3, hand * 2.1, hand * 1.4, { fill: TUG_RED });
      }
      g.oval(0, -H * .48, W, H * .68, { fill: TUG_RED, shade: true });
      for (const s of [-.3, 0, .3]) {
        g.line([[s * W * .8, -H * .76], [s * W, -H * .68]], { w: thick * .25, color: "#f8968a", soft: true });
        g.line([[s * W, -H * .3], [s * W * .7, -H * .2]], { w: thick * .25, color: "#f8968a", soft: true });
      }
      if (o.band) g.line([[-W * .4, -H * .7], [0, -H * .735], [W * .4, -H * .7]], { w: thick * .75, color: "#3f8fe0", soft: true });
    });
    g.at({ x: 0, y: fy, r: -r * .8 }, g => g.face(0, 0, fw, face));
    if (show > 0) g.at({ a: show }, g => {
      const sh = s => [s * W * .42, -H * .6];
      const limb = pts => { g.line(pts, { w: thick + 12, color: "#22304a", soft: true }); g.line(pts, { w: thick, color: TUG_RED, soft: true }); };
      limb([sh(-1), [-W * .62, -H * .8], [-grip, -H]]);
      g.circle(-grip, -H, hand, { fill: TUG_RED });
      let p = [grip, -H], el = [W * .62, -H * .8];
      const to = (q, e, k) => { p = [mix(p[0], q[0], k), mix(p[1], q[1], k)]; el = [mix(el[0], e[0], k), mix(el[1], e[1], k)]; };
      to([fw * .14, fy + fw * .34], [W * .62, -H * .38], hush);
      to([fw * .58, fy - fw * .44], [W * .88, -H * .55], sal);
      to([W * .72, -H * .76], [W * .86, -H * .52], flex);
      limb([sh(1), el, p]);
      if (flex > .3) g.oval(W * .66, -H * .59, thick * 2.4 * flex, thick * 1.9 * flex, { fill: TUG_RED });
      g.circle(p[0], p[1], hand, { fill: TUG_RED });
      if (hush > .5) g.line([p, [0, fy + fw * .18]], { w: thick * .55, color: TUG_RED });
    });
  });
}

/* a cut through skin; fills the whole picture, or a round window with o.win = {x, y, r} */
function skin(g, t, o = {}, act) {
  if (o.win) {
    const w = o.win, inner = Object.assign({}, o, { win: null }), s = w.r / (o.view || 520);
    const cx = o.focus ? o.focus[0] : 540, cy = o.focus ? o.focus[1] : (o.surface === undefined ? 500 : o.surface) + 220;
    let res;
    g.circle(w.x, w.y, w.r + 12, { fill: "#ffffff" });
    g.inside(c => c.arc(w.x, w.y, w.r, 0, 7), g => g.at({ x: w.x - cx * s, y: w.y - cy * s, s }, g => { res = skin(g, t, inner, act); }));
    return res;
  }
  const surf = o.surface === undefined ? 500 : o.surface, mid = o.mid === undefined ? surf + 150 : o.mid, rootY = o.root === undefined ? surf + 600 : o.root;
  const xs = o.hairs || [620], len = o.len || 420, thick = o.thick || 34, lean = o.lean === undefined ? 48 : o.lean;
  const color = o.color || HAIR_INK, deep = o.deep || SKIN_DEEP, withTug = o.tug !== false;
  const standOf = i => k01(Array.isArray(o.stand) ? o.stand[i] : typeof o.stand === "function" ? o.stand(i) : o.stand);
  const pk = k01(o.pucker), rad = Math.PI / 180;
  const sy = x => { let v = surf + Math.sin(x / 90) * 9; xs.forEach((e, i) => { v -= pk * standOf(i) * 46 * Math.exp(-Math.pow((x - e - 90) / 75, 2)); }); return v; };
  g.fill([o.air || "#dceaf1", o.air2 || "#eef5f6"]);
  const layer = (f, fill, ink) => { const p = []; for (let x = -600; x <= 1680; x += 30) p.push([x, f(x)]); p.push([1700, 2500], [-620, 2500]); g.shape(p, { fill, line: ink }); };
  layer(sy, SKIN_TOP);
  layer(x => mid + Math.sin(x / 130 + 2) * 8, deep);
  layer(x => Math.max(rootY + 170, mid + 300) + Math.sin(x / 170) * 24, dark(deep), 0);
  for (let i = 0; i < 16; i++) g.oval(rnd(i + 2) * 1080, mid + 60 + rnd(i + 31) * (1920 - mid - 80), 70 + rnd(i) * 60, 40, { fill: tint(deep, "#ffffff", .12), line: 0 });
  const info = { surface: surf, mid, hairs: [] };
  xs.forEach((ex, i) => {
    const k = standOf(i), ey = sy(ex), d = (rootY - surf) / Math.sin(58 * rad);
    const b = mix(58, 86, k) * rad, a = mix(lean, 90, k) * rad;
    const at1 = f => [ex - Math.cos(b) * d * f, ey + Math.sin(b) * d * f];
    const root = at1(1), P = at1(.82), H = [ex + d * .2, mid - 8];
    const tip = [ex + Math.cos(a) * len, ey - Math.sin(a) * len];
    g.line([[ex, ey + 6], root], { w: thick * 2.9, color: dark(deep) });
    g.line([[ex, ey + 6], root], { w: thick * 2.1, color: "#f3a9a0" });
    g.circle(root[0], root[1], thick * 1.9, { fill: "#f3a9a0", shade: true });
    g.circle(root[0], root[1], thick * 1.05, { fill: color });
    const nx = Math.sin(a) * thick / 2, ny = Math.cos(a) * thick / 2;
    g.line([[ex, ey], root], { w: thick * .8, color });
    g.shape([[ex - nx, ey - ny], [mix(ex, tip[0], .55) - nx * .65 - 4, mix(ey, tip[1], .55) - ny * .65 - 6], tip, [mix(ex, tip[0], .55) + nx * .65, mix(ey, tip[1], .55) + ny * .65], [ex + nx, ey + ny]], { fill: color });
    const F = [mix(P[0], H[0], .17), mix(P[1], H[1], .17)];
    const h = Math.hypot(H[0] - F[0], H[1] - F[1]), r = Math.atan2(H[0] - F[0], F[1] - H[1]) / rad;
    const rest = Math.hypot(H[0] - (ex - Math.cos(58 * rad) * d * .82), H[1] - (surf + Math.sin(58 * rad) * d * .82)) * .83;
    const w = rest * .4 * (1 + .6 * k);
    const mouth = [F[0] + Math.sin(r * rad) * h * .54, F[1] - Math.cos(r * rad) * h * .54];
    info.hairs.push({ exit: [ex, ey], tip, root, hands: H, feet: F, tug: mouth });
    if (withTug) {
      /* a third limb from the body's lower left to the hair just above the bulb; tied < 1: still reaching for it */
      const tied = o.tied === undefined ? 1 : k01(o.tied), shown = o.show === undefined ? 1 : k01(o.show);
      const th = Math.max(8, h * .06), hr = Math.max(th * .9, thick * .6);
      const cr = Math.cos(r * rad), sr = Math.sin(r * rad);
      const local = (lx, ly) => [F[0] + lx * cr - ly * sr, F[1] + lx * sr + ly * cr];
      const from = local(-w * .24, -h * .32), free = local(-w * .8, -h * .2);
      const grab = [mix(free[0], P[0], tied), mix(free[1], P[1], tied)];
      const limb = [from, [mix(from[0], grab[0], .5) - w * .22, mix(from[1], grab[1], .5) + h * .03], grab];
      if (shown > 0) g.at({ a: shown }, g => {
        g.line(limb, { w: th + 12, color: "#22304a", soft: true });
        g.line(limb, { w: th, color: TUG_RED, soft: true });
      });
      tug(g, t, { id: (o.id || "tug") + (i || ""), x: F[0], y: F[1], h, w, r, exact: true, pull: k, face: o.face, show: o.show, hush: o.hush, salute: o.salute, flex: o.flex, band: o.band, grip: w * .2 });
      if (shown > 0) g.at({ a: shown }, g => {
        const q = (along1, across) => [grab[0] - Math.cos(b) * along1 + Math.sin(b) * across, grab[1] + Math.sin(b) * along1 + Math.cos(b) * across];
        const palm = q(0, hr * .5);
        g.circle(palm[0], palm[1], hr, { fill: TUG_RED });
        for (const f of [-.65, 0, .65]) {
          const finger = [q(f * hr, hr * .45), q(f * hr, -hr * 1.05)];
          g.line(finger, { w: hr * .58 + 8, color: "#22304a" });
          g.line(finger, { w: hr * .58, color: TUG_RED });
        }
      });
    }
    if (o.nerve && i === 0) {
      const end = [mouth[0] + w * .42, mouth[1] - w * .2];
      const path1 = [[1000, -40], [960, surf + 40], [Math.max(end[0] + 120, 880), mid + 90], end];
      g.line(path1, { w: 46, color: "#d9a514", soft: true });
      g.line(path1, { w: 30, color: "#ffd93b", soft: true });
      if (o.flash > 0 && o.flash < 1) { const q = along(path1, o.flash); g.glow(q[0], q[1], 150, "#fff27a"); g.circle(q[0], q[1], 34, { fill: "#fffbe0", line: 0 }); }
    }
  });
  if (act) act(g, info);
  return info;
}

/* sam's forearm as a plucked chicken. x,y = bottom of the belly, w = width */
function chick(g, t, o = {}) {
  const x = (o.x === undefined ? 540 : o.x) + (o.w || 960) * .03, y = o.y === undefined ? 1200 : o.y, s = (o.w || 960) / 900 * .92;
  const d = k01(o.dress === undefined ? 1 : o.dress), hk = headTurn(d), comb = k01(o.comb === undefined ? hk : o.comb), beak = k01(o.beak === undefined ? hk : o.beak), off = k01(o.off);
  g.at({ x, y: y - 300 * s, s, id: o.id || "chick" }, g => {
    armDraw(g, t, { dress: d, bumps: o.bumps === undefined ? 1 : o.bumps, ext: o.ext === undefined ? 200 : o.ext });
    const hx = -340, hy = -190;
    if (d > .5) g.line([[30, -20], [150, 90], [300, 40]], { w: 12, color: "#d9a98c", soft: true });
    if (hk > 0) g.at({ a: hk }, g => {
      if (o.wink) g.line([[hx - 50, hy - 22], [hx - 30, hy - 8], [hx - 8, hy - 22]], { w: 10, color: "#2a1c18", soft: true });
      else { g.circle(hx - 28, hy - 14, 17, { fill: "#2a1c18", line: 0 }); g.circle(hx - 33, hy - 20, 6, { fill: "#fff", line: 0 }); g.line([[hx - 56, hy - 38], [hx - 2, hy - 28]], { w: 9, color: "#8a5a48" }); }
    });
    if (beak > 0 && off < 1) g.at({ x: hx - 90 - off * 500, y: hy + 18 + off * 250, s: beak, r: -off * 200 }, g => {
      g.shape([[10, -36], [-95, 0], [10, 8]], { fill: "#d9a45c" });
      g.shape([[10, 10], [-62, 14], [8, 40]], { fill: "#bd8844" });
    });
    if (comb > 0 && off < 1) g.at({ x: hx + 10 + off * 260, y: hy - 82 - off * 650, s: comb, r: (1 - comb) * -50 + off * 250 + wave(t, 1.6, 4) }, g => {
      g.shape([[-70, 10], [-85, -45], [-40, -55], [-25, -100], [20, -70], [55, -95], [70, -45], [110, -30], [100, 35], [60, 5], [0, -5]], { fill: "#d98c99", soft: true, shade: true });
    });
  });
}

/* sam's furry ancestor. x,y = feet, h = height when standing */
function gran(g, t, o = {}) {
  const x = o.x === undefined ? 540 : o.x, y = o.y === undefined ? 1310 : o.y, h = o.h || 1000;
  const hairy = o.hairy === undefined ? 1 : k01(o.hairy), fl = k01(o.fluff), sit = k01(o.sit), pose = k01(o.pose), wv = k01(o.wave), hug = k01(o.hug), swell = k01(o.swell), quilt = k01(o.quilt);
  const col = tint("#a9784f", FUR, hairy), sp = (14 + 34 * hairy) * (1 + fl), grow = 1 + fl * .3, drop = sit * 200;
  const wild = o.wild !== false, face = o.face || { mood: "calm" };
  g.at({ x, y, s: h / 1000, sx: o.turn < 0 ? -1 : 1, id: o.id || "gran" }, g => {
    g.at({ y: drop }, g => {
      if (wild) furBlob(g, 0, -760, 175 * grow, 215, sp * 1.8, 20, col);
      else furBlob(g, 0, -840, 165, 165, sp, 20, col);
    });
    for (const s of [-1, 1]) {
      const knee = [s * mix(95, 250, sit), mix(-170, -90, sit)], foot = [s * mix(100, 130, sit), -20];
      g.line([[s * 80, -310 + drop], knee, [foot[0], -18 - 60 * grow]], { w: 115 * grow, color: col, soft: true });
      furBlob(g, knee[0], knee[1], 55 * grow, 60, sp * .6, 9, col, false);
      g.oval(foot[0] + s * 25, -18, 150, 58, { fill: SAM_SKIN });
    }
    g.at({ y: drop, r: pose * 6 }, g => {
      if (swell > 0) furBlob(g, 0, -470, 190 + 270 * swell, 250 + 90 * swell, sp + 45 * swell, 36, col);
      furBlob(g, 0, -500, 185 * grow, 255 * (1 + fl * .1), sp, 26, col);
      for (let i = 0; i < 12; i++) {
        const px = (rnd(i + 9) - .5) * 260, py = -660 + rnd(i + 23) * 330;
        g.line([[px - 14, py], [px, py + 38], [px + 16, py + 8]], { w: 9, color: tint(col, "#c9925f", .35) });
      }
      if (quilt > 0) {
        for (const k of [-1, 0, 1]) {
          g.line([[k * 190 - 150, -720], [k * 190 + 150, -250]], { w: 9, color: "#f1d7b0", dash: [26, 20], draw: quilt });
          g.line([[k * 190 + 150, -720], [k * 190 - 150, -250]], { w: 9, color: "#f1d7b0", dash: [26, 20], draw: quilt });
        }
      }
      for (const s of [-1, 1]) {
        const sh = [s * 140, -660];
        let el = [s * 240 * grow, -500], hd = [s * 235 * grow, -340];
        const to = (e, q, k) => { el = [mix(el[0], e[0], k), mix(el[1], e[1], k)]; hd = [mix(hd[0], q[0], k), mix(hd[1], q[1], k)]; };
        if (s > 0) { to([400, -700], [385 + wave(t, .6, 40) * wv, -910], wv); to([410, -710], [305, -950], pose); }
        else to([-320, -500], [-160, -430], pose);
        to([s * 230, -500], [s * 45, -660], hug);
        const armc = tint(col, "#c9925f", .28);
        furBlob(g, el[0], el[1], 44 * grow, 44 * grow, sp * .7, 9, armc, false);
        g.line([sh, el, hd], { w: 92 * grow + 14, color: "#22304a", soft: true });
        g.line([sh, el, hd], { w: 92 * grow, color: armc, soft: true });
        g.circle(hd[0], hd[1], 42, { fill: SAM_SKIN });
      }
      samHead(g, 0, -840, 128, { face, turn: o.look, a: pose * 8 + (o.a || 0) });
      if (wild) for (const s of [-1, 1]) g.shape([[s * 95, -950], [s * 190, -900], [s * 155, -860], [s * 225, -790], [s * 165, -770], [s * 205, -690], [s * 125, -720], [s * 122, -840]], { fill: col });
      g.shape([[-135, -880], [-120, -970], [-40, -1000 - 20 * hairy], [60, -1000], [130, -945], [135, -870], [85, -925], [40, -900], [5, -940], [-50, -905], [-85, -930]], { fill: col });
    });
  });
}

/* grey cat facing us. x,y = paws; h = calm height; puff 0..1 makes it 1.9 times as high */
function cat(g, t, o = {}) {
  const x = o.x === undefined ? 540 : o.x, y = o.y === undefined ? 1310 : o.y, h = o.h || 450, p = k01(o.puff), lick = k01(o.lick);
  const GREY = "#8d929e", mood = o.face && o.face.mood ? (Array.isArray(o.face.mood) ? o.face.mood[0] : o.face.mood) : (p > .5 ? "angry" : "calm");
  g.at({ x, y, s: h / 1000 * (1 + .9 * p), id: o.id || "cat" }, g => {
    const calm = [[200, -90], [380, -90], [430, -280], [360, -430]], wild = [[200, -130], [470, -230], [450, -700], [330, -1040]];
    const P = calm.map((q, i) => [mix(q[0], wild[i][0], p), mix(q[1], wild[i][1], p)]);
    if (p > .02) {
      const bez = f => [0, 1].map(j => Math.pow(1 - f, 3) * P[0][j] + 3 * Math.pow(1 - f, 2) * f * P[1][j] + 3 * (1 - f) * f * f * P[2][j] + f * f * f * P[3][j]);
      const inner = [], outer = [], w = mix(28, 62, p);
      let tip = P[3];
      for (let i = 0; i <= 22; i++) {
        const f = i / 22, q = bez(f), a = bez(Math.max(0, f - .01)), b = bez(Math.min(1, f + .01));
        const len = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, tx = (b[0] - a[0]) / len, ty = (b[1] - a[1]) / len;
        const e = i % 2 ? 50 * p : 0;
        inner.push([q[0] + ty * w, q[1] - tx * w]);
        outer.push([q[0] - ty * (w + e) + tx * e * .5, q[1] + tx * (w + e) + ty * e * .5]);
        if (i === 22) tip = [q[0] + tx * (w + 30 * p), q[1] + ty * (w + 30 * p)];
      }
      g.shape(inner.concat([tip], outer.reverse()), { fill: "#7b808d", shade: true });
    } else g.line(P, { w: 55, color: GREY, soft: true });
    const catLeg = (from, to, w) => {
      g.line([[from[0], from[1] + 14], to], { w: w + 14, color: "#22304a" });
      g.line([from, to], { w, color: GREY });
    };
    if (p > .02) {
      for (const s of [-1, 1]) for (const k of [130, 290]) catLeg([s * k * .8, mix(-280, -520, p)], [s * k, -20], 80);
      furBlob(g, 0, -340 - 280 * p, 250 + 110 * p, 250 + 40 * p, 20 + 95 * p, 30, GREY);
    } else g.shape([[-150, -600], [150, -600], [270, -250], [240, -20], [-240, -20], [-270, -250]], { fill: GREY, soft: true, shade: true });
    g.oval(0, mix(-330, -470, p), 230, mix(340, 240, p), { fill: "#f7f5f1", line: 0 });
    for (const s of [-1, 1]) {
      if (!(s < 0 && lick > .3)) { catLeg([s * 85, mix(-230, -390, p)], [s * 90, -35], 90); g.oval(s * 95, -28, 130, 68, { fill: "#f7f5f1" }); }
    }
    g.at({ y: mix(-690, -560, p), r: -lick * 12 }, g => {
      const ears = () => {
        for (const s of [-1, 1]) {
          g.shape([[s * 70, -170 - 85 * p], [s * (230 + 35 * p), -310 - 40 * p], [s * 225, -40 - 85 * p]], { fill: GREY });
          g.shape([[s * 112, -168 - 85 * p], [s * (205 + 30 * p), -258 - 45 * p], [s * 198, -95 - 85 * p]], { fill: "#e7a6ab", line: 0 });
        }
      };
      if (p > .02) { furBlob(g, 0, 0, 215, 180, 55 * p, 18, GREY); ears(); }
      else { ears(); g.oval(0, 0, 450, 390, { fill: GREY, shade: true }); }
      g.oval(0, 85, 210, 140, { fill: "#f7f5f1", line: 0 });
      const big = mood === "shocked" || mood === "scared";
      for (const s of [-1, 1]) {
        if (mood === "happy" || mood === "proud" || lick > .5) g.line([[s * 145, -20], [s * 95, -50], [s * 45, -20]], { w: 17, color: "#2a2d33", soft: true });
        else {
          g.oval(s * 95, -30, big ? 135 : 115, big ? 140 : 100, { fill: "#8fd45a" });
          g.oval(s * 95, -30, big ? 66 : 28, big ? 80 : 80, { fill: "#1d2420", line: 0 });
          g.circle(s * 95 - 18, -55, 13, { fill: "#fff", line: 0 });
          if (mood === "angry") g.line([[s * 170, -125], [s * 35, -68]], { w: 26, color: "#3c404a" });
        }
        for (const k of [0, 1]) g.line([[s * 100, 68 + k * 34], [s * 290, 42 + k * 70]], { w: 7, color: "#3c404a" });
      }
      g.shape([[-28, 40], [28, 40], [0, 68]], { fill: "#e7808c" });
      if (mood === "angry") { g.oval(0, 125, 130, 105, { fill: "#6b2231" }); for (const s of [-1, 1]) g.shape([[s * 50, 82], [s * 18, 85], [s * 32, 128]], { fill: "#fff", line: 0 }); }
      else if (big) g.oval(0, 115, 60, 75, { fill: "#6b2231" });
      else g.line([[-48, 98], [-22, 112], [0, 78], [22, 112], [48, 98]], { w: 10, color: "#3c404a" });
      if (lick > .3) g.oval(-45, 135 + wave(t, .5, 14), 55, 75, { fill: "#ef8b96" });
    });
    if (lick > .3) {
      const paw = [[-150, -250], [-240, -370], [-95, -510]];
      g.line(paw, { w: 122, color: "#22304a", soft: true });
      g.line(paw, { w: 108, color: GREY, soft: true });
      g.circle(-90, -520, 62, { fill: "#f7f5f1" });
    }
  });
}

/* sandy dog, side view, looks left by default. x,y = paws */
function dog(g, t, o = {}) {
  const x = o.x === undefined ? 540 : o.x, y = o.y === undefined ? 1310 : o.y, h = o.h || 400, turn = o.turn === undefined ? -1 : o.turn;
  const sc = k01(o.scared), bark = k01(o.bark), walk = o.walk || 0, TAN = "#d8a866", EAR = "#a8743f";
  const mood = o.face && o.face.mood ? (Array.isArray(o.face.mood) ? o.face.mood[0] : o.face.mood) : (sc > .5 ? "scared" : "happy");
  g.at({ x, y, s: h / 1000, sx: turn < 0 ? -1 : 1, id: o.id || "dog" }, g => {
    const low = sc * 90;
    const tail = [[-300, -470 + low], [mix(-470, -440, sc), mix(-600, -270, sc)], [mix(-440, -200, sc), mix(-800, -110, sc)]];
    g.line(tail, { w: 75, color: TAN, soft: true });
    const leg = (lx, ph, col) => { const sw = walk ? Math.sin(walk * Math.PI * 2 + ph) : 0; g.line([[lx, -380 + low], [lx + sw * 60, -40 - Math.max(0, sw) * 60]], { w: 100, color: col }); g.oval(lx + sw * 60 + 30, -34 - Math.max(0, sw) * 60, 145, 68, { fill: col }); };
    leg(-180, Math.PI, dark(TAN)); leg(180, 0, dark(TAN));
    g.oval(-30, -440 + low, 700, 350, { fill: TAN, shade: true });
    leg(-280, 0, TAN); leg(240, Math.PI, TAN);
    g.at({ x: mix(290, 270, sc), y: mix(-700, -530, sc), r: sc * 14 }, g => {
      g.line([[-150, 200], [-20, 40]], { w: 200, color: TAN });
      g.line([[-190, 70], [0, 190]], { w: 62, color: "#1f9d99" });
      g.circle(-30, 185, 36, { fill: "#f2c744" });
      g.oval(0, 0, 410, 380, { fill: TAN, shade: true });
      if (bark > .3) {
        const drop = wave(t, .3, 8);
        g.shape([[70, 90], [180, 130], [295, 115], [292, 170 + drop], [235, 212 + drop], [140, 205 + drop], [80, 160]], { fill: "#f0d3a4", soft: true });
        g.shape([[95, 105], [190, 115], [278, 112], [245, 170 + drop], [160, 175 + drop], [105, 145]], { fill: "#7a2a35", soft: true });
        g.oval(205, 166 + drop, 100, 34, { fill: "#ef8b96" });
      }
      g.oval(185, 45, 270, 170, { fill: "#f0d3a4" });
      g.oval(308, 10, 100, 78, { fill: "#33231d" });
      if (bark <= .3) g.line(sc > .5 ? [[130, 110], [185, 92], [245, 110]] : [[130, 90], [185, 120], [255, 90]], { w: 14, color: "#5a3a2a", soft: true });
      const wide = mood === "scared" || mood === "shocked" || mood === "worried";
      g.circle(70, -65, wide ? 56 : 42, { fill: "#fff" });
      g.circle(wide ? 76 : 82, -62, wide ? 22 : 30, { fill: "#2a1c18", line: 0 });
      g.line(wide ? [[5, -125], [130, -170]] : mood === "angry" ? [[10, -165], [130, -115]] : [[20, -140], [125, -148]], { w: 20, color: EAR });
      g.at({ x: -100, y: -130, r: mix(25, -5, sc) - bark * 10 }, g => g.shape([[-20, -40], [60, -20], [30, 160], [-30, mix(230, 330, sc)], [-130, mix(190, 290, sc)], [-110, 30]], { fill: EAR, soft: true, shade: true }));
    });
  });
}

function show_sam(g, t) {
  g.fill(["#cfe8f5", "#eef6fa"]); g.ground(1310, "#b9d6a0");
  sam(g, t, { x: 330, y: 1310, h: 700, face: { mood: t < 1 ? "calm" : "shocked" }, do: t < 1 ? [] : [shrug(ease(t, 1, 1.3))] });
  sam(g, t, { part: "head", x: 800, y: 500, h: 360, shoulders: true, face: { mood: "happy" } });
  sam(g, t, { part: "arm", x: 640, y: 1600, w: 800, bumps: ease(t, .3, 1.4) });
}
function show_tug(g, t) {
  g.fill(["#c96f7e", "#a94f63"]); g.ground(1310, "#8e3f55");
  tug(g, t, { x: 540, y: 1310, h: 1100, pull: ease(t, .8, 1.3), face: { mood: t < 1 ? "happy" : "proud" } });
}
function show_skin(g, t) {
  skin(g, t, { stand: ease(t, .5, 1.5), nerve: true, flash: lin(t, 0, .6), face: { mood: t < .8 ? "calm" : "proud" } });
}
function show_chick(g, t) {
  g.fill(["#fbecc4", "#fff6e0"]);
  chick(g, t, { x: 540, y: 1200, dress: ease(t, .2, 1), wink: t > 1.5 });
}
function show_gran(g, t) {
  g.fill(["#8fa8c8", "#d8cfc0"]); g.ground(1310, "#8ea46c");
  gran(g, t, { x: 540, y: 1310, h: 950, fluff: ease(t, .4, .9), pose: ease(t, 1, 1.5), face: { mood: t < 1 ? "calm" : "proud" } });
}
function show_cat(g, t) {
  g.fill(["#6b4a8f", "#8c6bb0"]); g.ground(1310, "#57407a");
  cat(g, t, { x: 540, y: 1310, h: 470, puff: ease(t, .6, 1.1), lick: t < .5 ? 1 : 0 });
}
function show_dog(g, t) {
  g.fill(["#cfe8f5", "#eef6fa"]); g.ground(1310, "#8cc46a");
  dog(g, t, { x: 540, y: 1310, h: 600, bark: t < 1 ? 1 : 0, scared: ease(t, 1, 1.5) });
}
