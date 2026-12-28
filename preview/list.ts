// The projects (a project is a skill), each with its videos collapsed inside it: the home page, and the short list that is the column of a
// skill's page and the drop-down of a video's page. The home page is rows, like folders: a project opens in place and
// shows its videos. Its tools: import, export, the trash (at #home//trash).
import { make, menu, choice, question } from "./menu.js";
import * as folder from "./folder.js";
import type { Run } from "./graph.js";

type Post = (what: string, body: object) => Promise<any | null>;
type Tell = (t: string, ...does: [string, () => void][]) => void;
export type Listed = { name: string; title: string; state: string; branch: string; waits: number };
type Row = { name: string; branches: string[]; videos: Listed[]; problem?: string; proposals?: number; outside?: boolean };
export const SAYS: Record<string, string> = { new: "not started", working: "working", waits: "waits for you", stopped: "stopped", failed: "stopped by a problem", finished: "finished", parked: "resting" };      // the words of engine/standing.py
let post: Post, L: Row[] = [], others: Listed[] = [], here = { skill: "", video: "" }, asked = 0, changed: () => void = () => {}, tell: Tell = () => {};
const room = new Map<string, number>();      // how much of the disk each project takes
const news = new Map<string, number>();      // how many new proposals the learner of a project has
const open = new Set<string>(JSON.parse(sessionStorage.getItem("open") || "[]"));
export const skills = () => L;
export const videosOf = (skill: string) => L.find(s => s.name === skill)?.videos ?? [];
export const videoOf = (name: string) => all().find(v => v.name === name);
/** every video, those without a project too */
export const all = () => [...L.flatMap(s => s.videos), ...others];
export const go = (kind: "skill" | "video", name: string) => { location.hash = `${kind}/${encodeURIComponent(name)}`; };

export const files = (name: string) => { location.hash = `files/${encodeURIComponent(name)}`; };
const get = async (u: string) => { try { const r = await fetch(u); return r.ok ? await r.json() : null; } catch { return null; } };
export async function load() {
  const n = ++asked, [a, v] = await Promise.all([get("/flow/skills"), get("/videos")]); if (n !== asked) return;
  if (a?.skills) L = a.skills; const all = new Set(L.flatMap(s => s.videos.map(x => x.name)));
  if (Array.isArray(v)) others = v.filter((x: any) => !all.has(x.name) && !x.example).map((x: any) => ({ name: x.name, title: x.title, state: "", branch: "", waits: 0 })); if (inside()) void look(); paint(); changed(); void get("/flow/room").then(r => { if (!r?.room) return; room.clear(); for (const [k, x] of Object.entries(r.room)) room.set(k, x as number); if (atHome()) paintHome(); });
  await Promise.all(L.map(async s => { if (typeof s.proposals === "number") { news.set(s.name, s.proposals); return; } const p = (await get(`/flow/project?name=${encodeURIComponent(s.name)}`))?.project; news.set(s.name, (p?.proposals ?? []).filter((x: any) => x.state === "new").length); })); if (n === asked) paint();
}
/** the dot of a video follows its run without asking the server again */
export function run(name: string, r: Run) {
  const v = videoOf(name); if (!v) return;
  const { state, waits } = r.now; if (state !== v.state || waits.length !== v.waits) { v.state = state; v.waits = waits.length; paint(); }
}
/** where the owner is: that line is lit, its skill is open */
export function at(skill: string, video: string) { here = { skill, video }; if (skill) open.add(skill); paint(); if (!skill && !video) { if (inside()) void look(); drawTools(); } }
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
  const key = skill ? name : "", on = shown.has(key), r = make("div", "proj"), ar = make("button", `ar${on ? " open" : ""}`), t = make("button", "name cut", name), n = videos.reduce((n, v) => n + v.waits, 0), w = make("span", "waits"), side = make("span", "pstat"), c = skill ? news.get(name) ?? 0 : 0, out: HTMLElement[] = [r]; r.dataset.project = key;
  const flip = () => { if (on) shown.delete(key); else shown.add(key); localStorage.setItem("shown", JSON.stringify([...shown])); paint(); [...document.querySelectorAll<HTMLElement>("#projects .proj")].find(p => p.dataset.project === key)?.querySelector<HTMLElement>(".ar")?.focus(); };
  ar.setAttribute("aria-label", `Videos of ${name}`); ar.setAttribute("aria-expanded", String(on)); r.onclick = flip; if (skill) r.oncontextmenu = e => { e.preventDefault(); doing(name, t); }; if (n) w.append(make("span", "state waits"), `${n} ${n === 1 ? "waits" : "wait"} for you`); if (n) side.append(w)
  r.append(ar, t, make("span", "cnt", `${videos.length} ${videos.length === 1 ? "video" : "videos"}`), make("span", "cnt", skill && room.get(name) ? size(room.get(name)!) : ""), skill?.problem ? make("span", "wrong cut", skill.problem) : side); if (!on) return out;
  if (skill) { const d = make("div", "pdo"), a = make("button", "", "Open the project"), b = make("button", "", "New video"), f = make("button", "", "Files"); a.onclick = () => go("skill", name); b.onclick = () => void newVideo(name); f.onclick = () => files(name); d.append(a, b, f); if (skill.outside) d.append(trustButton(name)); out.push(d); }
  for (const v of videos) { const b = make("button", "pvid"), s = make("span", "word", SAYS[v.state] ?? ""); b.dataset.video = v.name; b.append(make("span", `state ${v.state || "none"}`), make("span", "cut", v.title), make("span", "cut faint", v.branch && v.branch !== "main" ? v.branch : ""), s); b.onclick = () => go("video", v.name); b.oncontextmenu = e => { e.preventDefault(); things(v, b); }; out.push(b); } return out;
}
/** the menu of a project (right click) */
function doing(name: string, from: HTMLElement) {
  menu(from, 230, box => box.append(choice({ label: "Open the project", run: () => go("skill", name) }), choice({ label: "New video", run: () => void newVideo(name) }), choice({ label: "Files", run: () => files(name) }), choice({ label: "Rename...", run: async () => {
    const to = await question("Rename", "", "Rename", "Name", name); if (!to || to === name) return; const a = await post("flow/skill", { name, branch: "main", ops: [{ op: "rename", to }] }); if (!a) return; if (!a.ok) { tell(a.why ?? "Not renamed"); return; }
    for (const [S, k] of [[shown, "shown"], [open, ""]] as [Set<string>, string][]) if (S.delete(name)) { S.add(to); if (k) localStorage.setItem(k, JSON.stringify([...S])); else keep(); } const row = L.find(x => x.name === name); if (row) row.name = to;
    void load(); } }),
    choice({ label: "Export...", run: () => void give(name) }), choice({ label: "Move to the trash", run: () => void toTrash("project", name, name) })));
}
/** the trash is open on the home page instead of the projects */
const TRASH = "#home//trash", inside = () => location.hash === TRASH;
function unfold(name: string) { shown.add(name); localStorage.setItem("shown", JSON.stringify([...shown])); if (location.hash !== "#home") location.hash = "home"; else paint(); }
/** the controls beside the title */
function drawTools() {
  const box = document.getElementById("tools")!, had = (document.activeElement as HTMLElement | null)?.dataset?.tool, b = (id: string, t: string, f: (b: HTMLButtonElement) => void) => { const x = make("button", "quiet", t) as HTMLButtonElement; x.dataset.tool = id; x.onclick = () => f(x); box.append(x); return x; }; box.replaceChildren();
  b("import", "Import...", x => void bring(x));
  if (L.length) b("export", "Export...", x => { menu(x, 240, m => m.append(make("div", "caption", "Which project"), ...L.map(s => choice({ label: s.name, run: () => void give(s.name) })))); });
  const t = b("trash", "Trash", () => { location.hash = inside() ? "home" : TRASH; }); t.classList.toggle("on", inside()); t.setAttribute("aria-pressed", String(inside())); if (had) box.querySelector<HTMLElement>(`[data-tool="${had}"]`)?.focus();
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
    if (!a?.ok) return; await load(); unfold(a.project);
    tell(`Imported: ${a.project}${a.lacks?.length ? `\nMissing on this PC: ${a.lacks.join(", ")}` : ""}`);
  } finally { from.disabled = false; drawToolsIfHome(); }
}
const atHome = () => !document.getElementById("homepage")!.hidden, drawToolsIfHome = () => { if (atHome()) drawTools(); };
// ---------- the trash ----------
const THING: Record<string, string> = { video: "Video", project: "Project", recording: "Recording", material: "Material", reference: "Reference" };
type Thrown = { id: string; what: string; name: string; project: string; at: string; from: string; size: number; videos: number };
let thrown: Thrown[] | null | undefined;      // undefined: not asked yet, null: no answer
async function look() { const a = await get("/desk/trash"); thrown = Array.isArray(a?.items) ? a.items : null; if (inside()) paintHome(); }
async function toTrash(what: "video" | "project", id: string, title: string) {
  const n = what === "project" ? videosOf(id).length : 0; if (n && !await question(`Move "${title}" and its ${many(n, "video")} to the trash?`, "", "Move to the trash")) return;
  const a = await post("desk/trash", { do: "put", what, id: what === "video" ? id.replace(/^projects\//, "") : id }); if (!a?.ok) { void load(); return; }
  if (what === "video" ? here.video === id : here.skill === id) location.hash = what === "video" && here.skill ? `skill/${encodeURIComponent(here.skill)}` : "";
  tell(`"${title}" is in the trash.`, ["Undo", () => void back(a.id)]); void load();
}
async function back(id: string) { const a = await post("desk/trash", { do: "restore", id }); await load(); return !!a?.ok; }
const many = (n: number, one: string) => `${n} ${one}${n === 1 ? "" : "s"}`, size = (n: number) => n >= 1e9 ? `${(n / 1e9).toFixed(1)} GB` : n >= 1e6 ? `${Math.round(n / 1e6)} MB` : `${Math.max(1, Math.round(n / 1e3))} KB`;
const when = (t: string) => { const d = new Date(t), n = Math.round((new Date().setHours(0, 0, 0, 0) - new Date(t).setHours(0, 0, 0, 0)) / 864e5), h = d.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" }); return n === 0 ? `Today ${h}` : n === 1 ? `Yesterday ${h}` : d.toLocaleDateString("en-GB", { day: "numeric", month: "short", ...(d.getFullYear() !== new Date().getFullYear() ? { year: "numeric" } : {}) }); };
function trash() {
  const head = make("div", "phead"); head.append(goBack(), make("h2", "", "Trash")); if (thrown === undefined) return [head]; if (!thrown?.length) return [head, make("p", "nothing", thrown ? "The trash is empty." : "The trash cannot be read.")];
  return [head, ...thrown.map(e => {
    const r = make("div", "gone"), a = make("button", "", "Restore") as HTMLButtonElement, b = make("button", "quiet", "Delete for good") as HTMLButtonElement, name = make("span", "cut", e.name), from = make("span", "cut soft", e.what === "project" ? many(e.videos, "video") : e.project || LOOSE); r.dataset.gone = e.id; name.title = e.name; from.title = e.from; a.dataset.key = `restore ${e.id}`; b.dataset.key = `delete ${e.id}`;
    a.onclick = async () => { a.disabled = b.disabled = true; if (await back(e.id)) tell(`"${e.name}" is back.`); else a.disabled = b.disabled = false; };
    b.onclick = async () => { if (!await question(`Delete "${e.name}" for good?`, e.what === "project" && e.videos ? `Its ${many(e.videos, "video")} ${e.videos === 1 ? "goes" : "go"} with it. This cannot be undone.` : "This cannot be undone.", "Delete for good")) return; if (await post("desk/trash", { do: "empty", id: e.id })) void look(); };
    r.append(make("span", "faint", THING[e.what] ?? ""), name, from, make("span", "soft", when(e.at)), make("span", "soft num", size(e.size)), a, b); return r;
  })];
}
function goBack() { const b = make("button", "quiet back", "‹"); b.setAttribute("aria-label", "Projects"); b.title = "Projects"; b.dataset.key = "back"; b.onclick = () => { location.hash = "home"; }; return b; }
let stood = "";      // what the page showed last: the same thing keeps its place, another begins at the top
function paintHome() {
  const home = document.getElementById("projects")!, top = home.scrollTop, on = document.activeElement as HTMLElement | null, key = on && home.contains(on) ? on.dataset.key : "", now = location.hash;
  if (inside()) home.replaceChildren(...trash());
  else { const R = [...L.flatMap(s => project(s.name, s.videos, s)), ...(others.length ? project(LOOSE, others, null) : [])]; home.replaceChildren(...(R.length || !asked ? R : [make("p", "nothing", "No project yet.")])); }
  home.scrollTop = now === stood ? top : 0; stood = now; if (key) [...home.querySelectorAll<HTMLElement>("[data-key]")].find(e => e.dataset.key === key)?.focus({ preventScroll: true });
}
const STYLE = `
#projects .soft, #projects .cnt, #projects .nothing { color: var(--soft); } #projects .nothing { margin: 10px 6px; } #projects .wrong { color: var(--bad); }
#projects .props { flex: none; padding: 1px 9px; border-radius: 10px; font-size: 12px; }
.phead { display: flex; align-items: center; gap: 10px; min-height: 32px; padding: 0 6px 8px 0; } .phead h2 { margin: 0; font-size: 15px; font-weight: 600; } .phead .back { font-size: 20px; line-height: 1; padding: 0 9px 3px; height: 28px; } .phead button { border-radius: 6px; }
.gone { display: grid; grid-template-columns: 74px minmax(0, 320px) minmax(0, 200px) 130px 70px auto auto; justify-content: start; align-items: center; gap: 0 12px; height: 38px; padding: 0 8px; border-radius: 6px; } .gone:hover { background: var(--lift); } .gone .num { text-align: right; font-variant-numeric: tabular-nums; } .gone button { padding: 2px 10px; border-radius: 6px; font-size: 12.5px; }
`;
function paint() { paintHome(); for (const host of document.querySelectorAll<HTMLElement>("#rows, #list")) { const top = host.scrollTop; host.replaceChildren(...L.flatMap(s => group(s.name, s.videos, s)), ...(others.length ? group(LOOSE, others, null) : [])); host.scrollTop = top; } }
export function start(p: Post, onChange: () => void, note: Tell) { post = p; changed = onChange; tell = note; const st = make("style"); st.id = "list-style"; st.textContent = STYLE; document.head.append(st); }
