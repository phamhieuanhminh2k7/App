// The drawing of a workflow, taken from the app's own builder page of an already started copy of the app (a copy of half slab test/work/shots.mjs).
// usage: node "research/three kinds/draw.mjs" <note file: app.json> <flow.json> <out.png>      (needs Chrome)
import { spawn } from "node:child_process";
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
const [NOTE, FLOW, OUT] = process.argv.slice(2), K = JSON.parse(readFileSync(NOTE, "utf8")), D = JSON.parse(readFileSync(FLOW, "utf8"));
const sleep = ms => new Promise(f => setTimeout(f, ms)), dir = mkdtempSync(join(tmpdir(), "draw-"));
const chrome = spawn("C:/Program Files/Google/Chrome/Application/chrome.exe", ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${dir}`, "--mute-audio", "--no-first-run", "--hide-scrollbars", "--window-size=1600,900", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
const kill = () => { try { spawn("taskkill", ["/T", "/F", "/PID", String(chrome.pid)], { stdio: "ignore", windowsHide: true }); } catch { } };
try {
  const port = await new Promise((f, r) => { let s = ""; chrome.stderr.on("data", d => { s += d; const m = s.match(/127\.0\.0\.1:(\d+)/); if (m) f(m[1]); }); setTimeout(() => r(new Error("Chrome did not start")), 15000); });
  const page = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(p => p.type === "page"), ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise(f => ws.onopen = f);
  let id = 0; const calls = new Map(); ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id) calls.get(d.id)?.(d); };
  const send = (method, params = {}) => new Promise(f => { calls.set(++id, f); ws.send(JSON.stringify({ id, method, params })); });
  const run = async js => (await send("Runtime.evaluate", { expression: `(async()=>{${js}})()`, awaitPromise: true, returnByValue: true })).result.result?.value;
  await send("Runtime.enable"); await send("Page.enable"); const far = Math.max(...[...D.resources, ...D.agents].map(o => o.x || 0));
  await send("Emulation.setDeviceMetricsOverride", { width: far + 900, height: 900, deviceScaleFactor: 1, mobile: false });
  await send("Page.navigate", { url: `${K.address}/?key=${K.key}#skill/${encodeURIComponent(D.name)}` }); await sleep(2500);
  const ok = await run(`for(let i=0;i<200;i++){ if(document.querySelectorAll('#sview .card').length >= ${D.agents.length}) return true; await new Promise(r=>setTimeout(r,50)); } return false`);
  await sleep(900); const box = await run(`const r=document.querySelector('#sview').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]`);
  // how many boxes there are (agents and resources), and which of them reach outside the drawing area
  const seen = await run(`const v=document.querySelector('#sview').getBoundingClientRect(), all=s=>[...document.querySelectorAll('#sview '+s)]; return {cards:all('.card').length, pills:all('.pill').length, out:all('.card, .pill').filter(e=>{const r=e.getBoundingClientRect(); return !r.width||r.bottom>v.bottom+1||r.right>v.right+1||r.top<v.top-1}).map(e=>e.innerText.split('\\n')[0]+' '+Math.round(e.getBoundingClientRect().bottom-v.bottom))}`);
  const r = await send("Page.captureScreenshot", { format: "png", clip: { x: box[0], y: box[1], width: box[2], height: box[3], scale: 1 } }); writeFileSync(OUT, Buffer.from(r.result.data, "base64"));
  console.log(ok ? "drawn" : "the boxes did not all appear", box.map(Math.round).join(" "), "cards", seen.cards, "of", D.agents.length, "agents,", seen.pills, "of", D.resources.length, "resources; outside (name, pixels below):", seen.out.join(", ") || "none");
} finally { kill(); await sleep(1200); try { rmSync(dir, { recursive: true, force: true }); } catch { } }
