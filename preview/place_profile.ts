// The place Profile: the user's name, the account (none yet: engine/desk.py account() is the seam), this PC, the phone, the assistant's name, a problem reported into one file.
import type { Given } from "./place.js";
import { line } from "./place.js";
import { make } from "./menu.js";
import * as lead from "./lead.js";
type Part = { value: string; state: string };
type Profile = { name: string; signed: boolean; email: string; plan: Part; credits: Part; pc: string; version: string; phone: { on: boolean; paired: number; phones: { id: string; name: string }[] } };
let g: Given, fresh: (() => Promise<void>) | null = null;
export const title = () => "Profile";
const STYLE = `
.profile { max-width: 772px; margin: 0 auto; padding: 16px 14px 38px; } .profile section { border-top: 1px solid var(--line); padding: 14px 0 6px; } .profile section:first-child { border-top: 0; padding-top: 0; }
.profile h2 { font-size: 13px; text-transform: uppercase; letter-spacing: .05em; color: var(--faint); margin: 0 0 4px; font-weight: 600; }
.profile .line1 { display: flex; align-items: center; gap: 16px; min-height: 36px; } .profile .line1 > b { width: 150px; flex: none; font-weight: 600; } .profile .val { flex: 1; min-width: 0; display: flex; align-items: center; gap: 8px; color: var(--soft); } .profile .val .cut { user-select: text; } .profile .line1 > button { flex: none; }
.profile input { flex: 1; min-width: 0; background: var(--card); border-color: var(--line); color: var(--text); } .profile input:focus { border-color: var(--line3); } .profile code { font-size: 12.5px; color: var(--soft); overflow-wrap: anywhere; user-select: text; }`;
function styled() { if (document.getElementById("profilestyle")) return; const s = make("style", "", STYLE); s.id = "profilestyle"; document.head.append(s); }
export async function open(given: Given) {
  const mine = g = given; fresh = null; styled(); const first: Profile | null = await mine.get("desk/profile"); if (g !== mine) return; if (!first) { line(mine.box, "Not signed in"); return; }
  let P = first; const page = make("div", "profile"), V: Record<string, HTMLElement> = {};
  const sec = (t: string) => { const s = make("section"); s.append(make("h2", "", t)); page.append(s); return s; };
  const row = (to: HTMLElement, id: string, label: string, ...more: HTMLElement[]) => { const r = make("div", "line1"), v = V[id] = make("div", "val"); r.dataset.row = id; r.append(make("b", "", label), v, ...more); to.append(r); return v; };
  const says = (id: string, text: string, state = "") => { V[id].replaceChildren(...(state ? [make("span", `state ${state}`)] : []), make("span", "cut", text)); V[id].title = text; };
  const button = (text: string, f: () => void) => { const b = make("button", "", text) as HTMLButtonElement; b.onclick = f; return b; };
  const name = make("input") as HTMLInputElement, into = button("Sign in", () => { location.hash = "start"; }), out = button("Sign out", () => { /* whoever builds the accounts ends the session here */ }), account = sec("Account"); out.disabled = true;
  name.id = "profilename"; name.maxLength = 60; name.placeholder = "Your name"; name.setAttribute("aria-label", "Name"); name.autocomplete = "off"; name.spellcheck = false; name.onkeydown = e => { if (e.key === "Enter") name.blur(); else if (e.key === "Escape") { name.value = P.name; name.blur(); } };
  name.onchange = async () => { const n = name.value.trim(); if (n !== P.name) await mine.post("settings", { user_name: n }).catch(() => mine.note("The app does not answer.")); await again(); if (document.activeElement !== name) name.value = P.name; };
  row(account, "name", "Name").append(name); row(account, "account", "Account", into, out); row(account, "plan", "Plan"); row(account, "credits", "Credits");
  const pc = sec("This PC"); row(pc, "pc", "Name"); row(pc, "version", "App version");
  const phone = sec("Phone"); row(phone, "door", "Phone app", button("Phone settings", () => { location.hash = "settings/phone"; })); row(phone, "phones", "Paired phones");
  row(sec("Assistant"), "lead", "Name");
  const wrong = sec("Report a problem"), what = make("input") as HTMLInputElement, send = button("Report", () => void report()); what.id = "problem"; what.maxLength = 500; what.placeholder = "What went wrong"; what.setAttribute("aria-label", "What went wrong"); send.disabled = true;
  what.oninput = () => { send.disabled = !what.value.trim(); }; what.onkeydown = e => { if (e.key === "Enter" && !e.isComposing && !send.disabled) void report(); };
  const field = make("div", "line1"), made = make("div", "line1"), path = make("code"), holder = make("div", "val"); field.append(what, send); holder.append(path); made.append(make("b", "", "Saved on this PC"), holder, button("Show", () => void mine.post("logs", {}))); made.id = "reported"; made.hidden = true; wrong.append(field, made);
  async function report() { send.disabled = true; const a = await mine.post("desk/report", { text: what.value.trim() }).catch(() => null); if (a?.file) { what.value = ""; path.textContent = path.title = a.file; made.hidden = false; } send.disabled = !what.value.trim(); }
  const part = (p: Part) => p.value || (p.state === "not connected" ? "Not connected" : p.state);
  function show() {
    if (document.activeElement !== name) name.value = P.name; says("account", P.signed ? P.email : "Not signed in"); into.hidden = P.signed; says("plan", part(P.plan)); says("credits", part(P.credits)); says("pc", P.pc); says("version", P.version);
    says("door", P.phone.on ? "On" : "Off", P.phone.on ? "finished" : "stopped"); says("phones", P.phone.paired ? `${P.phone.paired} (${P.phone.phones.map(p => p.name).join(", ")})` : "None"); says("lead", lead.name());
  }
  async function again() { const p = await mine.get("desk/profile"); if (p && g === mine) { P = p; show(); } }
  show(); mine.box.replaceChildren(page); fresh = again;
}
export function news(o: any) { if (o.type === "settings" || o.type === "lead") void fresh?.(); }
