// The assistant of the whole app (engine/lead.py): its place in the bar and, the same element, the panel at the right of the other pages (app.ts says which). What it writes is shown as in the chat (chat.ts).
import { make } from "./menu.js";
import { write } from "./chat.js";
import * as list from "./list.js";

type Line = { who: "you" | "lead"; text: string; at: string; card?: string; video?: string; file?: string; choices?: string[] };
type Lead = { name: string; state: "idle" | "working"; now: string; busy: boolean; lines: Line[] };
type Post = (what: string, body: object) => Promise<any | null>;
const el = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
let post: Post, S: Lead | null = null, files: string[] = [], sending = false, first = true, changed: () => void = () => {};
export const name = () => S?.name || "Lead";
export const now = () => S?.now ?? "";
export const working = () => S?.state === "working";

const send = async (text: string) => {
  if (sending || (!text.trim() && !files.length)) return; sending = true; const F = files; files = []; given();
  const ok = await post("lead", { do: "say", text, files: F }); sending = false; const t = el<HTMLTextAreaElement>("leadsay"); if (ok) { if (t.value === text) t.value = ""; el("leadlines").scrollTop = 1e6; } else files = F; given();      // nothing written is lost
};
/** the files that go with the next message */
function given() { const box = el("leadfiles"); box.hidden = !files.length; box.replaceChildren(...files.map(f => { const c = make("span", "file"), x = make("button", "", "×"); x.setAttribute("aria-label", `Remove ${f.split("/").pop()}`); x.onclick = () => { files = files.filter(g => g !== f); given(); }; c.append(make("span", "cut", f.split("/").pop()), x); return c; })); }
function row(l: Line) {
  const box = make("div", `line ${l.who === "you" ? "you" : "claude"}`), v = l.video ? list.videoOf(`projects/${l.video}`) : undefined; if (l.who === "you") box.textContent = l.text || l.file || ""; else write(box, l.text);
  if (l.who === "lead" && v) { const b = make("button", "goes"); b.dataset.video = v.name; b.append(make("span", `state ${v.state || "none"}`), make("span", "cut", v.title), make("small", "", list.SAYS[v.state] ?? "")); b.onclick = () => list.go("video", v.name); box.append(b); }
  if (l.choices?.length) { const d = make("div", "options"); for (const c of l.choices) { const b = make("button", "", c) as HTMLButtonElement; b.onclick = () => void send(c); d.append(b); } box.append(d); } return box;
}
export function draw() {
  if (!S) return; const L = el("leadlines"), low = first || L.scrollHeight - L.scrollTop - L.clientHeight < 80, was = L.scrollTop; first = false;
  el("leadname").textContent = S.name; el("leadnow").textContent = S.now; el("leaddot").classList.toggle("run", S.state === "working"); el("leadstop").hidden = !S.busy; el("leadsend").hidden = S.busy; el<HTMLTextAreaElement>("leadsay").placeholder = `Write to ${S.name}`;
  L.replaceChildren(...S.lines.map(row), ...(S.busy ? [(() => { const w = make("div", "thinks"); w.append(make("span", "dot run"), S!.now); return w; })()] : [])); L.scrollTop = low ? L.scrollHeight : was;
}
export function news(s: Lead) { S = s; draw(); changed(); }
export async function open() { try { const r = await fetch("/lead"); if (r.ok) { first = true; news(await r.json()); } } catch { /* the status line says that the app does not answer */ } }
export function start(p: Post, onChange: () => void) {
  post = p; changed = onChange; const t = el<HTMLTextAreaElement>("leadsay"); el("leadsend").onclick = () => void send(t.value); el("leadstop").onclick = () => void post("lead", { do: "stop" });
  t.onkeydown = e => { if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); if (!S?.busy) void send(t.value); } };
  el("leadattach").onclick = async () => { const a = await post("lead", { do: "pick" }); files = [...new Set([...files, ...(a?.files ?? [])])]; given(); };
}
