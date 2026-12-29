// The camera of a maker's workbench (engine/bench.py):  node bench_shot.mjs <job.json>     Chrome without a window and without the net.
// job: {page, w, h, clear (see-through ground, saved as png), gpu, who, probe (every how many pictures the letters are measured), query, shots: [{t, file}]}
// gpu: by OpenGL. Windows' own way (d3d11) was still translating the shader of one lit figure after 100 seconds, OpenGL drew it twice in 13; Vulkan lost the canvas and gave an empty picture (tried 25 December 2026)
// The page says window.ready (a promise) and seek(t), t in seconds; both may be missing for a picture that does not move. Answers one line of JSON: {ms, said: [what the page complained about], letters: [...]}
import { spawn } from "node:child_process"; import fs from "node:fs"; import path from "node:path"; import os from "node:os"; import { pathToFileURL } from "node:url";
const J = JSON.parse(fs.readFileSync(process.argv[2], "utf8")), exe = ["C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"].find(f => fs.existsSync(f)), prof = fs.mkdtempSync(path.join(os.tmpdir(), "bench-"));
const chrome = spawn(exe, ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${prof}`, "--no-first-run", "--mute-audio", "--hide-scrollbars", "--allow-file-access-from-files", "--host-resolver-rules=MAP * ~NOTFOUND", "--force-color-profile=srgb", `--force-device-scale-factor=${J.scale || 1}`, `--window-size=${J.w},${J.h}`, "--disable-background-timer-throttling", "--disable-renderer-backgrounding", "--disable-backgrounding-occluded-windows", ...(J.gpu ? ["--use-angle=gl", "--ignore-gpu-blocklist"] : ["--disable-gpu", "--enable-unsafe-swiftshader"]), "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
// Stop ends the agent and its tools, not what they started: this camera looks whether who called it still lives, and goes with its Chrome when not
if (J.by) setInterval(() => { try { process.kill(J.by, 0); } catch (e) { if (e.code === "ESRCH") { spawn("taskkill", ["/T", "/F", "/PID", String(chrome.pid)], { stdio: "ignore" }).once("exit", () => process.exit(3)); } } }, 2000).unref();
// what stands on the picture as letters: where, how far out of the picture, and what lies over its middle
const PROBE = `(() => { const out = [], W = innerWidth, H = innerHeight, w = document.createTreeWalker(document.body, 4); let n;
  while ((n = w.nextNode())) { const t = n.data.trim(), e = n.parentElement; if (!t || !e || /^(SCRIPT|STYLE)$/.test(e.tagName)) continue; let o = 1, q = e; for (; q; q = q.parentElement) { const s = getComputedStyle(q); if (s.display === "none" || s.visibility === "hidden") { o = 0; break; } o *= +s.opacity; } if (o < .6) continue;
    const r = document.createRange(); r.selectNodeContents(n); const b = r.getBoundingClientRect(); if (b.width < 2 || b.height < 2) continue; const gone = 1 - Math.max(0, Math.min(b.right, W) - Math.max(b.left, 0)) * Math.max(0, Math.min(b.bottom, H) - Math.max(b.top, 0)) / (b.width * b.height); if (gone > .98) continue;
    out.push([t.slice(0, 40), Math.round(b.left), Math.round(b.top), Math.round(b.width), Math.round(b.height), +gone.toFixed(2)]); } return out.slice(0, 80); })()`;
let code = 0; const said = [], letters = [], measured = [], T0 = Date.now(); try {
  const url = await new Promise((ok, no) => { let b = ""; const z = setTimeout(() => no(Error("Chrome did not start")), 30000); chrome.stderr.on("data", d => { b += d; const m = /ws:\/\/\S+/.exec(b); if (m) { clearTimeout(z); ok(m[0]); } }); });
  const sock = new WebSocket(url); await new Promise(r => sock.onopen = r); let id = 0; const wait = new Map(), note = t => { t = String(t).slice(0, 600); if (said.length < 12 && !said.includes(t)) said.push(t); };
  sock.onmessage = m => { const d = JSON.parse(m.data); if (d.id && wait.has(d.id)) { const [ok, no] = wait.get(d.id); wait.delete(d.id); d.error ? no(Error(d.error.message)) : ok(d.result); }
    else if (d.method === "Runtime.exceptionThrown") { const x = d.params.exceptionDetails; note(`error: ${x.exception?.description || x.text} (line ${x.lineNumber + 1}${x.url ? " of " + x.url.split("/").pop() : ""})`); }
    else if (d.method === "Runtime.consoleAPICalled" && ["error", "warning", "log"].includes(d.params.type)) note(`${d.params.type}: ${d.params.args.map(a => a.value ?? a.description ?? "").join(" ")}`);
    else if (d.method === "Network.loadingFailed" && !d.params.canceled) note(`a file could not be loaded: ${names.get(d.params.requestId) || "?"} (${d.params.errorText})`);
    else if (d.method === "Network.requestWillBeSent") names.set(d.params.requestId, decodeURI(d.params.request.url).slice(0, 200)); };
  const names = new Map(), send = (method, params = {}, sessionId) => new Promise((ok, no) => { wait.set(++id, [ok, no]); sock.send(JSON.stringify({ id, method, params, sessionId })); });
  const { targetId } = await send("Target.createTarget", { url: "about:blank" }), { sessionId } = await send("Target.attachToTarget", { targetId, flatten: true }), S = (m, p) => send(m, p, sessionId);
  const run = async expression => { const r = await S("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true }); if (r.exceptionDetails) throw Error((r.exceptionDetails.exception?.description || r.exceptionDetails.text).slice(0, 1200)); return r.result.value; };
  await S("Page.enable"); await S("Runtime.enable"); await S("Network.enable"); await S("Page.bringToFront"); await S("Emulation.setDeviceMetricsOverride", { width: J.w, height: J.h, deviceScaleFactor: J.scale || 1, mobile: false });
  if (J.clear) await S("Emulation.setDefaultBackgroundColorOverride", { color: { r: 0, g: 0, b: 0, a: 0 } });
  await S("Page.navigate", { url: pathToFileURL(path.resolve(J.page)).href + (J.query ? "?" + J.query : "") });
  for (let i = 0; i < 600; i++) { await new Promise(r => setTimeout(r, 50)); if (await run("location.protocol === 'file:' && document.readyState === 'complete'")) break; if (i === 599) throw Error("the page did not load in 30 seconds"); }
  if (J.who) await run(`document.body.dataset.who = ${JSON.stringify(J.who)}`);
  await run("Promise.race([Promise.resolve(window.ready).then(() => document.fonts.ready).then(() => 1), new Promise((_, no) => setTimeout(() => no(Error('window.ready did not come in 90 seconds')), 90000))])");
  const moves = await run("typeof window.seek === 'function' || typeof seek === 'function'"); if (!moves && J.moves) throw Error("the page has no function seek(t)" + (said.length ? ". It said: " + said.join(" | ") : ""));
  if (J.measure?.length) for (const t of J.measure) measured.push(await run(`(async () => await window.measure(${t}))()`));
  let k = 0; for (const s of J.shots) {
    if (moves) await run(`(async () => { await seek(${s.t}); })()`);
    if (J.probe && k++ % J.probe === 0) letters.push([s.t, await run(PROBE)]);
    const png = /\.png$/i.test(s.file), r = await S("Page.captureScreenshot", png ? { format: "png" } : { format: "jpeg", quality: 94, optimizeForSpeed: true }); fs.writeFileSync(s.file, Buffer.from(r.data, "base64")); }
  await Promise.race([send("Browser.close"), new Promise(r => setTimeout(r, 800))]);
} catch (e) { said.unshift("BROKE: " + e.message); code = 1; }
await new Promise(r => { if (chrome.exitCode !== null) r(); chrome.once("exit", r); setTimeout(() => { chrome.kill(); r(); }, 4000); }); try { fs.rmSync(prof, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); } catch { }
process.stdout.write(JSON.stringify({ ms: Date.now() - T0, said, letters, measured }) + "\n", () => process.exit(code));
