// Does the preview play smoothly, and jump well? Plays it in a hidden, muted, throwaway Chrome and counts pictures.
// The app must be running. usage: node tools/test_preview.mjs [from second] [seconds]
import { spawn } from "node:child_process";
import { mkdtempSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
const app = JSON.parse(readFileSync(new URL("../cache/app.json", import.meta.url), "utf8")), url = `${app.address}/?key=${app.key}`;
const [from = "0", secs = "30"] = process.argv.slice(2), dir = mkdtempSync(join(tmpdir(), "preview-test-"));
const sleep = ms => new Promise(f => setTimeout(f, ms));
const chrome = spawn("C:/Program Files/Google/Chrome/Application/chrome.exe", ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${dir}`, "--mute-audio", "--autoplay-policy=no-user-gesture-required", "--no-first-run", "--window-size=1280,1000", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
const port = await new Promise((f, r) => { let s = ""; chrome.stderr.on("data", d => { s += d; const m = s.match(/127\.0\.0\.1:(\d+)/); if (m) f(m[1]); }); setTimeout(() => r(new Error("Chrome did not start")), 15000); });
let code = 0;
try {
  const page = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(p => p.type === "page"), ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise(f => ws.onopen = f);
  let id = 0; const calls = new Map(); ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id) calls.get(d.id)?.(d); };
  const send = (method, params = {}) => new Promise(f => { calls.set(++id, f); ws.send(JSON.stringify({ id, method, params })); });
  const run = async js => { const r = await send("Runtime.evaluate", { expression: `(async()=>{${js}})()`, awaitPromise: true, returnByValue: true }); if (r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails)); return r.result.result.value; };
  await send("Page.navigate", { url }); await sleep(1500);
  console.log("ready after the page opened:", await run(`const t=performance.now();while(!(window.preview&&preview.state().sound))await new Promise(f=>setTimeout(f,50));return Math.round(performance.now())+" ms"`));
  console.log(await run(`
    preview.jump(${from});const log=[];let waits=0,last=-1,lw=false,stop=false;preview.play(true);
    (function w(){const s=preview.state();if(s.shown!==last){log.push([performance.now(),s.shown]);last=s.shown}if(s.waiting&&!lw)waits++;lw=s.waiting;if(!stop)requestAnimationFrame(w)})();
    await new Promise(f=>setTimeout(f,${Number(secs) * 1000}));stop=true;preview.play(false);const L=log.slice(2),n=L.length,gaps=L.slice(1).map((x,i)=>[Math.round(x[0]-L[i][0]),+(L[i][1]/30).toFixed(2)]).sort((a,b)=>b[0]-a[0]);
    return JSON.stringify({seconds:+((L[n-1][0]-L[0][0])/1000).toFixed(1),video:+((L[n-1][1]-L[0][1])/30).toFixed(1),pictures_a_second:+(n/((L[n-1][0]-L[0][0])/1000)).toFixed(1),skipped:L[n-1][1]-L[0][1]-n+1,stops_to_load:waits-1,longest_gaps_ms:gaps.slice(0,6)})`));
  console.log("jumps:", await run(`const out=[];for(const t of [100.3,12.2,155.1,45.2,88.9]){const a=performance.now();preview.jump(t);while(preview.state().shown<0)await new Promise(f=>setTimeout(f,4));out.push(Math.round(performance.now()-a)+" ms")}return out.join(", ")`));
} catch (e) { console.log("FAILED", e.message); code = 1; }
chrome.kill(); await sleep(1500); try { rmSync(dir, { recursive: true, force: true }); } catch { }
process.exit(code);
