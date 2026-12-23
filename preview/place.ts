// What a place of the left bar is: one file place_<name>.ts each, joined in app.ts. The frame shows its title above it and gives it an empty box.
import { make } from "./menu.js";
/** what a place gets. box: its page, empty; tools: the room beside its title, empty, for its own controls; get: a route of the app, null when it does not answer; post: the same for an order (what went wrong is shown by the frame) */
export type Given = { box: HTMLElement; tools: HTMLElement; get: (route: string) => Promise<any | null>; post: (what: string, body: object) => Promise<any | null>; note: (text: string) => void };
/** what every place_<name>.ts exports. open: it is come to; news: every message of the engine while it is open, and { type: "list" } when the projects or videos changed */
export type Place = { title: () => string; open: (g: Given) => void | Promise<void>; news?: (o: any) => void };
/** the one line of a place without anything in it */
export function line(box: HTMLElement, text: string) { box.replaceChildren(make("p", "none", text)); }
