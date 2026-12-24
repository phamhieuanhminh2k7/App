// node kittest.mjs parts|stage <file.js>  -> JSON list of faults of a drawing kit, before any cheap worker uses it
import fs from "node:fs"; import { run, IDS } from "./check.mjs";
const [kind, file] = process.argv.slice(2), code = fs.readFileSync(file, "utf8"), F = [];
const PARTS = ["cabinet", "food", "thermostat", "evaporator", "compressor", "condenser", "valve", "blob", "heat", "background"];
const STATES = [["off", { on: 0, hot: 0 }, 1.2], ["on", { on: 1, hot: 0 }, 1.2], ["hot", { on: 1, hot: 1 }, 1.2], ["later", { on: 1, hot: 0 }, 1.9], ["red", { on: 1, hot: 0, color: "#e01010" }, 1.2]];
const nameId = p => p === "cabinet" ? "fridge" : p === "blob" ? "coolant" : p === "background" ? "fridge" : p;
function load(video, n) { const words = [{ w: "a", s: .2, e: .5, line: 1 }]; fs.writeFileSync(file + ".kt.json", JSON.stringify({ fps: 30, length: n, lines: [{ text: "a", s: .2, e: .5 }], words })); fs.writeFileSync(file + ".kt.js", video); const R = run(file + ".kt.js", file + ".kt.json"); fs.rmSync(file + ".kt.js"); fs.rmSync(file + ".kt.json"); return R; }
const red = o => o && [...o.cols.keys()].some(k => { const [r, g, b] = k.split(",").map(Number); return r > 170 && g < 70 && b < 70; });
if (kind === "parts") {
  for (const p of PARTS) {
    const R = load(code + `\n;const __S = ${JSON.stringify(STATES)};\n__S.forEach((s, i) => scene(i, i + 1, (g, t) => { if (${p === "background"}) return g.at({ id: "${nameId(p)}" }, g => P.${p}(g, { t: s[2], ...s[1] })); g.fill("#ffffff"); g.at({ x: 540, y: 900, id: "${nameId(p)}" }, g => P.${p}(g, { t: s[2], ...s[1] })); }));`, STATES.length);
    if (R.errors.length) { F.push(`P.${p}: ${R.errors[0].msg.slice(0, 200)}`); continue; }
    if (p === "background") continue;
    const at = i => R.frames[i * 5 + 1]?.ids[nameId(p)], a = at(1); if (!a?.box) { F.push(`P.${p}: draws nothing`); continue; }
    const [x0, y0, x1, y1] = a.box.map((v, i) => Math.round(v - (i % 2 ? 900 : 540))), lim = p === "cabinet" ? [290, 520] : p === "blob" ? [34, 34] : p === "heat" ? [70, 70] : [215, 215];
    if (x0 < -lim[0] || x1 > lim[0] || y0 < -lim[1] || y1 > lim[1]) F.push(`P.${p}: leaves its box: it reaches x ${x0}..${x1}, y ${y0}..${y1}; allowed +-${lim[0]} by +-${lim[1]} round (0,0)`);
    const need = p === "cabinet" ? 850 : p === "blob" ? 36 : p === "heat" ? 70 : 300; if (Math.max(x1 - x0, y1 - y0) < need) F.push(`P.${p}: too small, ${x1 - x0} by ${y1 - y0}; its longer side must be at least ${need}`);
    if (["compressor", "evaporator", "condenser", "thermostat"].includes(p) && at(0)?.sig === a.sig && at(3)?.sig === a.sig) F.push(`P.${p}: looks the same with s.on 0 and 1 and at different s.t; it must visibly work when on`);
    if (["compressor", "evaporator", "condenser", "blob"].includes(p) && at(2)?.sig === a.sig) F.push(`P.${p}: looks the same with s.hot 0 and 1; hot must be orange-red, cold blue`);
    if (!["blob", "heat", "cabinet"].includes(p) && !red(at(4))) F.push(`P.${p}: s.color is not used as the main colour of the part`);
  }
} else {
  const ALL = IDS.filter(i => !["coolant", "heat"].includes(i)), st = (o, extra) => Object.fromEntries(ALL.map(p => [p, { on: 1, hot: .5, scale: 1, ...o }]).concat([["t", 1.2], ["flow", 1], ["heat", "both"], ...(extra || [])]));
  const states = [st({}), st({ on: 0 }, [["flow", 0], ["heat", "none"]]), st({ hot: 1 }), st({}, [["t", 1.9]]), (() => { const s = st({}); s.compressor.color = "#e01010"; s.compressor.scale = 1.4; return s; })()];
  const R = load(code + `\n;const __S = ${JSON.stringify(states)};\n__S.forEach((s, i) => scene(i, i + 1, (g, t) => STAGE(g, s)));\nif (typeof BOXES !== "object") throw Error("BOXES is missing");`, states.length);
  if (R.errors.length) F.push(`STAGE: ${R.errors[0].msg.slice(0, 250)}`);
  else {
    const fr = R.frames[1], B = {}; const lit = (i, id) => R.frames[i * 5 + 1]?.ids[id];
    for (const id of IDS) { const o = fr.ids[id]; if (!o?.box) { F.push(`STAGE: the part "${id}" is not drawn in a group with id "${id}" when everything is on`); continue; } const b = o.box.map(Math.round); B[id] = b;
      if (b[0] < 0 || b[2] > 1080 || b[1] < 200 || b[3] > 1385) F.push(`STAGE: "${id}" must stay inside x 0..1080, y 200..1380; it reaches x ${b[0]}..${b[2]}, y ${b[1]}..${b[3]}`);
      if (!["fridge", "coolant", "heat"].includes(id) && Math.max(b[2] - b[0], b[3] - b[1]) < 180) F.push(`STAGE: "${id}" is too small (${b[2] - b[0]} by ${b[3] - b[1]}); longer side at least 180`); }
    const parts = ["food", "thermostat", "evaporator", "compressor", "condenser", "valve"];
    for (let i = 0; i < parts.length; i++) for (let j = 0; j < i; j++) { const a = B[parts[i]], b = B[parts[j]]; if (!a || !b) continue; const w = Math.min(a[2], b[2]) - Math.max(a[0], b[0]), h = Math.min(a[3], b[3]) - Math.max(a[1], b[1]); if (w > 0 && h > 0 && w * h > .2 * Math.min((a[2] - a[0]) * (a[3] - a[1]), (b[2] - b[0]) * (b[3] - b[1]))) F.push(`STAGE: "${parts[i]}" and "${parts[j]}" lie on each other (boxes ${a.join(",")} and ${b.join(",")}); move them apart`); }
    for (const id of ["compressor", "coolant", "heat"]) if (lit(0, id) && lit(1, id) && lit(0, id).sig === lit(1, id).sig) F.push(`STAGE: "${id}" looks the same with everything on and everything off`);
    if (lit(0, "coolant") && lit(3, "coolant")?.sig === lit(0, "coolant").sig) F.push(`STAGE: the coolant does not move with s.t`);
    if (lit(4, "compressor") && ![...lit(4, "compressor").cols.keys()].some(k => { const [r, g, b] = k.split(",").map(Number); return r > 170 && g < 70 && b < 70; })) F.push(`STAGE: s.compressor.color is not used`);
    if (lit(4, "compressor")?.box && B.compressor && (lit(4, "compressor").box[2] - lit(4, "compressor").box[0]) < 1.2 * (B.compressor[2] - B.compressor[0])) F.push(`STAGE: s.compressor.scale 1.4 does not make the compressor bigger`);
    const bx = /\bBOXES\s*=/.test(code); if (!bx) F.push("STAGE: write const BOXES = {...}");
    else { const g = load(code + `\n;scene(0, 1, (g) => { g.at({ id: "food" }, g => { for (const [k, b] of Object.entries(BOXES)) g.text(k + "|" + b.map(Math.round).join(","), 540, 900, { size: 10 }); }); });`, 1); for (const x of g.frames[0]?.texts || []) { const [k, v] = x.text.split("|"), b = v.split(",").map(Number), d = B[k]; if (d && !["coolant", "heat", "fridge"].includes(k) && Math.max(...b.map((n, i) => Math.abs(n - d[i]))) > 90) F.push(`STAGE: BOXES.${k} says ${b.join(",")} but the part is drawn at ${d.join(",")}`); } }
  }
}
console.log(JSON.stringify(F));
