// Free check: the page of a project (preview/skill.ts, preview/saving.ts) while the app does not answer. A test copy of the app on its own port and in folders of its own,
// a throwaway headless Chrome. The connection is cut and comes back; an answer is lost. No model, nothing paid, no sound.
// usage: node tools/test_place_saving.mjs [port]      pictures: design/desktop round/saving/
import { spawn } from "node:child_process";
import { cpSync, mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { createInterface } from "node:readline";
const APP = resolve(decodeURIComponent(new URL("..", import.meta.url).pathname).replace(/^\/([A-Za-z]:)/, "$1")), PORT = process.argv[2] || "8965", dir = mkdtempSync(join(tmpdir(), "saving-")), SHOTS = join(APP, "design", "desktop round", "saving");
// the copy of the app: orders come line by line, it ends when its input ends
const PY = String.raw`
import os, sys, json, time, threading, socket
T, PORT = sys.argv[1], int(sys.argv[2]); APP = os.getcwd(); STATE = os.path.join(T, "state"); W = os.path.join(T, "work"); os.makedirs(STATE); os.makedirs(W); note = os.path.join(STATE, "app.json")
os.environ.update(SKILLS_HOME=os.path.join(T, "skills"), FLOW_STAND_IN=os.path.join(T, "answers.json"), VOICE_CACHE=os.path.join(T, "voices"), VOICE_STANDIN="limit", APP_NOTE=note, PHONE_BIND="127.0.0.1", HEAVY_LOCK=os.path.join(T, "heavy.lock"), LEARN_WAIT="600", USERPROFILE=os.path.join(T, "home")); os.makedirs(os.path.join(T, "home"))
json.dump({"work": W.replace("\\", "/")}, open(note, "w", encoding="utf-8")); json.dump({}, open(os.environ["FLOW_STAND_IN"], "w"))
sys.argv = sys.argv[:1]; sys.path.insert(0, os.path.join(APP, "engine"))
import app as AP, flow_skill as FS
AP.Info.ask = lambda self: None; out = sys.stdout; sys.stdout = sys.stderr
say = lambda o: (out.write(json.dumps(o) + "\n"), out.flush())
CUT, SWALLOW, OPEN, DONE, LOST = [False], [0], set(), [], []
class Server(AP.Server):
    """cut: every connection there is ends, and a new one ends before a word is said"""
    def process_request(self, request, address):
        if CUT[0]: return self.shutdown_request(request)
        OPEN.add(request); super().process_request(request, address)
class Answer(AP.Answer):
    """swallow: the change is done, its answer never leaves. For two seconds: Chrome itself sends again on a line that was open"""
    def give(self, body, *a, **k):
        if time.time() < SWALLOW[0] and self.command == "POST" and self.path == "/flow/skill": LOST.append(1); self.close_connection = True; raise ConnectionError("swallowed")
        return super().give(body, *a, **k)
SERVER, ANSWER = Server, Answer
for p in range(PORT, PORT + 20):
    try: main = SERVER(("127.0.0.1", p), ANSWER); break
    except OSError: continue
app = AP.Answer.app = AP.App(p)
threading.Thread(target=main.serve_forever, daemon=True).start()
real = FS.apply
def apply(name, branch, ops, did=None): n = real(name, branch, ops, did); DONE.append(ops); return n
FS.apply = apply
FS.new("Tower Shorts", {"resources": [{"id": "idea", "name": "Idea", "type": "variable"}, {"id": "script", "name": "The script", "gate": True}], "agents": [{"id": "writer", "name": "Script writer", "model": "opus", "reads": ["idea"], "steps": [{"works": ["write"], "gives": ["script"]}], "x": 200}, {"id": "gone", "name": "Goes away", "model": "sonnet", "reads": ["script"], "steps": [{"works": ["look"], "gives": []}], "x": 500}]})
say({"address": f"http://127.0.0.1:{p}", "key": app.key})
for l in sys.stdin:
    a = json.loads(l)
    try:
        if a["do"] == "cut":
            CUT[0] = True
            for s in list(OPEN):
                try: s.shutdown(socket.SHUT_RDWR)
                except OSError: pass
            OPEN.clear(); say({"ok": True})
        elif a["do"] == "back": CUT[0] = False; say({"ok": True})
        elif a["do"] == "swallow": SWALLOW[0] = time.time() + 2; say({"ok": True})
        elif a["do"] == "swallowed": say({"lost": len(LOST)})
        elif a["do"] == "elsewhere": real(a["name"], None, a["ops"]); say({"ok": True})
        elif a["do"] == "skill": say(FS.view(a["name"]))
        elif a["do"] == "names": say(FS.names())
        elif a["do"] == "done": say(DONE[:]); DONE.clear()
    except Exception as e: say({"error": repr(e)})
os._exit(0)
`;
const sleep = ms => new Promise(f => setTimeout(f, ms)), fails = []; let ok = 0; const check = (what, cond, more = "") => { if (cond) ok++; else { fails.push(what); console.log("FAIL", what, String(more).slice(0, 500)); } };
writeFileSync(join(dir, "test_copy.py"), PY); const COPY = join(dir, "app"); for (const d of ["engine", "preview", "tools", "format"]) cpSync(join(APP, d), join(COPY, d), { recursive: true, filter: f => !f.includes("__pycache__") }); mkdirSync(join(COPY, "projects")); let log = ""; const app = spawn("python", [join(dir, "test_copy.py"), dir, PORT], { cwd: COPY, env: { ...process.env, PYTHONIOENCODING: "utf-8", CLAUDE_CODE_DISABLE_AUTO_MEMORY: "1" }, stdio: ["pipe", "pipe", "pipe"], windowsHide: true }); app.stderr.on("data", d => log += d);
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
  const skill = (name = "Tower Shorts") => tell({ do: "skill", name }), writer = async n => (await skill(n)).agents.find(a => a.id === "writer"), done = () => tell({ do: "done" }), mark = `document.querySelector('#ssaved').textContent`, kinds = L => L.map(ops => ops.map(o => o.op).join("+")).join();
  const card = id => `#sview .card[data-id="${id}"]`, write = async (sel, text) => { await click(sel); await key("a", 65, 2); await send("Input.insertText", { text }); }, cards = `document.querySelectorAll('#sview .card').length`;
  for (const d of ["Runtime", "Page", "Network"]) await send(`${d}.enable`); await size(1600, 900); await send("Page.navigate", { url: `${info.address}/?key=${info.key}` }); await until(`location.search === ''`); await run(`location.hash = 'skill/Tower%20Shorts'; return 1`); await until(`${cards} === 2`);
  // ---- with a connection ----
  await click(card("writer")); await write("#instr", "One."); await sleep(1300); check("with a connection it saves as ever, without a mark", (await writer()).instructions === "One." && await run(`return ${mark}`) === ""); await done();
  // ---- the connection goes ----
  await tell({ do: "cut" }); await write("#instr", "Two."); check("no connection: Not saved", await until(`${mark} === 'Not saved'`)); check("  ... it is true", (await writer()).instructions === "One."); check("  ... what he writes stays on the page, and the field is still his", await run(`return document.querySelector('#instr').value === 'Two.' && document.activeElement.id === 'instr'`));
  await click("#addch"); await until(`document.querySelectorAll('#edit .chk').length === 1`); await write("#edit .chk", "The first check"); await click("#addch"); check("two checks one after the other are both there", await until(`document.querySelectorAll('#edit .chk').length === 2`));
  await click("#addA"); check("a new agent is seen at once and is chosen", await until(`${cards} === 3 && document.querySelector('#ename').value === 'New agent'`)); await write("#ename", "Cutter"); await sleep(1200); await shot("not saved");
  await run(`document.querySelector('#talksay').value = 'Are you there?'; document.querySelector('#talksend').click(); return 1`); check("a message to an agent is not lost, and it is said", await until(`document.querySelector('#talksay').value === 'Are you there?' && document.querySelector('#note').textContent.includes('The app does not answer.')`));
  await run(`location.hash = 'home'; return 1`); await sleep(400); await run(`location.hash = 'skill/Tower%20Shorts'; return 1`); await sleep(600); check("he goes away and comes back: his changes stand there", await run(`return ${cards} === 3 && ${mark} === 'Not saved'`)); check("nothing has arrived", (await done()).length === 0);
  // ---- it comes back ----
  await tell({ do: "back" }); check("it comes back: Saved, by itself", await until(`${mark} === 'Saved'`)); await shot("saved"); let s = await skill(), w = s.agents.find(a => a.id === "writer"), L = await done();
  check("everything of the time between is on the server", w.instructions === "Two." && w.checks.join() === "The first check,new check" && s.agents.length === 3 && s.agents[2].name === "Cutter", JSON.stringify([w.instructions, w.checks, s.agents.map(a => a.name)])); check("each change once, in order", kinds(L) === "agent.set,agent.set,agent.set,agent.set,agent.add,agent.set", kinds(L)); check("the mark goes", await until(`${mark} === ''`));
  await click(card("writer")); await write("#instr", "Three."); await sleep(1300); check("after it, saving goes on", (await writer()).instructions === "Three."); await done();
  // ---- only the answer is lost ----
  await tell({ do: "swallow" }); await click("#addR"); check("done, but the answer lost: it is asked again", await until(`${mark} === 'Saved'`) && (await tell({ do: "swallowed" })).lost > 1, JSON.stringify(await tell({ do: "swallowed" })) + await run(`return ${mark}`)); await sleep(1500); s = await skill(); L = await done(); check("  ... and not done twice", s.resources.length === 3 && kinds(L) === "resource.add", kinds(L) + s.resources.length); check("  ... nor on the page", await run(`return document.querySelectorAll('#sview .pill').length`) === 3, await run(`return document.querySelector('#sview').innerHTML.slice(0,900)`)); await until(`${mark} === ''`);
  // ---- a new name, and a change after it ----
  await tell({ do: "cut" }); await write("#sname", "Bridge Shorts"); await key("Enter", 13); await until(`${mark} === 'Not saved'`); await click(card("writer")); await write("#instr", "Four."); await sleep(1300); await tell({ do: "back" }); check("a new name without a connection, then a change: both arrive", await until(`${mark} === 'Saved' && location.hash === '#skill/Bridge%20Shorts'`) && (await tell({ do: "names" })).join() === "Bridge Shorts" && (await writer("Bridge Shorts")).instructions === "Four.", await run(`return location.hash + document.querySelector('#sstatus').textContent`)); check("  ... each once", kinds(await done()) === "rename,agent.set"); await until(`${mark} === ''`);
  // ---- what the server refuses afterwards ----
  await click(card("gone")); await tell({ do: "cut" }); await write("#instr", "Too late."); await until(`${mark} === 'Not saved'`); await tell({ do: "elsewhere", name: "Bridge Shorts", ops: [{ op: "agent.delete", id: "gone" }] }); await tell({ do: "back" }); check("refused afterwards: said, not called Saved, and the page shows what is true", await until(`/there is no agent/.test(document.querySelector('#sstatus').textContent) && ${mark} === '' && ${cards} === 2`), await run(`return document.querySelector('#sstatus').textContent + ${mark} + ${cards}`));
  await click(card("writer")); await write("#instr", "Five."); await sleep(1300); check("and saving goes on after that too", (await writer("Bridge Shorts")).instructions === "Five."); check("no error on the page", !errors.length, errors.join(" | "));
} catch (e) { fails.push("the walk broke off"); console.log("FAIL", e.stack ?? e, log.slice(-900)); }
app.stdin.end(); await Promise.race([new Promise(f => app.on("exit", f)), sleep(25000)]); for (const p of [app, chrome]) if (p.exitCode === null) spawn("taskkill", ["/T", "/F", "/PID", String(p.pid)], { stdio: "ignore", windowsHide: true }); await sleep(1500); try { rmSync(dir, { recursive: true, force: true, maxRetries: 5, retryDelay: 500 }); } catch { console.log("left behind:", dir); }
console.log(`${ok} ok, ${fails.length} failed`); process.exit(fails.length ? 1 : 0);
