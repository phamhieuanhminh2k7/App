// Writes the mock pages and takes their pictures with a hidden Chrome that is closed afterwards.
// usage (from the app's folder): node "design/foundation options/base/build.mjs" [part of a name, e.g. 1a] [--only-pages]
import { spawn } from "node:child_process"; import { mkdtempSync, writeFileSync, mkdirSync, existsSync, rmSync } from "node:fs"; import { tmpdir } from "node:os"; import { join } from "node:path"; import { pathToFileURL } from "node:url";
const O = "design/foundation options", args = process.argv.slice(2), want = args.filter(a => !a.startsWith("--")), all = {};
for (let i = 1; i <= 8; i++) { if (existsSync(`${O}/base/m${i}.mjs`)) Object.assign(all, (await import(`./m${i}.mjs`)).default); }
mkdirSync(`${O}/pages`, { recursive: true }); mkdirSync(`${O}/pictures`, { recursive: true });
const names = Object.keys(all).filter(n => !want.length || want.some(w => n.startsWith(w)));
for (const n of names) writeFileSync(`${O}/pages/${n}.html`, all[n]);
if (!args.includes("--only-pages")) {
  const dir = mkdtempSync(join(tmpdir(), "options-")), chrome = spawn("C:/Program Files/Google/Chrome/Application/chrome.exe", ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${dir}`, "--mute-audio", "--no-first-run", "--hide-scrollbars", "--disable-gpu", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
  try {
    const port = await new Promise((f, r) => { let s = ""; chrome.stderr.on("data", x => { s += x; const m = s.match(/127\.0\.0\.1:(\d+)/); if (m) f(m[1]); }); setTimeout(() => r(new Error("Chrome did not start")), 20000); });
    const pg = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(p => p.type === "page"), ws = new WebSocket(pg.webSocketDebuggerUrl); await new Promise(f => ws.onopen = f); let id = 0; const calls = new Map(), ev = new Map();
    ws.onmessage = m => { const x = JSON.parse(m.data); if (x.id) calls.get(x.id)?.(x.result); else ev.get(x.method)?.(); };
    const send = (method, params = {}) => new Promise(f => { calls.set(++id, f); ws.send(JSON.stringify({ id, method, params })); }); await send("Page.enable");
    for (const n of names) { const ph = n.includes("phone"); await send("Emulation.setDeviceMetricsOverride", { width: ph ? 390 : 1280, height: ph ? 844 : 800, deviceScaleFactor: ph ? 2 : 1.5, mobile: false });
      const loaded = new Promise(f => ev.set("Page.loadEventFired", f)); await send("Page.navigate", { url: pathToFileURL(`${O}/pages/${n}.html`).href }); await loaded;
      // what runs out of its box is told, so that no picture hides a cut word
      const r = await send("Runtime.evaluate", { returnByValue: true, expression: `(()=>{const W=innerWidth,H=innerHeight,o=[];for(const e of document.querySelectorAll('body *')){if(e.closest('svg'))continue;const t=[...e.childNodes].some(c=>c.nodeType===3&&c.data.trim());if(!t)continue;const q=e.getBoundingClientRect();if(!q.width)continue;let why='';if(q.right>W+1||q.bottom>H+1)why='outside';else if(e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).display!=='inline')why='wide';else for(let p=e.parentElement;p&&p!==document.body;p=p.parentElement){const s=getComputedStyle(p);if(s.overflow!=='visible'){const z=p.getBoundingClientRect();if(q.right>z.right+1||q.bottom>z.bottom+1){why='cut';}break;}}if(why)o.push(why+': '+e.textContent.trim().slice(0,40));}return o.slice(0,8)})()` }); if (r.result.value?.length) console.log(n, r.result.value);
      const s = await send("Page.captureScreenshot", { format: "png" }); writeFileSync(`${O}/pictures/${n}.png`, Buffer.from(s.data, "base64")); }
  } finally { spawn("taskkill", ["/T", "/F", "/PID", String(chrome.pid)], { stdio: "ignore", windowsHide: true }); await new Promise(f => setTimeout(f, 1500)); try { rmSync(dir, { recursive: true, force: true }); } catch { } }
}
console.log(names.length, "pages");
