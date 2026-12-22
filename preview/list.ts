// The projects (a project is a skill), each with its videos collapsed inside it: the home page, and the short list that is the column of a
// skill's page and the drop-down of a video's page.
import { make, menu, choice, question } from "./menu.js";
import type { Run } from "./graph.js";

type Post = (what: string, body: object) => Promise<any | null>;
export type Listed = { name: string; title: string; state: string; branch: string };
type Row = { name: string; branches: string[]; videos: Listed[]; problem?: string; proposals?: number };
export const SAYS: Record<string, string> = { new: "not started", working: "working", waits: "waits for you", stopped: "stopped", failed: "stopped by a problem", finished: "finished", parked: "parked" };
let post: Post, L: Row[] = [], others: Listed[] = [], here = { skill: "", video: "" }, asked = 0, changed: () => void = () => {}, tell: (t: string) => void = () => {};
const news = new Map<string, number>();      // how many new proposals the learner of a project has
/** the page of a skill opens on its learner when it is come to from the count of its proposals */
export const wish = { learner: "" };
const open = new Set<string>(JSON.parse(sessionStorage.getItem("open") || "[]"));
export const skills = () => L;
export const videosOf = (skill: string) => L.find(s => s.name === skill)?.videos ?? [];
export const videoOf = (name: string) => [...L.flatMap(s => s.videos), ...others].find(v => v.name === name);
export const go = (kind: "skill" | "video", name: string) => { location.hash = `${kind}/${encodeURIComponent(name)}`; };

export async function load() {
  const n = ++asked, get = async (u: string) => { try { const r = await fetch(u); return r.ok ? await r.json() : null; } catch { return null; } }, [a, v] = await Promise.all([get("/flow/skills"), get("/videos")]); if (n !== asked) return;
  if (a?.skills) L = a.skills; const all = new Set(L.flatMap(s => s.videos.map(x => x.name)));
  if (Array.isArray(v)) others = v.filter((x: any) => !all.has(x.name) && !x.example).map((x: any) => ({ name: x.name, title: x.title, state: "", branch: "" })); paint(); changed();
  await Promise.all(L.map(async s => { if (typeof s.proposals === "number") { news.set(s.name, s.proposals); return; } const p = (await get(`/flow/project?name=${encodeURIComponent(s.name)}`))?.project; news.set(s.name, (p?.proposals ?? []).filter((x: any) => x.state === "new").length); })); if (n === asked) paint();
}
/** the dot of a video follows its run without asking the server again */
export function run(name: string, r: Run) {
  const v = videoOf(name); if (!v) return; const S = Object.values(r.steps), stops = S.some(s => s.state === "failed") || Object.values(r.resources).some(x => x.state === "approval" || x.state === "give") || !!r.hold || S.some(s => s.state === "waits" && s.waits?.for === "question");
  const now = r.state === "new" || r.state === "parked" ? r.state : stops ? "waits" : r.state === "running" ? "working" : r.state; if (now !== v.state) { v.state = now; paint(); }
}
/** where the owner is: that line is lit, its skill is open */
export function at(skill: string, video: string) { here = { skill, video }; if (skill) open.add(skill); paint(); }
function keep() { sessionStorage.setItem("open", JSON.stringify([...open])); }

/** a new video of a skill: its title, then it opens */
export async function newVideo(skill: string, branch = "main") {
  const n = Math.max(0, ...videosOf(skill).map(v => Number(/^Video (\d+)$/.exec(v.title)?.[1] ?? 0))) + 1, title = await question("New video", "", "Make", "Title", `Video ${n}`); if (!title) return;
  const a = await post("flow/video/new", { skill, branch, title }); if (a?.video) { await load(); go("video", a.video); }
}
export async function newSkill() { const n = await question("New project", "", "Make", "Name"); if (!n) return; const a = await post("flow/skill/new", { name: n }); if (a) { await load(); go("skill", a.name ?? n); } }
function things(v: Listed, from: HTMLElement) {
  menu(from, 230, box => box.append(choice({ label: "Rename...", run: async () => { const t = await question("Rename", "", "Rename", "Title", v.title); if (t && t !== v.title && await post("rename", { name: v.name, title: t })) void load(); } }),
    choice({ label: "Move to the recycle bin...", run: async () => { if (!await question(`Move "${v.title}" to the recycle bin?`, "", "Move to the bin") || !await post("bin", { name: v.name })) return; if (here.video === v.name) location.hash = here.skill ? `skill/${encodeURIComponent(here.skill)}` : ""; void load(); } })));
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
  if (skill) { const d = make("div", "pdo"), a = make("button", "", "Open the skill"), b = make("button", "", "New video"); a.onclick = () => go("skill", name); b.onclick = () => void newVideo(name); d.append(a, b); out.push(d); }
  for (const v of videos) { const b = make("button", "pvid"), s = make("span", "word", SAYS[v.state] ?? ""); b.dataset.video = v.name; b.append(make("span", `state ${v.state || "none"}`), make("span", "cut", v.title), make("span", "cut faint", v.branch && v.branch !== "main" ? v.branch : ""), s); b.onclick = () => go("video", v.name); b.oncontextmenu = e => { e.preventDefault(); things(v, b); }; out.push(b); } return out;
}
/** the menu of a project (right click) */
function doing(name: string, from: HTMLElement) {
  menu(from, 230, box => box.append(choice({ label: "Open the skill", run: () => go("skill", name) }), choice({ label: "New video", run: () => void newVideo(name) }), choice({ label: "Rename...", run: async () => {
    const to = await question("Rename", "", "Rename", "Name", name); if (!to || to === name) return; const a = await post("flow/skill", { name, branch: "main", ops: [{ op: "rename", to }] }); if (!a) return; if (!a.ok) { tell(a.why ?? "Not renamed"); return; }
    for (const [S, k] of [[shown, "shown"], [open, ""]] as [Set<string>, string][]) if (S.delete(name)) { S.add(to); if (k) localStorage.setItem(k, JSON.stringify([...S])); else keep(); } void load(); } })));
}
function paint() { const home = document.getElementById("projects")!, was = home.scrollTop; home.replaceChildren(...L.flatMap(s => project(s.name, s.videos, s)), ...(others.length ? project(LOOSE, others, null) : [])); home.scrollTop = was; for (const host of document.querySelectorAll<HTMLElement>("#rows, #list")) { const top = host.scrollTop; host.replaceChildren(...L.flatMap(s => group(s.name, s.videos, s)), ...(others.length ? group(LOOSE, others, null) : [])); host.scrollTop = top; } }
export function start(p: Post, onChange: () => void, note: (t: string) => void) { post = p; changed = onChange; tell = note; }
