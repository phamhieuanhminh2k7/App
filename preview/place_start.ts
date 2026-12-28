// The first run. Three faces of one place: signing in (nobody has a name yet, or it was asked for from Profile), his workspace (none is chosen yet), and the app without any project: New project, Import a project.
import { NAME } from "./name.js";
import type { Given } from "./place.js";
import { line } from "./place.js";
import { make, question } from "./menu.js";
import * as list from "./list.js";
import * as folder from "./folder.js";

/** THE SEAM FOR REAL ACCOUNTS: whoever builds them replaces this one function (and account() in engine/desk.py). Today nothing is sent and nobody is signed in: the part before the @ becomes the name in the profile */
export async function signIn(email: string): Promise<{ signed: boolean; name: string }> { return { signed: false, name: email.split("@")[0].slice(0, 60) }; }

let g: Given, face = "", busy = false;
/** nothing is made yet: then this place stands where the projects would */
export const needed = () => !list.skills().length && !list.all().length;
const asked = () => location.hash === "#start";      // the address: from Profile. Without it: instead of the projects
export const title = () => "Sign in";
const STYLE = `
.first { display: flex; flex-direction: column; justify-content: center; width: 320px; max-width: 100%; margin: 0 auto; min-height: calc((100vh - 90px) / var(--z)); padding-bottom: 8vh; } .first h1 { font-size: 24px; font-weight: 650; margin: 0 0 18px; } .first form { display: flex; flex-direction: column; gap: 10px; }
.first input { height: 38px; background: var(--card); font-size: 14px; } .first button { height: 38px; justify-content: center; font-size: 14px; } .first button.quiet { margin-top: 2px; font-size: 13px; } .first.two { gap: 10px; } .first h2 { font-size: 17px; margin: 0; } .first .path { margin: 0 0 8px; color: var(--soft); overflow-wrap: anywhere; }
body[data-page=start]:has(.first.sign) :is(#side, #top, #lead) { display: none; } body[data-page=start]:has(.first.sign) #place { inset: 0; border: 0; border-radius: 0; background: var(--back); }`;
function styled() { if (document.getElementById("startstyle")) return; const s = make("style", "", STYLE); s.id = "startstyle"; document.head.append(s); }
const route = () => dispatchEvent(new HashChangeEvent("hashchange"));

function sign(name: string) {
  face = "sign"; const mine = g, p = make("div", "first sign"), f = make("form") as HTMLFormElement, mail = make("input") as HTMLInputElement, go = make("button", "main", "Continue") as HTMLButtonElement, no = make("button", "quiet", "Use without an account") as HTMLButtonElement;
  mail.type = "email"; mail.required = true; mail.maxLength = 254; mail.placeholder = "Email"; mail.setAttribute("aria-label", "Email"); mail.autocomplete = "email"; no.type = "button";
  const on = () => { if (asked()) location.hash = "profile"; else void next(mine); };
  f.onsubmit = async e => {
    e.preventDefault(); if (go.disabled) return; go.disabled = true;
    try { const a = await signIn(mail.value.trim()); if (!name && a.name && !await mine.post("settings", { user_name: a.name })) return; if (g !== mine) return; on(); if (!a.signed) mine.note("Not signed in: accounts are not connected yet."); }
    catch { mine.note("The app does not answer."); } finally { go.disabled = false; }
  };
  no.onclick = () => { localStorage.setItem("noaccount", "1"); on(); };
  f.append(mail, go, no); p.append(make("h1", "", NAME), f); mine.box.replaceChildren(p); mail.focus();
}
/** after the name: the folder, only while there is none */
async function next(mine: Given) {
  const usual = await folder.lacks(); if (g !== mine) return; if (usual === null) { projects(); return; }
  face = "folder"; const p = make("div", "first two"), s = folder.step(usual, mine.post, async () => { await list.load(); if (g !== mine) return; if (needed()) projects(); else route(); }); p.append(s.h, s.p, s.use, s.other); mine.box.replaceChildren(p); s.use.focus();
}
function projects() {
  face = "projects"; const p = make("div", "first two"), a = make("button", "main", "New project"), b = make("button", "", "Import a project") as HTMLButtonElement; a.onclick = () => void list.newSkill(); b.onclick = async () => { b.disabled = true; try { await bring(); } catch { g.note("The app does not answer."); } finally { b.disabled = false; } };
  p.append(a, b); g.box.replaceChildren(p);
  // his only project may lie in the trash: the way there, only then
  void g.get("desk/trash").then(t => { if (!t?.items?.length) return; const c = make("button", "quiet", "Trash"); c.onclick = () => { location.hash = "home//trash"; }; p.append(c); });
}
/** Windows asks for the file; a name that is taken is asked for again */
async function bring() {
  busy = true;
  try {
    const f = await g.post("desk/import_look", { pick: true }); if (!f?.ok || !await question(`Import "${f.project}"?`, `${f.agents} agent${f.agents === 1 ? "" : "s"}. Nothing of it runs until you trust it.`, "Import")) return;
    let a = await g.post("desk/import", { file: f.file }); while (a && !a.ok && a.exists) { const n = await question(a.why, "", "Import", "Name", a.as); if (!n) return; a = await g.post("desk/import", { file: a.file, as: n }); }
    if (!a?.ok) return; await list.load(); list.go("skill", a.project); if (a.lacks?.length) g.note(`Missing on this PC: ${a.lacks.join(", ")}`);
  } finally { busy = false; }
}
export async function open(given: Given) {
  const mine = g = given; face = ""; styled(); const p = await mine.get("desk/profile"); if (g !== mine) return; if (!p) { line(mine.box, "The app does not answer."); return; }
  if (asked() || (!p.name && !p.signed && !localStorage.getItem("noaccount"))) sign(p.name); else await next(mine);
}
/** a project came from somewhere else: the projects stand here again */
export function news(o: any) { if (o.type === "list" && face && !asked() && !busy && !needed()) route(); }
