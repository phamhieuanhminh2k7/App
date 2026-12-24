// CODE's part for ways 2 and 4: works out every position and second from TABLE (rows the workers wrote) and the kit P.
const C_LINES = TIMES.lines, C_TWEAK = (typeof TWEAK === "object" && TWEAK) || {};
const C_PARTS = ["food", "thermostat", "evaporator", "compressor", "condenser", "valve"];
const rowAt = i => TABLE[i] || {};
function stateAt(i) { const s = {}; for (const p of C_PARTS.concat("fridge")) s[p] = { on: p === "compressor" ? 0 : 1, hot: p === "condenser" ? 1 : p === "food" ? .8 : 0 };
  for (let k = 0; k <= i; k++) { const r = rowAt(k); for (const key of ["on", "hot"]) for (const [p, v] of Object.entries(r[key] || {})) if (s[p]) s[p][key] = +v; } return s; }
const C_HOME = { food: [345, 930, .72], thermostat: [430, 640, .52], evaporator: [320, 390, .8], compressor: [770, 1170, .85], condenser: [870, 640, 1.0], valve: [300, 1270, .5] };
const C_SEG = [["evaporator", "compressor", 0, 1], ["compressor", "condenser", 1, 1], ["condenser", "valve", .6, 0], ["valve", "evaporator", 0, 0]];   // from, to, hot, gas
function draw1(g, name, x, y, s, st, t, pop_) {
  const tw = C_TWEAK[name === "cabinet" ? "fridge" : name] || {}, id = name === "cabinet" ? "fridge" : name;
  g.at({ x, y, s: s * (tw.scale || 1) * pop_, id }, g => P[name](g, { t, on: st.on, hot: st.hot, color: tw.color }));
}
function flowLine(g, pts, hot, gas, t, moving, sc) {
  g.at({ id: "coolant" }, g => { g.line(pts, { w: 34 * sc, color: "#22304a" }); g.line(pts, { w: 22 * sc, color: hot > .5 ? "#f6b08a" : "#bfe0f7" });
    const L = []; let z = 0; for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); L.push([z, d, pts[i - 1], pts[i]]); z += d; }
    const gap = 110 * sc; for (let d = (moving ? (t * 170) % gap : 20); d < z; d += gap) { const q = L.find(q => d >= q[0] && d <= q[0] + q[1]); if (!q) continue; const k = (d - q[0]) / q[1]; g.at({ x: q[2][0] + (q[3][0] - q[2][0]) * k, y: q[2][1] + (q[3][1] - q[2][1]) * k, s: sc * .9 }, g => P.blob(g, { t, hot, gas })); } });
}
function heatFlow(g, from, to, t, sc) { g.at({ id: "heat" }, g => { for (let i = 0; i < 4; i++) { const k = (t * .55 + i / 4) % 1; g.at({ x: from[0] + (to[0] - from[0]) * k, y: from[1] + (to[1] - from[1]) * k + 30 * Math.sin(k * 9 + i), s: sc * (.7 + .4 * Math.sin(k * 3.14)), a: Math.min(1, 4 * k, 4 * (1 - k)) }, g => P.heat(g, { t })); } }); }
function view(g, i, t) {
  const r = rowAt(i), L = C_LINES[i], start = i ? L.s - .3 : 0, k = Math.min(1, Math.max(0, (t - start) / .5)), S0 = stateAt(Math.max(0, i - 1)), S1 = stateAt(i);
  const st = {}; for (const p in S1) st[p] = { on: S0[p].on + (S1[p].on - S0[p].on) * k, hot: S0[p].hot + (S1[p].hot - S0[p].hot) * k };
  const prev = i ? rowAt(i - 1) : null, same = prev && prev.view === r.view && JSON.stringify(prev.parts) === JSON.stringify(r.parts), pp = same ? 1 : .9 + .1 * Math.min(1.08, pop(t, start, .45));
  const flow = r.flow !== false && st.compressor.on > .5 || r.flow === true, heat = r.heat || "none", parts = (r.parts || []).filter(p => C_PARTS.includes(p) || p === "fridge");
  const nm = p => p === "fridge" ? "cabinet" : p, segOf = p => C_SEG.find(s => s[1] === p) || C_SEG[3];
  g.at({}, g => P.background(g, { t }));
  if (r.view === "big" && parts.length) {
    const p = parts[0], into = segOf(p), out = C_SEG.find(s => s[0] === p) || C_SEG[0], s = p === "fridge" ? 1.0 : 1.75;
    if (p !== "fridge" && p !== "thermostat" && p !== "food") { flowLine(g, [[-20, 300], [220, 330], [420, 640]], into[2], into[3], t, flow, 1.3); flowLine(g, [[660, 840], [860, 1180], [1100, 1220]], out[2], out[3], t, flow, 1.3); }
    draw1(g, nm(p), 540, 760, s, st[p], t, pp);
    if (heat === "out" || heat === "both") heatFlow(g, [720, 650], [990, 330], t, 1.6);
    if (heat === "in" || (heat === "both" && p !== "condenser")) heatFlow(g, [110, 1130], [380, 860], t, 1.6);
  } else if (r.view === "pair" && parts.length > 1) {
    const [a, b] = parts, seg = segOf(b);
    flowLine(g, [[800, 520], [930, 600], [930, 900], [780, 1010]], seg[2], seg[3], t, flow, 1.4);
    draw1(g, nm(a), 480, 510, a === "fridge" ? .56 : 1.25, st[a], t, pp); draw1(g, nm(b), 480, 1080, b === "fridge" ? .5 : 1.25, st[b], t, pp);
    if (heat === "out" || heat === "both") heatFlow(g, b === "condenser" ? [700, 1080] : [650, 500], b === "condenser" ? [1000, 760] : [1000, 250], t, 1.3);
    if (heat === "in") heatFlow(g, a === "food" ? [480, 640] : [480, 950], a === "food" ? [480, 960] : [480, 660], t, 1.3);
  } else {                                                                    // the whole loop
    draw1(g, "cabinet", 340, 750, 1.0, st.fridge, t, 1);
    for (const [a, b, hot, gas] of C_SEG) { const A = C_HOME[a], B = C_HOME[b]; const pts = a === "evaporator" ? [[A[0], A[1]], [650, 390], [650, 1170], [B[0], B[1]]] : a === "compressor" ? [[A[0], A[1]], [970, 1170], [970, 700], [B[0], B[1]]] : a === "condenser" ? [[A[0], A[1]], [870, 360], [1030, 360], [1030, 1340], [520, 1340], [B[0], B[1]]] : [[A[0], A[1]], [80, 1270], [80, 390], [B[0], B[1]]]; flowLine(g, pts, hot, gas, t, flow, .8); }
    for (const p of C_PARTS) { const [x, y, s] = C_HOME[p]; draw1(g, p, x, y, s * (r.focus === p ? 1.25 : 1), st[p], t, r.focus === p ? 1 + .04 * Math.sin(t * 7) : 1); }
    if (heat === "out" || heat === "both") heatFlow(g, [880, 560], [1000, 160], t, 1.1);
    if (heat === "in" || heat === "both") heatFlow(g, [345, 850], [320, 480], t, 1.1);
  }
  if (r.word) g.at({ x: 540, y: 150, s: Math.min(1.06, pop(t, start + .15)) }, g => g.text(String(r.word).toUpperCase(), 0, 0, { size: Math.min(100, 1500 / Math.max(8, String(r.word).length)), color: "#ffffff", plate: "#22304a" }));
}
C_LINES.forEach((L, i) => scene(i ? L.s - .3 : 0, i + 1 < C_LINES.length ? C_LINES[i + 1].s - .3 : TIMES.length, (g, t) => view(g, i, t)));
