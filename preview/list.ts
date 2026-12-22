// The list of skills, each with its videos collapsed inside it. The same list is the column of a skill's page and the drop-down of a video's page.
import { make, menu, choice, question } from "./menu.js";
import type { Run } from "./graph.js";

type Post = (what: string, body: object) => Promise<any | null>;
export type Listed = { name: string; title: string; state: string; branch: string };
type Row = { name: string; branches: string[]; videos: Listed[]; problem?: string };
export const SAYS: Record<string, string> = { new: "not started", working: "working", waits: "waits for you", stopped: "stopped", failed: "stopped by a problem", finished: "finished" };
let post: Post, L: Row[] = [], others: Listed[] = [], here = { skill: "", video: "" }, asked = 0, changed: () => void = () => {};
const open = new Set<string>(JSON.parse(sessionStorage.getItem("open") || "[]"));
export const skills = () => L;
export const videosOf = (skill: string) => L.find(s => s.name === skill)?.videos ?? [];
export const videoOf = (name: string) => [...L.flatMap(s => s.videos), ...others].find(v => v.name === name);
export const go = (kind: "skill" | "video", name: string) => { location.hash = `${kind}/${encodeURIComponent(name)}`; };

export async function load() {
  const n = ++asked, get = async (u: string) => { try { const r = await fetch(u); return r.ok ? await r.json() : null; } catch { return null; } }, [a, v] = await Promise.all([get("/flow/skills"), get("/videos")]); if (n !== asked) return;
  if (a?.skills) L = a.skills; const all = new Set(L.flatMap(s => s.videos.map(x => x.name)));
  if (Array.isArray(v)) others = v.filter((x: any) => !all.has(x.name) && !x.example).map((x: any) => ({ name: x.name, title: x.title, state: "", branch: "" })); paint(); changed();
}
/** the dot of a video follows its run without asking the server again */
export function run(name: string, r: Run) {
  const v = videoOf(name); if (!v) return; const S = Object.values(r.steps), stops = S.some(s => s.state === "failed") || Object.values(r.resources).some(x => x.state === "approval" || x.state === "give");
  const now = r.state === "new" ? "new" : stops ? "waits" : r.state === "running" ? "working" : r.state; if (now !== v.state) { v.state = now; paint(); }
}
/** where the owner is: that line is lit, its skill is open */
export function at(skill: string, video: string) { here = { skill, video }; if (skill) open.add(skill); paint(); }
function keep() { sessionStorage.setItem("open", JSON.stringify([...open])); }

/** a new video of a skill: its title, then it opens */
export async function newVideo(skill: string, branch = "main") {
  const n = Math.max(0, ...videosOf(skill).map(v => Number(/^Video (\d+)$/.exec(v.title)?.[1] ?? 0))) + 1, title = await question("New video", "", "Make", "Title", `Video ${n}`); if (!title) return;
  const a = await post("flow/video/new", { skill, branch, title }); if (a?.video) { await load(); go("video", a.video); }
}
export async function newSkill() { const n = await question("New skill", "", "Make", "Name"); if (!n) return; const a = await post("flow/skill/new", { name: n }); if (a) { await load(); go("skill", a.name ?? n); } }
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
function paint() { for (const host of document.querySelectorAll<HTMLElement>("#rows, #list")) { const top = host.scrollTop; host.replaceChildren(...L.flatMap(s => group(s.name, s.videos, s)), ...(others.length ? group("Without a skill", others, null) : [])); host.scrollTop = top; } }
export function start(p: Post, onChange: () => void) { post = p; changed = onChange; }
