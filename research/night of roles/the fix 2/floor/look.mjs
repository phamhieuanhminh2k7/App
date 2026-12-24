// one hidden Chrome, several built pages, one after the other.  node look.mjs spec.json
// spec: { jobs: [ {page, boxes: [t..], stills: [t..], rows: bool, width} ], out }
import { spawn } from "node:child_process"; import fs from "node:fs"; import path from "node:path"; import os from "node:os"; import { pathToFileURL } from "node:url";
const spec = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const exe = ["C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"].find(f => fs.existsSync(f)), prof = fs.mkdtempSync(path.join(os.tmpdir(), "fix2-"));
const chrome = spawn(exe, ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${prof}`, "--no-first-run", "--mute-audio", "--host-resolver-rules=MAP * ~NOTFOUND", "--force-color-profile=srgb", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
const ws = await new Promise((ok, no) => { let b = ""; const z = setTimeout(() => no(Error("Chrome did not start")), 30000); chrome.stderr.on("data", d => { b += d; const m = /ws:\/\/\S+/.exec(b); if (m) { clearTimeout(z); ok(m[0]); } }); });
const sock = new WebSocket(ws); await new Promise(r => sock.onopen = r); let id = 0; const wait = new Map(); sock.onmessage = m => { const d = JSON.parse(m.data); if (d.id && wait.has(d.id)) { const [ok, no] = wait.get(d.id); wait.delete(d.id); d.error ? no(Error(d.error.message)) : ok(d.result); } };
const send = (method, params = {}, sessionId) => new Promise((ok, no) => { wait.set(++id, [ok, no]); sock.send(JSON.stringify({ id, method, params, sessionId })); });
let code = 0; const out = [];
try {
  const { targetId } = await send("Target.createTarget", { url: "about:blank" }), { sessionId } = await send("Target.attachToTarget", { targetId, flatten: true });
  await send("Page.enable", {}, sessionId);
  const run = async expression => { const r = await send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true }, sessionId); if (r.exceptionDetails) throw Error((r.exceptionDetails.exception?.description || r.exceptionDetails.text).slice(0, 900)); return r.result.value; };
  for (const job of spec.jobs) { const t_job = Date.now();
    await send("Page.navigate", { url: "about:blank" }, sessionId);
    await send("Page.navigate", { url: pathToFileURL(path.resolve(job.page)).href }, sessionId);
    let ready = false; for (let i = 0; i < 200 && !ready; i++) { await new Promise(r => setTimeout(r, 50)); try { ready = await run("location.protocol === 'file:' && document.readyState === 'complete' && !!(window.__frame || window.__error)"); } catch { } }
    if (!ready) throw Error("the page did not start");
    const res = { faults: await run("window.__faults ? __faults() : [window.__error]") };
    if (job.rows) res.rows = await run("__rows()");
    if (job.boxes) res.boxes = await run(`[${job.boxes.join(",")}].map(t => { const r = __trace(t); return { t, items: r.words.concat(r.things).map(x => [x.id, x.b, x.a, x.col || [], x.txt || "", x.size || 0]) }; })`);
    if (job.stills) res.stills = await run(`(() => { const c = document.querySelector('canvas'), s = document.createElement('canvas'); s.width = ${job.width || 270}; s.height = Math.round(s.width * c.height / c.width); const x = s.getContext('2d'); x.imageSmoothingQuality = 'high'; return [${job.stills.join(",")}].map(t => { __frame(t); x.drawImage(c, 0, 0, s.width, s.height); return s.toDataURL('image/png').split(',')[1]; }); })()`);
    res.ms = Date.now() - t_job; out.push(res);
  }
  fs.writeFileSync(spec.out, JSON.stringify(out));
} catch (e) { console.error("ERROR: " + e.message); code = 1; }
try { await Promise.race([send("Browser.close"), new Promise(r => setTimeout(r, 800))]); } catch { } await new Promise(r => { if (chrome.exitCode !== null) r(); chrome.once("exit", r); setTimeout(r, 4000); }); try { fs.rmSync(prof, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); } catch { } process.exit(code);
