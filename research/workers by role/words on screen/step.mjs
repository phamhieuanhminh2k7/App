// steps the score's timeline in Node, no browser: every spoken word on its frame, every named moment resolves, nothing ends after its screen. prints a JSON list of faults
import fs from "fs"; import path from "path";
const file = process.argv[2], dir = path.dirname(file), sc = JSON.parse(fs.readFileSync(file, "utf8")), T = JSON.parse(fs.readFileSync(path.resolve(dir, sc.times), "utf8"));
const FPS = 30, out = [], fault = (type, screen, text) => out.push({ type, screen, text: "screen " + screen + ": " + text });
const plain = w => String(w).toLowerCase().replace(/[’']/g, "").replace(/[^\p{L}\p{N}_%]/gu, "");
let next = 0; const S = sc.screens.map((q, i) => {
  const words = [];
  for (const l of q.lines) { const s = typeof l === "string" ? l : (l.say ?? l.show); if (s === undefined) continue;
    for (const tok of s.split(/\s+/).filter(Boolean)) { const carried = /^\[/.test(tok); const raw = tok.replace(/[\[\]{}*]/g, "").split("=")[0]; if (!plain(raw)) continue;
      if (carried || (typeof l === "object" && l.show !== undefined)) { words.push({ w: plain(raw), on: null }); continue; }
      const t = T.words[next]; if (!t || plain(t.w) !== plain(raw)) { fault("does not step in node", i + 1, `'${raw}' is not the next spoken word`); continue; }
      words.push({ w: plain(raw), on: Math.round(t.s * FPS) }); next++; } }
  return { q, words, on: Math.min(...words.filter(w => w.on !== null).map(w => w.on)) };
});
if (next < T.words.length) fault("does not step in node", S.length, `${T.words.length - next} spoken words are never shown`);
const frames = Math.ceil(T.length * FPS);
S.forEach((s, i) => { s.t0 = i === 0 ? 0 : s.on - 5; s.t1 = i + 1 < S.length ? S[i + 1].on - 5 : frames; });
const find = (s, name) => { const m = String(name).match(/^(.+?)(?:#(\d+))?$/); if (!m) return; const L = s.words.filter(w => w.w === plain(m[1])); return L[(+m[2] || 1) - 1]; };
const moment = (s, i, a, what) => { if (a === undefined || a === null || typeof a === "number") return null; const m = String(a).match(/^(.*?)\s*([+-]\s*\d+)?$/), n = m[1], off = +(m[2] || "0").replace(/\s/g, "");
  if (n === "start") return s.t0 + off; if (n === "end") return s.t1 + off; const w = find(s, n); if (!w) { fault("names a word that is not there", i + 1, `${what} waits for '${a}', which is not a word of this screen`); return null; } return (w.on ?? s.t0) + off; };
S.forEach((s, i) => {
  const q = s.q; if (q.enter && typeof q.enter === "object" && q.enter.from && i && !find(S[i - 1], q.enter.from)) fault("names a word that is not there", i + 1, `enter from '${q.enter.from}', which is not on the screen before`);
  for (const a of q.acts || []) { for (const w of [].concat(a.of)) if (w !== "all" && !find(s, w)) fault("names a word that is not there", i + 1, `act ${a.do} of '${w}'`);
    const first = [].concat(a.of)[0]; const at = moment(s, i, a.at, "act " + a.do) ?? (first && find(s, first)?.on) ?? s.t0; const over = a.over ?? ({ fall: 20, scatter: 22, shake: 12, punch: 10 }[a.do] ?? 9);
    if (i + 1 < S.length && at + over > s.t1 + 2) fault("act not over in time", i + 1, `act ${a.do} on '${a.of}' ends ${at + over - s.t1} frames after its screen`); }
  for (const m of q.marks || []) { for (const w of [].concat(m.of)) if (!find(s, w)) fault("names a word that is not there", i + 1, `mark ${m.do} of '${w}'`); moment(s, i, m.at, "mark"); }
  for (const c of q.camera || []) moment(s, i, c.at, "camera");
  for (const h of q.shapes || []) { const at = moment(s, i, h.at, "shape"); if (at !== null && at > s.t1 - 8) fault("act not over in time", i + 1, "a shape comes when its screen is over"); moment(s, i, h.until, "shape until"); }
});
for (let f = 0; f < frames; f++) { const live = S.filter(s => f >= s.t0 && f < s.t1); if (live.length !== 1) { fault("does not step in node", 0, `frame ${f}: ${live.length} screens at once`); break; } }
console.log(JSON.stringify(out));
