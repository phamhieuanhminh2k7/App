// Draws one prepared job (a shader, a camera, a size) in Chrome without a window and saves a see-through PNG.   node render.mjs job.json [job2.json ...]
import { spawn } from "node:child_process"; import fs from "node:fs"; import path from "node:path"; import os from "node:os";
const exe = ["C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"].find(f => fs.existsSync(f)), prof = fs.mkdtempSync(path.join(os.tmpdir(), "objects-"));
const chrome = spawn(exe, ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${prof}`, "--no-first-run", "--mute-audio", "--host-resolver-rules=MAP * ~NOTFOUND", "--use-angle=d3d11", "--ignore-gpu-blocklist", "--enable-gpu", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
const ws = await new Promise((ok, no) => { let b = ""; const z = setTimeout(() => no(Error("Chrome did not start")), 30000); chrome.stderr.on("data", d => { b += d; const m = /ws:\/\/\S+/.exec(b); if (m) { clearTimeout(z); ok(m[0]); } }); });
const sock = new WebSocket(ws); await new Promise(r => sock.onopen = r); let id = 0; const wait = new Map(); sock.onmessage = m => { const d = JSON.parse(m.data); if (d.id && wait.has(d.id)) { const [ok, no] = wait.get(d.id); wait.delete(d.id); d.error ? no(Error(d.error.message)) : ok(d.result); } };
const send = (method, params = {}, sessionId) => new Promise((ok, no) => { wait.set(++id, [ok, no]); sock.send(JSON.stringify({ id, method, params, sessionId })); });
const { targetId } = await send("Target.createTarget", { url: "about:blank" }), { sessionId } = await send("Target.attachToTarget", { targetId, flatten: true });
const run = async expression => { const r = await send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true }, sessionId); if (r.exceptionDetails) throw Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result.value; };
const DRAW = async job => {
  const W = job.W, H = job.H, T = 160, c = document.createElement("canvas"); c.width = T; c.height = T;
  const g = c.getContext("webgl2", { preserveDrawingBuffer: true, premultipliedAlpha: false, antialias: false }); if (!g) throw Error("no WebGL2");
  const sh = (t, s) => { const o = g.createShader(t); g.shaderSource(o, s); g.compileShader(o); if (!g.getShaderParameter(o, g.COMPILE_STATUS)) throw Error(g.getShaderInfoLog(o)); return o; };
  const p = g.createProgram(); g.attachShader(p, sh(g.VERTEX_SHADER, "#version 300 es\nvoid main(){vec2 v=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(v*2.-1.,0,1);}")); g.attachShader(p, sh(g.FRAGMENT_SHADER, job.shader)); g.linkProgram(p);
  if (!g.getProgramParameter(p, g.LINK_STATUS)) throw Error(g.getProgramInfoLog(p)); g.useProgram(p);
  const info = g.getExtension("WEBGL_debug_renderer_info"), card = info ? g.getParameter(info.UNMASKED_RENDERER_WEBGL) : "?";
  const u = n => g.getUniformLocation(p, n), jit = [[.375, .125], [.875, .375], [.125, .625], [.625, .875], [.5, .5]].slice(0, job.samples || 4), buf = new Uint8Array(T * T * 4), out = new Uint8ClampedArray(W * H * 4);
  g.uniform1i(u("uN"), job.n); g.uniform1i(u("uFour"), 4);
  for (let ty = 0; ty < H; ty += T) for (let tx = 0; tx < W; tx += T) {
    const acc = new Float32Array(T * T * 4);
    for (const [jx, jy] of jit) { g.uniform2f(u("uAt"), tx + jx - .5, ty + jy - .5); g.drawArrays(g.TRIANGLES, 0, 3); g.readPixels(0, 0, T, T, g.RGBA, g.UNSIGNED_BYTE, buf);
      for (let i = 0; i < acc.length; i += 4) { const a = buf[i + 3] / 255; acc[i] += buf[i] * a; acc[i + 1] += buf[i + 1] * a; acc[i + 2] += buf[i + 2] * a; acc[i + 3] += a; } }
    for (let y = 0; y < T; y++) for (let x = 0; x < T; x++) { const X = tx + x, Y = ty + y; if (X >= W || Y >= H) continue; const i = (y * T + x) * 4, o = (Y * W + X) * 4, a = acc[i + 3]; if (a > 0) { out[o] = acc[i] / a; out[o + 1] = acc[i + 1] / a; out[o + 2] = acc[i + 2] / a; out[o + 3] = a / jit.length * 255; } }
    await new Promise(r => setTimeout(r, 4));
  }
  const o = new OffscreenCanvas(W, H); o.getContext("2d").putImageData(new ImageData(out, W, H), 0, 0);
  const b = new Uint8Array(await (await o.convertToBlob({ type: "image/png" })).arrayBuffer()); let s = ""; for (let i = 0; i < b.length; i += 8192) s += String.fromCharCode(...b.subarray(i, i + 8192)); return { png: btoa(s), card };
};
let code = 0;
try { for (const f of process.argv.slice(2)) { const job = JSON.parse(fs.readFileSync(f, "utf8")), t0 = Date.now(), r = await run(`(${DRAW})(${JSON.stringify(job)})`); fs.writeFileSync(job.out, Buffer.from(r.png, "base64")); console.log(JSON.stringify({ out: job.out, seconds: (Date.now() - t0) / 1000, card: r.card })); } }
catch (e) { console.error("ERROR: " + e.message); code = 1; }
try { await Promise.race([send("Browser.close"), new Promise(r => setTimeout(r, 800))]); } catch { } await new Promise(r => { if (chrome.exitCode !== null) r(); chrome.once("exit", r); setTimeout(r, 4000); }); try { fs.rmSync(prof, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); } catch { } process.exit(code);
