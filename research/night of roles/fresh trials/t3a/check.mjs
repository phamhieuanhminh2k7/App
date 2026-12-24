// hidden Chrome: node check.mjs page.html out.json   |   node check.mjs page.html dir "t,t,t"
import { spawn } from "node:child_process"; import fs from "node:fs"; import path from "node:path"; import os from "node:os"; import crypto from "node:crypto"; import { pathToFileURL } from "node:url";
const [page, out, times] = process.argv.slice(2);
const exe = ["C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"].find(f => fs.existsSync(f)), prof = fs.mkdtempSync(path.join(os.tmpdir(), "t3a-"));
const chrome = spawn(exe, ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${prof}`, "--no-first-run", "--mute-audio", "--host-resolver-rules=MAP * ~NOTFOUND", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
const ws = await new Promise((ok, no) => { let b = ""; const z = setTimeout(() => no(Error("Chrome did not start")), 30000); chrome.stderr.on("data", d => { b += d; const m = /ws:\/\/\S+/.exec(b); if (m) { clearTimeout(z); ok(m[0]); } }); });
const sock = new WebSocket(ws); await new Promise(r => sock.onopen = r); let id = 0; const wait = new Map(), errs = [];
sock.onmessage = m => { const d = JSON.parse(m.data); if (d.method === "Runtime.exceptionThrown") errs.push((d.params.exceptionDetails.exception?.description || "error").slice(0, 300)); if (d.id && wait.has(d.id)) { const [ok, no] = wait.get(d.id); wait.delete(d.id); d.error ? no(Error(d.error.message)) : ok(d.result); } };
const send = (method, params = {}, s) => new Promise((ok, no) => { wait.set(++id, [ok, no]); sock.send(JSON.stringify({ id, method, params, sessionId: s })); });
const hook = `window.__w=[];const f=CanvasRenderingContext2D.prototype.fillText;CanvasRenderingContext2D.prototype.fillText=function(s,x,y,...r){const m=this.measureText(s),T=this.getTransform();const p=T.transformPoint(new DOMPoint(x-m.actualBoundingBoxLeft,y-m.actualBoundingBoxAscent)),q=T.transformPoint(new DOMPoint(x+m.actualBoundingBoxRight,y+m.actualBoundingBoxDescent));const px=parseFloat((/([\\d.]+)px/.exec(this.font)||[0,0])[1])*Math.hypot(T.a,T.b);if(this.globalAlpha>0.05)__w.push({s:String(s),px,b:[p.x,p.y,q.x,q.y]});return f.call(this,s,x,y,...r)}`;
let code = 0;
try {
  const { targetId } = await send("Target.createTarget", { url: "about:blank" }), { sessionId: S } = await send("Target.attachToTarget", { targetId, flatten: true });
  await send("Page.enable", {}, S); await send("Runtime.enable", {}, S); await send("Page.addScriptToEvaluateOnNewDocument", { source: hook }, S);
  await send("Page.navigate", { url: pathToFileURL(path.resolve(page)).href }, S);
  const run = async e => { const r = await send("Runtime.evaluate", { expression: e, awaitPromise: true, returnByValue: true }, S); if (r.exceptionDetails) throw Error((r.exceptionDetails.exception?.description || r.exceptionDetails.text).slice(0, 600)); return r.result.value; };
  let ready = false; for (let i = 0; i < 100 && !ready; i++) { await new Promise(r => setTimeout(r, 100)); try { ready = await run("typeof window.seek==='function' && typeof window.state==='function'"); } catch { } }
  if (!ready) throw Error("no seek/state " + errs.join(" | "));
  if (times) { fs.mkdirSync(out, { recursive: true }); let i = 0; for (const t of times.split(",")) { const u = await run(`(seek(${t}),document.querySelector('canvas').toDataURL('image/png'))`); fs.writeFileSync(path.join(out, `${i++}.png`), Buffer.from(u.split(",")[1], "base64")); } }
  else { const fr = []; for (let n = 0; n <= 200; n++) { const t = n / 10; const r = await run(`(__w.length=0,seek(${t}),{s:state(${t}),w:__w.slice()})`); if (n % 5 === 0) r.h = crypto.createHash("md5").update(await run("document.querySelector('canvas').toDataURL('image/jpeg',0.8)")).digest("hex"); r.t = t; fr.push(r); }
    fs.writeFileSync(out, JSON.stringify({ frames: fr, errs })); }
} catch (e) { console.error("ERROR: " + e.message); code = 1; }
try { await Promise.race([send("Browser.close"), new Promise(r => setTimeout(r, 800))]); } catch { } await new Promise(r => { if (chrome.exitCode !== null) r(); chrome.once("exit", r); setTimeout(r, 4000); }); try { fs.rmSync(prof, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); } catch { } process.exit(code);
