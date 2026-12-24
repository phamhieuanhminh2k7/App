// one hidden Chrome: node harness.mjs page.html jobs.json out.json   (jobs: [{id, frames:[props...], shots:[frame numbers], tag}])
import { spawn } from "node:child_process"; import fs from "node:fs"; import path from "node:path"; import os from "node:os"; import { pathToFileURL } from "node:url";
const [page, jobsFile, outFile] = process.argv.slice(2);
const exe = ["C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"].find(f => fs.existsSync(f)), prof = fs.mkdtempSync(path.join(os.tmpdir(), "drawer2-"));
const chrome = spawn(exe, ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${prof}`, "--no-first-run", "--mute-audio", "--host-resolver-rules=MAP * ~NOTFOUND", "--force-color-profile=srgb", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
const ws = await new Promise((ok, no) => { let b = ""; const z = setTimeout(() => no(Error("Chrome did not start")), 30000); chrome.stderr.on("data", d => { b += d; const m = /ws:\/\/\S+/.exec(b); if (m) { clearTimeout(z); ok(m[0]); } }); });
const sock = new WebSocket(ws); await new Promise(r => sock.onopen = r); let id = 0; const wait = new Map(); sock.onmessage = m => { const d = JSON.parse(m.data); if (d.id && wait.has(d.id)) { const [ok, no] = wait.get(d.id); wait.delete(d.id); d.error ? no(Error(d.error.message)) : ok(d.result); } };
const send = (method, params = {}, sessionId) => new Promise((ok, no) => { wait.set(++id, [ok, no]); sock.send(JSON.stringify({ id, method, params, sessionId })); });
let code = 0;
try {
  const { targetId } = await send("Target.createTarget", { url: "about:blank" }), { sessionId } = await send("Target.attachToTarget", { targetId, flatten: true });
  await send("Page.enable", {}, sessionId);
  const run = async expression => { const r = await send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true, timeout: 20000 }, sessionId); if (r.exceptionDetails) throw Error((r.exceptionDetails.exception?.description || r.exceptionDetails.text).slice(0, 600)); return r.result.value; };
  const open = async () => { await send("Page.navigate", { url: pathToFileURL(path.resolve(page)).href }, sessionId); for (let i = 0; i < 100; i++) { await new Promise(r => setTimeout(r, 100)); try { if (await run("!!window.__one && document.readyState === 'complete'")) return; } catch { } } throw Error("page not ready"); };
  await open();
  const out = [];
  for (const j of JSON.parse(fs.readFileSync(jobsFile, "utf8"))) {
    const R = { id: j.id, tag: j.tag, frames: [], shots: [], error: "" };
    try {
      R.load = await run(`__loaded(${JSON.stringify(j.id)})`);
      if (!R.load) for (let i = 0; i < j.frames.length; i++) {
        R.frames.push(await run(`__one(${JSON.stringify(j.id)}, ${JSON.stringify(j.frames[i])}, ${i % 7 === 0}, ${i % 14 === 3})`));
        if ((j.shots || []).includes(i)) R.shots.push((await run(`__shot()`)).split(",")[1]);
      }
    } catch (e) { R.error = e.message.slice(0, 300); try { await open(); } catch { } }
    out.push(R);
  }
  fs.writeFileSync(outFile, JSON.stringify(out));
} catch (e) { console.error("ERROR: " + e.message); code = 1; }
try { await Promise.race([send("Browser.close"), new Promise(r => setTimeout(r, 800))]); } catch { } await new Promise(r => { if (chrome.exitCode !== null) r(); chrome.once("exit", r); setTimeout(r, 4000); }); try { fs.rmSync(prof, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); } catch { } process.exit(code);
