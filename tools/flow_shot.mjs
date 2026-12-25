// A picture of one workflow as the builder page draws it, in a running copy of the app.
// usage: node tools/flow_shot.mjs <app.json of the copy> <skill name> <out.png> [width] [height]
import { spawn } from "node:child_process";
import { mkdtempSync, readFileSync, writeFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
const [appJson, name, out, W = "5200", H = "1300"] = process.argv.slice(2);
const K = JSON.parse(readFileSync(appJson, "utf8")), dir = mkdtempSync(join(tmpdir(), "flow-shot-")), sleep = ms => new Promise(f => setTimeout(f, ms));
const chrome = spawn("C:/Program Files/Google/Chrome/Application/chrome.exe", ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${dir}`, "--mute-audio", "--no-first-run", "--hide-scrollbars", "--window-size=1600,900", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
const kill = () => { try { spawn("taskkill", ["/T", "/F", "/PID", String(chrome.pid)], { stdio: "ignore", windowsHide: true }); } catch { } };
try {
  const port = await new Promise((f, r) => { let s = ""; chrome.stderr.on("data", d => { s += d; const m = s.match(/127\.0\.0\.1:(\d+)/); if (m) f(m[1]); }); setTimeout(() => r(new Error("Chrome did not start")), 15000); });
  const page = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(p => p.type === "page"), ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise(f => ws.onopen = f);
  let id = 0; const calls = new Map(); ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id) calls.get(d.id)?.(d); };
  const send = (method, params = {}) => new Promise(f => { calls.set(++id, f); ws.send(JSON.stringify({ id, method, params })); });
  const run = async js => (await send("Runtime.evaluate", { expression: `(async()=>{${js}})()`, awaitPromise: true, returnByValue: true })).result.result?.value;
  await send("Runtime.enable"); await send("Page.enable");
  await send("Emulation.setDeviceMetricsOverride", { width: Number(W), height: Number(H), deviceScaleFactor: 1, mobile: false });
  await send("Page.navigate", { url: `${K.address}/?key=${K.key}` }); await sleep(2500);
  await run(`location.hash=${JSON.stringify("#skill/" + encodeURIComponent(name))}; return 1`);
  const n = await run(`for(let i=0;i<200;i++){ const c=document.querySelectorAll('#sview .card').length; if(c>3){ await new Promise(r=>setTimeout(r,1500)); return document.querySelectorAll('#sview .card').length; } await new Promise(r=>setTimeout(r,50)); } return 0`);
  const r = await send("Page.captureScreenshot", { format: "png" }); writeFileSync(out, Buffer.from(r.result.data, "base64"));
  console.log(n, "boxes drawn");
} finally { kill(); await sleep(1200); try { rmSync(dir, { recursive: true, force: true }); } catch { } }
