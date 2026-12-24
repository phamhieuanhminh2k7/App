// node render.mjs job.json frames FIRST LAST OUTDIR | stills "t,t,t" OUTDIR | boxes "t,t" OUT.json   (hidden Chrome, local page, no network)
import { spawn } from "node:child_process"; import fs from "node:fs"; import path from "node:path"; import os from "node:os"; import { fileURLToPath } from "node:url";
const HERE = path.dirname(fileURLToPath(import.meta.url));
const exe = ["C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"].find(f => fs.existsSync(f)), prof = fs.mkdtempSync(path.join(os.tmpdir(), "exkind-"));
const chrome = spawn(exe, ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${prof}`, "--no-first-run", "--mute-audio", "--host-resolver-rules=MAP * ~NOTFOUND", "--use-angle=d3d11", "--ignore-gpu-blocklist", "--enable-gpu", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
const ws = await new Promise((ok, no) => { let b = ""; const z = setTimeout(() => no(Error("Chrome did not start")), 30000); chrome.stderr.on("data", d => { b += d; const m = /ws:\/\/\S+/.exec(b); if (m) { clearTimeout(z); ok(m[0]); } }); });
const sock = new WebSocket(ws); await new Promise(r => sock.onopen = r); let id = 0; const wait = new Map(); sock.onmessage = m => { const d = JSON.parse(m.data); if (d.id && wait.has(d.id)) { const [ok, no] = wait.get(d.id); wait.delete(d.id); d.error ? no(Error(d.error.message)) : ok(d.result); } };
const send = (method, params = {}, sessionId) => new Promise((ok, no) => { wait.set(++id, [ok, no]); sock.send(JSON.stringify({ id, method, params, sessionId })); });
const { targetId } = await send("Target.createTarget", { url: "about:blank" }), { sessionId } = await send("Target.attachToTarget", { targetId, flatten: true });
const run = async expression => { const r = await send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true }, sessionId); if (r.exceptionDetails) throw Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result.value; };
let code = 0;
try {
  const [jobf, mode, ...rest] = process.argv.slice(2);
  await run("document.body || new Promise(r => onload = r); 1");
  await run(fs.readFileSync(path.join(HERE, "engine.js"), "utf8") + "\n;1");
  await run(`window.setup(${fs.readFileSync(jobf, "utf8")})`);
  if (mode === "frames") { const [a, b, dir] = rest; for (let n = +a; n < +b; n++) fs.writeFileSync(path.join(dir, `f${String(n).padStart(5, "0")}.jpg`), Buffer.from(await run(`window.frame(${n / 25})`), "base64")); }
  else if (mode === "stills") { const [ts, dir] = rest; let i = 0; for (const t of ts.split(",")) fs.writeFileSync(path.join(dir, `s${String(i++).padStart(2, "0")}.jpg`), Buffer.from(await run(`window.frame(${t})`), "base64")); }
  else { const [ts, outf] = rest; const all = {}; for (const t of ts.split(",")) all[t] = await run(`window.boxes(${t})`); fs.writeFileSync(outf, JSON.stringify(all)); }
} catch (e) { console.error("ERROR: " + e.message); code = 1; }
try { await Promise.race([send("Browser.close"), new Promise(r => setTimeout(r, 800))]); } catch { } await new Promise(r => { if (chrome.exitCode !== null) r(); chrome.once("exit", r); setTimeout(r, 4000); }); try { fs.rmSync(prof, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); } catch { } process.exit(code);
