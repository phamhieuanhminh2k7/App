// The walk of a stranger through the real pages, in a TEST COPY (harness taken from tools/test_place_first_video.mjs).
// usage, from the app's folder: node "research/foundation/outside in/walk/driver.mjs" <temp folder> [port] ; then POST a piece of JavaScript to http://127.0.0.1:<port+1000>/ : it runs with
// click, type, key, shot, run, until, text, tell. "quit" closes everything. No voice; models only after tell({do:"real", on:true}).
import { spawn } from "node:child_process"; import { cpSync, mkdirSync, writeFileSync, copyFileSync } from "node:fs"; import { join, resolve } from "node:path"; import { createInterface } from "node:readline"; import http from "node:http";
const HERE = resolve(decodeURIComponent(new URL(".", import.meta.url).pathname).replace(/^\/([A-Za-z]:)/, "$1")), APP = resolve(HERE, "../../../.."), dir = resolve(process.argv[2]), PORT = Number(process.argv[3] || 8871);
const PY = String.raw`
import os, sys, json, threading
T, PORT = sys.argv[1], int(sys.argv[2]); APP = os.getcwd(); STATE = os.path.join(T, "state"); W = os.path.join(T, "work"); os.makedirs(STATE, exist_ok=True); os.makedirs(W, exist_ok=True); note = os.path.join(STATE, "app.json")
ANSWERS = os.path.join(T, "answers.json")
os.environ.update(SKILLS_HOME=os.path.join(T, "skills"), PROJECTS_HOME=os.path.join(T, "projects"), LOGS_HOME=os.path.join(T, "logs"), FLOW_STAND_IN=ANSWERS, LEAD_REAL="1", VOICE_CACHE=os.path.join(T, "voices"), VOICE_STANDIN="limit", APP_NOTE=note, PHONE_BIND="127.0.0.1", HEAVY_LOCK=os.path.join(T, "heavy.lock"), LEARN_WAIT="99999")
for k in ("SKILLS_HOME", "PROJECTS_HOME", "LOGS_HOME"): os.makedirs(os.environ[k], exist_ok=True)
json.dump({}, open(ANSWERS, "w", encoding="utf-8"))
sys.argv = sys.argv[:1]; sys.path.insert(0, os.path.join(APP, "engine"))
import app as AP
AP.Info.ask = lambda self: None; out = sys.stdout; sys.stdout = sys.stderr
say = lambda o: (out.write(json.dumps(o) + "\n"), out.flush())
for p in range(PORT, PORT + 20):
    try: main = AP.Server(("127.0.0.1", p), AP.Answer); break
    except OSError: continue
app = AP.Answer.app = AP.App(p)
threading.Thread(target=main.serve_forever, daemon=True).start()
PICK = [[]]; ASKED = []
def pick(what, begin=None):
    ASKED.append(what); got = list(PICK[0]); app.picked |= {AP.same(y) for x in got for y in (x, os.path.realpath(x))}; app.folders_picked |= {AP.same(x) for x in got if os.path.isdir(x)}; return got
app.pick = pick
say({"address": f"http://127.0.0.1:{p}", "key": app.key})
for l in sys.stdin:
    a = json.loads(l)
    try:
        if a["do"] == "window": PICK[0] = a["files"]; say({"ok": True})
        elif a["do"] == "asked": say(ASKED)
        elif a["do"] == "answers": json.dump(a["answers"], open(ANSWERS, "w", encoding="utf-8")); say({"ok": True})
        elif a["do"] == "real":
            if a["on"]: os.environ.pop("FLOW_STAND_IN", None)
            else: os.environ["FLOW_STAND_IN"] = ANSWERS
            say({"ok": True})
        elif a["do"] == "turns": say(app.lead.chat.turns)
        elif a["do"] == "eval": say({"r": repr(eval(a["code"]))})
    except Exception as e: say({"error": repr(e)})
os._exit(0)
`;
const sleep = ms => new Promise(f => setTimeout(f, ms)); mkdirSync(dir, { recursive: true }); writeFileSync(join(dir, "test_copy.py"), PY); const COPY = join(dir, "app");
for (const d of ["engine", "preview", "tools", "format"]) cpSync(join(APP, d), join(COPY, d), { recursive: true, filter: f => !f.includes("__pycache__") }); cpSync(join(APP, ".claude", "skills"), join(COPY, ".claude", "skills"), { recursive: true }); mkdirSync(join(COPY, "projects"), { recursive: true });
copyFileSync(join(APP, "research/night of roles/design to film/first.mp4"), join(dir, "video I like.mp4"));
let log = ""; const app = spawn("python", [join(dir, "test_copy.py"), dir, String(PORT)], { cwd: COPY, env: { ...process.env, PYTHONIOENCODING: "utf-8" }, stdio: ["pipe", "pipe", "pipe"], windowsHide: true }); app.stderr.on("data", d => { log += d; });
const heard = [], ears = []; createInterface({ input: app.stdout }).on("line", l => { let o; try { o = JSON.parse(l); } catch { return; } ears.length ? ears.shift()(o) : heard.push(o); }); const hear = () => Promise.race([new Promise(f => heard.length ? f(heard.shift()) : ears.push(f)), sleep(60000).then(() => { throw new Error("silent: " + log.slice(-900)); })]);
const tell = async o => { app.stdin.write(JSON.stringify(o) + "\n"); const a = await hear(); if (a?.error) throw new Error(a.error); return a; };
const chrome = spawn("C:/Program Files/Google/Chrome/Application/chrome.exe", ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${join(dir, "chrome")}`, "--mute-audio", "--no-first-run", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
const cport = await new Promise(f => { let s = ""; chrome.stderr.on("data", d => { s += d; const m = s.match(/127\.0\.0\.1:(\d+)/); if (m) f(m[1]); }); }), info = await hear();
const page = (await (await fetch(`http://127.0.0.1:${cport}/json`)).json()).find(p => p.type === "page"), ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise(f => ws.onopen = f); let id = 0; const calls = new Map(), errors = [], posts = []; let clicks = 0;
ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id) calls.get(d.id)?.(d); else if (d.method === "Runtime.exceptionThrown") errors.push(d.params.exceptionDetails.exception?.description); else if (d.method === "Network.requestWillBeSent" && d.params.request.method === "POST") posts.push(new URL(d.params.request.url).pathname + " " + (d.params.request.postData ?? "").slice(0, 400)); };
const send = (method, params = {}) => new Promise(f => { calls.set(++id, f); ws.send(JSON.stringify({ id, method, params })); }), run = async js => { const r = await send("Runtime.evaluate", { expression: `(async()=>{${js}})()`, awaitPromise: true, returnByValue: true }); if (r.result.exceptionDetails) throw new Error(r.result.exceptionDetails.exception?.description); return r.result.result.value; };
const until = (js, s = 12) => run(`for(let i=0;i<${s * 10};i++){ try { if(${js}) return true; } catch {} await new Promise(r=>setTimeout(r,100)); } return false`);
const shot = async n => { await sleep(500); writeFileSync(join(HERE, `${n}.png`), Buffer.from((await send("Page.captureScreenshot", { format: "png" })).result.data, "base64")); return n; };
const mouse = async (x, y, n = 1, button = "left") => { for (const type of ["mousePressed", "mouseReleased"]) await send("Input.dispatchMouseEvent", { type, x, y, button, clickCount: n }); await sleep(150); };
const click = async (sel, text = "", exact = false) => { const p = await run(`for(let i=0;i<50;i++){ const e=[...document.querySelectorAll(${JSON.stringify(sel)})].find(e=>!e.disabled&&(${exact}?e.textContent.trim()===${JSON.stringify(text)}:e.textContent.includes(${JSON.stringify(text)}))); if(e){ e.scrollIntoView({block:'nearest'}); const r=e.getBoundingClientRect(), x=r.left+r.width/2, y=r.top+r.height/2, h=document.elementFromPoint(x,y); if(h&&(e.contains(h)||h.contains(e))) return [x,y]; } await new Promise(r=>setTimeout(r,100)); } return null`); if (!p) throw new Error(`nothing to click: ${sel} ${text}`); clicks++; await mouse(p[0], p[1]); return p; };
const type = async t => { await send("Input.insertText", { text: t }); await sleep(80); };
const key = async (k, c, mod = 0) => { for (const type of [k === "Enter" ? "keyDown" : "rawKeyDown", "keyUp"]) await send("Input.dispatchKeyEvent", { type, key: k, code: k, windowsVirtualKeyCode: c, modifiers: mod, ...(k === "Enter" && type === "keyDown" ? { text: "\r" } : {}) }); await sleep(100); };
/** a file dragged from Windows and let go at a place of the page */
const drop = async (file, x, y) => { const data = { items: [], files: [file], dragOperationsMask: 1 }; for (const type of ["dragEnter", "dragOver"]) await send("Input.dispatchDragEvent", { type, x, y, data }); await sleep(300); const over = await run("const d=document.getElementById('drop'); return d.hidden?'':d.innerText"); await send("Input.dispatchDragEvent", { type: "drop", x, y, data }); await sleep(1200); return over; };
const text = (sel = "body") => run(`return document.querySelector(${JSON.stringify(sel)})?.innerText`), api = u => run(`return await (await fetch(${JSON.stringify(u)})).json()`), D = dir.replace(/\\/g, "/");
for (const d of ["Runtime", "Page", "Network"]) await send(`${d}.enable`); await send("Emulation.setDeviceMetricsOverride", { width: 1600, height: 900, deviceScaleFactor: 1, mobile: false }); await send("Page.navigate", { url: `${info.address}/?key=${info.key}` });
const AF = Object.getPrototypeOf(async function () {}).constructor, C = { tell, run, until, shot, mouse, click, type, key, drop, text, api, sleep, send, errors, posts, D, log: () => log.slice(-3000), clicks: () => clicks, zero: () => { clicks = 0; } };
const quit = async () => { app.stdin.end(); await sleep(2500); for (const p of [app, chrome]) if (p.exitCode === null) spawn("taskkill", ["/T", "/F", "/PID", String(p.pid)], { stdio: "ignore", windowsHide: true }); await sleep(1500); process.exit(0); };
http.createServer((q, a) => { let b = ""; q.on("data", d => b += d); q.on("end", async () => { if (b.trim() === "quit") { a.end("closed"); await quit(); } try { const r = await new AF(...Object.keys(C), b)(...Object.values(C)); a.end(typeof r === "string" ? r : JSON.stringify(r, null, 1) ?? "ok"); } catch (e) { a.end("ERROR " + (e.stack ?? e)); } }); }).listen(PORT + 1000, "127.0.0.1", () => console.log("ready", info.address));
