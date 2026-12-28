// Free check: a new PC. A test copy of the app with empty settings, from the first screen to a finished run with stand-in agents, and the question for the folder Claude works in
// (preview/folder.ts, preview/place_start.ts) wherever a video needs it. Its own port, folders and home; a throwaway headless Chrome. No model, nothing paid, no sound.
// usage: node tools/test_place_first_video.mjs [port]      pictures: design/desktop round/first video/
import { spawn } from "node:child_process";
import { cpSync, mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { createInterface } from "node:readline";
const APP = resolve(decodeURIComponent(new URL("..", import.meta.url).pathname).replace(/^\/([A-Za-z]:)/, "$1")), PORT = process.argv[2] || "8985", dir = mkdtempSync(join(tmpdir(), "first video-")), SHOTS = join(APP, "design", "desktop round", "first video");
// the copy of the app: orders come line by line, it ends when its input ends
const PY = String.raw`
import os, sys, json, time, threading, socket
T, PORT = sys.argv[1], int(sys.argv[2]); APP = os.getcwd(); STATE = os.path.join(T, "state"); W = os.path.join(T, "work"); os.makedirs(STATE); os.makedirs(W); note = os.path.join(STATE, "app.json")
os.environ.update(FLOW_STAND_IN=os.path.join(T, "answers.json"), VOICE_CACHE=os.path.join(T, "voices"), VOICE_STANDIN="limit", APP_NOTE=note, PHONE_BIND="127.0.0.1", HEAVY_LOCK=os.path.join(T, "heavy.lock"), LEARN_WAIT="600", USERPROFILE=os.path.join(T, "home")); os.makedirs(os.path.join(T, "home"))
json.dump({"writer.0": "=== script ===\nThe tower fell.", "filmer.0": "=== shots ===\nThe shots."}, open(os.environ["FLOW_STAND_IN"], "w", encoding="utf-8"))      # no app.json, no settings: a new PC
sys.argv = sys.argv[:1]; sys.path.insert(0, os.path.join(APP, "engine"))
import app as AP, flow_skill as FS
AP.Info.ask = lambda self: None; out = sys.stdout; sys.stdout = sys.stderr
say = lambda o: (out.write(json.dumps(o) + "\n"), out.flush())
SERVER, ANSWER = AP.Server, AP.Answer
for p in range(PORT, PORT + 20):
    try: main = SERVER(("127.0.0.1", p), ANSWER); break
    except OSError: continue
app = AP.Answer.app = AP.App(p)
threading.Thread(target=main.serve_forever, daemon=True).start()
PICK = [[]]; app.pick = lambda what, begin=None: PICK[0]
say({"address": f"http://127.0.0.1:{p}", "key": app.key})
for l in sys.stdin:
    a = json.loads(l)
    try:
        if a["do"] == "work": say({"work": app.work, "there": os.path.isdir(app.work), "home": os.environ["USERPROFILE"].replace("\\", "/")})
        elif a["do"] == "none": app.shut(); app.work = ""; app.recent = []; app.remember(); say({"ok": True})
        elif a["do"] == "window": PICK[0] = [W] if a["yes"] else []; say({"ok": True})
        elif a["do"] == "phone": say(app.phone.act("new_video", {"project": FS.slug("Tower Shorts"), "title": a["title"]}, {"id": "phone"}))
        elif a["do"] == "videos": say([v["title"] for v in app.flows.videos()])
    except Exception as e: say({"error": repr(e)})
os._exit(0)
`;
const sleep = ms => new Promise(f => setTimeout(f, ms)), fails = []; let ok = 0; const check = (what, cond, more = "") => { if (cond) ok++; else { fails.push(what); console.log("FAIL", what, String(more).slice(0, 500)); } };
writeFileSync(join(dir, "test_copy.py"), PY); const COPY = join(dir, "app"); for (const d of ["engine", "preview", "tools", "format"]) cpSync(join(APP, d), join(COPY, d), { recursive: true, filter: f => !f.includes("__pycache__") }); let log = ""; const app = spawn("python", [join(dir, "test_copy.py"), dir, PORT], { cwd: COPY, env: { ...process.env, PYTHONIOENCODING: "utf-8", CLAUDE_CODE_DISABLE_AUTO_MEMORY: "1" }, stdio: ["pipe", "pipe", "pipe"], windowsHide: true }); app.stderr.on("data", d => log += d);
const heard = [], ears = []; createInterface({ input: app.stdout }).on("line", l => { let o; try { o = JSON.parse(l); } catch { return; } ears.length ? ears.shift()(o) : heard.push(o); }); const hear = () => Promise.race([new Promise(f => heard.length ? f(heard.shift()) : ears.push(f)), sleep(60000).then(() => { throw new Error("the copy is silent: " + log.slice(-600)); })]);
const tell = async o => { app.stdin.write(JSON.stringify(o) + "\n"); const a = await hear(); if (a?.error) throw new Error(a.error); return a; };
const chrome = spawn("C:/Program Files/Google/Chrome/Application/chrome.exe", ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${join(dir, "chrome")}`, "--mute-audio", "--no-first-run", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
try {
  const cport = await new Promise((f, r) => { let s = ""; chrome.stderr.on("data", d => { s += d; const m = s.match(/127\.0\.0\.1:(\d+)/); if (m) f(m[1]); }); setTimeout(() => r(new Error("Chrome did not start")), 15000); }), info = await hear();
  const page = (await (await fetch(`http://127.0.0.1:${cport}/json`)).json()).find(p => p.type === "page"), ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise(f => ws.onopen = f); let id = 0; const calls = new Map(), errors = [], posts = [];
  ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id) calls.get(d.id)?.(d); else if (d.method === "Runtime.exceptionThrown") errors.push(d.params.exceptionDetails.exception?.description ?? d.params.exceptionDetails.text); else if (d.method === "Network.requestWillBeSent" && d.params.request.method === "POST") posts.push(new URL(d.params.request.url).pathname); };
  const send = (method, params = {}) => new Promise(f => { calls.set(++id, f); ws.send(JSON.stringify({ id, method, params })); }), run = async js => { const r = await send("Runtime.evaluate", { expression: `(async()=>{${js}})()`, awaitPromise: true, returnByValue: true }); if (r.result.exceptionDetails) throw new Error(r.result.exceptionDetails.exception?.description + " in " + js.slice(0, 200)); return r.result.result.value; };
  const until = (js, s = 12) => run(`for(let i=0;i<${s * 20};i++){ try { if(${js}) return true; } catch {} await new Promise(r=>setTimeout(r,50)); } return false`), size = (width, height) => send("Emulation.setDeviceMetricsOverride", { width, height, deviceScaleFactor: 1, mobile: false });
  const shot = async n => { mkdirSync(SHOTS, { recursive: true }); await sleep(400); writeFileSync(join(SHOTS, `${n}.png`), Buffer.from((await send("Page.captureScreenshot", { format: "png" })).result.data, "base64")); };
  const click = async (sel, text = "") => { const p = await run(`for(let i=0;i<100;i++){ const e=[...document.querySelectorAll(${JSON.stringify(sel)})].find(e=>!e.disabled&&e.textContent.includes(${JSON.stringify(text)})); if(e){ e.scrollIntoView({block:'nearest'}); const r=e.getBoundingClientRect(), x=r.left+r.width/2, y=r.top+r.height/2, h=document.elementFromPoint(x,y); if(h&&e.contains(h)) return [x,y]; } await new Promise(r=>setTimeout(r,50)); } return null`); if (!p) throw new Error(`nothing to click: ${sel} ${text}`); for (const type of ["mousePressed", "mouseReleased"]) await send("Input.dispatchMouseEvent", { type, x: p[0], y: p[1], button: "left", clickCount: 1 }); await sleep(60); };
  const key = async (k, c, mod = 0, autoRepeat = false) => { for (const type of [k === "Enter" ? "keyDown" : "rawKeyDown", "keyUp"]) await send("Input.dispatchKeyEvent", { type, key: k, code: k, windowsVirtualKeyCode: c, modifiers: mod, autoRepeat: autoRepeat && type !== "keyUp", ...(k === "Enter" && type === "keyDown" ? { text: "\r" } : {}) }); await sleep(60); }, down = () => key("ArrowDown", 40), up = () => key("ArrowUp", 38), enter = () => key("Enter", 13), yes = (again = false) => key("Enter", 13, 2, again);
  const work = () => tell({ do: "work" }), asks = `document.querySelector('#askfolder')`, H = `document.querySelector('.first h2')?.textContent`;
  for (const d of ["Runtime", "Page", "Network"]) await send(`${d}.enable`); await size(1600, 900); await send("Page.navigate", { url: `${info.address}/?key=${info.key}` });
  // ---- the first run ----
  await click(".first button", "Use without an account"); check("the first run asks for the workspace, and proposes one", await until(`${H} === 'Choose your workspace' && /Video workspace/.test(document.querySelector('.first .path').textContent)`), await run(`return document.body.innerText`)); const w0 = await work(); check("nothing is chosen or made before he says so", w0.work === ""); await shot("first run");
  await tell({ do: "window", yes: false }); await click(".first button", "Choose another"); await sleep(500); check("the window closed without a choice: still asked", await run(`return ${H}`) === "Choose your workspace");
  await click(".first button", "Use this folder"); check("one press: the projects", await until(`[...document.querySelectorAll('.first button')].some(b=>b.textContent==='New project')`)); const w1 = await work(); check("the folder is chosen and is there", w1.there && w1.work.startsWith(w1.home + "/Video workspace"), JSON.stringify(w1));
  // ---- a project, a video, a finished run ----
  await click(".first button", "New project"); await until(`document.querySelector('dialog input')`); await send("Input.insertText", { text: "Tower Shorts" }); await click("dialog button.main"); check("a new project opens", await until(`location.hash === '#skill/Tower%20Shorts' && !document.querySelector('#skillpage').hidden`));
  await run(`const r = await fetch('/flow/skill', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ name: 'Tower Shorts', ops: [{ op: 'resource.add', resource: { id: 'idea', name: 'Idea', type: 'variable' } }, { op: 'resource.add', resource: { id: 'script', name: 'The script' } }, { op: 'resource.add', resource: { id: 'shots', name: 'Shots' } }, { op: 'agent.add', agent: { id: 'writer', name: 'Script writer', reads: ['idea'], steps: [{ works: ['write'], gives: ['script'] }], x: 200 } }, { op: 'agent.add', agent: { id: 'filmer', name: 'Filmer', reads: ['script'], steps: [{ works: ['film'], gives: ['shots'] }], x: 500 } }] }) }); if (!(await r.json()).ok) throw new Error('ops'); return 1`);
  await until(`document.querySelectorAll('#sview .card').length === 2`); await click("#newvideo"); await until(`document.querySelector('dialog input')`); check("a video: its title is asked, not the folder again", !await run(`return !!${asks}`)); await click("dialog button.main"); check("the video opens", await until(`location.hash.startsWith('#video/') && !document.querySelector('#videopage').hidden`), await run(`return document.querySelector('#note').textContent`));
  const name = decodeURIComponent((await run(`return location.hash`)).slice(7)), state = () => run(`return (await (await fetch('/flow/video?name=' + encodeURIComponent(${JSON.stringify(name)}))).json()).run.state`), post = (what, body) => run(`const r = await fetch('/flow/video/${what}', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: ${JSON.stringify(JSON.stringify(body))} }); return r.ok ? '' : await r.text()`);
  check("the idea is given", await post("give", { video: name, resource: "idea", material: { text: "Why did it fall?" } }) === ""); if (await state() === "new") await click("#run"); let st = ""; for (let i = 0; i < 150 && st !== "finished"; i++) { await sleep(200); st = await state(); } check("the run is finished", st === "finished", st); await shot("finished");
  // ---- the folder is missing later ----
  await run(`location.hash = 'home'; return 1`); await tell({ do: "none" }); const n = (await tell({ do: "videos" })).length; await run(`location.hash = 'skill/Tower%20Shorts'; return 1`); await click("#newvideo"); check("a video without a folder: asked in one step", await until(`${asks}?.open`)); await shot("asked at a new video"); await click("#askfolder button", "Cancel"); await sleep(300); check("Cancel: nothing is made", !await run(`return !!document.querySelector('dialog')`) && (await tell({ do: "videos" })).length === n);
  await tell({ do: "window", yes: true }); await click("#newvideo"); await until(`${asks}?.open`); await click("#askfolder button", "Choose another"); check("another folder in the window: then the title", await until(`!${asks} && document.querySelector('dialog input')`) && /work$/.test((await work()).work), JSON.stringify(await work())); await click("dialog button.main"); check("  ... which has no such project: said in a sentence, nothing is made", await until(`/there is no project/.test(document.querySelector('#note').innerText)`));
  check("the other workspace is empty: its projects are its own", await run(`return (await (await fetch('/flow/skills')).json()).skills.length`) === 0); await key("Escape", 27); await run(`return fetch('/folder', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ path: ${JSON.stringify(w1.work)} }) }).then(r => r.status)`);
  check("back in the first one: the project and its video are there", await run(`const L = (await (await fetch('/flow/skills')).json()).skills; return L.length === 1 && L[0].name === 'Tower Shorts' && L[0].videos.length === 1`));
  // ---- from the phone, then opened here ----
  await run(`location.hash = 'home'; return 1`); const v = await tell({ do: "phone", title: "From the phone" }); check("the phone makes a video", v.ok === true, JSON.stringify(v)); await run(`location.hash = 'video/' + encodeURIComponent('projects/${v.video}'); return 1`); check("  ... and it opens here", await until(`!${asks} && !document.querySelector('#videopage').hidden && document.querySelector('#crumbs').textContent.includes('From the phone')`));
  check("no sentence of the engine came up", !/Choose the folder/.test(await run(`return document.body.innerText`))); check("no error on the page", !errors.length, errors.join(" | "));
} catch (e) { fails.push("the walk broke off"); console.log("FAIL", e.stack ?? e, log.slice(-900)); }
app.stdin.end(); await Promise.race([new Promise(f => app.on("exit", f)), sleep(25000)]); for (const p of [app, chrome]) if (p.exitCode === null) spawn("taskkill", ["/T", "/F", "/PID", String(p.pid)], { stdio: "ignore", windowsHide: true }); await sleep(1500); try { rmSync(dir, { recursive: true, force: true, maxRetries: 5, retryDelay: 500 }); } catch { console.log("left behind:", dir); }
console.log(`${ok} ok, ${fails.length} failed`); process.exit(fails.length ? 1 : 0);
