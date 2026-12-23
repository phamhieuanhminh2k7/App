// The projects (a project is a skill), each with its videos collapsed inside it: the home page, and the short list that is the column of a
// skill's page and the drop-down of a video's page. The home page has two views: pictures (a project is a large tile, its videos are smaller ones
// inside it, at the address #home/<project>) and rows (they open in place). Its tools: the view, import, export, the trash (at #home//trash).
import { make, menu, choice, question } from "./menu.js";
import * as folder from "./folder.js";
import { stateOf, waiting, type Run, type Skill } from "./graph.js";

type Post = (what: string, body: object) => Promise<any | null>;
type Tell = (t: string, ...does: [string, () => void][]) => void;
export type Listed = { name: string; title: string; state: string; branch: string };
type Row = { name: string; branches: string[]; videos: Listed[]; problem?: string; proposals?: number; outside?: boolean };
export const SAYS: Record<string, string> = { new: "not started", working: "working", waits: "waits for you", stopped: "stopped", failed: "stopped by a problem", finished: "finished", parked: "parked" };
let post: Post, L: Row[] = [], others: Listed[] = [], here = { skill: "", video: "" }, asked = 0, changed: () => void = () => {}, tell: Tell = () => {};
const news = new Map<string, number>();      // how many new proposals the learner of a project has
/** the page of a skill opens on its learner when it is come to from the count of its proposals */
export const wish = { learner: "" };
const open = new Set<string>(JSON.parse(sessionStorage.getItem("open") || "[]"));
export const skills = () => L;
export const videosOf = (skill: string) => L.find(s => s.name === skill)?.videos ?? [];
export const videoOf = (name: string) => all().find(v => v.name === name);
/** every video, those without a project too */
export const all = () => [...L.flatMap(s => s.videos), ...others];
export const go = (kind: "skill" | "video", name: string) => { location.hash = `${kind}/${encodeURIComponent(name)}`; };

const get = async (u: string) => { try { const r = await fetch(u); return r.ok ? await r.json() : null; } catch { return null; } };
export async function load() {
  const n = ++asked, [a, v] = await Promise.all([get("/flow/skills"), get("/videos")]); if (n !== asked) return;
  if (a?.skills) L = a.skills; const all = new Set(L.flatMap(s => s.videos.map(x => x.name)));
  if (Array.isArray(v)) others = v.filter((x: any) => !all.has(x.name) && !x.example).map((x: any) => ({ name: x.name, title: x.title, state: "", branch: "" })); renew(); paint(); changed();
  await Promise.all(L.map(async s => { if (typeof s.proposals === "number") { news.set(s.name, s.proposals); return; } const p = (await get(`/flow/project?name=${encodeURIComponent(s.name)}`))?.project; news.set(s.name, (p?.proposals ?? []).filter((x: any) => x.state === "new").length); })); if (n === asked) paint();
}
/** the dot of a video follows its run without asking the server again */
export function run(name: string, r: Run) {
  const v = videoOf(name); if (!v) return; const k = runs.get(name); if (k) k.run = r; const S = Object.values(r.steps), stops = S.some(s => s.state === "failed") || Object.values(r.resources).some(x => x.state === "approval" || x.state === "give") || !!r.hold || S.some(s => s.state === "waits" && s.waits?.for === "question");
  const now = r.state === "new" || r.state === "parked" ? r.state : stops ? "waits" : r.state === "running" ? "working" : r.state; if (now !== v.state) { v.state = now; paint(); } else if (k) refresh();
}
/** where the owner is: that line is lit, its skill is open */
export function at(skill: string, video: string) { here = { skill, video }; if (skill) open.add(skill); paint(); if (!skill && !video) { if (inside()?.trash) void look(); drawTools(); } }
function keep() { sessionStorage.setItem("open", JSON.stringify([...open])); }

/** a new video of a skill: its title, then it opens */
export async function newVideo(skill: string, branch = "main") {
  if (!await folder.ready(post)) return;
  const n = Math.max(0, ...videosOf(skill).map(v => Number(/^Video (\d+)$/.exec(v.title)?.[1] ?? 0))) + 1, title = await question("New video", "", "Make", "Title", `Video ${n}`); if (!title) return;
  const a = await post("flow/video/new", { skill, branch, title }); if (a?.video) { await load(); go("video", a.video); }
}
export async function newSkill() { const n = await question("New project", "", "Make", "Name"); if (!n) return; const a = await post("flow/skill/new", { name: n }); if (a) { await load(); go("skill", a.name ?? n); } }
function things(v: Listed, from: HTMLElement) {
  menu(from, 230, box => box.append(choice({ label: "Rename...", run: async () => { const t = await question("Rename", "", "Rename", "Title", v.title); if (t && t !== v.title && await post("rename", { name: v.name, title: t })) void load(); } }),
    choice({ label: "Move to the trash", run: () => void toTrash("video", v.name, v.title) })));
}
function lineOf(v: Listed, branch: string) {
  const b = make("button", `row vid${here.video === v.name ? " on" : ""}`); b.dataset.video = v.name; b.append(make("span", `state ${v.state || "none"}`), make("span", "cut", v.title)); if (branch) b.append(make("small", "cut", branch));
  b.title = SAYS[v.state] ?? ""; b.onclick = () => go("video", v.name); b.oncontextmenu = e => { e.preventDefault(); things(v, b); }; return b;
}
function group(name: string, videos: Listed[], skill: Row | null) {
  const key = skill ? name : "", r = make("div", `row${skill && here.skill === name && !here.video ? " on" : ""}`), ar = make("button", `ar${open.has(key) ? " open" : ""}`), t = make("button", "name cut", name), out: HTMLElement[] = [r]; if (skill) { r.dataset.skill = name; r.title = skill.problem ?? ""; }
  const flip = () => { if (open.has(key)) open.delete(key); else open.add(key); keep(); paint(); }; ar.setAttribute("aria-label", `Videos of ${name}`); ar.setAttribute("aria-expanded", String(open.has(key))); ar.onclick = flip; t.onclick = () => { if (skill) go("skill", name); else flip(); };
  r.append(ar, t, make("small", "cnt", String(videos.length))); if (skill) { const p = make("button", "plus", "+"); p.title = "New video"; p.setAttribute("aria-label", `New video of ${name}`); p.onclick = () => void newVideo(name); r.append(p); }
  if (open.has(key)) out.push(...videos.map(v => lineOf(v, v.branch && v.branch !== "main" ? v.branch : ""))); return out;
}
// ---------- the home page ----------
const LOOSE = "Without a project", shown = new Set<string>((() => { try { return JSON.parse(localStorage.getItem("shown") || "[]"); } catch { return []; } })());      // the projects that stand open there
function project(name: string, videos: Listed[], skill: Row | null) {
  const key = skill ? name : "", on = shown.has(key), r = make("div", "proj"), ar = make("button", `ar${on ? " open" : ""}`), t = make("button", "name cut", name), n = videos.filter(v => v.state === "waits" || v.state === "failed").length, w = make("span", "waits"), side = make("span", "pstat"), c = skill ? news.get(name) ?? 0 : 0, out: HTMLElement[] = [r]; r.dataset.project = key;
  const flip = () => { if (on) shown.delete(key); else shown.add(key); localStorage.setItem("shown", JSON.stringify([...shown])); paint(); [...document.querySelectorAll<HTMLElement>("#projects .proj")].find(p => p.dataset.project === key)?.querySelector<HTMLElement>(".ar")?.focus(); };
  ar.setAttribute("aria-label", `Videos of ${name}`); ar.setAttribute("aria-expanded", String(on)); r.onclick = flip; if (skill) r.oncontextmenu = e => { e.preventDefault(); doing(name, t); }; if (n) w.append(make("span", "state waits"), `${n} ${n === 1 ? "waits" : "wait"} for you`); if (n) side.append(w); if (c) { const b = make("button", "props", `${c} ${c === 1 ? "proposal" : "proposals"}`); b.onclick = e => { e.stopPropagation(); wish.learner = name; go("skill", name); }; side.append(b); }
  r.append(ar, t, make("span", "cnt", `${videos.length} ${videos.length === 1 ? "video" : "videos"}`), skill?.problem ? make("span", "wrong cut", skill.problem) : side); if (!on) return out;
  if (skill) { const d = make("div", "pdo"), a = make("button", "", "Open the skill"), b = make("button", "", "New video"); a.onclick = () => go("skill", name); b.onclick = () => void newVideo(name); d.append(a, b); if (skill.outside) d.append(trustButton(name)); out.push(d); }
  for (const v of videos) { const b = make("button", "pvid"), s = make("span", "word", SAYS[v.state] ?? ""); b.dataset.video = v.name; b.append(make("span", `state ${v.state || "none"}`), make("span", "cut", v.title), make("span", "cut faint", v.branch && v.branch !== "main" ? v.branch : ""), s); b.onclick = () => go("video", v.name); b.oncontextmenu = e => { e.preventDefault(); things(v, b); }; out.push(b); } return out;
}
/** the menu of a project (right click) */
function doing(name: string, from: HTMLElement) {
  menu(from, 230, box => box.append(choice({ label: "Open the skill", run: () => go("skill", name) }), choice({ label: "New video", run: () => void newVideo(name) }), choice({ label: "Rename...", run: async () => {
    const to = await question("Rename", "", "Rename", "Name", name); if (!to || to === name) return; const was = inside()?.project === name; const a = await post("flow/skill", { name, branch: "main", ops: [{ op: "rename", to }] }); if (!a) return; if (!a.ok) { tell(a.why ?? "Not renamed"); return; }
    for (const [S, k] of [[shown, "shown"], [open, ""]] as [Set<string>, string][]) if (S.delete(name)) { S.add(to); if (k) localStorage.setItem(k, JSON.stringify([...S])); else keep(); } const row = L.find(x => x.name === name); if (row) row.name = to; if (was && (inside()?.project === name || location.hash === "#home")) location.replace(address(to));      // the news of it can be here before the answer: then the page has already stepped back to the projects
    void load(); } }),
    choice({ label: "Export...", run: () => void give(name) }), choice({ label: "Move to the trash", run: () => void toTrash("project", name, name) })));
}
/** what is open on the home page beside the projects themselves: a project (of the pictures; "" = the videos without one) or the trash */
const address = (project: string) => `#home/${encodeURIComponent(project)}`, TRASH = "#home//trash";
function inside(): { project?: string; trash?: boolean } | null { const h = location.hash; if (h === TRASH) return { trash: true }; if (!h.startsWith("#home/") || view !== "pictures") return null; try { return { project: decodeURIComponent(h.slice(6)) }; } catch { return null; } }
let view: "pictures" | "rows" = localStorage.getItem("projects_view") === "rows" ? "rows" : "pictures";
function see(v: typeof view) {
  if (v === view) return; const p = inside()?.project; view = v; localStorage.setItem("projects_view", v); if (p !== undefined) { shown.add(p); localStorage.setItem("shown", JSON.stringify([...shown])); }
  if (location.hash !== "#home") location.hash = "home"; else { paint(); drawTools(); }
}
/** the controls beside the title */
function drawTools() {
  const box = document.getElementById("tools")!, segs = make("div", "views"), had = (document.activeElement as HTMLElement | null)?.dataset?.tool, b = (id: string, t: string, f: (b: HTMLButtonElement) => void, to: HTMLElement = box) => { const x = make("button", to === box ? "quiet" : "", t) as HTMLButtonElement; x.dataset.tool = id; x.onclick = () => f(x); to.append(x); return x; }; box.replaceChildren(segs); segs.setAttribute("role", "group"); segs.setAttribute("aria-label", "View");
  for (const [k, t] of [["pictures", "Pictures"], ["rows", "Rows"]] as [typeof view, string][]) { const x = b(k, t, () => see(k), segs); x.classList.toggle("on", view === k); x.setAttribute("aria-pressed", String(view === k)); }
  b("import", "Import...", x => void bring(x)); const p = inside()?.project;
  if (p !== "" && L.length) b("export", "Export...", x => { if (p) void give(p); else menu(x, 240, m => m.append(make("div", "caption", "Which project"), ...L.map(s => choice({ label: s.name, run: () => void give(s.name) })))); });
  const t = b("trash", "Trash", () => { location.hash = inside()?.trash ? "home" : TRASH; }); t.classList.toggle("on", !!inside()?.trash); t.setAttribute("aria-pressed", String(!!inside()?.trash)); if (had) box.querySelector<HTMLElement>(`[data-tool="${had}"]`)?.focus();
}
// ---------- a project to a file and back ----------
async function give(name: string) { const a = await post("desk/export", { project: name, pick: true }); if (a?.ok) tell(`Exported: ${a.name}${a.left_out?.length ? `\nNot in it: ${a.left_out.join(", ")}` : ""}`, ["Show", () => void post("reveal", { project_file: a.file })]); }
/** a project out of a file runs only after this one yes. What it would run is said by the server, and the yes holds for exactly that */
export async function trust(name: string) {
  const a = await post("desk/trust_look", { project: name }); if (!a?.ok || !await question(`Trust "${a.project}"?`, a.say, "Trust")) return false;
  const b = await post("desk/trust", { project: name, sign: a.sign }); await load(); return !!b?.ok;
}
const trustButton = (name: string) => { const b = make("button", "", "Trust...") as HTMLButtonElement; b.dataset.key = "trust"; b.onclick = e => { e.stopPropagation(); void trust(name); }; return b; };
async function bring(from: HTMLButtonElement) {
  from.disabled = true;
  try {
    // first only a look into the file: what comes in is somebody else's instructions, so nothing is taken in without his yes
    const f = await post("desk/import_look", { pick: true }); if (!f?.ok || !await question(`Import "${f.project}"?`, `${many(f.agents, "agent")}. Nothing of it runs until you trust it.`, "Import")) return;
    let a = await post("desk/import", { file: f.file }); while (a && !a.ok && a.exists) { const as = await question(a.why, "", "Import", "Name", a.as); a = as ? await post("desk/import", { file: a.file, as }) : null; }
    if (!a?.ok) return; await load(); if (view === "pictures") location.hash = address(a.project); else { shown.add(a.project); localStorage.setItem("shown", JSON.stringify([...shown])); if (location.hash !== "#home") location.hash = "home"; else paint(); }
    tell(`Imported: ${a.project}${a.lacks?.length ? `\nMissing on this PC: ${a.lacks.join(", ")}` : ""}`);
  } finally { from.disabled = false; drawToolsIfHome(); }
}
const atHome = () => !document.getElementById("homepage")!.hidden, drawToolsIfHome = () => { if (atHome()) drawTools(); };
// ---------- the trash ----------
type Thrown = { id: string; what: "video" | "project"; name: string; project: string; at: string; from: string; size: number; videos: number };
let thrown: Thrown[] | null | undefined;      // undefined: not asked yet, null: no answer
async function look() { const a = await get("/desk/trash"); thrown = Array.isArray(a?.items) ? a.items : null; if (inside()?.trash) paintHome(); }
async function toTrash(what: "video" | "project", id: string, title: string) {
  const n = what === "project" ? videosOf(id).length : 0; if (n && !await question(`Move "${title}" and its ${many(n, "video")} to the trash?`, "", "Move to the trash")) return;
  const a = await post("desk/trash", { do: "put", what, id: what === "video" ? id.replace(/^projects\//, "") : id }); if (!a?.ok) { void load(); return; }
  if (what === "video" ? here.video === id : here.skill === id) location.hash = what === "video" && here.skill ? `skill/${encodeURIComponent(here.skill)}` : ""; else if (what === "project" && inside()?.project === id) location.hash = "home";
  tell(`"${title}" is in the trash.`, ["Undo", () => void back(a.id)]); void load();
}
async function back(id: string) { const a = await post("desk/trash", { do: "restore", id }); await load(); return !!a?.ok; }
const many = (n: number, one: string) => `${n} ${one}${n === 1 ? "" : "s"}`, size = (n: number) => n >= 1e9 ? `${(n / 1e9).toFixed(1)} GB` : n >= 1e6 ? `${Math.round(n / 1e6)} MB` : `${Math.max(1, Math.round(n / 1e3))} KB`;
const when = (t: string) => { const d = new Date(t), n = Math.round((new Date().setHours(0, 0, 0, 0) - new Date(t).setHours(0, 0, 0, 0)) / 864e5), h = d.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" }); return n === 0 ? `Today ${h}` : n === 1 ? `Yesterday ${h}` : d.toLocaleDateString("en-GB", { day: "numeric", month: "short", ...(d.getFullYear() !== new Date().getFullYear() ? { year: "numeric" } : {}) }); };
function trash() {
  const head = make("div", "phead"); head.append(goBack(), make("h2", "", "Trash")); if (thrown === undefined) return [head]; if (!thrown?.length) return [head, make("p", "nothing", thrown ? "The trash is empty." : "The trash cannot be read.")];
  return [head, ...thrown.map(e => {
    const r = make("div", "gone"), a = make("button", "", "Restore") as HTMLButtonElement, b = make("button", "quiet", "Delete for good") as HTMLButtonElement, name = make("span", "cut", e.name), from = make("span", "cut soft", e.what === "video" ? e.project || LOOSE : many(e.videos, "video")); r.dataset.gone = e.id; name.title = e.name; from.title = e.from; a.dataset.key = `restore ${e.id}`; b.dataset.key = `delete ${e.id}`;
    a.onclick = async () => { a.disabled = b.disabled = true; if (await back(e.id)) tell(`"${e.name}" is back.`); else a.disabled = b.disabled = false; };
    b.onclick = async () => { if (!await question(`Delete "${e.name}" for good?`, e.what === "project" && e.videos ? `Its ${many(e.videos, "video")} ${e.videos === 1 ? "goes" : "go"} with it. This cannot be undone.` : "This cannot be undone.", "Delete for good")) return; if (await post("desk/trash", { do: "empty", id: e.id })) void look(); };
    r.append(make("span", "faint", e.what === "video" ? "Video" : "Project"), name, from, make("span", "soft", when(e.at)), make("span", "soft num", size(e.size)), a, b); return r;
  })];
}
// ---------- the pictures ----------
/** the runs of the videos where something goes on: for the thin lines of the tiles */
const runs = new Map<string, { skill: Skill; run: Run }>(), old = new Set<string>(), coming = new Set<string>(), LIVE = ["working", "waits", "failed", "stopped", "parked"];
/** a list that was asked for again: the runs too, and the pictures that were not there a minute ago */
function renew() { for (const k of runs.keys()) old.add(k); for (const [k, x] of pics) if (x.none && Date.now() - x.none > 6e4) pics.delete(k); if (inside()?.trash) void look(); }
async function follow(V: Listed[]) {
  const L = V.filter(v => LIVE.includes(v.state) && (!runs.has(v.name) || old.has(v.name)) && !coming.has(v.name)); if (!L.length) return; for (const v of L) coming.add(v.name);
  await Promise.all(L.map(async v => { const a = await get(`/flow/video?name=${encodeURIComponent(v.name)}`); old.delete(v.name); if (a?.skill && a.run) runs.set(v.name, { skill: a.skill, run: a.run }); })); refresh(); setTimeout(() => { for (const v of L) coming.delete(v.name); }, 2000);
}
/** the parts of the tiles that move while an agent works: only they are drawn again, so a click is never lost */
let moving: [HTMLElement, () => HTMLElement][] = [];
const moves = (f: () => HTMLElement) => { const e = f(); moving.push([e, f]); return e; };
function refresh() { moving = moving.filter(([e]) => e.isConnected).map(([e, f]) => { const n = f(); e.replaceWith(n); return [n, f]; }); }
/** the picture of a video, once it is known to be there */
const pics = new Map<string, { got: Promise<HTMLImageElement | null>; none: number }>();
function picture(v: Listed) {
  const u = `/cover?name=${encodeURIComponent(v.name)}&v=${v.state}`; let x = pics.get(u); if (x) return x.got; const i = new Image(); x = { none: 0, got: new Promise(f => { i.onload = () => f(i); i.onerror = () => { x!.none = Date.now(); f(null); }; }) }; pics.set(u, x); i.alt = ""; i.src = u; return x.got;
}
const count = (t: string) => { let h = 7; for (const c of t) h = (h * 31 + c.codePointAt(0)!) >>> 0; return h; };
/** the stand-in of a video without a picture: a flat scene in the greys of the app, the same kind for a whole project, a little other for each video. The subject stands in the middle, so it works tall and wide */
function drawn(project: string, video: string) {
  const n = count(video), k = n % 5, x = (n >> 3) % 60, R = (c: string, x: number, y: number, w: number, h: number, r = 0) => `<rect class="${c}" x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}"/>`, P = (c: string, d: string) => `<path class="${c}" d="${d}"/>`, C = (c: string, x: number, y: number, r: number) => `<circle class="${c}" cx="${x}" cy="${y}" r="${r}"/>`;
  const S = [() => C("s4", 90 + x * 3, 236 - k * 6, 26) + P("s1", `M0 330 L${90 + x} 246 L210 340 L${280 - x / 2} 280 L360 330 V640 H0z`) + P("s2", `M0 ${372 + k * 4} Q120 ${330 + x / 2} 240 380 T360 372 V640 H0z`) + P("s3", "M0 440 Q180 404 360 446 V640 H0z"),
    () => R("s1", 40, 150, 280, 210, 6) + R("s2", 60 + x, 176, 60, 158) + R("s2", 200 + x / 2, 176, 70, 158) + P("s3", "M96 640 V470 Q96 404 180 404 T264 470 V640z") + C("s4", 180, 326, 50),
    () => R("s1", 0, 400, 360, 240) + R("s2", 60 + x / 2, 300, 110, 110, 4) + R("s3", 176 + x / 2, 340 - k * 6, 90, 70 + k * 6, 4) + R("s4", 96 + x / 2, 226, 78, 70, 4) + R("s2", 0, 440, 360, 6),
    () => P("s1", "M0 0 H360 L240 210 H120z") + P("s1", "M0 640 H360 L240 400 H120z") + R("s2", 120, 210, 120, 190) + R("s3", 146 + (x % 20), 250, 62, 150) + R("s4", 24, 250 + x, 54, 40, 3) + R("s4", 288, 270 + k * 8, 46, 28, 3)][count(project) % 4]();
  const t = document.createElement("template"); t.innerHTML = `<svg viewBox="0 0 360 640" preserveAspectRatio="xMidYMid slice" aria-hidden="true">${S}</svg>`; return t.content.firstElementChild!;
}
function frame(cls: string, project: string, V: Listed[]) {
  const p = make("div", `pic ${cls}`); p.append(drawn(project, V[0]?.name ?? project)); void (async () => { for (const v of V.slice(0, 8)) { const i = await picture(v); if (i) { p.append(i.cloneNode()); return; } } })(); return p;
}
const share = (k: { skill: Skill; run: Run }) => { const S = Object.values(k.run.steps); return S.length ? S.reduce((n, s) => n + (s.state === "done" || s.state === "left" ? 1 : s.state === "working" ? s.progress : 0), 0) / S.length : 0; };
/** how much waits for him in one video */
const waitsIn = (v: Listed) => v.state !== "waits" && v.state !== "failed" ? 0 : Math.max(1, (k => k ? waiting(k.skill, k.run).length : 1)(runs.get(v.name)));
const badge = (V: Listed[]) => moves(() => { const n = V.reduce((n, v) => n + waitsIn(v), 0), b = make("span", "badge", n ? `${n} ${n === 1 ? "waits" : "wait"}` : ""); b.hidden = !n; return b; });
function strip(k: { skill: Skill; run: Run }) {
  const s = make("div", "agents"); for (const a of k.skill.agents) { const st = stateOf(k.run, a), i = make("i", `a-${st}`), S = a.steps.map((_, n) => k.run.steps[`${a.id}.${n}`]).filter(Boolean); i.title = a.name; if (st === "working") { const b = make("b"); b.style.width = `${Math.max(8, 100 * S.reduce((n, x) => n + (x.state === "done" ? 1 : x.state === "working" ? x.progress : 0), 0) / Math.max(1, S.length))}%`; i.append(b); } s.append(i); } return s;
}
const say = (v: Listed, k?: { skill: Skill; run: Run }) => (SAYS[v.state] ?? "") + (v.state === "working" && k ? ` ${Math.round(100 * share(k))}%` : "");
/** the button with the three dots; the right click opens the same */
function dots(t: HTMLElement, name: string, f: (from: HTMLElement) => void) { const b = make("button", "dots", "⋯"); b.setAttribute("aria-label", `More: ${name}`); b.dataset.key = `dots ${t.dataset.key}`; b.onclick = () => f(b); t.oncontextmenu = e => { e.preventDefault(); f(b); }; return b; }
function props(name: string) { const c = news.get(name) ?? 0; if (!c) return null; const b = make("button", "props", `${c} ${c === 1 ? "proposal" : "proposals"}`); b.onclick = () => { wish.learner = name; go("skill", name); }; return b; }
function tile(name: string, V: Listed[], skill: Row | null) {
  const t = make("div", "ptile big"), key = skill ? name : "", b = make("button", "open cut", name), foot = make("div", "foot"), top = make("div", "line1"), p = skill ? props(name) : null; t.dataset.project = key; t.dataset.key = `p ${key}`; b.dataset.key = `open p ${key}`; b.title = name; b.onclick = () => { location.hash = address(key); };
  top.append(b, make("span", "cnt", many(V.length, "video"))); foot.append(top);
  // the video that moves speaks for the project, then one that waits
  const lead = () => ["working", "waits", "failed", "parked", "stopped"].map(s => V.find(v => v.state === s)).find(v => v);
  if (skill?.problem) { const w = make("div", "now wrong cut", skill.problem); w.title = skill.problem; foot.append(w); } else foot.append(moves(() => { const v = lead(), k = v && runs.get(v.name), w = make("div", "now"); if (!v) return w; const at = k && v.state === "working" ? Object.values(k.run.steps).find(s => s.state === "working")?.now : ""; w.append(make("span", `state ${v.state}`), make("span", "cut", at || `${v.title}: ${SAYS[v.state]}`)); return w; }));
  foot.append(moves(() => { const v = lead(), k = v && runs.get(v.name); return k ? strip(k) : make("div", "agents"); })); const c = frame("wide", name, V); c.append(badge(V)); t.append(make("i", "behind"), c, foot); if (p) c.append(p); if (skill) t.append(dots(t, name, from => doing(name, from))); return t;
}
function small(v: Listed, project: string) {
  const t = make("div", "ptile vid"), b = make("button", "open", v.title), c = frame("tall", project, [v]); t.dataset.video = v.name; t.dataset.key = `v ${v.name}`; b.dataset.key = `open v ${v.name}`; b.title = v.title; b.onclick = () => go("video", v.name);
  c.append(badge([v]), moves(() => { const k = runs.get(v.name), i = make("i", "far"); i.hidden = v.state !== "working"; i.style.width = `${k ? 100 * share(k) : 0}%`; return i; }));
  t.append(c, b, moves(() => { const w = make("div", "now"); if (v.state) w.append(make("span", `state ${v.state}`), make("span", "word cut", say(v, runs.get(v.name)))); return w; })); if (v.branch && v.branch !== "main") t.append(make("div", "branch cut", v.branch)); t.append(dots(t, v.title, from => things(v, from))); return t;
}
function goBack() { const b = make("button", "quiet back", "‹"); b.setAttribute("aria-label", "Projects"); b.title = "Projects"; b.dataset.key = "back"; b.onclick = () => { location.hash = "home"; }; return b; }
function within(name: string, V: Listed[], skill: Row | null) {
  const h = make("div", "phead"), g = make("div", "tiles videos"); h.dataset.key = `p ${name}`; h.append(goBack(), make("h2", "cut", skill ? name : LOOSE), make("span", "cnt", many(V.length, "video"))); if (skill?.problem) h.append(make("span", "wrong cut", skill.problem)); else if (skill?.outside) h.append(make("span", "wrong cut", "Not trusted yet"), trustButton(name));
  if (skill) { const p = props(name), a = make("button", "", "Open the skill"), b = make("button", "main", "New video"); if (p) h.append(p); a.dataset.key = "skill"; b.dataset.key = "new"; a.onclick = () => go("skill", name); b.onclick = () => void newVideo(name); h.append(make("span", "sp"), a, b, dots(h, name, from => doing(name, from))); }
  g.append(...V.map(v => small(v, name || LOOSE))); return [h, V.length ? g : make("p", "nothing", "No video yet.")];
}
let stood = "";      // what the page showed last: the same thing keeps its place, another begins at the top
function paintHome() {
  const home = document.getElementById("projects")!, top = home.scrollTop, on = document.activeElement as HTMLElement | null, key = on && home.contains(on) ? on.dataset.key : "", i = inside(); let s = i?.project ? L.find(x => x.name === i.project) ?? null : null, now = `${view} ${location.hash}`; moving = [];
  if (i?.project && !s && L.length) { window.history.replaceState(null, "", "#home"); now = "pictures #home"; if (atHome()) drawTools(); }      // it was renamed, or is gone
  if (i?.trash) home.replaceChildren(...trash()); else if (view === "rows") home.replaceChildren(...L.flatMap(s => project(s.name, s.videos, s)), ...(others.length ? project(LOOSE, others, null) : []));
  else if (s || i?.project === "") home.replaceChildren(...within(s?.name ?? "", s?.videos ?? others, s));
  else { const g = make("div", "tiles"); g.append(...L.map(s => tile(s.name, s.videos, s)), ...(others.length ? [tile(LOOSE, others, null)] : [])); home.replaceChildren(...(g.childElementCount || !asked ? [g] : [make("p", "nothing", "No project yet.")])); }
  home.scrollTop = now === stood ? top : 0; stood = now; if (key) [...home.querySelectorAll<HTMLElement>("[data-key]")].find(e => e.dataset.key === key)?.focus({ preventScroll: true });
  if (view === "pictures" && !i?.trash && atHome()) void follow(s ? s.videos : L.flatMap(s => s.videos));
}
const STYLE = `
.views { display: flex; gap: 2px; padding: 2px; border: 1px solid var(--line); border-radius: 8px; margin-right: 4px; } .placed #top .views button { height: 22px; border-color: transparent; background: none; color: var(--soft); } .placed #top .views button.on { background: var(--lift); color: var(--text); }
#projects .soft, #projects .cnt, #projects .now, #projects .nothing { color: var(--soft); } #projects .nothing { margin: 10px 6px; } #projects .wrong { color: var(--bad); }
#projects .tiles { display: grid; grid-template-columns: repeat(auto-fill, minmax(290px, 1fr)); gap: 26px 18px; padding: 12px 6px 10px; } #projects .tiles.videos { grid-template-columns: repeat(auto-fill, minmax(172px, 1fr)); gap: 20px 14px; padding-top: 8px; }
.ptile { position: relative; min-width: 0; } .ptile .open { border: 0; background: none !important; padding: 0; text-align: left; font-weight: 600; outline: 0; } .ptile .open::after { content: ""; position: absolute; inset: 0; border-radius: 12px; z-index: 1; } .ptile .open:focus-visible::after { outline: 2px solid var(--clay); outline-offset: 2px; }
.ptile.big { padding: 0; color: inherit; background: var(--card); border: 1px solid var(--line2); border-radius: 12px; } .ptile.big:hover { border-color: var(--line3); background: var(--lift); } .ptile .behind { position: absolute; left: 14px; right: 14px; top: -7px; height: 14px; background: var(--lift); border: 1px solid var(--line2); border-radius: 9px 9px 0 0; z-index: -1; } #projects .tiles { isolation: isolate; }
.pic { position: relative; overflow: hidden; background: var(--side); } .pic.wide { aspect-ratio: 16 / 9; border-radius: 11px 11px 0 0; } .pic.tall { aspect-ratio: 9 / 16; border-radius: 10px; margin-bottom: 8px; box-shadow: 0 0 0 1px var(--line); } .ptile.vid:hover .pic { box-shadow: 0 0 0 1px var(--line3); } .pic svg, .pic img { position: absolute; inset: 0; width: 100%; height: 100%; stroke: none; } .pic img { object-fit: cover; }
.pic .s1 { fill: color-mix(in srgb, var(--lift) 70%, var(--side)); } .pic .s2 { fill: var(--lift); } .pic .s3 { fill: var(--line2); } .pic .s4 { fill: color-mix(in srgb, var(--clay) 26%, var(--line2)); }
.ptile .badge { z-index: 1; position: absolute; right: 8px; top: 8px; padding: 2px 9px; border-radius: 10px; background: var(--warn); color: #15171a; font-size: 12px; font-weight: 600; } .ptile .far { z-index: 1; position: absolute; left: 0; bottom: 0; height: 3px; background: var(--clay); }
#projects .props { flex: none; padding: 1px 9px; border-radius: 10px; font-size: 12px; } .ptile .props { position: absolute; left: 8px; top: 8px; z-index: 2; }
.ptile .foot { padding: 10px 12px 12px; } .ptile .line1 { display: flex; align-items: baseline; gap: 10px; } .ptile .line1 .open { flex: 1; font-size: 15px; } .ptile .line1 .cnt { flex: none; font-size: 12.5px; } .ptile .now { display: flex; align-items: center; gap: 7px; height: 20px; font-size: 12.5px; } .ptile.big .now { margin-top: 2px; padding-right: 30px; }
.ptile.vid .open { display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 2; overflow: hidden; line-height: 1.3; margin-bottom: 2px; } .ptile .branch { color: var(--faint); font-size: 12px; } .ptile .now:has(.state.waits) .word { color: var(--warn); } .ptile .now:has(.state.working) .word { color: var(--clay); }
.agents { display: flex; gap: 3px; height: 3px; margin-top: 7px; } .agents i { flex: 1; min-width: 2px; border-radius: 2px; background: var(--line2); overflow: hidden; } .agents b { display: block; height: 100%; background: var(--clay); } .agents .a-done { background: var(--good); } .agents .a-ask, .agents .a-asked, .agents .a-held { background: var(--warn); } .agents .a-failed { background: var(--red); } .agents .a-left { background: var(--line3); } .agents .a-check { background: var(--blue); }
#projects .dots { display: grid; place-items: center; font-size: 16px; padding: 0; width: 26px; height: 22px; line-height: 1; } .ptile .dots { position: absolute; z-index: 2; right: 8px; opacity: 0; } .ptile.big .dots { bottom: 20px; } .ptile.vid .dots { right: 0; bottom: 0; } .ptile:hover .dots, .ptile .dots:focus-visible, .ptile .dots[aria-expanded=true] { opacity: 1; }
.phead { display: flex; align-items: center; gap: 10px; min-height: 32px; padding: 0 6px 8px 0; } .phead h2 { margin: 0; font-size: 15px; font-weight: 600; } .phead .back { font-size: 20px; line-height: 1; padding: 0 9px 3px; height: 28px; } .phead button { border-radius: 6px; } #projects .phead .dots { height: 28px; }
.gone { display: grid; grid-template-columns: 60px minmax(0, 320px) minmax(0, 200px) 130px 70px auto auto; justify-content: start; align-items: center; gap: 0 12px; height: 38px; padding: 0 8px; border-radius: 6px; } .gone:hover { background: var(--lift); } .gone .num { text-align: right; font-variant-numeric: tabular-nums; } .gone button { padding: 2px 10px; border-radius: 6px; font-size: 12.5px; }
`;
function paint() { paintHome(); for (const host of document.querySelectorAll<HTMLElement>("#rows, #list")) { const top = host.scrollTop; host.replaceChildren(...L.flatMap(s => group(s.name, s.videos, s)), ...(others.length ? group(LOOSE, others, null) : [])); host.scrollTop = top; } }
export function start(p: Post, onChange: () => void, note: Tell) { post = p; changed = onChange; tell = note; const st = make("style"); st.id = "list-style"; st.textContent = STYLE; document.head.append(st); }
