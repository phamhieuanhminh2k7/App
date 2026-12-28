// Free check of the page where a workflow is made (preview/skill.ts, apart.ts; engine/take_apart.py, flow_maker.py): a finished video is given, taken apart in front of the reader, the workflow stands,
// its agents can be read and nothing can be changed by hand. A test copy of the real app with stand-in models; the clip is made here and has no sound. Its own port, folders and home; a throwaway headless Chrome.
// usage: node tools/test_apart_page.mjs [port]      pictures: design/desktop round/workflow page/
import { spawn } from "node:child_process";
import { cpSync, mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { createInterface } from "node:readline";
const APP = resolve(decodeURIComponent(new URL("..", import.meta.url).pathname).replace(/^\/([A-Za-z]:)/, "$1")), PORT = process.argv[2] || "8945", dir = mkdtempSync(join(tmpdir(), "apart-")), SHOTS = join(APP, "design", "desktop round", "workflow page");
// the copy of the app: orders come line by line, it ends when its input ends
const PY = String.raw`
import os, sys, json, time, threading, socket
T, PORT = sys.argv[1], int(sys.argv[2]); APP = os.getcwd(); STATE = os.path.join(T, "state"); W = os.path.join(T, "work"); os.makedirs(STATE); os.makedirs(W); note = os.path.join(STATE, "app.json")
os.environ.update(FLOW_STAND_IN=os.path.join(T, "answers.json"), VOICE_CACHE=os.path.join(T, "voices"), VOICE_STANDIN="limit", APP_NOTE=note, PHONE_BIND="127.0.0.1", HEAVY_LOCK=os.path.join(T, "heavy.lock"), LEARN_WAIT="600", USERPROFILE=os.path.join(T, "home")); os.makedirs(os.path.join(T, "home"))
json.dump({}, open(os.environ["FLOW_STAND_IN"], "w"))
sys.argv = sys.argv[:1]; sys.path.insert(0, os.path.join(APP, "engine"))
import app as AP, flow_skill as FS
AP.Info.ask = lambda self: None; out = sys.stdout; sys.stdout = sys.stderr
say = lambda o: (out.write(json.dumps(o) + "\n"), out.flush())
SERVER, ANSWER = AP.Server, AP.Answer
for p in range(PORT, PORT + 20):
    try: main = SERVER(("127.0.0.1", p), ANSWER); break
    except OSError: continue
app = AP.Answer.app = AP.App(p); FS.new("Empty"); os.path.isdir(app.work) or None
threading.Thread(target=main.serve_forever, daemon=True).start()
import subprocess; CLIP = os.path.join(T, "a finished one.mp4"); subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "color=c=0x203040:s=640x360:r=25:d=3", "-f", "lavfi", "-i", "color=c=0xd08030:s=640x360:r=25:d=3", "-filter_complex", "[0:v][1:v]concat=n=2:v=1[v]", "-map", "[v]", "-pix_fmt", "yuv420p", CLIP])
say({"address": f"http://127.0.0.1:{p}", "key": app.key})
for l in sys.stdin:
    a = json.loads(l)
    try:
        if a["do"] == "clip": say({"file": CLIP.replace("\\", "/")})
        elif a["do"] == "where": say({"memory": [os.path.join(d, f) for d, _, F in os.walk(STATE) for f in F if f.endswith(".mp4")], "workspace": [os.path.join(d, f) for d, _, F in os.walk(W) for f in F if f.endswith(".mp4")]})
        elif a["do"] == "chat": app.flows.chat("Reference", None, None).tell_it(a["text"]); say({"ok": True})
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
  const api = (u, body) => run(`const r = await fetch(${JSON.stringify(u)}${body ? `, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: ${JSON.stringify(JSON.stringify(body))} }` : ""}); return r.ok ? await r.json() : { error: await r.text() }`), mode = m => until(`document.querySelector('#skillpage').dataset.mode === '${m}'`), text = sel => run(`return document.querySelector(${JSON.stringify(sel)})?.innerText ?? ''`);
  for (const d of ["Runtime", "Page", "Network", "DOM"]) await send(`${d}.enable`); await size(1600, 900); await send("Page.navigate", { url: `${info.address}/?key=${info.key}` }); await until("document.querySelector('.first, #rows')"); await api("/flow/skill/new", { name: "Reference" });
  await run(`localStorage.setItem('begun', '1'); location.hash = 'skill/Reference'; return 1`); await sleep(300); if (await run(`return !!document.querySelector('.first')`)) { await click(".first button", "Use without an account"); await click(".first button", "Use this folder"); await sleep(800); await api("/flow/skill/new", { name: "Reference" }); await run(`location.hash = 'home'; return 1`); await sleep(300); await run(`location.hash = 'skill/Reference'; return 1`); }
  // ---- nothing yet ----
  check("a project without a video: the place to give one", await mode("empty") && /A finished video/.test(await text("#ref"))); await shot("1 empty");
  // ---- the video is given and taken apart ----
  await run(`window.SEEN = []; new MutationObserver(() => { const p = document.querySelector('#skillpage'), n = document.querySelectorAll('#ref .tb:not(.looks)').length, l = document.querySelectorAll('#ref .looks').length; if (p.dataset.mode === 'apart') window.SEEN.push([n, l]); }).observe(document.querySelector('#ref'), { childList: true, subtree: true }); return 1`);
  const clip = await tell({ do: "clip" }); await run(`const i = document.querySelector('#ref input[type=file]'); i.id = 'givenfile'; return 1`); const doc = (await send("DOM.getDocument")).result.root.nodeId, inp = (await send("DOM.querySelector", { nodeId: doc, selector: "#givenfile" })).result.nodeId; await send("DOM.setFileInputFiles", { nodeId: inp, files: [clip.file] });
  check("the page turns into the timeline", await mode("apart")); let d = null; for (let i = 0; i < 400; i++) { d = (await api("/flow/apart?name=Reference")).apart; if (d && d.state !== "working") break; await sleep(150); } check("it is taken apart to the end", d?.state === "done", JSON.stringify(d).slice(0, 400));
  check("a cut is found by code, and every stretch was looked at", d.code.scenes.length === 1 && Math.abs(d.code.scenes[0].at - 3) < .2 && d.rows.every(r => r.made && r.text && r.move), JSON.stringify(d.code.scenes)); const seen = await run(`return window.SEEN`); check("the rows fill in one after the other, not all at once", new Set(seen.map(x => x[0])).size > 2 && seen.some(x => x[1] > 0), JSON.stringify(seen.slice(0, 12)));
  // ---- the workflow stands ----
  check("the drawing appears by itself", await mode("flow") && await until(`document.querySelectorAll('#sview .card').length === 7`)); check("the chat says what it saw", await until(`/I saw a video and made its agents/.test(document.querySelector('#talklines').innerText)`)); await sleep(300); await shot("2 workflow");
  const S = (await api("/flow/skill?name=Reference")).skill, A = Object.fromEntries(S.agents.map(a => [a.id, a])); check("each agent that thinks is one Sonnet", S.agents.filter(a => a.kind !== "tool").every(a => a.kind === "one" && a.model === "sonnet")); check("one seat assigns, code checks it, the work stops there", S.resources.find(r => r.id === "assignments").gate); check("the reviewer sends back to those who make something seen", S.back.map(b => b.to).sort().join() === "ground,words", JSON.stringify(S.back)); check("the drawing runs from left to right", A.reading.x < A.assigning.x && A.assigning.x < A.ground.x && A.ground.x < A.words.x && A.words.x < A.together.x);
  const w = await tell({ do: "where" }); check("the video lies in the app's memory and never in the project", w.memory.length === 1 && !w.workspace.length, JSON.stringify(w));
  // ---- reading an agent ----
  await run(`document.querySelector('#sview .card[data-id=words], #sview [data-id=words]').dispatchEvent(new PointerEvent('pointerdown', { bubbles: true })); return 1`).catch(() => 0); await click("#sview .card", "Words"); check("a click on an agent: why it is there, what it reads and gives, its skill", await until(`/The viewer sees words/.test(document.querySelector('#edit').innerText) && /You are Words/.test(document.querySelector('#edit').innerText) && /Assignments/.test(document.querySelector('#edit').innerText)`), await text("#edit")); await shot("3 an agent");
  await click("#edit .tag", "Assignments"); check("a click on a thing it reads", await until(`/Assigning/.test(document.querySelector('#edit').innerText)`), await text("#edit"));
  check("nothing can be added, deleted or changed by hand", await run(`return !document.querySelector('#edit input, #edit textarea, #edit select, #addA, #addR, #linkb, #delb, #edit table') && ![...document.querySelectorAll('#skillpage button')].some(b => /^(Delete|Add|\\+ )/.test(b.textContent.trim()))`)); const x0 = A.words.x; await key("Delete", 46); await sleep(300); check("the key Delete does nothing", (await api("/flow/skill?name=Reference")).skill.agents.length === 7);
  // ---- back to the video ----
  await click("#ref .learnt"); check("the video beside the drawing opens the timeline again", await mode("apart")); await run(`const t = document.querySelector('#ref .tk'), r = t.getBoundingClientRect(), o = { bubbles: true, clientX: r.left + r.width * .75, clientY: r.top + 40, button: 0, buttons: 1, pointerId: 1 }; t.dispatchEvent(new PointerEvent('pointerdown', o)); t.dispatchEvent(new PointerEvent('pointerup', { ...o, buttons: 0 })); return 1`); check("what was found at any moment can be read", await until(`/0:04/.test(document.querySelector('#ref .rat, #ref .rlow').innerText) && /a ground/.test(document.querySelector('#ref .rlow').innerText)`), await text("#ref .rlow")); check("silence is said, no more", /no sound/i.test(await text("#ref")), (await text("#ref")).slice(0, 600)); await shot("4 a moment");
  await size(1280, 720); await sleep(400); check("at 1280 x 720 nothing sticks out of the window", await run(`return document.documentElement.scrollWidth <= innerWidth && document.documentElement.scrollHeight <= innerHeight`)); await shot("5 small");
  // ---- the chat ----
  await tell({ do: "chat", text: "Why is there a reviewer?" }); check("the chat answers", await until(`/I read: Why is there a reviewer/.test(document.querySelector('#talklines').innerText)`));
  check("no error on the page", !errors.length, errors.join(" | "));
} catch (e) { fails.push("the walk broke off"); console.log("FAIL", e.stack ?? e, log.slice(-900)); }
app.stdin.end(); await Promise.race([new Promise(f => app.on("exit", f)), sleep(25000)]); for (const p of [app, chrome]) if (p.exitCode === null) spawn("taskkill", ["/T", "/F", "/PID", String(p.pid)], { stdio: "ignore", windowsHide: true }); await sleep(1500); try { rmSync(dir, { recursive: true, force: true, maxRetries: 5, retryDelay: 500 }); } catch { console.log("left behind:", dir); }
console.log(`${ok} ok, ${fails.length} failed`); process.exit(fails.length ? 1 : 0);
