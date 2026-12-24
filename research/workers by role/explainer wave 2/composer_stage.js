// CODE's part for way 5: one big world drawn by STAGE (Sonnet); code moves the camera and sets the states from TABLE.
globalThis.CAMERA = true;
const C_LINES = TIMES.lines, C_TWEAK = (typeof TWEAK === "object" && TWEAK) || {}, C_PARTS = ["fridge", "food", "thermostat", "evaporator", "compressor", "condenser", "valve"];
const rowAt = i => TABLE[i] || {};
function camOf(i) { const f = rowAt(i).focus; const b = BOXES[f]; if (!b || f === "fridge") return [540, 800, 1];
  const z = Math.max(1, Math.min(2.2, 760 / Math.max(b[2] - b[0], b[3] - b[1]))), cx = (b[0] + b[2]) / 2, cy = (b[1] + b[3]) / 2;
  return [Math.max(540 / z, Math.min(1080 - 540 / z, cx)), Math.max(960 / z - 120, Math.min(1920 - 960 / z, cy + 160 / z)), z]; }
function stateAt(i) { const s = {}; for (const p of C_PARTS) s[p] = { on: p === "compressor" ? 0 : 1, hot: p === "condenser" ? 1 : p === "food" ? .8 : 0 };
  for (let k = 0; k <= i; k++) { const r = rowAt(k); for (const key of ["on", "hot"]) for (const [p, v] of Object.entries(r[key] || {})) if (s[p]) s[p][key] = +v; } return s; }
function view(g, i, t) {
  const r = rowAt(i), L = C_LINES[i], start = i ? L.s - .3 : 0, k = ease(t, start, start + .8), S0 = stateAt(Math.max(0, i - 1)), S1 = stateAt(i);
  const st = { t }; for (const p in S1) { const tw = C_TWEAK[p] || {}; st[p] = { on: S0[p].on + (S1[p].on - S0[p].on) * k, hot: S0[p].hot + (S1[p].hot - S0[p].hot) * k, color: tw.color, scale: tw.scale || 1 }; }
  st.flow = r.flow !== undefined ? +r.flow : st.compressor.on; st.heat = r.heat || "none";
  const a = camOf(Math.max(0, i - 1)), b = camOf(i), drift = 1 + .03 * Math.min(1, (t - start) / 4);
  g.cam({ x: a[0] + (b[0] - a[0]) * k, y: a[1] + (b[1] - a[1]) * k, zoom: (a[2] + (b[2] - a[2]) * k) * drift }, g => STAGE(g, st));
  if (r.word) g.at({ x: 540, y: 150, s: Math.min(1.06, pop(t, start + .15)) }, g => g.text(String(r.word).toUpperCase(), 0, 0, { size: Math.min(100, 1500 / Math.max(8, String(r.word).length)), color: "#ffffff", plate: "#22304a" }));
}
C_LINES.forEach((L, i) => scene(i ? L.s - .3 : 0, i + 1 < C_LINES.length ? C_LINES[i + 1].s - .3 : TIMES.length, (g, t) => view(g, i, t)));
