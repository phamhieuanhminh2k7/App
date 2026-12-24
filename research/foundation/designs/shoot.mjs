// many svg files -> png, in ONE hidden Chrome. node shoot.mjs list.json    list: [{svg, png, w, h}]
import { spawn } from "node:child_process"; import fs from "node:fs"; import path from "node:path"; import os from "node:os";
const list = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const exe = ["C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"].find(f => fs.existsSync(f)), prof = fs.mkdtempSync(path.join(os.tmpdir(), "designs-"));
const chrome = spawn(exe, ["--headless=new", "--disable-gpu", "--remote-debugging-port=0", `--user-data-dir=${prof}`, "--no-first-run", "--mute-audio", "--host-resolver-rules=MAP * ~NOTFOUND", "--force-color-profile=srgb", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
const ws = await new Promise((ok, no) => { let b = ""; setTimeout(() => no(Error("Chrome did not start")), 30000).unref(); chrome.stderr.on("data", d => { b += d; const m = /ws:\/\/\S+/.exec(b); if (m) ok(m[0]); }); });
const s = new WebSocket(ws); await new Promise(r => s.onopen = r); let id = 0; const wait = new Map();
s.onmessage = e => { const m = JSON.parse(e.data); if (m.id && wait.has(m.id)) { wait.get(m.id)(m); wait.delete(m.id); } };
const send = (method, params = {}, sessionId) => new Promise(r => { const n = ++id; wait.set(n, r); s.send(JSON.stringify({ id: n, method, params, sessionId })); });
let bad = 0;
const worker = async q => {
  const { result: { targetId } } = await send("Target.createTarget", { url: "about:blank" }); const { result: { sessionId } } = await send("Target.attachToTarget", { targetId, flatten: true });
  await send("Page.enable", {}, sessionId); await send("Target.activateTarget", { targetId }); await send("Runtime.enable", {}, sessionId); const { result: { frameTree } } = await send("Page.getFrameTree", {}, sessionId);
  for (let x; (x = q.shift());) {
    await send("Emulation.setDeviceMetricsOverride", { width: x.w, height: x.h, deviceScaleFactor: x.scale || 1, mobile: false }, sessionId);
    await send("Page.setDocumentContent", { frameId: frameTree.frame.id, html: `<!doctype html><meta charset=utf-8><style>html,body{margin:0;overflow:hidden;background:#fff}svg{display:block}</style>` + fs.readFileSync(x.svg, "utf8") }, sessionId);
    await send("Runtime.evaluate", { expression: "new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))", awaitPromise: true }, sessionId);
    const r = await send("Page.captureScreenshot", { format: "png" }, sessionId); if (r.result) fs.writeFileSync(x.png, Buffer.from(r.result.data, "base64")); else { bad++; console.log("no picture", x.svg); }
  } };
const q = [...list]; await Promise.all([1].map(() => worker(q))); console.log("pictures", list.length - bad);
try { await Promise.race([send("Browser.close"), new Promise(r => setTimeout(r, 800))]); } catch { } await new Promise(r => { if (chrome.exitCode !== null) r(); chrome.once("exit", r); setTimeout(r, 4000); });
try { fs.rmSync(prof, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); } catch { } process.exit(0);
