// Free check of the place Projects: rows like folders, that open in place to their videos, with the trash, export and import (preview/list.ts), on the REAL engine in a test copy: its own
// skills, trash, port and note, stand-in agents, the windows of Windows answered by the check. No model, nothing paid, no sound.
// usage: node tools/test_place_projects.mjs [port] [--shots <folder>]
import { spawn } from "node:child_process";
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
const args = process.argv.slice(2), si = args.indexOf("--shots"), SHOTS = si < 0 ? "" : args.splice(si, 2)[1], PORT = Number(args[0] || 8870), APP = resolve(decodeURIComponent(new URL("..", import.meta.url).pathname).replace(/^\/([A-Za-z]:)/, "$1")), dir = mkdtempSync(join(tmpdir(), "placeprojects-")), NOTE = join(dir, "copy.json");
const COPY = String.raw`
import os, sys, json, time, types, shutil, threading
APP, T, PORT = sys.argv[1], sys.argv[2], int(sys.argv[3]); sys.argv = sys.argv[:1]; STATE = os.path.join(T, "state"); os.makedirs(STATE); os.makedirs(os.path.join(T, "work"))
os.environ.update(FLOW_STAND_IN=os.path.join(T, "answers.json"), FLOW_STAND_IN_WAIT="600", APP_NOTE=os.path.join(STATE, "app.json"), PHONE_BIND="127.0.0.1", HEAVY_LOCK=os.path.join(T, "heavy.lock"), LEARN_WAIT="9000")
json.dump({"work": os.path.join(T, "work").replace("\\", "/")}, open(os.environ["APP_NOTE"], "w")); json.dump({"writer.0": "=== script ===\n# The count\n\n## Shot 1\nOne line.", "filmer.0": "=== shots ===\nThe shots.", "judge.0": "=== review ===\nfine"}, open(os.environ["FLOW_STAND_IN"], "w"))
sys.path[:0] = [os.path.join(APP, "engine"), os.path.join(APP, "tools")]
import library, places
import app as AP, flow_skill as FS
from PIL import Image, ImageDraw
AP.Info.ask = lambda self: None; made = {}; main = AP.Server(("127.0.0.1", PORT), AP.Answer); app = AP.Answer.app = AP.App(PORT); app.stays = True
assert places.PROJECTS.startswith(T)
into, box = os.path.join(T, "work"), []
def pick(what, begin=None):
    got = [into] if what == "into" else [os.path.join(into, x) for x in os.listdir(into) if x.endswith(".project.zip")][:1]; app.picked |= {AP.same(os.path.realpath(x)) for x in got}; return got
app.pick = pick; app.reveal = lambda f: open(os.path.join(T, "revealed.txt"), "w", encoding="utf-8").write(str(f))
ag = lambda i, n, r, g, x: {"id": i, "name": n, "model": "sonnet", "reads": [r], "steps": [{"works": ["work"], "gives": [g]}], "x": x}
D = lambda: {"resources": [{"id": "idea", "name": "Idea", "type": "variable"}, {"id": "script", "name": "The script", "gate": True}, {"id": "shots", "name": "Shots"}, {"id": "review", "name": "Review", "kind": "list"}], "agents": [ag("writer", "Script writer", "idea", "script", 0), ag("filmer", "Filmer", "script", "shots", 300), ag("judge", "Judge", "shots", "review", 600)]}
for n in ("Among Us Short", "Minecraft Short", "Slow Mandarin story", "Stream clip"): FS.new(n, D())
threading.Thread(target=main.serve_forever, daemon=True).start()
def new(skill, title, go="", cover=None):
    v = app.flows.post("video/new", {"skill": skill, "branch": "main", "title": title})["video"]; made[title] = v; d = places.at(v)
    if cover:
        im = Image.new("RGB", (270, 480), cover[0]); q = ImageDraw.Draw(im); q.rectangle((0, 300, 270, 480), fill=cover[1]); q.rectangle((70, 190, 200, 330), fill=cover[2]); os.makedirs(os.path.join(d, "cache"), exist_ok=True); im.save(os.path.join(d, "cache", "cover.jpg"))
    if go: app.flows.post("video/give", {"video": v, "resource": "idea", "material": {"text": "How many?"}}); app.flows.post("video/run", {"video": v})
    return v
err = ""
try:
    new("Among Us Short", "I Guarded a Dead Button", "", ("#3a2823", "#5d4137", "#b0745a")); new("Among Us Short", "The Vent Nobody Checked", "go"); new("Among Us Short", "Video 3")
    new("Minecraft Short", "Every Minecraft Boat Is Wrong", "go", ("#4d7f86", "#2f6474", "#9a7449")); new("Minecraft Short", "Minecraft Recipes Are Broken and Nobody Has Noticed It"); new("Slow Mandarin story", "Video 1")
except Exception as e: err = repr(e)
json.dump({"address": f"http://127.0.0.1:{PORT}", "key": app.key, "made": made, "err": err}, open(os.path.join(T, "copy.tmp"), "w")); os.replace(os.path.join(T, "copy.tmp"), os.path.join(T, "copy.json"))
try:
    while not os.path.exists(os.path.join(T, "stop")):
        time.sleep(0.2)
        if os.path.exists(os.path.join(T, "answer now")): os.environ["FLOW_STAND_IN_WAIT"] = "0.2"
finally:
    try: app.flows.close()
    except Exception as e: print("close:", repr(e), flush=True)
    time.sleep(1)
    os._exit(0)
`;
const sleep = ms => new Promise(f => setTimeout(f, ms)), fails = []; let ok = 0; const check = (what, cond, more = "") => { if (cond) ok++; else { fails.push(what); console.log("FAIL", what, String(more).slice(0, 500)); } };
writeFileSync(join(dir, "place_copy.py"), COPY); const app = spawn("python", [join(dir, "place_copy.py"), APP, dir, String(PORT)], { env: { ...process.env, PYTHONIOENCODING: "utf-8", PYTHONDONTWRITEBYTECODE: "1" }, stdio: ["ignore", "pipe", "pipe"], windowsHide: true }); let log = "", over = false; app.stdout.on("data", d => log += d); app.stderr.on("data", d => log += d); app.on("exit", () => { over = true; });
const chrome = spawn("C:/Program Files/Google/Chrome/Application/chrome.exe", ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${join(dir, "chrome")}`, "--mute-audio", "--no-first-run", "--window-size=1600,900", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
const kill = p => { try { spawn("taskkill", ["/T", "/F", "/PID", String(p.pid)], { stdio: "ignore", windowsHide: true }); } catch { } };
try {
  const cport = await new Promise((f, r) => { let s = ""; chrome.stderr.on("data", d => { s += d; const m = s.match(/127\.0\.0\.1:(\d+)/); if (m) f(m[1]); }); setTimeout(() => r(new Error("Chrome did not start")), 20000); });
  let info; for (let i = 0; i < 160 && !info && !over; i++) { await sleep(250); if (existsSync(NOTE)) info = JSON.parse(readFileSync(NOTE, "utf8")); } if (!info || info.err) throw new Error("the copy did not start: " + (info?.err ?? "") + log.slice(-900));
  const page = (await (await fetch(`http://127.0.0.1:${cport}/json`)).json()).find(p => p.type === "page"), ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise(f => ws.onopen = f); let id = 0; const calls = new Map(), errors = [];
  ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id) calls.get(d.id)?.(d); else if (d.method === "Runtime.exceptionThrown") errors.push((d.params.exceptionDetails.exception?.description ?? d.params.exceptionDetails.text).slice(0, 300)); };
  const send = (method, params = {}) => new Promise(f => { calls.set(++id, f); ws.send(JSON.stringify({ id, method, params })); }), run = async js => { const r = await send("Runtime.evaluate", { expression: `(async()=>{${js}})()`, awaitPromise: true, returnByValue: true }); if (r.result.exceptionDetails) throw new Error((r.result.exceptionDetails.exception?.description ?? "") + " in " + js.slice(0, 200)); return r.result.result.value; };
  const until = (js, s = 12) => run(`for(let i=0;i<${s * 20};i++){ try { if(${js}) return true; } catch {} await new Promise(r=>setTimeout(r,50)); } return false`), shot = async n => { if (!SHOTS) return; mkdirSync(SHOTS, { recursive: true }); await sleep(500); const r = await send("Page.captureScreenshot", { format: "png" }); writeFileSync(join(SHOTS, `${n}.png`), Buffer.from(r.result.data, "base64")); };
  const size = (width, height) => send("Emulation.setDeviceMetricsOverride", { width, height, deviceScaleFactor: 1, mobile: false }), J = JSON.stringify;
  const mouse = async (sel, text, button = "left") => { const p = await run(`for(let i=0;i<120;i++){ const e=[...document.querySelectorAll(${J(sel)})].filter(e=>!e.disabled && ${text ? `e.textContent.trim().startsWith(${J(text)})` : "true"})[0]; if(e){ e.scrollIntoView({block:'nearest'}); const r=e.getBoundingClientRect(), x=r.left+r.width/2, y=r.top+r.height/2, h=document.elementFromPoint(x,y); if(r.width && h && (e.contains(h)||h.contains(e)||h.closest('.ptile')===e.closest('.ptile') && e.closest('.ptile'))) return [x,y]; } await new Promise(r=>setTimeout(r,50)); } return null`); if (!p) throw new Error(`nothing to click: ${sel} ${text ?? ""}`); await send("Input.dispatchMouseEvent", { type: "mouseMoved", x: p[0], y: p[1] }); for (const type of ["mousePressed", "mouseReleased"]) await send("Input.dispatchMouseEvent", { type, x: p[0], y: p[1], button, clickCount: 1 }); await sleep(80); };
  const click = (s, t) => mouse(s, t), key = async (k, c) => { for (const type of ["keyDown", "keyUp"]) await send("Input.dispatchKeyEvent", { type, key: k, code: k, windowsVirtualKeyCode: c, ...(k === "Enter" && type === "keyDown" ? { text: "\r" } : {}) }); }, write = async t => { await run(`document.querySelector('dialog input').select(); return 1`); await send("Input.insertText", { text: t }); await key("Enter", 13); };
  const V = n => `.pvid[data-video=${J(info.made[n])}]`, P = n => `.proj[data-project=${J(n)}]`, Q = s => `document.querySelector(${J(s)})`, text = s => run(`return ${Q(s)}?.innerText ?? ''`), place = {}, disk = async n => run(`const L=await (await fetch('/videos')).json(); return L.some(v=>v.name===${J(info.made[n])})`), rows = (p, v) => `document.querySelectorAll('.proj').length === ${p} && document.querySelectorAll('.pvid').length === ${v}`;
  const post = (what, body) => run(`const r=await fetch('/${what}',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(${J(body)})}); return r.status`), said = () => text("#note"), menuIs = L => `[...document.querySelectorAll('.menu .choice')].map(b=>b.textContent).join() === ${J(L)}`;
  await send("Runtime.enable"); await send("Page.enable"); await size(1600, 900); await send("Page.navigate", { url: `${info.address}/?key=${info.key}` });

  // ---- the projects as rows, like folders ----
  check("Projects opens as rows: four, closed, no picture and no other view", await until(`${rows(4, 0)} && !document.querySelector('#projects img, #projects svg, .views')`), await run(`return document.body.innerText.slice(0,400)`) + errors.join());
  check("a row: name, how many videos", /Among Us Short/.test(await text(P("Among Us Short"))) && /3 videos/.test(await text(P("Among Us Short"))), await text(P("Among Us Short")));
  await click(P("Among Us Short")); check("a click opens it in place: its videos under it, the other projects stay", await until(rows(4, 3))); check("a video that works says so", await until(`/working/.test(${Q(V("The Vent Nobody Checked"))}.innerText)`), await text(V("The Vent Nobody Checked"))); check("a video that has not begun says so", /not started/.test(await text(V("Video 3")))); await shot("1 rows");
  await click(P("Minecraft Short")); check("two projects stand open side by side, two videos work at the same time", await until(`${rows(4, 5)} && [...document.querySelectorAll('.pvid .word')].filter(e=>e.textContent==='working').length === 2`)); await shot("2 two open");
  writeFileSync(join(dir, "answer now"), ""); await sleep(600); // whoever starts from here on answers at once
  await post("flow/video/give", { video: info.made["Video 3"], resource: "idea", material: { text: "How many?" } }); await post("flow/video/run", { video: info.made["Video 3"] });
  check("a video that stops at an approval says so without a reload", await until(`/waits for you/.test(${Q(V("Video 3"))}.innerText)`, 20), await text(V("Video 3"))); check("  ... and so does its project's row", await until(`/waits? for you/.test(${Q(P("Among Us Short"))}.innerText)`)); await shot("3 one waits");
  await run(`location.reload(); return 1`).catch(() => {}); await sleep(900); check("what stood open stands open again", await until(rows(4, 5)));
  await click(V("Every Minecraft Boat Is Wrong")); check("a click on a video opens it", await until(`document.body.dataset.page === 'video' && document.querySelectorAll('#vview .card').length === 3`)); await run(`history.back(); return 1`); check("Back leads to the same rows", await until(`document.body.dataset.page === 'home' && ${rows(4, 5)}`));
  await click(".pdo button", "New video"); await until(`document.querySelector('dialog input')`); await key("Escape", 27); check("New video asks for a title", await until(`!document.querySelector('dialog')`));
  // ---- menus, names ----
  const R = "Minecraft Recipes Are Broken and Nobody Has Noticed It"; await mouse(V(R), "", "right"); check("a right click on a video: its menu", await until(menuIs("Rename...,Move to the trash"))); await click(".menu .choice", "Rename"); await until(`document.querySelector('dialog input')`); await write("Recipes"); check("a video is renamed", await until(`/Recipes/.test(${Q(V(R))}?.innerText)`));
  await post("flow/video/stop", { video: info.made["Every Minecraft Boat Is Wrong"] }); await sleep(800);
  await mouse(P("Minecraft Short") + " .name", "", "right"); check("a right click on a project: its menu", await until(menuIs("Open the project,New video,Files,Rename...,Export...,Move to the trash"))); await click(".menu .choice", "Rename"); await until(`document.querySelector('dialog input')`); await write("Minecraft films"); check("a project is renamed and stays open with its videos", await until(`${Q(P("Minecraft films"))} && ${rows(4, 5)}`), await said());
  // ---- the trash ----
  await mouse(V(R), "", "right"); await click(".menu .choice", "Move to the trash"); check("a video goes to the trash, with Undo", await until(`${rows(4, 4)} && /"Recipes" is in the trash/.test(document.querySelector('#note').innerText)`) && !await disk(R), await said()); await click("#note button", "Undo"); check("Undo brings it back", await until(rows(4, 5)) && await disk(R));
  await mouse(P("Minecraft films") + " .name", "", "right"); await click(".menu .choice", "Move to the trash"); check("a project asks once, with how many videos go along", await until(`document.querySelector('dialog h2')?.textContent === 'Move "Minecraft films" and its 2 videos to the trash?'`), await text("dialog")); await click("dialog button", "Cancel"); await sleep(300); check("Cancel leaves it", await disk(R));
  await mouse(P("Minecraft films") + " .name", "", "right"); await click(".menu .choice", "Move to the trash"); await click("dialog button", "Move"); check("it goes with its videos", await until(rows(3, 3)) && !await disk(R) && !await disk("Every Minecraft Boat Is Wrong"), await said()); await click("#note button", "Undo"); check("Undo brings the project back with its videos", await until(rows(4, 5)) && await disk(R), await said());
  await mouse(V("The Vent Nobody Checked"), "", "right"); await click(".menu .choice", "Move to the trash"); check("a video at work is refused, with the engine's sentence", await until(`/The Vent Nobody Checked/.test(document.querySelector('#note').innerText) && !/is in the trash/.test(document.querySelector('#note').innerText)`) && await disk("The Vent Nobody Checked"), await said());
  await mouse(P("Slow Mandarin story")); await until(rows(4, 6)); await mouse(V("Video 1"), "", "right"); await click(".menu .choice", "Move to the trash"); await until(rows(4, 5)); await mouse(P("Stream clip") + " .name", "", "right"); await click(".menu .choice", "Move to the trash"); check("a project without videos goes without a question", await until(`document.querySelectorAll('.proj').length === 3`));
  await click("#tools button", "Trash"); check("the trash: what, from where, when", await until(`document.querySelectorAll('.gone').length === 2 && /Project\\s+Stream clip/.test(document.querySelector('#projects').innerText) && /Video\\s+Video 1\\s+Slow Mandarin story\\s+Today \\d\\d:\\d\\d/.test(document.querySelector('#projects').innerText)`), await text("#projects")); await shot("4 trash");
  await click(".gone button", "Delete for good"); check("Delete for good asks, by name", await until(`document.querySelector('dialog h2')?.textContent === 'Delete "Stream clip" for good?'`), await text("dialog")); await click("dialog button", "Cancel"); await sleep(200); check("Cancel leaves it there", await run(`return document.querySelectorAll('.gone').length === 2`)); await click(".gone button", "Delete for good"); await click("dialog button", "Delete for good"); check("then it is gone for good, the other stays", await until(`document.querySelectorAll('.gone').length === 1`));
  await click(".gone button", "Restore"); check("Restore puts it back, the trash is empty", await until(`/The trash is empty/.test(document.querySelector('#projects').innerText)`) && await disk("Video 1")); await click(".phead .back"); await until(`document.querySelectorAll('.proj').length === 3`);
  // ---- a project to a file and back ----
  await click("#tools button", "Export..."); await click(".menu .choice", "Among Us Short"); check("Export from the tools asks which project and says what it made", await until(`/Exported: Among Us Short.project.zip/.test(document.querySelector('#note').innerText)`), await said()); await click("#note button", "Show"); await sleep(400); check("  ... Show: the file is shown in Windows", /Among Us Short.project.zip$/.test(readFileSync(join(dir, "revealed.txt"), "utf8")));
  await click("#tools button", "Import..."); check("Import shows whose instructions will run, before anything", await until(`document.querySelector('dialog h2')?.textContent === 'Import "Among Us Short"?' && document.querySelector('dialog p').textContent === "3 agents. Nothing of it runs until you trust it."`), await text("dialog") + await said()); await click("dialog button", "Cancel"); await sleep(300); check("Cancel takes nothing in", await run(`return document.querySelectorAll('.proj').length === 3`));
  await click("#tools button", "Import..."); await click("dialog button", "Import"); check("the name is taken: another is offered", await until(`document.querySelector('dialog input')?.value === 'Among Us Short 2'`), await text("dialog")); await key("Enter", 13); check("the imported project stands open among the rows", await until(`${Q(P("Among Us Short 2") + " .ar.open")}`), await said());
  const trusted = `(await (await fetch('/flow/skill?name=Among%20Us%20Short%202')).json()).skill.trusted`; check("it is not trusted yet", await run(`return ${trusted}`) === false); await shot("5 imported");
  await click(".pdo button", "Trust..."); check("Trust says what will be able to run, and asks once", await until(`document.querySelector('dialog h2')?.textContent === 'Trust "Among Us Short 2"?' && /"Script writer", "Filmer", "Judge"/.test(document.querySelector('dialog p').textContent) && /no ceiling of credits/.test(document.querySelector('dialog p').textContent)`), await text("dialog")); await click("dialog button", "Cancel"); await sleep(200); check("Cancel leaves it without trust", await run(`return ${trusted}`) === false);
  await run(`location.hash = 'skill/' + encodeURIComponent('Among Us Short 2'); return 1`); check("the workflow's own page says it too", await until(`!document.querySelector('#trustb').hidden && /Not trusted yet/.test(document.querySelector('#sstatus').textContent)`), await text("#sstatus")); await click("#trustb", "Trust..."); await until(`document.querySelector('dialog h2')`); await click("dialog button", "Trust"); check("one yes there, and it runs", await until(`document.querySelector('#trustb').hidden`) && await run(`return ${trusted}`) === true);
  // ---- widths, places ----
  await click("#tohome"); await click("#toactivity"); check("the controls belong to Projects only", await until(`document.body.dataset.page === 'activity' && !document.querySelector('[data-tool=import]')`)); await click("#tohome"); await until(`document.querySelectorAll('.proj').length === 4`);
  await size(1100, 700); await sleep(400); check("1100 wide: nothing runs out of the page", await run(`const p=document.querySelector('#projects'), n=document.querySelector('#newproject').getBoundingClientRect(), l=document.querySelector('#tools').getBoundingClientRect(); return p.scrollWidth <= p.clientWidth + 1 && l.right <= n.left`)); await shot("6 narrow");
  check("no error in the page", !errors.length, errors.join(" | "));
} catch (e) { fails.push(e.message); console.log("FAILED", e.message.slice(0, 600), log.slice(-900)); }
writeFileSync(join(dir, "stop"), ""); for (let i = 0; i < 80 && !over; i++) await sleep(250); if (!over) kill(app); if (/left behind/.test(log)) console.log(log.match(/left behind.*/g).join("\n")); kill(chrome); await sleep(1200); for (let i = 0; i < 5; i++) try { rmSync(dir, { recursive: true, force: true }); break; } catch { await sleep(800); }
console.log(`${ok} checks passed, ${fails.length} failed`); process.exit(fails.length ? 1 : 0);
