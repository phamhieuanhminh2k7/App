// Free smoke test of the pages: no model, nothing paid, nothing fetched. Starts a test copy of the app on its own port with its own state and its own
// skills folder (a copy of "Among Us Short.skill" when it is there, else a new skill), drives the menu, the Skills list, one skill's grid (boxes, lines,
// a box's chat with its model and its skill text, branches, a moved box), Settings and its History link, checks that no page holds a paragraph of
// explanation, says a dollar sign or throws an error, and stops what it started.
// usage: node tools/test_pages.mjs [port] [--shots <folder>] [--standin <server.py>] [--chat]      (about a minute; needs Chrome)
//   --chat: PAID (one short model call): one message to an agent's chat, its answer must come in the panel.   --shots: pictures at 1280 x 800 of each page into that folder.   --standin: a stand-in server instead of engine/app.py (it answers as the contract says).
import { spawn, spawnSync } from "node:child_process";
import { cpSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
const args = process.argv.slice(2), opt = k => { const i = args.indexOf(k); if (i < 0) return ""; const v = args[i + 1]; args.splice(i, 2); return v; };
const SHOTS = opt("--shots"), STANDIN = opt("--standin"), CHAT = args.includes("--chat") ? (args.splice(args.indexOf("--chat"), 1), true) : false;
const APP = resolve(new URL("..", import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1")), PORT = Number(args[0] || 8793), BOX = join(APP, "cache", "test_pages", String(process.pid));
const sleep = ms => new Promise(f => setTimeout(f, ms)); const fails = []; let ok = 0;
let last = ""; const check = (what, cond, more = "") => { last = what; if (cond) ok++; else { fails.push(`${what} ${more}`.trim()); console.log("FAIL", what, more); } };
try { rmSync(join(APP, "cache", "test_pages"), { recursive: true, force: true }); } catch { }
for (const d of ["state", "skills", "work"]) mkdirSync(join(BOX, d), { recursive: true });
const SKILL = "Among Us Short", hasSkill = existsSync(join(APP, "skills", `${SKILL}.skill`));
if (hasSkill) { cpSync(join(APP, "skills", `${SKILL}.skill`), join(BOX, "skills", `${SKILL}.skill`)); if (existsSync(join(APP, "skills", ".machine"))) cpSync(join(APP, "skills", ".machine"), join(BOX, "skills", ".machine")); }      // the PC's key too: the copy is trusted as the original
writeFileSync(join(BOX, "state", "app.json"), JSON.stringify({ work: join(BOX, "work").replaceAll("\\", "/") }));
// the material of a stand-in run in a project (no model, no voice service: see tools/project_standin.py)
const MAT = (() => { if (STANDIN) return { skip: "a stand-in server" }; const r = spawnSync("python", [join(APP, "tools", "project_standin.py"), join(BOX, "work", "material")], { encoding: "utf8", windowsHide: true }); try { return JSON.parse(r.stdout.trim().split("\n").pop()); } catch { return { skip: (r.stderr || "the material could not be made").slice(0, 200) }; } })();
const env = { ...process.env, ...(MAT.answers ? { SKILL_STAND_IN: MAT.answers, SKILL_STAND_IN_WAIT: "2.5", HEAVY_LOCK: process.env.HEAVY_LOCK || join(APP, "cache", "heavy.lock") } : {}), APP_NOTE: join(BOX, "state", "app.json"), SKILLS_HOME: join(BOX, "skills"), FORMATS_HOME: join(BOX, "formats"), SKILLS_CACHE: join(BOX, "cache"), VOICE_STANDIN: "limit", VOICE_CACHE: join(BOX, "voices"), CLAUDE_CODE_DISABLE_AUTO_MEMORY: "1", PYTHONIOENCODING: "utf-8", STANDIN_STEP: "0.6" };
const app = STANDIN ? spawn("python", [STANDIN, join(APP, "preview"), String(PORT), join(BOX, "state", "app.json")], { env, cwd: APP, stdio: ["ignore", "pipe", "pipe"], windowsHide: true })
  : spawn("python", [join(APP, "engine", "app.py"), "--no-open", "--port", String(PORT)], { env, cwd: APP, stdio: ["ignore", "pipe", "pipe"], windowsHide: true });
let applog = ""; app.stdout.on("data", d => applog += d); app.stderr.on("data", d => applog += d);
const dir = mkdtempSync(join(tmpdir(), "pages-test-")), chrome = spawn("C:/Program Files/Google/Chrome/Application/chrome.exe", ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${dir}`, "--mute-audio", "--no-first-run", "--window-size=1280,800", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
let code = 0, heldLock = ""; const leftovers = [];
const killTree = p => { try { if (p?.pid) spawn("taskkill", ["/T", "/F", "/PID", String(p.pid)], { stdio: "ignore", windowsHide: true }); } catch { } };
async function finish() { killTree(app); killTree(chrome); try { app.kill(); } catch { } try { chrome.kill(); } catch { } await sleep(2500); if (heldLock) try { rmSync(heldLock); } catch { } for (const p of leftovers) for (let i = 0; i < 5; i++) { try { rmSync(p, { recursive: true, force: true }); break; } catch { await sleep(1000); } } try { rmSync(dir, { recursive: true, force: true }); } catch { } for (let i = 0; i < 5; i++) { try { rmSync(join(APP, "cache", "test_pages"), { recursive: true, force: true }); break; } catch { await sleep(1000); } } }
const t0 = Date.now();
try {
  const cport = await new Promise((f, r) => { let s = ""; chrome.stderr.on("data", d => { s += d; const m = s.match(/127\.0\.0\.1:(\d+)/); if (m) f(m[1]); }); setTimeout(() => r(new Error("Chrome did not start")), 15000); });
  let info; for (let i = 0; i < 60 && !info; i++) { await sleep(500); try { info = JSON.parse(readFileSync(join(BOX, "state", "app.json"), "utf8")); if (!info.address || !info.key) info = null; } catch { info = null; } }
  if (!info) throw new Error("the test copy did not start: " + applog.slice(-400));
  const page = (await (await fetch(`http://127.0.0.1:${cport}/json`)).json()).find(p => p.type === "page"), ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise(f => ws.onopen = f);
  let id = 0; const calls = new Map(), errors = []; ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id) calls.get(d.id)?.(d); else if (d.method === "Runtime.exceptionThrown") errors.push(JSON.stringify(d.params.exceptionDetails.exception?.description ?? d.params.exceptionDetails.text).slice(0, 200)); else if (d.method === "Runtime.consoleAPICalled" && d.params.type === "error") errors.push(d.params.args.map(a => a.value ?? a.description).join(" ").slice(0, 200)); };
  const send = (method, params = {}) => new Promise(f => { calls.set(++id, f); ws.send(JSON.stringify({ id, method, params })); });
  const run = async js => { const r = await send("Runtime.evaluate", { expression: `(async()=>{${js}})()`, awaitPromise: true, returnByValue: true }); if (r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 300)); return r.result.result.value; };
  await send("Runtime.enable"); await send("Page.enable"); await send("Emulation.setDeviceMetricsOverride", { width: 1280, height: 800, deviceScaleFactor: 1, mobile: false });
  await send("Page.navigate", { url: `${info.address}/?key=${info.key}` }); await sleep(2000);
  const until = js => run(`for(let i=0;i<200;i++){ if(${js}) return true; await new Promise(r=>setTimeout(r,100)); } return false`);
  const shot = async name => { if (!SHOTS) return; mkdirSync(SHOTS, { recursive: true }); await sleep(450); const r = await send("Page.captureScreenshot", { format: "png" }); writeFileSync(join(SHOTS, `${name}.png`), Buffer.from(r.result.data, "base64")); };
  const noDollar = async what => { const t = await run(`return document.body.innerText`); check(`no dollar sign: ${what}`, !t.includes("$"), JSON.stringify(t.slice(Math.max(0, t.indexOf("$") - 30), t.indexOf("$") + 30))); };
  /** every block of text that is seen, outside the chat and the skill text: none is longer than about 60 characters */
  const noParagraph = async what => { const L = await run(`const out=[]; for (const e of document.querySelectorAll('body *')) { if (e.closest('aside, dialog.sk-text, #lines, script, style') || !e.offsetParent && getComputedStyle(e).position !== 'fixed') continue; const own=[...e.childNodes].filter(n=>n.nodeType===3).map(n=>n.textContent).join('').trim(); if (own.length > 60) out.push(own.slice(0,90)); } return out`); check(`no paragraph of explanation: ${what}`, L.length === 0, JSON.stringify(L.slice(0, 3))); };
  const post = (what, body) => run(`const r = await fetch('/${what}', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(${JSON.stringify(body)}) }); return [r.status, (await r.text()).slice(0, 300)]`);
  const get = url => run(`const r = await fetch(${JSON.stringify(url)}); return r.ok ? await r.json() : null`);
  const rail = k => run(`for(let i=0;i<300;i++){ const b=document.querySelector('#home .rail [data-view=${k}]'); if(b){ b.click(); return 1 } await new Promise(r=>setTimeout(r,100)) } return 0`);
  // record what the page asks the server, to see that the chat is switched
  const spy = () => run(`if(!window.__real){ window.__real = window.fetch; window.__asked = []; window.fetch = (u, o) => { window.__asked.push([String(u), o?.body ? String(o.body) : '']); return window.__real(u, o); }; } return 1`);
  const reload = async () => { await send("Page.reload"); await sleep(1500); await spy(); }; await spy();

  // ---- 1. the menu: three entries ----
  check("the menu", await until(`document.querySelectorAll('#home .rail .go').length === 3`), await run(`return [...document.querySelectorAll('#home .rail .go')].map(b=>b.textContent).join(', ')`));
  check("the menu says Projects, Skills, Settings", await run(`return [...document.querySelectorAll('#home .rail .go')].map(b=>b.textContent).join(',') === 'Projects,Skills,Settings'`));
  await noParagraph("Projects"); await noDollar("Projects");
  // ---- 2. the Skills list ----
  if (!hasSkill && !((await get("/skills")) ?? []).some(x => x.name === SKILL)) { const n = await post("skill", { do: "new", name: SKILL }); check("a skill is made for the test", n[0] === 200, JSON.stringify(n)); }
  await rail("skills"); check("the Skills list shows the skill", await until(`[...document.querySelectorAll('#home .card .title')].some(t=>t.textContent===${JSON.stringify(SKILL)})`), await run(`return document.querySelector('#home .page').innerText.slice(0,300)`));
  check("the list has New skill", await run(`return [...document.querySelectorAll('#home button')].some(b=>b.textContent==='New skill')`));
  await noParagraph("the Skills list"); await noDollar("the Skills list"); await shot("1 menu and skills");
  // ---- 3. the grid ----
  const S = await get(`/skill?name=${encodeURIComponent(SKILL)}&branch=main`); check("the server gives the skill", !!S?.agents?.length, JSON.stringify(S).slice(0, 200));
  await run(`[...document.querySelectorAll('#home .card')].find(c=>c.querySelector('.title').textContent===${JSON.stringify(SKILL)}).querySelector('.open').click(); return 1`);
  check("the grid draws one box per agent", await until(`document.querySelectorAll('.sk-node').length === ${S.agents.length}`), String(await run(`return document.querySelectorAll('.sk-node').length`)));
  check("the grid draws one line per link", await run(`return document.querySelectorAll('.sk-lines path.edge').length === ${S.links.length}`));
  check("a box holds only its name and its model", await run(`const n=document.querySelector('.sk-node'); return [...n.children].filter(c=>c.textContent.trim()).length === 2`));
  check("the chat panel is beside the grid", await run(`const a=document.querySelector('aside').getBoundingClientRect(), g=document.querySelector('.sk-ground').getBoundingClientRect(); return a.width > 300 && a.left >= g.right - 2`));
  const geo = await run(`const B=[...document.querySelectorAll('.sk-box')].map(b=>{const r=b.getBoundingClientRect(); return [r.left,r.top,r.right,r.bottom, b.closest('.sk-node').dataset.id]}), T=[...document.querySelectorAll('.sk-title, .sk-model')].map(b=>{const r=b.getBoundingClientRect(); return [r.left,r.top,r.right,r.bottom]}), g=document.querySelector('.sk-ground').getBoundingClientRect();
    const E=[...document.querySelectorAll('.sk-lines path.edge')].map(p=>{const n=p.getTotalLength(), m=p.getScreenCTM(), pts=[]; for(let i=0;i<=60;i++){ const q=p.getPointAtLength(n*i/60); pts.push([m.a*q.x+m.c*q.y+m.e, m.b*q.x+m.d*q.y+m.f]); } return pts});
    return {B,T,E,g:[g.left,g.top,g.right,g.bottom]}`);
  const inside = ([x, y], [a, b, c, d], m = 0) => x > a + m && x < c - m && y > b + m && y < d - m;
  check("every box is in sight at first", geo.B.every(b => inside([b[0], b[1]], geo.g, -1) && inside([b[2], b[3]], geo.g, -1)));
  check("no line runs through a box", geo.E.every(pts => pts.slice(3, -3).every(p => geo.B.every(b => !inside(p, b, 2)))));
  const cross = (p, q, r, s) => { const d = (a, b, c) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); return d(p, q, r) * d(p, q, s) < 0 && d(r, s, p) * d(r, s, q) < 0; };
  let crossed = 0; for (let i = 0; i < geo.E.length; i++) for (let j = i + 1; j < geo.E.length; j++) { const A = geo.E[i].slice(2, -2), B = geo.E[j].slice(2, -2); for (let a = 1; a < A.length; a++) for (let b = 1; b < B.length; b++) if (cross(A[a - 1], A[a], B[b - 1], B[b])) crossed++; }
  check("no two lines cross", crossed === 0, `${crossed} crossings`);
  check("no box covers another", geo.B.every((b, i) => geo.B.every((c, j) => i === j || b[2] < c[0] || c[2] < b[0] || b[3] < c[1] || c[3] < b[1])));
  await noParagraph("the grid"); await noDollar("the grid"); await shot("2 grid at first sight");
  if (SHOTS) { await send("Emulation.setDeviceMetricsOverride", { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false }); await reload(); await until(`document.querySelectorAll('.sk-node').length === ${S.agents.length}`); await shot("2b grid on a wide screen"); await send("Emulation.setDeviceMetricsOverride", { width: 1280, height: 800, deviceScaleFactor: 1, mobile: false }); await reload(); await until(`document.querySelectorAll('.sk-node').length === ${S.agents.length}`); }
  // ---- 4. a box: its chat, its model, its skill ----
  const A = S.agents.find(a => a.id === "script_writer") ?? S.agents[1] ?? S.agents[0];
  const clickNode = id => run(`const n=document.querySelector('.sk-node[data-id="${id}"]'), r=n.querySelector('.sk-box').getBoundingClientRect(), o={bubbles:true,clientX:r.left+20,clientY:r.top+20,pointerId:1}; n.dispatchEvent(new PointerEvent('pointerdown',o)); n.dispatchEvent(new PointerEvent('pointerup',o)); return 1`);
  await run(`window.__asked.length = 0; return 1`); await clickNode(A.id);
  check("a box clicked: the chat is that agent's", await until(`window.__asked.some(([u,b])=>u.includes('skill/chat') && b.includes('"agent":"${A.id}"'))`));
  check("above the chat: its name, its model, Skill", await until(`document.querySelector('#skillhead b')?.textContent === ${JSON.stringify(A.title)} && document.querySelector('#skillhead .sk-modelpick') && [...document.querySelectorAll('#skillhead button')].some(b=>b.textContent==='Skill')`), await run(`return document.querySelector('#skillhead')?.innerText`));
  check("the box is marked", await run(`return document.querySelector('.sk-node.sel')?.dataset.id === '${A.id}'`));
  if (CHAT) { await run(`const b=document.querySelector('#say'); b.focus(); document.execCommand('insertText', false, 'In one short sentence: what is your job?'); return 1`); await sleep(300); await run(`document.querySelector('#send').click(); return 1`);
    check("an agent's chat answers in the panel", await run(`for(let i=0;i<900;i++){ if(document.querySelector('#lines .line.claude')) return true; await new Promise(r=>setTimeout(r,200)); } return false`), await run(`return document.querySelector('#lines')?.innerText.slice(0,300) ?? ''`)); await sleep(1500); await shot("3b an agent's answer"); }
  await run(`document.querySelector('#skillhead .sk-modelpick').click(); return 1`); check("the model picker has the four models", await until(`[...document.querySelectorAll('.menu .choice .head')].map(x=>x.textContent).join(',') === 'Fable 5.2,Opus 5.5,Sonnet 5.5,Haiku 5.5'`), await run(`return document.querySelector('.menu')?.innerText`));
  await shot("3 a box clicked, its chat");
  await run(`[...document.querySelectorAll('.menu .choice')].find(c=>c.textContent.startsWith('Sonnet')).click(); return 1`);
  check("a model chosen shows on the box", await until(`document.querySelector('.sk-node[data-id="${A.id}"] .sk-model')?.textContent === 'Sonnet 5.5'`), await run(`return document.querySelector('#note')?.innerText ?? ''`));
  check("the model is kept by the server", (await get(`/skill?name=${encodeURIComponent(SKILL)}&branch=main`))?.agents.find(a => a.id === A.id)?.model === "sonnet");
  await post("skill/agent", { name: SKILL, branch: "main", agent: A.id, model: A.model }); await reload(); await until(`document.querySelectorAll('.sk-node').length === ${S.agents.length}`); await clickNode(A.id); await until(`document.querySelector('#skillhead .sk-skill')`);
  await run(`[...document.querySelectorAll('#skillhead button')].find(b=>b.textContent==='Skill').click(); return 1`);
  check("Skill opens the agent's skill text", await until(`document.querySelector('dialog.sk-text textarea')?.value.length > 0`));
  await shot("4 the skill text open");
  const before = await run(`return document.querySelector('dialog.sk-text textarea').value`);
  await run(`const t=document.querySelector('dialog.sk-text textarea'); t.value = t.value + '\\nA line from the test.'; document.querySelector('dialog.sk-text button.main').click(); return 1`);
  check("the skill text is saved", await until(`!document.querySelector('dialog.sk-text')`) && (await get(`/skill/agent?name=${encodeURIComponent(SKILL)}&branch=main&agent=${A.id}`))?.skill?.endsWith("A line from the test."));
  await post("skill/agent", { name: SKILL, branch: "main", agent: A.id, skill: before });
  await run(`[...document.querySelectorAll('#skillhead button')].find(b=>b.textContent==='Skill').click(); return 1`); await until(`document.querySelector('dialog.sk-text')`);
  await run(`[...document.querySelectorAll('dialog.sk-text button')].find(b=>b.textContent==='Cancel').click(); return 1`); check("Cancel closes the skill text", await until(`!document.querySelector('dialog.sk-text')`));
  await run(`window.__asked.length = 0; const g=document.querySelector('.sk-ground'), r=g.getBoundingClientRect(), o={bubbles:true,clientX:r.left+8,clientY:r.bottom-8,pointerId:1}; g.dispatchEvent(new PointerEvent('pointerdown',o)); g.dispatchEvent(new PointerEvent('pointerup',o)); return 1`);
  check("the ground clicked: back to the workflow's chat", await until(`document.querySelector('#skillhead b')?.textContent === 'Workflow' && window.__asked.some(([u,b])=>u.includes('skill/chat') && !b.includes('"agent"'))`));
  // ---- 5. branches ----
  await run(`document.querySelector('.sk-branch').click(); return 1`); check("the branch menu has New branch", await until(`[...document.querySelectorAll('.menu .choice')].some(c=>c.textContent.startsWith('New branch'))`));
  await run(`[...document.querySelectorAll('.menu .choice')].find(c=>c.textContent.startsWith('New branch')).click(); return 1`); await until(`document.querySelector('dialog input')`);
  await run(`const i=document.querySelector('dialog input'); i.value='test branch'; i.closest('form').requestSubmit(); return 1`);
  check("a branch is made and shown", await until(`document.querySelector('.sk-branch span')?.textContent === 'test branch'`), await run(`return document.querySelector('#note')?.innerText ?? ''`));
  await clickNode(A.id); await until(`document.querySelector('#skillhead .sk-modelpick')`); await run(`document.querySelector('#skillhead .sk-modelpick').click(); return 1`); await until(`document.querySelector('.menu .choice')`);
  await run(`[...document.querySelectorAll('.menu .choice')].find(c=>c.textContent.startsWith('Haiku')).click(); return 1`);
  check("on the branch, the model changes", await until(`document.querySelector('.sk-node[data-id="${A.id}"] .sk-model')?.textContent === 'Haiku 5.5'`));
  check("main is not changed by the branch", (await get(`/skill?name=${encodeURIComponent(SKILL)}&branch=main`))?.agents.find(a => a.id === A.id)?.model === A.model);
  await run(`document.querySelector('.sk-branch').click(); return 1`); check("on a branch: Up to main and Delete branch", await until(`[...document.querySelectorAll('.menu .choice')].some(c=>c.textContent==='Up to main') && [...document.querySelectorAll('.menu .choice')].some(c=>c.textContent.startsWith('Delete branch'))`));
  await shot("5 the branch menu");
  await run(`[...document.querySelectorAll('.menu .choice')].find(c=>c.textContent==='Up to main').click(); return 1`); await until(`document.querySelector('dialog button.main')`); await run(`document.querySelector('dialog button.main').click(); return 1`);
  check("Up to main: back on main", await until(`document.querySelector('.sk-branch span')?.textContent === 'main'`));
  const upped = await get(`/skill?name=${encodeURIComponent(SKILL)}&branch=main`); check("Up to main: main has the change, the branch is gone", upped?.agents.find(a => a.id === A.id)?.model === "haiku" && !upped.branches.includes("test branch"), JSON.stringify(upped?.branches));
  await post("skill/agent", { name: SKILL, branch: "main", agent: A.id, model: A.model });
  await run(`document.querySelector('.sk-branch').click(); return 1`); await until(`document.querySelector('.menu .choice')`); await run(`[...document.querySelectorAll('.menu .choice')].find(c=>c.textContent.startsWith('New branch')).click(); return 1`); await until(`document.querySelector('dialog input')`);
  await run(`const i=document.querySelector('dialog input'); i.value='left'; i.closest('form').requestSubmit(); return 1`); check("a second branch", await until(`document.querySelector('.sk-branch span')?.textContent === 'left'`));
  await run(`document.querySelector('.sk-branch').click(); return 1`); await until(`document.querySelector('.menu .choice')`); await run(`[...document.querySelectorAll('.menu .choice')].find(c=>c.textContent.startsWith('Delete branch')).click(); return 1`); await until(`document.querySelector('dialog button.main')`); await run(`document.querySelector('dialog button.main').click(); return 1`);
  check("Delete branch: gone, back on main", await until(`document.querySelector('.sk-branch span')?.textContent === 'main'`) && !(await get(`/skill?name=${encodeURIComponent(SKILL)}&branch=main`))?.branches.includes("left"));
  // ---- 6. a moved box keeps its place ----
  const B0 = S.agents.at(-1).id, was = await run(`const r=document.querySelector('.sk-node[data-id="${B0}"] .sk-box').getBoundingClientRect(); return [r.left, r.top]`);
  await run(`const n=document.querySelector('.sk-node[data-id="${B0}"]'), r=n.querySelector('.sk-box').getBoundingClientRect(), x=r.left+30, y=r.top+30; n.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,clientX:x,clientY:y,pointerId:1})); for (let i=1;i<=6;i++) n.dispatchEvent(new PointerEvent('pointermove',{bubbles:true,clientX:x+i*6,clientY:y+i*5,pointerId:1})); n.dispatchEvent(new PointerEvent('pointerup',{bubbles:true,clientX:x+36,clientY:y+30,pointerId:1})); return 1`);
  check("a moved box is kept in the file", await until(`true`) && await (async () => { for (let i = 0; i < 30; i++) { const s = await get(`/skill?name=${encodeURIComponent(SKILL)}&branch=main`); const a = s?.agents.find(x => x.id === B0); if (Number.isFinite(a?.x) && s.agents.every(x => Number.isFinite(x.x))) return true; await sleep(200); } return false; })());
  await reload(); await until(`document.querySelectorAll('.sk-node').length === ${S.agents.length}`);
  const pos = await run(`const P={}; for (const n of document.querySelectorAll('.sk-node')) P[n.dataset.id]=[parseFloat(n.style.left), parseFloat(n.style.top)]; return P`), file = await get(`/skill?name=${encodeURIComponent(SKILL)}&branch=main`);
  check("after a reload the boxes stand where they were left", file.agents.every(a => Math.abs(pos[a.id][1] - a.y) < 1), JSON.stringify([pos[B0], file.agents.find(a => a.id === B0)]));
  // ---- 7. a video is made in its project (New video: recording and skill); the Skills page shows a run and can stop it ----
  check("the Skills page only builds: no Run button while nothing runs", await run(`const r = document.querySelector('.sk-run'); return !r || r.hidden`));
  // a run that waits for the owner: the stand-in runs one; the real server is shown faked states (a real run costs money)
  if (STANDIN) {
    await post("skill/run", { name: SKILL, branch: "main", recording: "D:/x.mp4", folder: "D:/y" });
    check("a run: the box that waits is marked", await until(`document.querySelector('.sk-node.st-asking')`));
    check("the question shows in the workflow's chat with its answers", await until(`[...document.querySelectorAll('#lines .ask .options button')].length >= 2`));
    await shot("6 a run waiting for you");
    await run(`[...document.querySelectorAll('#lines .ask .options button')][0].click(); document.querySelector('#lines .ask button.main').click(); return 1`);
    check("answered: the run goes on to the end", await until(`document.querySelectorAll('.sk-node.st-done').length === ${S.agents.length}`));
    check("after the run each box shows its credits and seconds", await run(`return [...document.querySelectorAll('.sk-took')].length === ${S.agents.length} && /credit/.test(document.querySelector('.sk-took').textContent)`));
    await shot("7 a run done"); await noDollar("a run");
  } else {
    await run(`const real=window.__real; window.fetch = async (u,o) => { const r = await real(u,o); if (!String(u).startsWith('/skill?')) return r; const j = await r.clone().json(); const ids=j.agents.map(a=>a.id); j.agents = j.agents.map((a,i)=> ({...a, state: i<1?'done':i===1?'waiting for you':'waiting', ...(i<1?{credits:120,seconds:42}:{})})); j.run = {id:'t', state:'waiting for you', waiting:{agent: ids[1], question:'Is this script approved?', answers:['Approved','Change it']}}; return new Response(JSON.stringify(j), {status:200, headers:{'Content-Type':'application/json'}}); }; return 1`);
    await run(`document.querySelector('.sk-back').click(); return 1`); await until(`document.querySelector('#home .skills .card')`); await run(`[...document.querySelectorAll('#home .card')].find(c=>c.querySelector('.title').textContent===${JSON.stringify(SKILL)}).querySelector('.open').click(); return 1`);
    check("faked run: the box that waits is marked", await until(`document.querySelector('.sk-node.st-asking')`)); check("faked run: a done box shows its credits", await until(`/credit/.test(document.querySelector('.sk-took')?.textContent ?? '')`));
    await shot("6 a run waiting for you (faked states)"); await noDollar("a faked run");
    await run(`window.fetch = window.__real; return 1`);
  }
  // ---- 8. Settings, and its History link ----
  await run(`document.querySelector('.sk-back').click(); return 1`); check("back to the list", await until(`document.querySelector('#home .skills')`));
  check("the chat panel is gone with the grid", await run(`return getComputedStyle(document.querySelector('aside')).display === 'none'`));
  await rail("settings"); check("Settings", await until(`document.querySelector('#home .settings')`)); await noParagraph("Settings"); await noDollar("Settings");
  check("Settings never shows a key", !/AIza/.test(await run(`return document.body.innerText`)));
  await run(`[...document.querySelectorAll('#home .settings button')].find(b=>b.textContent==='Show').click(); return 1`); check("Settings opens History", await until(`document.querySelector('#home .history')`)); await noParagraph("History");
  await rail("projects"); check("Projects again", await until(`document.querySelector('#home .projects')`));
  if (!STANDIN) { // ---- 9. the editor of a video: it opens, it has no Skill chip and no crew button, the chat is the video's again ----
    const v = await run(`const r = await fetch('/tool', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ name: 'videos', args: { new: 'Pages smoke test' } }) }); return (await r.json()).content?.[0]?.text ?? ''`);
    check("a test video is made", /Pages smoke test|files lie in/.test(v), v.slice(0, 200)); await rail("projects"); await sleep(800);
    await run(`for(let i=0;i<50;i++){ const c=[...document.querySelectorAll('#home .card')].find(c=>c.textContent.includes('Pages smoke test')); if(c){ c.querySelector('.open').click(); return 1 } await new Promise(r=>setTimeout(r,200)) } return 0`);
    check("the editor opens", await until(`!document.body.classList.contains('at-home') && document.querySelector('#videos span')?.textContent === 'Pages smoke test'`));
    check("the editor has no Skill chip and no crew button", await run(`return !document.querySelector('#format, #sendto')`)); check("the editor's chat is Claude's again", await run(`return document.querySelector('#say').dataset.placeholder === 'Write to Claude'`)); await noDollar("the editor");
    check("a video without a skill has no workflow panel", await until(`document.querySelector('#flow')?.hidden === true && !document.body.classList.contains('has-flow')`));
    await shot("8 the editor"); const made = (/files lie in (.+)$/m.exec(v)?.[1] ?? "").trim(); if (made && resolve(made).startsWith(join(APP, "projects"))) leftovers.push(made);
  }
  if (!STANDIN && MAT.skip) console.log("skip  the editing page with a workflow:", MAT.skip);
  if (!STANDIN && MAT.answers) { // ---- 10. the editing page of a video made with a skill: preview top left, the workflow under it, the chat on the right; a stand-in run ----
    const v = await run(`const r = await fetch('/tool', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ name: 'videos', args: { new: 'Panel page test' } }) }); return (await r.json()).content?.[0]?.text ?? ''`);
    const dirP = (/files lie in (.+)$/m.exec(v)?.[1] ?? "").trim(); check("the editor shows it", await until(`!document.body.classList.contains('at-home') && document.querySelector('#videos span')?.textContent === 'Panel page test'`)); check("a video for the workflow is made", !!dirP && resolve(dirP).startsWith(join(APP, "projects")), v.slice(0, 200));
    try {
      const work = spawnSync("python", [join(APP, "tools", "project_standin.py"), join(BOX, "work", "material"), join(dirP, "work")], { encoding: "utf8", windowsHide: true }); check("its work folder is filled (script, voice file, real takes)", work.status === 0 && existsSync(join(dirP, "work", "voice", "line03.wav")), work.stderr?.slice(0, 200));
      writeFileSync(join(dirP, "skill.json"), JSON.stringify({ skill: SKILL, branch: "main", recording: MAT.recording }));
      const S2 = await get(`/skill?name=${encodeURIComponent(SKILL)}&branch=main`), n = S2.agents.length;
      await send("Emulation.setDeviceMetricsOverride", { width: 1280, height: 720, deviceScaleFactor: 1, mobile: false }); await reload(); await sleep(1500);
      check("with skill.json: the workflow panel shows one box per agent", await until(`document.querySelectorAll('#flow .sk-node').length === ${n}`), String(await run(`return document.querySelectorAll('#flow .sk-node').length`)));
      const order = (await get("/project/workflow"))?.agents.map(a => a.id) ?? [];
      check("the boxes stand in the order of the links, with an arrow between each two", await run(`return [...document.querySelectorAll('#flow .sk-node')].map(x=>x.dataset.id).join(',') === ${JSON.stringify(order.join(","))} && document.querySelectorAll('#flow .flow-arrow').length === ${n - 1}`));
      check("the panel's caption is the skill's name", await run(`return document.querySelector('#flow .flow-head')?.textContent === ${JSON.stringify(SKILL)}`));
      const layout = async what => { const g = await run(`const r = s => document.querySelector(s).getBoundingClientRect(), st = r('#stage'), pic = r('#picture'), fl = r('#flow'), as = r('aside'), row = document.querySelector('#flow .flow-row'), nodes = [...document.querySelectorAll('#flow .sk-node')].map(x => x.getBoundingClientRect());
          return { stage: [st.left, st.top, st.right, st.bottom], pic: [pic.width, pic.height], flow: [fl.left, fl.top, fl.right, fl.bottom], aside: [as.left, as.top, as.right, as.bottom], H: innerHeight, W: innerWidth, rowH: row.clientHeight, inside: nodes.every(b => b.bottom <= row.getBoundingClientRect().top + row.clientHeight + 0.5 && b.top >= fl.top), cut: [...document.querySelectorAll('#flow .sk-title')].some(t => t.scrollWidth > t.clientWidth + 1) }`);
        check(`${what}: the preview is top left, the workflow under it, the chat on the right`, g.stage[0] < 20 && g.stage[1] < 80 && g.flow[1] >= g.stage[3] - 1 && Math.abs(g.flow[3] - g.H) < 2 && g.flow[0] < 2 && g.aside[0] >= g.flow[2] - 2 && g.aside[0] >= g.stage[2] - 2 && g.aside[3] >= g.H - 2, JSON.stringify(g));
        check(`${what}: the panel is 160 to 205 px high, its boxes inside it, no name cut off`, g.flow[3] - g.flow[1] >= 160 && g.flow[3] - g.flow[1] <= 205 && g.inside && !g.cut, JSON.stringify(g));
        check(`${what}: the preview keeps a fair size`, g.stage[3] - g.stage[1] >= 0.38 * g.H, JSON.stringify(g)); };
      await layout("1280x720");
      await run(`document.body.style.setProperty('--panel', '620px'); dispatchEvent(new Event('resize')); return 1`); await sleep(400); await layout("1280x720, the divider dragged"); await run(`document.body.style.removeProperty('--panel'); dispatchEvent(new Event('resize')); return 1`);
      await send("Emulation.setDeviceMetricsOverride", { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false }); await sleep(600); await layout("1920x1080");
      check("1920x1080: all the boxes are in sight without scrolling", await run(`const row = document.querySelector('#flow .flow-row'); return row.scrollWidth <= row.clientWidth + 1`));
      await send("Emulation.setDeviceMetricsOverride", { width: 1600, height: 900, deviceScaleFactor: 1, mobile: false }); await sleep(600);
      await run(`document.querySelector('#flow .sk-node')?.click(); return 1`); check("a box that has not worked: a click does nothing", await run(`await new Promise(r=>setTimeout(r,300)); return !document.querySelector('.menu')`));
      await shot("edit page 1 before a run");
      // the lock of heavy jobs (speech-to-text of the takes) is held while the run goes on
      const HEAVY = env.HEAVY_LOCK; for (let i = 0; i < 600 && existsSync(HEAVY); i++) await sleep(2000); try { writeFileSync(HEAVY, `test_pages edit page run ${process.pid}`, { flag: "wx" }); heldLock = HEAVY; } catch { }
      const r0 = await post("skill/run", { name: SKILL, branch: "main", recording: MAT.recording, project: true }); check("the run starts in the open project", r0[0] === 200, JSON.stringify(r0));
      check("a question: the box that waits for the owner is marked", await until(`document.querySelector('#flow .sk-node.st-asking')?.dataset.id === 'script_writer'`), await run(`return [...document.querySelectorAll('#flow .sk-node')].map(x=>x.dataset.id+':'+x.className).join(' ')`));
      check("the question is in the video's chat", await until(`[...document.querySelectorAll('#lines .ask .options button')].length >= 2`)); await sleep(500);
      await shot("edit page 3 at a question");
      await run(`[...document.querySelectorAll('#lines .ask .options button')][0].click(); document.querySelector('#lines .ask button.main').click(); return 1`);
      check("during the run: the box at work is marked", await run(`for(let i=0;i<1200;i++){ if(document.querySelector('#flow .sk-node.st-working')) return true; await new Promise(r=>setTimeout(r,100)); } return false`));
      check("a done box shows its time", await until(`[...document.querySelectorAll('#flow .sk-node.st-done .sk-took')].some(t => / s$/.test(t.textContent))`)); await sleep(300);
      await shot("edit page 2 during a run");
      check("after the voice the preview shows the video, not Empty", await run(`for(let i=0;i<3000;i++){ if(document.querySelector('#flow .sk-node.st-done[data-id="voice_writer"]')) break; await new Promise(r=>setTimeout(r,200)); } await new Promise(r=>setTimeout(r,1500)); return document.querySelector('#empty').hidden && document.querySelector('#cover').hidden && /of \\d/.test(document.querySelector('#time').textContent)`), await run(`return [document.querySelector('#empty').hidden, document.querySelector('#cover').hidden, document.querySelector('#time').textContent].join(' | ')`));
      await shot("edit page 2b after the voice");
      check("the run ends: every box done", await run(`for(let i=0;i<4500;i++){ const N=[...document.querySelectorAll('#flow .sk-node')]; if(N.length && N.every(x=>/st-(done|skipped)/.test(x.className))) return true; if(N.some(x=>/st-failed/.test(x.className))) return false; await new Promise(r=>setTimeout(r,200)); } return false`), await run(`return [...document.querySelectorAll('#flow .sk-node')].map(x=>x.dataset.id+':'+x.className.replace('sk-node','')).join(' ')`));
      if (heldLock) { try { rmSync(heldLock); } catch { } heldLock = ""; }
      check("each agent's line in the chat says what it did", await until(`/Allocator: done.*slots laid/.test(document.querySelector('#lines').innerText)`), await run(`return document.querySelector('#lines').innerText.slice(-600)`));
      check("after the run the preview shows the cut video", await run(`return document.querySelector('#empty').hidden && document.querySelector('#cover').hidden`));
      await sleep(800); await shot("edit page 4 after a run");
      await run(`document.querySelector('#flow .sk-node[data-id="allocator"]').click(); return 1`);
      check("a click on a done box shows what it reported", await until(`/slots laid/.test(document.querySelector('.menu.flow-card')?.innerText ?? '') && /Opus|Sonnet|Haiku|Fable/.test(document.querySelector('.menu.flow-card .flow-meta')?.textContent ?? '')`), await run(`return document.querySelector('.menu')?.innerText ?? 'no card'`));
      await shot("edit page 5 the card of a done box"); await noDollar("the editing page with a workflow");
      await run(`document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true })); return 1`);
      await run(`document.documentElement.dataset.theme = 'light'; return 1`); await sleep(300); await shot("edit page 6 after a run, light theme");
      await send("Emulation.setDeviceMetricsOverride", { width: 1280, height: 720, deviceScaleFactor: 1, mobile: false }); await sleep(500); await shot("edit page 7 at 1280x720, light theme");
      await run(`document.documentElement.dataset.theme = 'dark'; return 1`); await sleep(300); await shot("edit page 8 at 1280x720");
      await send("Emulation.setDeviceMetricsOverride", { width: 1280, height: 800, deviceScaleFactor: 1, mobile: false });
    } finally { if (heldLock) { try { rmSync(heldLock); } catch { } heldLock = ""; } if (dirP && resolve(dirP).startsWith(join(APP, "projects"))) { await post("skill/stop", {}); leftovers.push(dirP); } }
  }
  check("no page of the old app is left", await run(`return !document.querySelector('.skc, .ftabs, .crew, .ccard, #format, #sendto')`));
  check("no error in the console of any page", errors.length === 0, errors.slice(0, 3).join(" | "));
  console.log(`${ok} checks passed, ${fails.length} failed, ${Math.round((Date.now() - t0) / 1000)} s`);
  if (fails.length) code = 1;
} catch (e) { console.log("FAILED after", JSON.stringify(last), e.message.slice(0, 200), applog.slice(-500)); code = 1; }
await finish(); process.exit(code);
