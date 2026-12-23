// The place of the assistant: the same talk as the panel at the right (lead.ts, one element in the page), here as wide as is good to read.
import type { Given } from "./place.js";
import { make } from "./menu.js";
import * as lead from "./lead.js";
let g: Given;
export const title = () => lead.name();
function now() { const w = make("span", `works${lead.working() ? " run" : ""}`); w.append(make("i"), make("i"), make("i"), make("i")); g.tools.replaceChildren(w, make("span", "cut", lead.now())); }
export function open(given: Given) { g = given; now(); }
export function news(o: any) { if (o.type === "lead") now(); }
