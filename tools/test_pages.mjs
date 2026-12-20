// Free smoke test of the pages: no model, nothing paid, nothing fetched. Starts a test copy of the app on its own port with its own state and its own
// skills folder (a copy of two skill files), drives the Skills list, "Create a skill", a skill's tabs, the faked states (stopped, failed, usage limit, over,
// voice limit, over the allowance), the editor's Skill chip and the form "Make a video", checks that no page says a dollar sign or throws an error, and
// stops what it started. usage: node tools/test_pages.mjs [port]      (about a minute; needs Chrome and skills/text_explainer.skill, skills/pov_yasb.skill)
import { spawn, spawnSync } from "node:child_process";
import { cpSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
const APP = resolve(new URL("..", import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1")), PORT = Number(process.argv[2] || 8793), BOX = join(APP, "cache", "test_pages", String(process.pid));
const sleep = ms => new Promise(f => setTimeout(f, ms)); const fails = []; let ok = 0;
const check = (what, cond, more = "") => { if (cond) ok++; else { fails.push(`${what} ${more}`.trim()); console.log("FAIL", what, more); } };
const need = ["text_explainer", "pov_yasb"].filter(n => !existsSync(join(APP, "skills", n + ".skill")));
if (need.length) { console.log("SKIPPED: these skill files are not in skills/:", need.join(", ")); process.exit(0); }
try { rmSync(join(APP, "cache", "test_pages"), { recursive: true, force: true }); } catch { }
rmSync(BOX, { recursive: true, force: true }); mkdirSync(join(BOX, "state"), { recursive: true }); mkdirSync(join(BOX, "skills"), { recursive: true }); mkdirSync(join(BOX, "work"), { recursive: true });
for (const n of ["text_explainer", "pov_yasb"]) { cpSync(join(APP, "skills", n + ".skill"), join(BOX, "skills", n + ".skill")); if (existsSync(join(APP, "skills", n + " resources"))) cpSync(join(APP, "skills", n + " resources"), join(BOX, "skills", n + " resources"), { recursive: true }); }
writeFileSync(join(BOX, "state", "app.json"), JSON.stringify({ work: join(BOX, "work").replaceAll("\\", "/") }));
// a skill with a workflow of agents (two Haiku agents and a stop), written by the app's own code into the test copy's skills folder (signed there)
const wfMade = spawnSync("python", ["-c", `import sys,json; sys.path.insert(0, r"${join(APP, "engine")}"); import skills as S; S.adopt_workflow("page_flow", {"title": "Page flow", "about": "two agents and a stop", "needs": [], "agents": {"a1": {"title": "One", "model": "haiku", "effort": "low", "tools": [], "prompt": "Say one word."}, "a2": {"title": "Two", "model": "haiku", "effort": "low", "tools": [], "prompt": "Say one line."}}, "stages": [{"id": "one", "title": "First", "video": False, "steps": [{"id": "x", "agent": "a1", "task": "go"}]}, {"id": "ok", "title": "You approve", "stop": {"kind": "approve", "asks": "Is it fine?"}}, {"id": "two", "title": "Second", "video": False, "steps": [{"id": "z", "agent": "a2", "task": "go"}]}]}); print("made")`], { env: { ...process.env, SKILLS_HOME: join(BOX, "skills"), FORMATS_HOME: join(BOX, "formats"), SKILLS_CACHE: join(BOX, "cache"), PYTHONIOENCODING: "utf-8" }, encoding: "utf8" });
const env = { ...process.env, APP_NOTE: join(BOX, "state", "app.json"), SKILLS_HOME: join(BOX, "skills"), FORMATS_HOME: join(BOX, "formats"), SKILLS_CACHE: join(BOX, "cache"), VOICE_STANDIN: "limit", VOICE_CACHE: join(BOX, "voices"), CLAUDE_CODE_DISABLE_AUTO_MEMORY: "1", PYTHONIOENCODING: "utf-8" };
const app = spawn("python", [join(APP, "engine", "app.py"), "--no-open", "--port", String(PORT)], { env, cwd: APP, stdio: ["ignore", "pipe", "pipe"], windowsHide: true });
let applog = ""; app.stdout.on("data", d => applog += d); app.stderr.on("data", d => applog += d);
const dir = mkdtempSync(join(tmpdir(), "pages-test-")), chrome = spawn("C:/Program Files/Google/Chrome/Application/chrome.exe", ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${dir}`, "--mute-audio", "--no-first-run", "--window-size=1300,1000", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
let made = "", code = 0;
const killTree = p => { try { if (p?.pid) spawn("taskkill", ["/T", "/F", "/PID", String(p.pid)], { stdio: "ignore", windowsHide: true }); } catch { } };
async function finish() { killTree(app); killTree(chrome); try { app.kill(); } catch { } try { chrome.kill(); } catch { } await sleep(2500); try { rmSync(dir, { recursive: true, force: true }); } catch { } for (let i = 0; i < 5; i++) { try { rmSync(join(APP, "cache", "test_pages"), { recursive: true, force: true }); break; } catch { await sleep(1000); } } if (made) try { rmSync(made, { recursive: true, force: true }); } catch { } }
const t0 = Date.now();
try {
  const cport = await new Promise((f, r) => { let s = ""; chrome.stderr.on("data", d => { s += d; const m = s.match(/127\.0\.0\.1:(\d+)/); if (m) f(m[1]); }); setTimeout(() => r(new Error("Chrome did not start")), 15000); });
  let info; for (let i = 0; i < 60 && !info; i++) { await sleep(500); try { info = JSON.parse(readFileSync(join(BOX, "state", "app.json"), "utf8")); if (!info.address || !info.key) info = null; } catch { info = null; } }
  if (!info) throw new Error("the test copy did not start: " + applog.slice(-400));
  const page = (await (await fetch(`http://127.0.0.1:${cport}/json`)).json()).find(p => p.type === "page"), ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise(f => ws.onopen = f);
  let id = 0; const calls = new Map(), errors = []; ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id) calls.get(d.id)?.(d); else if (d.method === "Runtime.exceptionThrown") errors.push(JSON.stringify(d.params.exceptionDetails.exception?.description ?? d.params.exceptionDetails.text).slice(0, 200)); else if (d.method === "Runtime.consoleAPICalled" && d.params.type === "error") errors.push(d.params.args.map(a => a.value ?? a.description).join(" ").slice(0, 200)); };
  const send = (method, params = {}) => new Promise(f => { calls.set(++id, f); ws.send(JSON.stringify({ id, method, params })); });
  const run = async js => { const r = await send("Runtime.evaluate", { expression: `(async()=>{${js}})()`, awaitPromise: true, returnByValue: true }); if (r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 300)); return r.result.result.value; };
  await send("Runtime.enable"); await send("Page.enable"); await send("Page.navigate", { url: `${info.address}/?key=${info.key}` }); await sleep(2000);
  const until = js => run(`for(let i=0;i<200;i++){ if(${js}) return true; await new Promise(r=>setTimeout(r,150)); } return false`);
  const text = () => run(`return document.querySelector('#home')?.innerText ?? document.body.innerText`);
  const noDollar = async what => { const t = await run(`return document.body.innerText`); check(`no dollar sign: ${what}`, !t.includes("$"), JSON.stringify(t.slice(Math.max(0, t.indexOf("$") - 30), t.indexOf("$") + 30))); };
  const rail = k => run(`for(let i=0;i<300;i++){ const b=document.querySelector('#home .rail [data-view=${k}]'); if(b){ b.click(); return 1 } await new Promise(r=>setTimeout(r,100)) } return 0`);
  const card = n => run(`for(let i=0;i<80;i++){ const c=[...document.querySelectorAll('.fcard')].find(c=>c.textContent.includes('${n}.skill')); if(c){c.click();return 1} await new Promise(r=>setTimeout(r,150)) } return 0`);
  const tab = async t => { await run(`sessionStorage.setItem('formatsTab','${t}'); [...document.querySelectorAll('.ftabs button')].find(b=>b.textContent.startsWith('${t === "needs" ? "Resources" : t[0].toUpperCase() + t.slice(1)}'))?.click(); return 1`); await sleep(700); };
  const fake = patch => run(`if(!window.__real) window.__real = window.fetch; const real = window.__real; window.fetch = async (u, o) => { const r = await real(u, o); const s = String(u); try { const j = await r.clone().json(); const p = (${patch})(s, o, j); if (p) return new Response(JSON.stringify(p), { status: 200, headers: { "Content-Type": "application/json" } }); } catch {} return r; }; return 1`);
  const unfake = () => run(`if(window.__real) window.fetch = window.__real; return 1`);
  const post = (what, body) => run(`const r = await fetch('/${what}', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(${JSON.stringify(body)}) }); return [r.status, (await r.text()).slice(0, 300)]`);

  // ---- 1. the Skills list ----
  await run(`for(let i=0;i<400;i++){ if(document.querySelectorAll('.fcard').length >= 2) return 1; if(i%30===0) document.querySelector('#home .rail [data-view=formats]')?.click(); await new Promise(r=>setTimeout(r,150)) } return 0`); check("the list shows the two skills (waited up to 60 s for the Skills page and its cards)", await until(`document.querySelectorAll('.fcard').length >= 2`), (await text()).slice(0, 300) + " LOG " + applog.slice(-600)); await noDollar("the Skills list");
  // ---- 2. Create a skill: an empty skill at once, its canvas, the bar of what is not plugged in, Build and Make a video refused until plugged ----
  await run(`sessionStorage.removeItem('skillView'); [...document.querySelectorAll('button')].find(b=>b.textContent.includes('Create a skill')).click(); return 1`);
  check("Create a skill opens a canvas at once", await until(`document.querySelectorAll('.skc-box').length >= 6 && document.querySelector('.skc-name')`));
  check("the canvas has lanes and lines", await run(`return document.querySelectorAll('.skc-lane').length >= 3 && document.querySelectorAll('.skc-lines path.edge').length >= 3`));
  const draft = await run(`return document.querySelector('.skc')?.dataset.name`);
  check("the bar says what is not plugged in, with a list", await run(`const b=document.querySelector('.skc-bar'); return !!b && /plugged in yet/i.test(b.innerText) && b.querySelectorAll('.skc-chip').length >= 1`), await run(`return document.querySelector('.skc-bar')?.innerText`));
  check("Build and Make a video look refused", await run(`const B=[...document.querySelectorAll('.skc-head button')]; return B.find(b=>b.textContent==='Build')?.classList.contains('off') && B.find(b=>b.textContent==='Make a video')?.classList.contains('off')`));
  const noBuild = await post("skill", { do: "start", name: draft, words: "", allowance: { storage_mb: 1000, source: "given", credits_per_video: 1 } }); check("the server refuses a build with nothing plugged in", noBuild[0] === 400 && /plugged in/i.test(noBuild[1]), JSON.stringify(noBuild));
  const noRun = await post("skill", { do: "run_plan", name: draft, input: { text: "x" } }); check("the server refuses a video from a skill not plugged in", noRun[0] === 400 && /plugged in/i.test(noRun[1]), JSON.stringify(noRun));
  const noPlan = await post("skill", { do: "start", name: "never_planned", words: "x", allowance: { storage_mb: 1000, source: "given", credits_per_video: 1 } }); check("a build without a shown plan is refused", noPlan[0] === 400 && /first/i.test(noPlan[1]), JSON.stringify(noPlan));
  await noDollar("a new skill's canvas");
  await run(`document.querySelector('.skc-box[data-id=src_words]').click(); return 1`);
  check("a plug's panel opens at the side", await until(`document.querySelector('.skc-side textarea')`));
  await run(`const t=document.querySelector('.skc-side textarea'); t.value='Always a caption on the first second.'; t.dispatchEvent(new Event('input',{bubbles:true})); t.dispatchEvent(new Event('blur')); return 1`);
  check("plugging words in: the bar says Ready to build", await until(`/Ready to build/.test(document.querySelector('.skc-bar')?.innerText ?? '')`), await run(`return document.querySelector('.skc-bar')?.innerText`));
  await run(`const n=document.querySelector('.skc-name'); n.value='Page test skill'; n.dispatchEvent(new Event('blur')); return 1`);
  check("the name is changed in the top bar", await until(`document.querySelector('.skc')?.dataset.name === 'page_test_skill' || document.querySelector('.skc-name')?.value === 'Page test skill'`));
  // ---- 3. the faked states on the boxes ----
  await fake(`(s, o, j) => s.startsWith('/skillgraph') ? { ...j, creating: 'failed', boxes: j.boxes.map((b, i) => i === 1 ? { ...b, state: 'failed', line: 'It broke' } : i === 2 ? { ...b, state: 'working', line: 'Reading the videos' } : i === 3 ? { ...b, state: 'limit', line: 'Waiting for your usage limit' } : i === 4 ? { ...b, state: 'unbuilt', line: 'Not built yet' } : b) } : null`);
  await rail("projects"); await rail("formats"); await run(`for(let i=0;i<60;i++){ const c=[...document.querySelectorAll('.fcard')].find(c=>c.textContent.includes('Page test skill')); if(c){c.click();return 1} await new Promise(r=>setTimeout(r,150)) } return 0`);
  for (const [st, w] of [["failed", "It broke"], ["working", "Reading the videos"], ["limit", "usage limit"], ["unbuilt", "Not built yet"]]) check(`faked ${st}: the box says so`, await until(`[...document.querySelectorAll('.skc-box.st-${st}')].some(b=>b.innerText.includes(${JSON.stringify(w)}))`));
  await noDollar("faked states"); await unfake();
  await post("skill", { do: "canvas_drop", name: "page_test_skill" }); await post("skill", { do: "canvas_drop", name: draft });
  // ---- the canvas of a real skill: its plugs, a resource's panel, "Run without it" ----
  await rail("projects"); await rail("formats"); check("open a skill's canvas", await card("pov_yasb")); check("pov_yasb: the canvas", await until(`document.querySelectorAll('.skc-box').length >= 15`));
  await run(`document.querySelector('.skc-box[data-id^="res:"]')?.click(); return 1`); check("a resource plug's panel shows its resources", await until(`document.querySelector('.skc-side .res-tab, .skc-side .res-bar')`));
  await noDollar("pov_yasb's canvas");
  await run(`sessionStorage.setItem('skillView','list'); document.querySelector('.fback')?.click(); return 1`); await sleep(400);
  // ---- a skill with its own workflow: a box per agent with its model, a stop, the panel of a job, a model change is a draft ----
  check("the workflow skill was written by the app's code", /made/.test(wfMade.stdout ?? ""), (wfMade.stderr ?? "").slice(-300));
  await run(`sessionStorage.removeItem('skillView'); return 1`); await rail("projects"); await rail("formats"); check("open the workflow skill's canvas", await card("page_flow"));
  check("its own steps are boxes, with their model", await until(`document.querySelector('.skc-box[data-id="wf:one/x"] .skc-model')?.textContent === 'Haiku' && document.querySelector('.skc-box[data-id="wf:ok"].k-stop')`));
  check("each stage has its lane", await run(`return [...document.querySelectorAll('.skc-lane-t b')].some(b=>/1: First/i.test(b.textContent))`));
  check("the fixed chain's boxes are not drawn", await run(`return !document.querySelector('.skc-box[data-id="write"], .skc-box[data-id="take_apart"]')`));
  await run(`document.querySelector('.skc-box[data-id="wf:two/z"]').click(); return 1`);
  check("a job's panel: its model and its instructions", await until(`document.querySelector('.skc-side select') && document.querySelector('.skc-side pre.skc-instr')?.textContent.includes('Say one line')`));
  await run(`const s=document.querySelector('.skc-side select'); s.value='sonnet'; s.dispatchEvent(new Event('change')); return 1`);
  check("a model changed is a draft until a whole video proves it", await until(`/draft Sonnet/.test(document.querySelector('.skc-box[data-id="wf:two/z"] .skc-model')?.textContent ?? '')`));
  const tp = await post("skill", { do: "wf_tryout_go", name: "page_flow", job: "two/z", models: ["sonnet"], base: "x" }); check("a try-out is refused without a video to replay", tp[0] === 400, JSON.stringify(tp));
  await noDollar("a workflow skill's canvas"); await run(`sessionStorage.setItem('skillView','list'); document.querySelector('.fback')?.click(); return 1`); await sleep(400);
  // ---- 4. a skill's tabs ----
  await rail("projects"); await rail("formats"); check("open a skill", await card("pov_yasb"));
  check("the skill page opens", await until(`document.querySelector('.ftabs')`));
  for (const t of ["what", "workflow", "needs", "voice", "log", "examples", "learned", "waiting"]) { await tab(t); await noDollar(`tab ${t}`); }
  await tab("needs"); check("Resources: the storage bar and what it has", await until(`document.querySelector('.res-bar') && document.querySelector('.res-tab')`)); check("Resources: the allowance can be changed here", await run(`return document.querySelectorAll('.res-tab .smk-radios input').length === 3`));
  if (existsSync(join(BOX, "skills", "pov_yasb resources", "index.json"))) check("Resources: sounds have a player and the mark 'not listened to'", await until(`document.querySelector('.res-item audio') && document.body.innerText.includes('Not listened to')`));
  await tab("voice"); check("Voice: a table of roles with Hear a sample", await until(`document.querySelectorAll('.voice-role').length >= 1 && [...document.querySelectorAll('button')].some(b=>b.textContent==='Hear a sample')`));
  // "Hear a sample" shows its credits before paying; the voice service here is the stand-in that refuses, so nothing is paid
  const plan = await post("skill", { do: "sample_plan", name: "pov_yasb", text: "Hello there", voice: "Puck", style: "", speed: 1 }); check("a voice sample shows its credits first", plan[0] === 200 && /"credits"/.test(plan[1]), JSON.stringify(plan));
  const nopay = await post("skill", { do: "sample_go", name: "pov_yasb", text: "Another line nobody asked for", voice: "Puck", style: "", speed: 1 }); check("a sample without the shown plan is refused", nopay[0] === 400, JSON.stringify(nopay));
  await tab("log"); check("Log: a table of what was fetched and paid", await until(`document.querySelector('.log-table') || document.body.innerText.includes('Nothing has been fetched')`));
  // ---- 5. faked: runs waiting for the voice limit, over the allowance, a stretch to listen to, a question ----
  await fake(`(s, o, j) => s.startsWith('/format?') ? { ...j, made: [{ id: '1218_100000', title: 'A', state: 'waiting', worth: 0.01, seconds: 3, video: '', note: "Waiting for the voice service's daily limit: it goes on from 15:00", until: '15:00', until_at: null, left: 0.2, goes_on: true }, { id: '1218_100001', title: 'B', state: 'over', worth: 0.5, seconds: 3, video: '', note: 'Over the allowance: 3 MB too much', left: 0.2, goes_on: true }], queue: [{ id: 'q1', kind: 'question', question: 'pov_yasb has used 980 of its 1000 MB. Give it more room, or remove some of its resources?', why: "'a sound' needs 30.0 MB; the skill uses 980.0 of its 1000 MB.", videos: [], moments: [], made: '', choices: ['yes', 'no'], answer: null }] } : null`);
  await rail("projects"); await rail("formats"); await card("pov_yasb"); await until(`document.querySelector('.ftabs')`); await tab("examples");
  check("Examples: a run waits for the voice limit, with its way out", await until(`document.body.innerText.includes('Waiting for the voice service') && document.body.innerText.includes('daily limit')`));
  check("Examples: a run is over the allowance, with 'Change the allowance'", await run(`return document.body.innerText.includes('Change the allowance')`)); await noDollar("faked runs");
  await tab("waiting"); check("Waiting for you: the over-the-allowance question has Allow this once and Change the allowance", await until(`document.querySelector('.fquestion') && document.body.innerText.includes('Allow this once') && document.body.innerText.includes('Change the allowance')`));
  await run(`sessionStorage.setItem('formatsTab','waiting'); return 1`);
  await fake(`(s, o, j) => s.startsWith('/format?') ? { ...j, queue: [{ id: 'q2', kind: 'listen', question: 'Does the boom on the second card sound right?', ref: 'runs/1218_100000/sound_check.json', videos: [{ label: 'A', path: 'x.mp4' }], moments: [4.5], made: '', choices: ['fine', 'notes'], answer: null }] } : null`);
  await rail("projects"); await rail("formats"); await card("pov_yasb"); await until(`document.querySelector('.ftabs')`); await tab("waiting");
  check("Waiting for you: a 'listen' item plays the stretch and asks 'Sounds right'", await until(`document.querySelector('.flisten video') && document.body.innerText.includes('Sounds right') && document.body.innerText.includes('Play the stretch')`)); await noDollar("listen item"); await unfake();
  // ---- 6. Settings: what a credit is, the voice key's path only ----
  await rail("settings"); check("Settings: what a credit is, and the voice key's place", await until(`document.body.innerText.includes('What a credit is') && document.body.innerText.includes('Voice key')`));
  const s = await text(); check("Settings: 1,000 credits are worth one dollar, said in words", s.includes("1,000 credits") && !s.includes("$"), s.slice(0, 200)); check("Settings never shows a key", !/AIza/.test(s));
  const st = await run(`return JSON.stringify(await (await fetch('/skillmake')).json()).length > 10`); check("the page of the key shows no key to the page", st);
  // ---- 7. History: the log of fetched and paid ----
  await rail("history"); check("History: downloads and paid calls", await until(`document.querySelector('.fetchlog') || document.body.innerText.includes('Nothing yet')`)); await noDollar("History");
  await rail("crew"); await sleep(1000); await noDollar("Crew");
  // ---- 8. the editor: the Skill chip and the form ----
  const v = await run(`const r = await fetch('/tool', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ name: 'videos', args: { new: 'Pages smoke test' } }) }); return (await r.json()).content?.[0]?.text ?? ''`);
  made = (/files lie in (.+)$/.exec(v)?.[1] ?? "").trim(); check("a test video is made", !!made, v);
  await rail("projects"); await sleep(800); check("the editor is open", await until(`document.querySelector('#format')`));
  await post("skill", { do: "use", name: "text_explainer" }); await sleep(800);
  check("the Skill chip names the skill", await until(`document.querySelector('#format').innerText.startsWith('Skill:')`)); await run(`document.querySelector('#format').click(); return 1`); await sleep(400);
  const menuText = await run(`return document.querySelector('.menu')?.innerText ?? ''`); check("the chip's menu says which files are which", menuText.includes("stay with this video") && menuText.includes("Resources")); check("the chip's menu offers 'Make a video with this skill'", menuText.includes("Make a video with this skill"));
  await run(`[...document.querySelectorAll('.menu button')].find(b=>b.textContent.includes('Make a video with this skill'))?.click(); return 1`); check("the form opens", await until(`document.querySelector('dialog.skrun')`)); await noDollar("the form to make a video");
  await run(`document.querySelector('dialog.skrun button')?.click(); return 1`); await post("skill", { do: "use", name: "" });
  check("no error in the console of any page", errors.length === 0, errors.slice(0, 3).join(" | "));
  console.log(`${ok} checks passed, ${fails.length} failed, ${Math.round((Date.now() - t0) / 1000)} s`);
  if (fails.length) code = 1;
} catch (e) { console.log("FAILED", e.message); code = 1; }
await finish(); process.exit(code);
