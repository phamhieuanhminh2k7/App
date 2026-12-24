// the test page: records every text, draws one piece for one set of props
var KINDS = {}, __errors = {};
(function () {
  const C = CanvasRenderingContext2D.prototype; let rec = null;
  for (const name of ["fillText", "strokeText"]) {
    const real = C[name];
    C[name] = function (txt, x, y, mw) {
      if (rec && String(txt).trim()) {
        const m = this.measureText(String(txt)), T = this.getTransform();
        let w = m.width, squeeze = 1; if (mw != null && mw < w) { squeeze = mw / w; w = mw; }
        const l = x - (this.textAlign === "center" ? w / 2 : this.textAlign === "right" || this.textAlign === "end" ? w : 0);
        const up = m.actualBoundingBoxAscent, down = m.actualBoundingBoxDescent;
        const P = [[l, y - up], [l + w, y - up], [l, y + down], [l + w, y + down]].map(([a, b]) => [T.a * a + T.c * b + T.e, T.b * a + T.d * b + T.f]);
        const xs = P.map(q => q[0]), ys = P.map(q => q[1]);
        const size = parseFloat((/([\d.]+)px/.exec(this.font) || [0, 0])[1]) * Math.hypot(T.a, T.b);
        const bb = [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)].map(Math.round);
        rec.push({ txt: String(txt), b: bb, contrast: window.__probe && name === "fillText" ? window.__contrast(this, bb, this.fillStyle) : null, size: Math.round(size), a: +this.globalAlpha.toFixed(2), stroke: name === "strokeText", squeeze: +squeeze.toFixed(2) });
      }
      return mw == null ? real.call(this, txt, x, y) : real.call(this, txt, x, y, mw);
    };
  }
  let cv, c, small, sc;
  const lum = (r, g, b) => { const f = v => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }; return .2126 * f(r) + .7152 * f(g) + .0722 * f(b); };
  window.__contrast = (ctx, b, style) => {
    if (typeof style !== "string") return null; const m = /^#([0-9a-f]{6})/i.exec(style); if (!m) return null;
    const x = Math.max(0, b[0]), y = Math.max(0, b[1]), w = Math.min(1080, b[2]) - x, h = Math.min(1920, b[3]) - y; if (w < 2 || h < 2) return null;
    const d = ctx.getImageData(x, y, w, h).data, L = []; for (let i = 0; i < d.length; i += 4 * 7) L.push(lum(d[i], d[i + 1], d[i + 2])); L.sort((a, b) => a - b);
    const under = L[L.length >> 1], v = parseInt(m[1], 16), ink = lum(v >> 16, (v >> 8) & 255, v & 255);
    return +((Math.max(under, ink) + .05) / (Math.min(under, ink) + .05)).toFixed(2);
  };
  function setup() { if (cv) return; cv = document.createElement("canvas"); cv.width = 1080; cv.height = 1920; c = cv.getContext("2d"); small = document.createElement("canvas"); small.width = 135; small.height = 240; sc = small.getContext("2d", { willReadFrequently: true }); }
  const paint = (K, p) => { c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.fillStyle = p.col.ground; c.fillRect(0, 0, 1080, 1920); c.save(); K.draw(c, p, { W: 1080, H: 1920 }); c.restore(); };
  const grab = () => { sc.drawImage(cv, 0, 0, 135, 240); const d = sc.getImageData(0, 0, 135, 240).data; let s = ""; for (let i = 0; i < d.length; i += 4) s += String.fromCharCode(d[i], d[i + 1], d[i + 2]); return btoa(s); };
  window.__loaded = id => { const K = KINDS[id]; if (!K) return "did not load" + (__errors[id] ? ": " + __errors[id] : ""); for (const f of ["draw", "box", "report"]) if (typeof K[f] !== "function") return "has no function " + f; return ""; };
  window.__one = (id, p, again, probe) => {
    window.__probe = probe;
    setup(); const K = KINDS[id]; const r = { texts: [], error: "" };
    try {
      rec = r.texts; paint(K, p); rec = null; r.img = grab();
      if (again) { paint(K, p); r.unsteady = grab() !== r.img; }
      const b = K.box(p); r.box = Array.isArray(b) && b.every(Number.isFinite) ? b.map(Math.round) : null;
      const rep = K.report(p) || {}; r.state = String(rep.state); r.anchors = JSON.parse(JSON.stringify(rep.anchors || {}));
    } catch (e) { rec = null; r.error = e.message; }
    return r;
  };
  window.__shot = () => cv.toDataURL("image/png");
  // a whole video's frame: rows = [{piece, props, a}]
  let tiny, tc;
  window.__film = rows => { setup(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.fillStyle = window.__ground; c.fillRect(0, 0, 1080, 1920); const errs = [];
    for (const r of rows) { c.save(); c.globalAlpha = r.a; try { KINDS[r.piece].draw(c, r.props, { W: 1080, H: 1920 }); } catch (e) { errs.push(r.piece + ": " + e.message); } c.restore(); c.setTransform(1, 0, 0, 1, 0, 0); }
    return errs; };
  window.__small = () => { if (!tiny) { tiny = document.createElement("canvas"); tiny.width = 270; tiny.height = 480; tc = tiny.getContext("2d"); tc.imageSmoothingQuality = "high"; } tc.drawImage(cv, 0, 0, 270, 480); return tiny.toDataURL("image/png"); };
})();
