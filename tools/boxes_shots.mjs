// Pictures of the paper workflows as boxes in the builder page: research/breakdown/<kind>/boxes.png
// Needs the copy of the app started by `python tools/boxes_show.py --serve 8795` (its address and key: cache/breakdown/app.json) and Chrome.
// It starts a throwaway headless Chrome and stops it again. Nothing is run by an agent: the boxes are only drawn.
// usage: node tools/boxes_shots.mjs
import { spawn } from "node:child_process";
import { mkdtempSync, readFileSync, readdirSync, existsSync, writeFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
const APP = resolve(decodeURIComponent(new URL("..", import.meta.url).pathname).replace(/^\/([A-Za-z]:)/, "$1")), K = JSON.parse(readFileSync(join(APP, "cache", "breakdown", "app.json"), "utf8"));
const HOME = join(APP, "research", "breakdown"), dir = mkdtempSync(join(tmpdir(), "boxes-shot-")), sleep = ms => new Promise(f => setTimeout(f, ms));
const chrome = spawn("C:/Program Files/Google/Chrome/Application/chrome.exe", ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${dir}`, "--mute-audio", "--no-first-run", "--hide-scrollbars", "--window-size=1600,900", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
const kill = () => { try { spawn("taskkill", ["/T", "/F", "/PID", String(chrome.pid)], { stdio: "ignore", windowsHide: true }); } catch { } };
try {
  const port = await new Promise((f, r) => { let s = ""; chrome.stderr.on("data", d => { s += d; const m = s.match(/127\.0\.0\.1:(\d+)/); if (m) f(m[1]); }); setTimeout(() => r(new Error("Chrome did not start")), 15000); });
  const page = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(p => p.type === "page"), ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise(f => ws.onopen = f);
  let id = 0; const calls = new Map(); ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id) calls.get(d.id)?.(d); };
  const send = (method, params = {}) => new Promise(f => { calls.set(++id, f); ws.send(JSON.stringify({ id, method, params })); });
  const run = async js => (await send("Runtime.evaluate", { expression: `(async()=>{${js}})()`, awaitPromise: true, returnByValue: true })).result.result?.value;
  await send("Runtime.enable"); await send("Page.enable");
  await send("Emulation.setDeviceMetricsOverride", { width: 1600, height: 900, deviceScaleFactor: 1, mobile: false });
  await send("Page.navigate", { url: `${K.address}/?key=${K.key}` }); await sleep(2500);
  for (const kind of readdirSync(HOME)) {
    const f = join(HOME, kind, "boxes.json"); if (!existsSync(f)) continue;
    const d = JSON.parse(readFileSync(f, "utf8")), far = Math.max(...[...d.resources, ...d.agents].map(o => o.x || 0)), name = kind[0].toUpperCase() + kind.slice(1);
    await send("Emulation.setDeviceMetricsOverride", { width: Math.min(7000, Math.max(1600, far + (Number(process.argv[2]) || 900))), height: Number(process.argv[3]) || 820, deviceScaleFactor: 1, mobile: false });
    await run(`location.hash=${JSON.stringify("#skill/" + encodeURIComponent(name))}; return 1`);
    const ok = await run(`for(let i=0;i<200;i++){ if(document.querySelectorAll('#sview .card').length >= ${d.agents.length}) return true; await new Promise(r=>setTimeout(r,50)); } return false`);
    await sleep(900); const r = await send("Page.captureScreenshot", { format: "png" }); writeFileSync(join(HOME, kind, "boxes.png"), Buffer.from(r.result.data, "base64"));
    console.log(kind, ok ? "drawn" : "the boxes did not all appear");
  }
} finally { kill(); await sleep(1200); try { rmSync(dir, { recursive: true, force: true }); } catch { } }
