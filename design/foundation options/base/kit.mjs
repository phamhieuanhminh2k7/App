// The frame of the mock pages: the app's real left bar and top line, the phone's real head and tabs, and a few small pieces used by all moments.
import { readFileSync } from "node:fs";
const html = readFileSync(new URL("./side.html", import.meta.url), "utf8");
export const A = "../assets/";
export const still = (n, w, more = "") => `<img class="still" src="${A}${n}.jpg" style="width:${w}px;${more}" alt="">`;
export const art = (n, w, c = "", more = "") => `<img class="sq ${c}" src="${A}${n}.svg" style="width:${w}px;height:${w}px;${more}" alt="">`;
export const d = c => `<i class="d ${c}"></i>`;
export const pl = (p, c = "") => `<span class="pl"><i style="width:${p}%;${c && "background:var(--" + c + ")"}"></i></span>`;
const ic = { back: "M15 5l-7 7 7 7", nx: "M9 5l7 7-7 7", plus: "M12 5v14M5 12h14" };
export const icon = (n, c = "") => `<svg viewBox="0 0 24 24" class="${c}"><path d="${ic[n]}"/></svg>`;
// "c" and "end" mean something else in the phone's own styles, so they are renamed on the way out
const own = h => h.replace(/class="([^"]*)"/g, (m, c) => `class="${c.split(" ").map(x => x === "c" ? "co" : x === "end" ? "fe" : x).join(" ")}"`);
export function desk({ on = "home", crumbs, tools = "", body, lead = null, flat = false, narrow = false, wait = "", sideMore = "", dialog = "", leadNow = "" }) {
  let s = html.replace(`data-go="${on}"`, `data-go="${on}" class="on"`); if (wait) s = s.replace(`<b id="waiting" hidden></b>`, `<b class="waitn">${wait}</b>`); s = s.replace(`<div class="sp"></div>`, sideMore + `<div class="sp"></div>`);
  return own(`<!doctype html><html lang="en" data-theme="dark"><meta charset="utf-8"><title>Option</title><link rel="stylesheet" href="../base/style.css"><link rel="stylesheet" href="../base/flow.css"><link rel="stylesheet" href="../base/mock.css">
<body class="desk placed${lead !== null ? " beside" : ""}${narrow ? " narrow" : ""}"><div id="top"><div id="crumbs">${crumbs}</div><div id="tools">${tools}</div><span class="sp"></span><button class="main">New project</button><button id="askb" class="${lead !== null ? "on" : ""}"><svg viewBox="0 0 16 16"><circle cx="8" cy="3.7" r="1.9"/><circle cx="3.6" cy="12.3" r="1.9"/><circle cx="12.4" cy="12.3" r="1.9"/><path d="M8 5.6V8M3.6 10.4V8h8.8v2.4"/></svg><span>Lead</span></button></div>
${s}<section class="box ${flat ? "flat" : ""}" id="place"><div class="body">${body}</div></section>${lead !== null ? `<section class="box" id="lead"><div class="head"><b>Lead</b><span class="sp"></span><span id="leadnow">${leadNow}</span></div><div class="body" id="leadlines">${lead}</div><div class="write"><button id="leadattach" class="quiet"><svg viewBox="0 0 16 16"><path d="M8 3v10M3 8h10"/></svg></button><textarea rows="2" placeholder="Write to Lead"></textarea><button class="main">&#8593;</button></div></section>` : ""}${dialog}</body></html>`);
}
export const crumb = (...a) => a.map((x, i) => i < a.length - 1 ? `<button class="crumb">${x}</button><span class="faint">/</span>` : `<b>${x}</b>`).join("");
export const P = crumb("Projects", "Parts that act");
const T = [["Profile", '<circle cx="12" cy="8" r="4"/><path d="M4.5 20.5a7.5 7.5 0 0 1 15 0"/>'], ["Lead", '<circle cx="12" cy="5.4" r="2.8"/><circle cx="5.4" cy="18.4" r="2.8"/><circle cx="18.6" cy="18.4" r="2.8"/><path d="M12 8.2V12M5.4 15.6V12h13.2v3.6"/>'], ["Notifications", '<path d="M5 17.4c1.5-1.5 2-3 2-6.4a5 5 0 0 1 10 0c0 3.4.5 4.9 2 6.4zM10.300 20.500h3.400"/>'], ["Projects", '<path d="M3.700 10.500h16.600V20.300H3.700zM5.700 7h12.600M7.800 3.600h8.400"/>']];
export function phone({ tab = "Projects", head, body, foot = "", sheet = "", wait = 0, over = "" }) {
  return own(`<!doctype html><html lang="en"><meta charset="utf-8"><title>Option</title><link rel="stylesheet" href="../base/phone.css"><link rel="stylesheet" href="../base/mock.css"><body class="ph"><div id="app" class="${tab ? "tabbed" : ""} ${sheet ? "over" : ""}"><main id="view">${head}${body}${foot}</main>${tab ? `<nav id="tabs">${T.map(([n, p]) => `<button class="${n === tab ? "on" : ""}"><svg viewBox="0 0 24 24">${p}</svg><span>${n}</span>${n === "Notifications" && wait ? `<em>${wait}</em>` : ""}</button>`).join("")}</nav>` : ""}<div id="shade"></div>${sheet ? `<section class="sheet"><div class="grab"><i></i></div>${sheet}</section>` : ""}${over}</div></body></html>`);
}
export const vhead = (small, big) => `<div class="head vh"><button class="ic">${icon("back")}</button><div><small>${small}</small><h1>${big}</h1></div></div>`;
export const phead = big => `<div class="head"><h1>${big}</h1></div>`;
export const talk = now => `<div class="head talk"><h1>Lead</h1><div id="now">${now ? `<span class="works"><i></i><i></i><i></i><i></i></span>` : ""}<span>${now}</span></div></div>`;
export const form = `<div id="form"><button class="ic">${icon("plus")}</button><textarea id="say" placeholder="Message Lead"></textarea></div>`;
export const you = t => `<div class="you line">${t}</div>`, says = t => `<div class="line">${t}</div>`;
export const opt = (t, on, more = "") => `<div class="opt ${on ? "on" : ""}"><span>${t}</span>${more ? `<small>${more}</small>` : on ? `<small>its guess</small>` : ""}</div>`;
export const b = (t, c = "") => `<button class="b ${c}">${t}</button>`;
