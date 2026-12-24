// SURFACE HOOK for any canvas page, in one hidden Chrome: every fillText is noted at the canvas itself (with its box on the
// picture, through layers laid on layers), and a small copy of each picture is kept. The page is not changed and says nothing.
//   node stage_page.mjs spec.json out.json      spec: {eval:[{file}|{js}], call:"name of draw(t)", canvas:"js expression", w, h, length}
import { spawn } from "node:child_process"; import fs from "node:fs"; import path from "node:path"; import os from "node:os";
const [specf, outf] = process.argv.slice(2), spec = JSON.parse(fs.readFileSync(specf, "utf8"));
const HOOK = `(() => {
  const ALL = new Set(), items = c => c.__items || (ALL.add(c), c.__items = []);
  const col = s => { if (typeof s !== "string") return [0,0,0]; if (s[0] === "#") { let h = s.slice(1); if (h.length === 3) h = [...h].map(x => x+x).join(""); return [0,2,4].map(i => parseInt(h.slice(i,i+2),16)); } const m = s.match(/[\\d.]+/g); return m ? m.slice(0,3).map(Number) : [0,0,0]; };
  const box = (m, x0, y0, x1, y1) => { const P = [[x0,y0],[x1,y0],[x0,y1],[x1,y1]].map(([x,y]) => [m.a*x + m.c*y + m.e, m.b*x + m.d*y + m.f]); return [Math.min(...P.map(p=>p[0])), Math.min(...P.map(p=>p[1])), Math.max(...P.map(p=>p[0])), Math.max(...P.map(p=>p[1]))]; };
  for (const P of [CanvasRenderingContext2D.prototype, OffscreenCanvasRenderingContext2D.prototype]) {
    const ft = P.fillText, di = P.drawImage, cr = P.clearRect, fr = P.fillRect;
    const whole = (ctx, x, y, w, h) => { const b = box(ctx.getTransform(), x, y, x+w, y+h); return b[0] <= 1 && b[1] <= 1 && b[2] >= ctx.canvas.width-1 && b[3] >= ctx.canvas.height-1; };
    P.clearRect = function (x, y, w, h) { if (whole(this, x, y, w, h)) items(this.canvas).length = 0; return cr.call(this, x, y, w, h); };
    P.fillRect = function (x, y, w, h) { if (whole(this, x, y, w, h) && this.globalAlpha > .9 && typeof this.fillStyle === "string" && !/rgba/.test(this.fillStyle)) items(this.canvas).length = 0; return fr.call(this, x, y, w, h); };
    P.fillText = function (t, x, y, ...r) {
      const a = this.globalAlpha, m = this.getTransform(), str = String(t);
      if (a > .05 && str.trim()) {
        const all = this.measureText(str), al = this.textAlign, x0 = al === "center" ? x - all.width/2 : al === "right" || al === "end" ? x - all.width : x;
        const bl = this.textBaseline; this.textBaseline = "alphabetic"; const h = this.measureText("H").actualBoundingBoxAscent; this.textBaseline = bl;
        const top = bl === "middle" ? y - h/2 : bl === "top" ? y : y - h; let done = 0;
        for (const part of str.split(/(\\s+)/)) { const w = this.measureText(str.slice(0, done + part.length)).width, w0 = this.measureText(str.slice(0, done)).width; done += part.length;
          if (part.trim()) items(this.canvas).push({ txt: part, b: box(m, x0 + w0, top, x0 + w, top + h), a, col: col(this.fillStyle) }); }
      }
      return ft.call(this, t, x, y, ...r);
    };
    P.drawImage = function (src, ...g) {
      if (src && src.__items && src.__items.length) {
        let sx = 0, sy = 0, sw = src.width, sh = src.height, dx, dy, dw, dh;
        if (g.length === 2) [dx, dy, dw, dh] = [g[0], g[1], sw, sh]; else if (g.length === 4) [dx, dy, dw, dh] = g; else [sx, sy, sw, sh, dx, dy, dw, dh] = g;
        const m = this.getTransform(), a = this.globalAlpha;
        for (const i of src.__items) { const b = box(m, dx + (i.b[0]-sx)*dw/sw, dy + (i.b[1]-sy)*dh/sh, dx + (i.b[2]-sx)*dw/sw, dy + (i.b[3]-sy)*dh/sh); items(this.canvas).push({ ...i, b, a: i.a * a }); }
      }
      return di.call(this, src, ...g);
    };
    P.__plain = di;
  }
  window.__clear = () => ALL.forEach(c => c.__items.length = 0);
})()`;
const exe = ["C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"].find(f => fs.existsSync(f)), prof = fs.mkdtempSync(path.join(os.tmpdir(), "stage-"));
const chrome = spawn(exe, ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${prof}`, "--no-first-run", "--mute-audio", "--host-resolver-rules=MAP * ~NOTFOUND", "--force-color-profile=srgb", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
const ws = await new Promise((ok, no) => { let b = ""; const z = setTimeout(() => no(Error("Chrome did not start")), 30000); chrome.stderr.on("data", d => { b += d; const m = /ws:\/\/\S+/.exec(b); if (m) { clearTimeout(z); ok(m[0]); } }); });
const sock = new WebSocket(ws); await new Promise(r => sock.onopen = r); let id = 0; const wait = new Map(); sock.onmessage = m => { const d = JSON.parse(m.data); if (d.id && wait.has(d.id)) { const [ok, no] = wait.get(d.id); wait.delete(d.id); d.error ? no(Error(d.error.message)) : ok(d.result); } };
const send = (method, params = {}, sessionId) => new Promise((ok, no) => { wait.set(++id, [ok, no]); sock.send(JSON.stringify({ id, method, params, sessionId })); });
let code = 0;
try {
  const { targetId } = await send("Target.createTarget", { url: "about:blank" }), { sessionId } = await send("Target.attachToTarget", { targetId, flatten: true });
  const run = async expression => { const r = await send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true }, sessionId); if (r.exceptionDetails) throw Error((r.exceptionDetails.exception?.description || r.exceptionDetails.text).slice(0, 600)); return r.result.value; };
  await run("document.body || new Promise(r => onload = r); 1"); await run(HOOK);
  for (const e of spec.eval) await run((e.file ? fs.readFileSync(e.file, "utf8") : e.js) + "\n;0");
  const [sw, sh] = spec.w > spec.h ? [240, 135] : [135, 240];
  await run(`window.__small = document.createElement("canvas"); __small.width = ${sw}; __small.height = ${sh}; window.__sx = __small.getContext("2d", { willReadFrequently: true }); 0`);
  const out = [];
  for (let n = 0; n / 10 < spec.length; n++) {
    const t = n / 10;
    out.push(await run(`(() => { __clear(); ${spec.call}(${t}); const c = ${spec.canvas}; __sx.__plain(c, 0, 0, ${sw}, ${sh}); const d = __sx.getImageData(0, 0, ${sw}, ${sh}).data; let s = ""; for (let i = 0; i < d.length; i += 4) s += String.fromCharCode(d[i], d[i+1], d[i+2]); return { t: ${t}, items: (c.__items || []).map(i => ({ ...i, b: i.b.map(Math.round), a: +i.a.toFixed(2) })), img: btoa(s) }; })()`));
  }
  fs.writeFileSync(outf, JSON.stringify({ sw, sh, frames: out }));
} catch (e) { console.error("ERROR: " + e.message); code = 1; }
try { await Promise.race([send("Browser.close"), new Promise(r => setTimeout(r, 800))]); } catch { } await new Promise(r => { if (chrome.exitCode !== null) r(); chrome.once("exit", r); setTimeout(r, 4000); }); try { fs.rmSync(prof, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); } catch { } process.exit(code);
