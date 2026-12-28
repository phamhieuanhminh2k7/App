// His workspace, the one folder with everything of his: asked for once, in one step, before anything is made. The first run shows the step as a page (place_start.ts), a video that is started without it as a window.
import { make, question } from "./menu.js";
type Post = (what: string, body: object) => Promise<any | null>;
type Folder = { work: string; there: boolean; usual: string; strange: string[] };
const look = async (): Promise<Folder | null> => { try { const r = await fetch("/folder"); return r.ok ? await r.json() : null; } catch { return null; } };
/** the folder that is proposed while none is chosen, or null when nothing has to be asked. gone: a chosen folder that is not there any more counts too */
export async function lacks(gone = true): Promise<string | null> { const f = await look(); return f && (!f.work || (gone && !f.there)) ? f.usual : null; }
/** a workspace that came from another PC: its projects run after one yes. true: something was trusted */
export async function welcome(post: Post) {
  const f = await look(), L = f?.strange ?? []; if (!L.length || !await question(L.length === 1 ? "Trust the project in this workspace?" : `Trust the ${L.length} projects in this workspace?`, `They come from another PC: ${L.slice(0, 6).join(", ")}${L.length > 6 ? "..." : ""}`, "Trust")) return false;
  return !!(await post("folder", { trust: true }))?.ok;
}
/** the step itself: the proposed folder with one press, or another one in the window of Windows */
export function step(usual: string, post: Post, done: () => void) {
  const h = make("h2", "", "Choose your workspace"), p = make("p", "path", usual), use = make("button", "main", "Use this folder") as HTMLButtonElement, other = make("button", "", "Choose another...") as HTMLButtonElement;
  const go = (what: string, body: object) => async () => { use.disabled = other.disabled = true; try { if (await post(what, body) && await lacks() === null) { await welcome(post); done(); } } finally { use.disabled = other.disabled = false; } };
  use.type = other.type = "button"; use.onclick = go("folder", { usual: true }); other.onclick = go("pick", {}); return { h, p, use, other };
}
/** true when there is a folder, after asking when there was none; false when he changed his mind */
export async function ready(post: Post, gone = true): Promise<boolean> {
  const usual = await lacks(gone); if (usual === null) return true;
  return new Promise(end => {
    const d = document.createElement("dialog"), row = make("div", "row"), no = make("button", "", "Cancel") as HTMLButtonElement, leave = (ok: boolean) => { d.close(); d.remove(); end(ok); }, s = step(usual, post, () => leave(true));
    d.id = "askfolder"; s.p.style.overflowWrap = "anywhere"; no.onclick = () => leave(false); d.oncancel = e => { e.preventDefault(); leave(false); }; row.append(no, s.other, s.use); d.append(s.h, s.p, row); document.body.append(d); d.showModal(); s.use.focus();
  });
}
