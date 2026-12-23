// The drawing program: runs a video.js in Chrome (without a window) and takes its pictures.   node film.mjs <what> <folder> ...
//   times  <folder>                 script.txt (one sentence a line) -> times.json, ESTIMATED word times (only while there is no voice)
//   look   <folder> 1.2 3.5 ...     these seconds side by side -> look.jpg     (also "4.0-5.2x8" = eight pictures from 4.0 to 5.2)   --out name.jpg
//   sheet  <folder>                 one picture a second of the whole video -> sheet.jpg (more than 30 seconds: sheet 1.jpg, sheet 2.jpg)
//   check  <folder>                 every picture by numbers -> check.txt: words cut, small, pale, over each other, jumps, stillness, empty parts
//   film   <folder>                 every picture -> video.mp4 (with voice.wav, if it lies there)
// The folder holds video.js and times.json. Errors come with the scene and the second.
import { spawn } from "node:child_process"; import fs from "node:fs"; import path from "node:path"; import os from "node:os"; import { fileURLToPath } from "node:url";
const HERE = path.dirname(fileURLToPath(import.meta.url)), [what, dir, ...rest] = process.argv.slice(2), P = f => path.join(dir, f), die = m => { console.error(m); process.exit(1); };
if (!what || !dir) die("node film.mjs times|look|sheet|check|film <folder>"); const opt = (n, d) => { const i = rest.indexOf("--" + n); return i < 0 ? d : rest.splice(i, 2)[1]; };
const outName = opt("out"), workers = +opt("workers", 4);
if (what === "times") {
  const L = fs.readFileSync(P("script.txt"), "utf8").replace(/^\uFEFF/, "").split(/\r?\n/).map(l => l.trim()).filter(Boolean), words = [], lines = []; let t = .25;
  L.forEach((l, i) => { const s = t; for (const w of l.split(/\s+/)) { const n = w.replace(/[^A-Za-z0-9]/g, "").length, d = .13 + .047 * Math.max(2, n); words.push({ w, s: +t.toFixed(3), e: +(t + d).toFixed(3), line: i + 1 }); t += d + (/[,;:]$/.test(w) ? .16 : .012); } lines.push({ text: l, s: +s.toFixed(3), e: +t.toFixed(3) }); t += .38; });
  fs.writeFileSync(P("times.json"), JSON.stringify({ estimated: true, fps: 30, length: +(t + .5).toFixed(2), lines, words }, null, 1)); console.log(`${words.length} words, ${L.length} lines, ${(t + .5).toFixed(1)} s (estimated)`); process.exit(0);
}
if (!fs.existsSync(P("video.js"))) die(`there is no video.js in ${dir}`); if (!fs.existsSync(P("times.json"))) die("there is no times.json: run  times  first");
const T = JSON.parse(fs.readFileSync(P("times.json"), "utf8")), FPS = T.fps || 30, N = Math.round(T.length * FPS);
for (const f of { look: [outName || "look.jpg"], sheet: ["sheet.jpg", "sheet 1.jpg", "sheet 2.jpg"], check: ["check.txt"], film: [outName || "video.mp4"] }[what] || []) fs.rmSync(P(f), { force: true });      // an old picture must never pass for the new one
// ---------- Chrome ----------
const exe = ["C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"].find(f => fs.existsSync(f)), prof = fs.mkdtempSync(path.join(os.tmpdir(), "film-"));
const chrome = spawn(exe, ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${prof}`, "--no-first-run", "--mute-audio", "--disable-background-timer-throttling", "--disable-renderer-backgrounding", "--force-color-profile=srgb", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
const ws = await new Promise((ok, no) => { let b = ""; const z = setTimeout(() => no(Error("Chrome did not start")), 30000); chrome.stderr.on("data", d => { b += d; const m = /ws:\/\/\S+/.exec(b); if (m) { clearTimeout(z); ok(m[0]); } }); });
const sock = new WebSocket(ws); await new Promise(r => sock.onopen = r); let id = 0; const wait = new Map(); sock.onmessage = m => { const d = JSON.parse(m.data); if (d.id && wait.has(d.id)) { const [ok, no] = wait.get(d.id); wait.delete(d.id); d.error ? no(Error(d.error.message)) : ok(d.result); } };
const send = (method, params = {}, sessionId) => new Promise((ok, no) => { wait.set(++id, [ok, no]); sock.send(JSON.stringify({ id, method, params, sessionId })); });
const bye = async code => { try { await Promise.race([send("Browser.close"), new Promise(r => setTimeout(r, 800))]); } catch { } await new Promise(r => { if (chrome.exitCode !== null) r(); chrome.once("exit", r); setTimeout(r, 4000); }); try { fs.rmSync(prof, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); } catch { } process.exit(code); };
const clean = s => String(s).split("\n").filter(l => !/kit\.js|about:blank|<anonymous>:1:/.test(l) || !/^\s+at /.test(l)).slice(0, 5).join("\n");
async function page() {
  const { targetId } = await send("Target.createTarget", { url: "about:blank" }), { sessionId } = await send("Target.attachToTarget", { targetId, flatten: true });
  const run = async (expression, by = true) => { const r = await send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: by }, sessionId); if (r.exceptionDetails) { const x = r.exceptionDetails; throw Error(clean(x.exception?.description || x.text) + (x.url && /video\.js/.test(x.url) ? `\n    video.js line ${x.lineNumber + 1}` : "")); } return r.result.value; };
  await run(fs.readFileSync(path.join(HERE, "kit.js"), "utf8") + "\n//# sourceURL=kit.js"); await run(`TIMES = ${JSON.stringify(T)}; var cv = document.createElement("canvas"); cv.width = W; cv.height = H; var cx = cv.getContext("2d", { willReadFrequently: ${what === "check"} }); 0`);
  for (const f of ["parts.js", "video.js"]) if (fs.existsSync(P(f))) await run(fs.readFileSync(P(f), "utf8") + `\n;0\n//# sourceURL=${f}`);
  return run;
}
const jpg = s => Buffer.from(s, "base64"), save = (f, s) => { fs.writeFileSync(P(f), jpg(s)); console.log(path.join(dir, f)); };
const SHEET = `async (list, cols, w) => { const h = Math.round(w * H / W), bar = 30, R = Math.ceil(list.length / cols), o = new OffscreenCanvas(cols * (w + 6), R * (h + bar + 6)), c = o.getContext("2d"); c.fillStyle = "#111"; c.fillRect(0, 0, o.width, o.height); c.imageSmoothingQuality = "high";
  list.forEach((t, i) => { const x = i % cols * (w + 6), y = Math.floor(i / cols) * (h + bar + 6); picture(cx, t); c.drawImage(cv, x, y + bar, w, h); c.fillStyle = "#ffe14d"; c.font = "bold 22px Arial"; c.fillText(t.toFixed(2) + " s", x + 4, y + 22); });
  const b = new Uint8Array(await (await o.convertToBlob({ type: "image/jpeg", quality: .88 })).arrayBuffer()); let s = ""; for (let i = 0; i < b.length; i += 8192) s += String.fromCharCode(...b.subarray(i, i + 8192)); return btoa(s); }`;
try {
  if (what === "look") {
    const list = []; for (const a of rest) { const m = /^([\d.]+)-([\d.]+)x(\d+)$/.exec(a); if (m) for (let i = 0; i < +m[3]; i++) list.push(+m[1] + (+m[2] - +m[1]) * i / Math.max(1, m[3] - 1)); else if (Number.isFinite(+a)) list.push(+a); else throw Error(`"${a}" is not a second`); }
    if (!list.length) throw Error("say which seconds"); const run = await page(), n = list.length, cols = n <= 4 ? n : n <= 8 ? 4 : n <= 15 ? 5 : 8, w = cols <= 2 ? 620 : cols <= 4 ? 460 : cols === 5 ? 340 : 230; save(outName || "look.jpg", await run(`(${SHEET})(${JSON.stringify(list)}, ${cols}, ${w})`));
  } else if (what === "sheet") {
    const run = await page(), all = []; for (let s = 0; s < T.length; s++) all.push(Math.min(s + .5, T.length - .05)); const parts = all.length > 32 ? 2 : 1, k = Math.ceil(all.length / parts); for (let i = 0; i < parts; i++) save(parts > 1 ? `sheet ${i + 1}.jpg` : "sheet.jpg", await run(`(${SHEET})(${JSON.stringify(all.slice(i * k, i * k + k))}, 8, 230)`));
  } else if (what === "check") {
    const R = Array(N), K = Math.min(workers, 6); await Promise.all([...Array(K)].map(async (_, k) => { const run = await page(); for (let i = k; i < N; i += K * 10) { const list = []; for (let j = i; j < Math.min(N, i + K * 10); j += K) list.push(j); const r = await run(`(() => { const o = window.small || (window.small = new OffscreenCanvas(54, 96)), c = o.getContext("2d", { willReadFrequently: true }); return ${JSON.stringify(list)}.map(i => { const rep = { things: [], texts: [], scene: 0 }; picture(cx, i / ${FPS}, { report: rep, subs: false }); c.drawImage(cv, 0, 0, 54, 96); const d = c.getImageData(0, 0, 54, 96).data, p = []; for (let j = 0; j < d.length; j += 4) p.push(d[j], d[j + 1], d[j + 2]); return { ...rep, p }; }); })()`); r.forEach((v, j) => R[list[j]] = v); } }));
    const { report } = await import("./check.mjs"); const text = report(R, T, FPS); fs.writeFileSync(P("check.txt"), text); console.log(text);
  } else if (what === "film") {
    const t0 = Date.now(), voice = fs.existsSync(P("voice.wav")), tmp = P("video.part.mp4"), ff = spawn("ffmpeg", ["-v", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-r", String(FPS), "-i", "-", ...(voice ? ["-i", P("voice.wav"), "-c:a", "aac", "-b:a", "192k"] : []), "-t", String(N / FPS), "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-movflags", "+faststart", tmp], { stdio: ["pipe", "inherit", "inherit"] });
    const done = new Promise((ok, no) => ff.on("exit", c => c ? no(Error("ffmpeg stopped with " + c)) : ok())), K = Math.min(workers, 8), ready = new Map(); let next = 0, take = 0, wake = () => { };
    const shoot = async () => { const run = await page(); while (take < N) { const i = take++; while (i > next + 60) await new Promise(r => setTimeout(r, 15)); ready.set(i, jpg(await run(`(picture(cx, ${i / FPS}), cv.toDataURL("image/jpeg", .95).slice(23))`))); wake(); } };
    let bad = null; const all = Promise.all([...Array(K)].map(shoot)).catch(e => { bad = e; wake(); }); while (next < N) { if (bad) { ff.kill(); throw bad; } if (!ready.has(next)) { await new Promise(r => { wake = r; setTimeout(r, 200); }); continue; } const b = ready.get(next); ready.delete(next); next++; if (!ff.stdin.write(b)) await new Promise(r => ff.stdin.once("drain", r)); } await all; ff.stdin.end(); await done; fs.renameSync(tmp, P(outName || "video.mp4")); console.log(`${path.join(dir, outName || "video.mp4")}: ${N} pictures, ${(N / FPS).toFixed(1)} s${voice ? ", with voice" : ", silent"}, made in ${((Date.now() - t0) / 1000).toFixed(0)} s`);
  } else throw Error(`"${what}" is not known: times, look, sheet, check, film`);
  await bye(0);
} catch (e) { console.error("ERROR: " + e.message); await bye(1); }
