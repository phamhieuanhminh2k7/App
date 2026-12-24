// node stills.mjs <jobs.json>   jobs: [{video, times, out, at:[seconds]}] -> one hidden Chrome, PNGs of 540x960 in out/<i>.png, then closed
import { spawn } from "node:child_process"; import fs from "node:fs"; import path from "node:path"; import os from "node:os"; import { fileURLToPath } from "node:url";
const HERE = path.dirname(fileURLToPath(import.meta.url)), KIT = path.join(HERE, "../../kinds by skill/animation 2d/kit"), jobs = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const exe = ["C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"].find(f => fs.existsSync(f)), prof = fs.mkdtempSync(path.join(os.tmpdir(), "stills-"));
const chrome = spawn(exe, ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${prof}`, "--no-first-run", "--mute-audio", "--host-resolver-rules=MAP * ~NOTFOUND", "--force-color-profile=srgb", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
const ws = await new Promise((ok, no) => { let b = ""; const z = setTimeout(() => no(Error("Chrome did not start")), 30000); chrome.stderr.on("data", d => { b += d; const m = /ws:\/\/\S+/.exec(b); if (m) { clearTimeout(z); ok(m[0]); } }); });
const sock = new WebSocket(ws); await new Promise(r => sock.onopen = r); let id = 0; const wait = new Map(); sock.onmessage = m => { const d = JSON.parse(m.data); if (d.id && wait.has(d.id)) { const [ok, no] = wait.get(d.id); wait.delete(d.id); d.error ? no(Error(d.error.message)) : ok(d.result); } };
const send = (method, params = {}, sessionId) => new Promise((ok, no) => { wait.set(++id, [ok, no]); sock.send(JSON.stringify({ id, method, params, sessionId })); });
try {
  for (const j of jobs) {
    const { targetId } = await send("Target.createTarget", { url: "about:blank" }), { sessionId } = await send("Target.attachToTarget", { targetId, flatten: true });
    const run = async expression => { const r = await send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true, timeout: 30000 }, sessionId); if (r.exceptionDetails) throw Error((r.exceptionDetails.exception?.description || r.exceptionDetails.text).slice(0, 300)); return r.result.value; };
    try {
      for (const m of ["kit", "figures", "inside", "movement", "words", "worlds"]) await run(fs.readFileSync(path.join(KIT, m + ".js"), "utf8") + "\n;0");
      await run(`TIMES = ${fs.readFileSync(j.times, "utf8")}; var cv = document.createElement("canvas"); cv.width = W; cv.height = H; var cx = cv.getContext("2d"); var sm = document.createElement("canvas"); sm.width = 540; sm.height = 960; 0`);
      await run(`(() => {${fs.readFileSync(j.video, "utf8")}\n})();0`);
      fs.mkdirSync(j.out, { recursive: true });
      for (let i = 0; i < j.at.length; i++) { let s; try { s = await run(`(() => { picture(cx, ${j.at[i]}); const c = sm.getContext("2d"); c.imageSmoothingQuality = "high"; c.drawImage(cv, 0, 0, 540, 960); return sm.toDataURL("image/png").slice(22); })()`); } catch (e) { console.log("ERR", j.out, j.at[i], e.message.slice(0, 120)); s = await run(`(() => { const c = sm.getContext("2d"); c.fillStyle = "#400"; c.fillRect(0, 0, 540, 960); c.fillStyle = "#fff"; c.font = "40px Arial"; c.fillText("ERROR", 200, 480); return sm.toDataURL("image/png").slice(22); })()`); }
        fs.writeFileSync(path.join(j.out, i + ".png"), Buffer.from(s, "base64")); }
    } catch (e) { console.log("JOB FAILED", j.video, e.message.slice(0, 200)); }
    await send("Target.closeTarget", { targetId });
  }
} finally { try { await Promise.race([send("Browser.close"), new Promise(r => setTimeout(r, 800))]); } catch { } await new Promise(r => { if (chrome.exitCode !== null) r(); chrome.once("exit", r); setTimeout(r, 4000); }); try { fs.rmSync(prof, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); } catch { } process.exit(0); }
