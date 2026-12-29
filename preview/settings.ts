// The settings: a list of parts at the left, the rows of the open part at the right. Every part has its address (#settings/phone); #settings alone is General. The page History opens from General.
import { make, question } from "./menu.js";
import { limitMenu, sayLimit } from "./limit.js";
import { setRate } from "./credits.js";

type Look = { theme: string; accent: string; text: string };
type Post = (what: string, body: object) => Promise<any | null>;
let post: Post, note: (t: string) => void = () => {}, S: Record<string, any> = {};
const root = document.documentElement, light = matchMedia("(prefers-color-scheme: light)"), $ = <T extends HTMLElement>(s: string) => document.querySelector(s) as T;
const ACCENTS: [string, string][] = [["clay", "Clay"], ["blue", "Blue"], ["green", "Green"], ["violet", "Violet"], ["rose", "Rose"]];
export function start(p: Post, n: (t: string) => void) { post = p; note = n; }
/** the data goes to another place: how far it is. Over: the app opens again from there, and this window goes on with it */
export function moving(o: { to: string; done?: number; all?: number; over?: boolean; problem?: string }) {
  S = { ...S, moving: o.problem ? null : { to: o.to, done: o.done ?? 0, all: o.all ?? 1 } }; again(); if (o.problem) { void question(o.problem, "", "OK"); return; }
  if (o.over) { let old = ""; const ask = async () => { try { const r = await fetch("/here"); if (r.ok) { const p = String((await r.json()).pid); if (old && p !== old) { location.reload(); return; } old = p; } } catch { old ||= "gone"; } setTimeout(ask, 400); }; void ask(); }
}
const room = (n: number) => n >= 1e9 ? `${(n / 1e9).toFixed(1)} GB` : `${Math.max(1, Math.round(n / 1e6))} MB`;
async function move() { const a = await post("data", { do: "pick" }); if (a?.to && await question("Move your data?", `To ${a.to}\n${room(a.size)}. The app opens again by itself.`, "Move")) await post("data", { do: "move", to: a.to }); }

// ---------- the look ----------
function apply(l: Partial<Look>) {
  const t = l.theme === "system" ? (light.matches ? "light" : "dark") : l.theme === "light" ? "light" : "dark";
  root.dataset.theme = t; root.dataset.accent = l.accent || "clay"; root.dataset.text = l.text || "normal"; dispatchEvent(new Event("theme"));
}
const kept = (): Partial<Look> => { try { return JSON.parse(localStorage.getItem("look") || "{}"); } catch { return {}; } };
apply(kept()); light.addEventListener("change", () => apply(S.theme ? S as Look : kept()));
/** the settings from the server: at the start and after every change */
export function settings(s: Record<string, any>) {
  if ((s.phone_door?.at ?? 0) < (S.phone_door?.at ?? 0)) s = { ...s, phone_door: S.phone_door };      // overtaken by a newer message
  S = { ...S, ...s }; setRate(S.credits_per_dollar); apply(S as Look); localStorage.setItem("look", JSON.stringify({ theme: S.theme, accent: S.accent, text: S.text })); again();
}
/** draws the page anew, but not under his fingers: while he writes in a field it waits until he leaves it */
let later = false;
function again() {
  if (later || !document.querySelector("#prefs .settings")) return; const a = document.activeElement;
  if (a instanceof HTMLInputElement && a.closest("#prefs")) { later = true; a.addEventListener("blur", () => setTimeout(() => { later = false; again(); }), { once: true }); } else draw();
}
async function change(k: string, v: any) { const was = S[k]; settings({ [k]: v }); if (await post("settings", { [k]: v }) === null) settings({ [k]: was }); }

// ---------- the rows ----------
function row(label: string, control: HTMLElement) { const r = make("div", "set"), w = make("div", "words"); w.append(make("b", "", label)); r.append(w, control); return r; }
function group(to: HTMLElement, title: string, ...rows: HTMLElement[]) { const s = make("section"); s.append(...(title ? [make("h2", "", title)] : []), ...rows); to.append(s); }
/** a few choices side by side, one of them on */
function choose<T>(L: [T, string][], now: T, pick: (v: T) => void, name = (t: string) => t) { const s = make("div", "levels"); for (const [v, t] of L) { const b = make("button", v === now ? "on" : "", t); b.setAttribute("aria-label", name(t)); b.setAttribute("aria-pressed", String(v === now)); b.onclick = () => pick(v); s.append(b); } return s; }
function flip(label: string, on: boolean, f: () => void) { const b = make("button", "switch"); b.setAttribute("role", "switch"); b.setAttribute("aria-checked", String(on)); b.setAttribute("aria-label", label); b.onclick = f; return row(label, b); }
const toggle = (k: string, label: string) => flip(label, !!S[k], () => void change(k, !S[k]));
function button(text: string, f: (b: HTMLButtonElement) => void, name = text, cls = "") { const b = make("button", cls, text) as HTMLButtonElement; b.setAttribute("aria-label", name); b.onclick = () => f(b); return b; }
/** a value one can read, and what can be done with it */
function value(text: string, ...more: HTMLElement[]) { const w = make("div", "where"), c = make("code", text ? "" : "said", text || "None"); c.title = text; w.append(c, ...more); return w; }
/** the same for words, not a path or an address */
function said(w: HTMLElement) { w.querySelector("code")!.className = "said"; return w; }
function field(id: string, name: string, was: string, save: (v: string) => Promise<boolean>) {
  const n = make("input") as HTMLInputElement; n.value = was; n.id = id; n.spellcheck = false; n.setAttribute("aria-label", name); n.onkeydown = e => { if (e.key === "Enter") n.blur(); }; n.onchange = async () => { if (!await save(n.value.trim())) n.value = was; }; return n;
}
const dot = (good: boolean) => make("span", `dot ${good ? "made" : "bad"}`), when = (t: number) => new Date(t * 1000).toLocaleString("en-GB", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
type Door = { on: boolean; address: string; code: string; until: number; page: string; pages: string[]; lead: string; problem: string; link?: { relay: string; connected: boolean; since: number; problem: string; open: string; key: string }; phones: { id: string; name: string; at: number; seen: number }[] };
const door = () => (S.phone_door ?? {}) as Partial<Door>, hand = async (body: object) => { const a = await post("phone", body); if (a?.phone) settings({ phone_door: a.phone }); return !!a?.phone; };

type Kept = { title: string; size: number };
/** how much the materials of a project may take, when nothing else was set on its page Files */
function limitRow() {
  const now = S.materials_mb ?? 0, b = button(sayLimit(now), x => limitMenu(x, now, n => void change("materials_mb", n), note), "Materials of a project, at most"); b.id = "materialslimit"; return row("Materials of a project, at most", b);
}
/** what the app remembers of finished videos that were taken apart: never the films themselves */
async function foundIn(to: HTMLElement, had?: Kept[]) {
  const L: Kept[] = had ?? await fetch("/flow/aparts").then(r => r.ok ? r.json() : { kept: [] }, () => ({ kept: [] })).then(a => a.kept ?? []), n = L.reduce((x, k) => x + k.size, 0), names = L.map(k => k.title).join("\n"), w = value(L.length ? `${L.length} video${L.length === 1 ? "" : "s"}, ${room(n)}` : ""); w.firstElementChild!.className = "said"; (w.firstElementChild as HTMLElement).title = names; w.id = "keptfound";
  if (L.length) w.append(button("Clear", async () => { if (!await question("Clear what was found in finished videos?", `${L.map(k => k.title).join(", ")}. The workflows made from them stay. To make one anew, give the video again: it is analysed and paid once more.`, "Clear")) return; const a = await post("flow/aparts", { do: "clear" }); if (a?.kept) void foundIn(to, a.kept); }, "Clear what was found in finished videos"));
  to.replaceChildren(...(L.length ? [row("Found in finished videos", w)] : []));
}

// ---------- the parts ----------
function general(to: HTMLElement) {
  const m = S.moving as { to: string; done: number; all: number } | null, open = button("Open", () => void post("reveal", { data: true }), "Open the folder with your data");
  const kept = make("div"); void foundIn(kept);
  group(to, "Your data", row("Folder", m ? said(value(`${room(m.done)} of ${room(m.all)} moved to ${m.to}`)) : value(S.data ?? "", open, button("Move...", () => void move(), "Move your data"))), kept, limitRow());
  group(to, "Work", row("Stop a job at", choose([[0, "Never"], [15, "15%"], [30, "30%"], [50, "50%"]], S.guard ?? 0, v => void change("guard", v), t => `Stop a job at: ${t}`)),
    toggle("resume", "Go on after the limit resets"), toggle("small", "Light memory"), toggle("awake", "Keep the PC awake"), toggle("tell", "Windows messages"));
  group(to, "Records", row("History", button("Show", () => { location.hash = "history"; }, "Show the history")), row("Logs", button("Open", () => void post("logs", {}), "Open the logs")));
}
function models(to: HTMLElement) {
  const n = field("leadset", "Name of the assistant", String(door().lead ?? "Lead"), name => hand({ do: "lead", name })); n.maxLength = 24;
  group(to, "Assistant", row("Name", n), row("Model", choose([["sonnet", "Sonnet 5.6"], ["opus", "Opus 5.6"]], S.lead_model || "sonnet", v => void change("lead_model", v))));
  group(to, "Agents", row("Model of a new agent", choose([["haiku", "Haiku 5.5"], ["sonnet", "Sonnet 5.6"], ["opus", "Opus 5.6"]], S.agent_model || "opus", v => void change("agent_model", v), t => `Model of a new agent: ${t}`)));
}
/** where the key file lies and whether it is there: its content never comes to a page */
function voice(to: HTMLElement) {
  const k = (S.voice_key ?? {}) as { path?: string; there?: boolean; default?: boolean }, go = async (what: string) => { const a = await post("skill", { do: what }); if (a?.key) settings({ voice_key: a.key }); };
  const w = value(k.path ?? "", button("Choose...", () => void go("voice_key"), "Choose the voice key"), ...(k.default ? [] : [button("Usual place", () => void go("voice_key_default"), "Usual place", "quiet")])), st = make("span", "is"); st.id = "keyis"; st.append(dot(!!k.there), k.there ? "Found" : "Missing"); w.prepend(st);
  group(to, "Voice service", row("Voice key", w));
}
/** the door on this PC (engine/phone_app.py), the pairing code, the paired phones, the way from outside */
function phone(to: HTMLElement) {
  const d = door(), R = [flip("Phone app", !!d.on, () => void hand({ do: d.on ? "off" : "on" }))];
  if (d.problem) { const p = make("p", "wrong", d.problem); p.setAttribute("role", "alert"); R.push(p); }
  if (d.on) {
    R.push(row("Address", value(d.address ?? "")));
    const live = !!d.code && (d.until ?? 0) * 1000 > Date.now(), c = value(live ? `${d.code!.slice(0, 3)} ${d.code!.slice(3)}` : "", button("New code", () => void hand({ do: "code" })));
    if (live) { c.firstElementChild!.className = "code"; c.firstElementChild!.after(make("span", "is", `until ${new Date(d.until! * 1000).toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" })}`)); } R.push(row("Pairing code", c));
    if ((d.pages?.length ?? 0) > 1) R.push(row("Design", choose(d.pages!.map(x => [x, x.toUpperCase()] as [string, string]), d.page ?? "", x => void hand({ do: "page", page: x }), t => `Design ${t}`)));
  }
  group(to, "This PC", ...R);
  group(to, "Paired phones", ...(d.phones?.length ? d.phones.map(p => row(p.name, said(value(`Last seen ${when(p.seen)}`, button("Remove", () => void hand({ do: "remove", id: p.id }), `Remove ${p.name}, paired ${when(p.at)}`))))) : [make("p", "none", "None")]),
    ...(d.phones?.length ? [row("Remove when not used for", choose([[7, "7 days"], [30, "30 days"], [90, "90 days"], [365, "A year"]], S.phone_days ?? 30, v => void change("phone_days", v), t => `Remove when not used for: ${t}`))] : []));
  if (!d.on) return;
  const l = d.link, r = field("relayset", "Relay", l?.relay ?? "", relay => hand({ do: "relay", relay })), A = [row("Relay", r)]; r.className = "long";
  if (l?.relay) {
    const text = (id: string, t: string, ...more: HTMLElement[]) => { const w = value(t, ...more); w.querySelector("code")!.id = id; return w; }, is = said(text("relayis", l.connected ? `Connected since ${when(l.since)}` : l.problem || (l.since ? `Not connected since ${when(l.since)}` : "Not connected"))); is.prepend(dot(l.connected));
    A.push(row("Relay connection", is), row("Address away from home", text("relayopen", l.open, button("Copy", b => void navigator.clipboard.writeText(l.open).then(() => { b.textContent = "Copied"; }), "Copy the address"))), row("Key", text("relaykey", l.key, button("New key", async () => { if (await question("Make a new key?", "Every phone needs the new address then.", "Make a new key")) await hand({ do: "renew" }); }))));
  }
  group(to, "Away from home", ...A);
}
function look(to: HTMLElement) {
  /** a row of pictures or colours, one of them chosen */
  const radio = (cls: string, name: string, k: string, now: string, L: [string, string][], dress: (b: HTMLElement, v: string, t: string) => void) => { const g = make("div", cls); g.setAttribute("role", "radiogroup"); g.setAttribute("aria-label", name); for (const [v, t] of L) { const b = make("button"); b.setAttribute("role", "radio"); b.setAttribute("aria-label", t); b.setAttribute("aria-checked", String(v === now)); dress(b, v, t); b.onclick = () => void change(k, v); g.append(b); } return row(name, g); };
  group(to, "", radio("tiles", "Theme", "theme", S.theme || "dark", [["dark", "Dark"], ["light", "Light"], ["system", "Like Windows"]], (b, v, t) => { b.className = `tile ${v}`; b.append(make("span", "mini"), make("span", "", t)); }),
    radio("dots", "Accent colour", "accent", S.accent || "clay", ACCENTS, (b, v, t) => { b.className = `dot-${v}`; b.title = t; }), row("Text size", choose([["small", "Small"], ["normal", "Normal"], ["large", "Large"]], S.text || "normal", v => void change("text", v))));
}
const PARTS: [string, string, (to: HTMLElement) => void][] = [["general", "General", general], ["models", "Models", models], ["voice", "Voice", voice], ["phone", "Phone", phone], ["look", "Look", look]];
let shown = "";
/** the page: the part of the address, General when it names none */
export function draw() {
  const [k, , fill] = PARTS.find(p => location.hash === `#settings/${p[0]}`) ?? PARTS[0], page = make("div", "settings"), nav = make("nav", "parts-of"), body = make("div", "part"), box = $("#prefs"), name = (e: Element | null) => e?.getAttribute("aria-label") ?? e?.textContent; later = false; body.dataset.part = k; nav.setAttribute("aria-label", "Settings");
  for (const [p, t] of PARTS) { const a = make("a", p === k ? "on" : "", t) as HTMLAnchorElement; a.href = `#settings/${p}`; if (p === k) a.setAttribute("aria-current", "page"); nav.append(a); }
  fill(body); page.append(nav, body); const had = document.activeElement?.closest("#prefs") ? name(document.activeElement) : null; box.replaceChildren(page); if (shown !== k) { shown = k; box.scrollTop = 0; }
  if (had) [...page.querySelectorAll<HTMLElement>("button, a")].find(b => name(b) === had)?.focus();
}
