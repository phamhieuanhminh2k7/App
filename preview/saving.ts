// How the page of a project saves: one change at a time, sent again until the app has answered. Each has an id, so a change whose answer got lost is
// not done twice (Flows.once in engine/flow_app.py). While the app does not answer, a mark says so.
type Answer = { ok: boolean; why?: string; skill?: any };
let mark: HTMLElement | null = null, out = false, hiding = 0, heard: (lost: boolean) => void = () => {};
/** m: where "Not saved" and "Saved" stand; f: hears when the app stops answering, and when everything has arrived */
export function start(m: HTMLElement, f: (lost: boolean) => void) { mark = m; heard = f; }
/** the app does not answer: what is changed now waits here */
export const lost = () => out;
function say(text: string, cls: string) { clearTimeout(hiding); mark!.className = cls; mark!.textContent = text; }
/** sends one change; it comes back only with the app's answer. No answer, or a window whose key is old: once more in a second */
export async function deliver(body: object): Promise<Answer> {
  const text = JSON.stringify({ ...body, id: crypto.randomUUID() });
  for (;;) {
    try {
      const r = await fetch("/flow/skill", { method: "POST", headers: { "Content-Type": "application/json" }, body: text, signal: AbortSignal.timeout(20000) }), t = await r.text();
      if (r.ok) return JSON.parse(t); if (r.status !== 403) return { ok: false, why: t || "Not changed" };
    } catch { /* it does not answer */ }
    if (!out) { out = true; say("Not saved", "lost"); heard(true); }
    await new Promise(f => setTimeout(f, 1000));
  }
}
/** everything has been answered. all: nothing of it was refused */
export function done(all: boolean) { if (!out) return; out = false; say(all ? "Saved" : "", "kept"); hiding = window.setTimeout(() => say("", ""), 4000); heard(false); }
