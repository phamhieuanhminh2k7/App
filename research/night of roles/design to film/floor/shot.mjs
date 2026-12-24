// one hidden Chrome on a built page.  node shot.mjs page.html trace out.json  |  stills out.json "t,t,t" dir  |  film out.mp4 [width]
import { spawn } from "node:child_process"; import fs from "node:fs"; import path from "node:path"; import os from "node:os"; import { pathToFileURL } from "node:url";
const [page, mode, a1, a2, a3] = process.argv.slice(2);
const exe = ["C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"].find(f => fs.existsSync(f)), prof = fs.mkdtempSync(path.join(os.tmpdir(), "floor-"));
const chrome = spawn(exe, ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${prof}`, "--no-first-run", "--mute-audio", "--host-resolver-rules=MAP * ~NOTFOUND", "--force-color-profile=srgb", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
const ws = await new Promise((ok, no) => { let b = ""; const z = setTimeout(() => no(Error("Chrome did not start")), 30000); chrome.stderr.on("data", d => { b += d; const m = /ws:\/\/\S+/.exec(b); if (m) { clearTimeout(z); ok(m[0]); } }); });
const sock = new WebSocket(ws); await new Promise(r => sock.onopen = r); let id = 0; const wait = new Map(); sock.onmessage = m => { const d = JSON.parse(m.data); if (d.id && wait.has(d.id)) { const [ok, no] = wait.get(d.id); wait.delete(d.id); d.error ? no(Error(d.error.message)) : ok(d.result); } };
const send = (method, params = {}, sessionId) => new Promise((ok, no) => { wait.set(++id, [ok, no]); sock.send(JSON.stringify({ id, method, params, sessionId })); });
let code = 0;
try {
  const { targetId } = await send("Target.createTarget", { url: "about:blank" }), { sessionId } = await send("Target.attachToTarget", { targetId, flatten: true });
  await send("Page.enable", {}, sessionId); await send("Page.navigate", { url: pathToFileURL(path.resolve(page)).href }, sessionId);
  const run = async expression => { const r = await send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true }, sessionId); if (r.exceptionDetails) throw Error((r.exceptionDetails.exception?.description || r.exceptionDetails.text).slice(0, 900)); return r.result.value; };
  let ready = false; for (let i = 0; i < 100 && !ready; i++) { await new Promise(r => setTimeout(r, 100)); try { ready = await run("location.protocol === 'file:' && document.readyState === 'complete'"); } catch { } }
  const bad = await run("window.__faults ? null : (window.__error || 'the page did not start')"); if (bad) throw Error(bad + " | " + await run("JSON.stringify([location.href.slice(0,60), typeof FLOOR, typeof __DATA, window.__error, document.scripts.length])"));
  const meta = await run("({length: __DATA.length, fps: __DATA.fps, w: __DATA.frame[0], h: __DATA.frame[1]})");
  if (mode === "trace") {
    const frames = []; const [sw, sh] = meta.w > meta.h ? [240, 135] : [135, 240];
    await run(`window.__t = document.createElement("canvas"); __t.width = ${sw}; __t.height = ${sh}; window.__tx = __t.getContext("2d", { willReadFrequently: true }); 0`);
    for (let n = 0; n / 10 < meta.length; n++) frames.push(await run(`(() => { const r = __trace(${n / 10}); __tx.drawImage(document.querySelector('canvas'), 0, 0, ${sw}, ${sh}); const d = __tx.getImageData(0, 0, ${sw}, ${sh}).data; let s = ""; for (let i = 0; i < d.length; i += 4) s += String.fromCharCode(d[i], d[i+1], d[i+2]); r.img = btoa(s); return r; })()`));
    meta.sw = sw; meta.sh = sh;
    fs.writeFileSync(a1, JSON.stringify({ ...meta, frames, faults: await run("__faults()") }));
  } else {
    const jpg = async (t, w) => Buffer.from((await run(`(() => { __frame(${t}); const c = document.querySelector('canvas'); const s = window.__s || (window.__s = document.createElement('canvas')); s.width = ${w}; s.height = Math.round(${w} * c.height / c.width / 2) * 2; const x = s.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(c, 0, 0, s.width, s.height); return s.toDataURL('image/jpeg', 0.92); })()`)).split(",")[1], "base64");
    if (mode === "stills") { fs.mkdirSync(a2, { recursive: true }); let i = 0; for (const t of a1.split(",")) fs.writeFileSync(path.join(a2, `${String(i++).padStart(2, "0")}.jpg`), await jpg(+t, +(a3 || 270))); }
    else {
      const w = +(a2 || meta.w), ff = spawn("ffmpeg", ["-y", "-v", "error", "-f", "image2pipe", "-framerate", String(meta.fps), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "veryfast", "-threads", "6", a1], { stdio: ["pipe", "inherit", "inherit"] });
      const n = Math.round(meta.length * meta.fps);
      for (let i = 0; i < n; i++) { const b = await jpg(i / meta.fps, w); if (!ff.stdin.write(b)) await new Promise(r => ff.stdin.once("drain", r)); }
      ff.stdin.end(); await new Promise((ok, no) => ff.on("close", c => c ? no(Error("ffmpeg " + c)) : ok()));
    }
  }
} catch (e) { console.error("ERROR: " + e.message); code = 1; }
try { await Promise.race([send("Browser.close"), new Promise(r => setTimeout(r, 800))]); } catch { } await new Promise(r => { if (chrome.exitCode !== null) r(); chrome.once("exit", r); setTimeout(r, 4000); }); try { fs.rmSync(prof, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); } catch { } process.exit(code);
