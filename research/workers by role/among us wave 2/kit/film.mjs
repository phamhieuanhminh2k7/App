// node film.mjs page.html out.mp4 seconds : one hidden browser draws every frame, ffmpeg joins them. No sound track.
import { spawn } from 'node:child_process';
import fs from 'node:fs'; import path from 'node:path';
const [page, out, secs = '60'] = process.argv.slice(2); const FPS = 30;
const chrome = ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'].find(p => fs.existsSync(p));
const prof = path.resolve(out + '.prof');
const br = spawn(chrome, ['--headless=new', '--disable-gpu', '--no-first-run', '--mute-audio', '--host-resolver-rules=MAP * ~NOTFOUND', '--user-data-dir=' + prof, '--remote-debugging-port=0', 'file:///' + path.resolve(page).replace(/\\/g, '/')], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
let ff;
try {
  let port; for (let i = 0; i < 200 && !port; i++) { await sleep(100); try { port = fs.readFileSync(prof + '/DevToolsActivePort', 'utf8').split('\n')[0]; } catch { } }
  let tab; for (let i = 0; i < 100 && !tab; i++) { await sleep(100); tab = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(t => t.type === 'page' && t.url.startsWith('file:')); }
  const ws = new WebSocket(tab.webSocketDebuggerUrl); await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
  let id = 0; const wait = new Map(); ws.onmessage = e => { const m = JSON.parse(e.data); wait.get(m.id)?.(m); wait.delete(m.id); };
  const ev = async x => { const m = await new Promise(r => { const n = ++id; wait.set(n, r); ws.send(JSON.stringify({ id: n, method: 'Runtime.evaluate', params: { expression: x, returnByValue: true } })); }); if (m.result?.exceptionDetails) throw new Error(JSON.stringify(m.result.exceptionDetails).slice(0, 500)); return m.result.result.value; };
  for (let i = 0; i < 100 && !(await ev('typeof draw === "function"')); i++) await sleep(100);
  ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-pix_fmt', 'yuv420p', '-threads', '6', '-an', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const n = Math.round(+secs * FPS); const t0 = Date.now();
  for (let f = 0; f < n; f++) { const b = Buffer.from(await ev(`draw(${f / FPS})`), 'base64'); if (!ff.stdin.write(b)) await new Promise(r => ff.stdin.once('drain', r)); }
  ff.stdin.end(); const code = await new Promise(r => ff.on('close', r)); ws.close();
  console.log('frames', n, 'seconds', Math.round((Date.now() - t0) / 1000), 'ffmpeg', code);
} finally { br.kill(); await sleep(1500); try { fs.rmSync(prof, { recursive: true, force: true }); } catch { } }
