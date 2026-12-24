// The drawing: small marks, an agent's box, the wires, what an agent asks, and the whole workflow standing upright. All of it returns text (HTML).
var esc = function (s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); };
var num = function (n) { return Math.round(n || 0).toLocaleString("en"); };
var ago = function (at) { var m = Math.round((Date.now() - new Date(at)) / 60000); return m < 1 ? "now" : m < 60 ? m + " min" : m < 1440 ? Math.floor(m / 60) + " h" : Math.floor(m / 1440) + " d"; };
var day = function (d) { return new Date(d).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" }); };
var clock = function (s) { s = Math.floor(s || 0); return Math.floor(s / 60) + ":" + ("0" + s % 60).slice(-2); };
var bytes = function (n) { return n >= 1e9 ? (n / 1073741824).toFixed(1) + " GB" : n >= 1e6 ? Math.round(n / 1048576) + " MB" : Math.max(1, Math.round(n / 1024)) + " KB"; };
var by = function (L, id) { return (L || []).filter(function (x) { return x.id === id; })[0]; };
var I = function (p) { return '<svg viewBox="0 0 18 18" aria-hidden="true"><path d="' + p + '"/></svg>'; };
var IC = { back: I("M11 4L6 9l5 5"), list: I("M3 4.5h12M3 9h12M3 13.5h12"), inbox: I("M2.5 10h4l1 2h3l1-2h4M2.5 10l2-6h9l2 6v4.5h-13z"), plus: I("M9 3.5v11M3.5 9h11"), user: I("M9 9a3 3 0 100-6 3 3 0 000 6zM3.5 15.5c.5-3 2.7-4.3 5.5-4.3s5 1.3 5.5 4.3"), play: I("M5.5 3.500v11l9-5.500z"), pause: I("M5 3.500h2.800v11H5zM10.2 3.500H13v11h-2.800z"), stop: '<svg viewBox="0 0 18 18" aria-hidden="true"><rect x="4.5" y="4.5" width="9" height="9" rx="1" fill="currentColor" stroke="none"/></svg>', send: I("M9 14.500v-11M4.5 8L9 3.5 13.5 8"), up: I("M9 11.500v-8M5.8 6.500L9 3.500l3.2 3M3.5 12v2.500h11V12"), down: I("M9 3.500v11M4.5 10L9 14.5 13.5 10") };
var KIND = { approve: "Approve", question: "Question", credits: "Credits", permission: "Permission", give: "Missing", told: "News" };
var SAYS = { waiting: "waiting", working: "working", ask: "waits for you", asked: "asks you", done: "done", stopped: "stopped", failed: "failed", "new": "new" };

var itemsOf = function (S, v, a) { return S.inbox.filter(function (i) { return i.video === v.id && (!a || i.agent === a.id); }); };
var calls = function (S, v) { return S.inbox.filter(function (i) { return i.open && i.kind !== "told" && (!v || i.video === v.id); }); };
/** an agent's state as the user should read it: one whose work stands at a gate waits for him */
var stateOf = function (S, v, a) { return a.state === "waiting" && itemsOf(S, v, a).some(function (i) { return i.open && (i.kind === "approve" || i.kind === "give"); }) ? "ask" : a.state; };
var mark = function (s, more) { return '<span class="st s-' + s + '"><i class="dot"></i>' + (SAYS[s] || esc(s)) + (more || "") + "</span>"; };
var vstate = function (S, v) { return v.state === "waiting" && calls(S, v).length ? "ask" : v.state; };
var strip = function (S, v) { return '<div class="seg" aria-hidden="true">' + v.agents.map(function (a) { var s = stateOf(S, v, a); return '<i class="s-' + s + '">' + (/working|stopped|failed/.test(s) ? '<b style="width:' + Math.max(14, Math.round(100 * a.share)) + '%"></b>' : "") + "</i>"; }).join("") + "</div>"; };
var modelOf = function (a) { return a.kind === "tool" ? "Tool: code, no model" : esc(a.model) + (a.kind === "crew" ? ' · <span class="k">crew</span>' : ""); };
var creditBar = function (v) { var top = v.ceiling || v.expected || 1; return '<div class="bar' + (v.credits > v.expected ? " over" : "") + '"><i style="width:' + Math.min(100, 100 * v.credits / top) + '%"></i>' + (v.expected ? '<u style="left:' + 100 * v.expected / top + '%"></u>' : "") + "</div>"; };
var lines = function (t, big) { return '<div class="txt' + (big ? " big" : "") + '">' + String(t).split("\n").map(function (l, i) { return "<div><i>" + (i + 1) + "</i><span>" + esc(l) + "</span></div>"; }).join("") + "</div>"; };

var box = function (S, v, a) {
  var s = stateOf(S, v, a), over = itemsOf(S, v, a).some(function (i) { return i.kind === "credits" && i.open; }), part = a.share > 0 && a.share < 1;
  return '<button class="box ' + a.kind + " s-" + s + '" data-go="agent/' + v.id + "/" + a.id + '"><div class="l"><b class="cut">' + esc(a.name) + "</b>" + mark(s, part && s !== "asked" ? " " + Math.round(100 * a.share) + "%" : "") + "</div>" +
    '<div class="m"><span class="cut">' + modelOf(a) + "</span>" + (a.credits ? '<span class="cr' + (over ? " over" : "") + '">' + num(a.credits) + " cr</span>" : "") + "</div>" +
    (a.work && s !== "done" && s !== "ask" && s !== "asked" ? '<p class="wk">' + esc(a.work) + "</p>" : "") + (part ? '<span class="sh"><i style="width:' + 100 * a.share + '%"></i></span>' : "") + "</button>";
};
/** a thing an agent wants or told, answerable where it stands. U: what the page remembers (choice picked, text typed) */
var ask = function (S, U, i, where) {
  var v = by(S.videos, i.video), a = by(v.agents, i.agent), h = "", pick = U.pick[i.id] || i.guess || "", own = U.draft["own-" + i.id] || "", dis = U.busy ? " disabled" : "";
  if (!i.open) { var o = U.open[i.id]; return '<button class="was' + (o ? " open" : "") + '" id="i-' + i.id + '" data-act="unfold" data-id="' + i.id + '"><div class="l"><span class="cut">' + esc(i.title) + '</span><em class="cut">' + esc(i.answer) + "</em></div>" + (o ? "<p>" + esc(i.text) + "</p>" + (i.cost ? "<p>" + esc(i.cost) + "</p>" : "") : "") + "</button>"; }
  h = '<section class="askp ' + i.kind + (U.aim === i.id ? " aim" : "") + '" id="i-' + i.id + '"><div class="h"><b>' + KIND[i.kind] + "</b>" + (where ? "" : "<span>" + esc(a ? a.name : "") + "</span>") + (i.kind === "question" ? "<span>· " + (i.waits === false ? "goes on with its guess" : "waits for your answer") + "</span>" : "") + '<span class="n">' + ago(i.at) + "</span></div><h3>" + esc(i.title) + "</h3><p>" + esc(i.text) + "</p>";
  if (i.kind === "approve") {
    if (where !== "read") h += U.text[i.resource] == null ? "" : '<div data-go="read/' + v.id + "/" + i.resource + '">' + lines(U.text[i.resource].split("\n").slice(0, 8).join("\n")) + "</div>";
    h += '<p class="cost">' + esc(i.cost) + '</p><div class="go"><button class="b sm" data-act="tonote" data-v="' + v.id + '" data-a="' + i.agent + '">Note</button>' + (where !== "read" ? '<button class="b sm" data-go="read/' + v.id + "/" + i.resource + '">Open</button>' : "") + '<button class="b main" data-act="approve" data-id="' + i.id + '"' + dis + ">Approve</button></div>";
  } else if (i.kind === "question") {
    h += '<div class="opts">' + (i.choices || []).map(function (c) { return '<button class="opt' + (!own && pick === c ? " on" : "") + '" data-act="pick" data-id="' + i.id + '" data-c="' + esc(c) + '"><i class="o"></i><span>' + esc(c) + "</span>" + (c === i.guess ? "<small>its guess</small>" : "") + "</button>"; }).join("") + '<input data-d="own-' + i.id + '" value="' + esc(own) + '" placeholder="Another answer" enterkeyhint="done"></div><p class="cost">' + esc(i.cost) + '</p><div class="go"><button class="b main" data-act="answer" data-id="' + i.id + '"' + (own || pick ? dis : " disabled") + ">Answer</button></div>";
  } else if (i.kind === "give") {
    var n = by(v.needs, i.needs), u = U.ups.filter(function (x) { return x.need === i.needs; })[0];
    h += u ? '<div class="bar" style="margin-top:12px"><i style="width:' + 100 * u.have / u.size + '%;background:var(--accent)"></i></div><p class="cost n" style="border:0;margin:0">' + esc(u.name) + " · " + bytes(u.have) + " of " + bytes(u.size) + "</p>" : n ? '<div class="go"><label class="b main file">' + IC.up + "Give " + esc(n.name.toLowerCase()) + '<input type="file" data-file="' + v.id + '" data-need="' + n.id + '"' + accept(n.kind) + "></label></div>" : "";
  } else {
    h += (i.cost ? '<p class="cost">' + esc(i.cost) + "</p>" : "") + '<div class="go">' + (i.kind === "told" ? ["Seen"] : i.choices || ["Seen"]).slice().reverse().map(function (c) { return '<button class="b' + (c === (i.guess || "Go on") ? " main" : "") + '" data-act="say" data-id="' + i.id + '" data-c="' + esc(c) + '"' + dis + ">" + esc(c) + "</button>"; }).join("") + "</div>";
  }
  return h + "</section>";
};
var accept = function (k) { return { video: ' accept="video/*"', sound: ' accept="audio/*"', picture: ' accept="image/*"', pictures: ' accept="image/*"' }[k] || ""; };
var wire = function (c, end, crew) { return '<i class="w ' + c + (end ? " a" : " s") + (crew ? " crew" : "") + '"></i>'; };
var pill = function (S, v, m) { var w = S.inbox.some(function (i) { return i.open && i.kind === "approve" && i.resource === m.id; }); return '<button class="pill ' + (w ? "ask" : "ok") + (m.from === "you" ? " you" : "") + '" data-go="' + (m.kind === "video" && m.from !== "you" && v.preview ? "preview/" + v.id : "read/" + v.id + "/" + m.id) + '"><i class="dot"></i><span class="cut">' + esc(m.name) + "</span>" + (m.v > 1 ? "<small>v" + m.v + "</small>" : "") + "</button>"; };
/** pills two by two on the line, joined to it by a fork; out: they come out of an agent (a fork above as well) */
var rows = function (P, c, out) {
  var h = "";
  for (var i = 0; i < P.length; i += 2) { var two = P.length > i + 1; if (out || i) h += wire(c); h += (two && (out || i) ? '<i class="fork up ' + c + '"></i>' : "") + '<div class="pills ' + (two ? "two" : "one") + '">' + P.slice(i, i + 2).join("") + "</div>" + (two ? '<i class="fork ' + c + '"></i>' : ""); }
  return h;
};
/** the workflow of a video from top to bottom */
var upright = function (S, U, v) {
  var h = "", used = {}, given = [], c = "lit";
  v.materials.forEach(function (m) { if (!by(v.agents, m.from) && !v.agents.some(function (a) { return a.name === m.from; })) given.push(pill(S, v, m)); });
  U.ups.forEach(function (u) { if (u.video === v.id && !u.need) given.push('<div class="pill you"><i class="dot"></i><span class="cut">' + esc(u.name) + "</span><small>" + (u.error ? "failed" : Math.floor(100 * u.have / u.size) + "%") + '</small><span class="up"><i style="width:' + 100 * u.have / u.size + '%"></i></span></div>'); });
  h += rows(given, "lit");
  (v.needs || []).forEach(function (n) { var i = S.inbox.filter(function (x) { return x.open && x.video === v.id && x.needs === n.id; })[0]; if (given.length) h += wire("hold"); c = "hold"; if (i) { used[i.id] = 1; h += ask(S, U, i); } else h += '<label class="pill you ask"><i class="dot"></i><span class="cut">' + esc(n.name) + '</span><small>give</small><input type="file" data-file="' + v.id + '" data-need="' + n.id + '"' + accept(n.kind) + "></label>"; });
  var first = !h, prev = c === "hold" ? "ask" : "done";
  v.agents.forEach(function (a) {
    var s = stateOf(S, v, a), begun = a.share > 0 || s !== "waiting", mine = itemsOf(S, v, a).filter(function (i) { return !used[i.id]; }), P = v.materials.filter(function (m) { return m.from === a.name; });
    c = prev === "ask" || (prev === "asked" && !begun) ? "hold" : (prev === "done" && v.state !== "new") || begun ? "lit" : "";
    if (!first) h += wire(c, true, a.kind === "crew"); first = false; h += box(S, v, a);
    mine.filter(function (i) { return i.kind !== "approve"; }).forEach(function (i) { h += wire(i.open && i.kind !== "told" ? "hold" : begun ? "lit" : "") + ask(S, U, i); });
    if (P.length) h += rows(P.map(function (m) { return pill(S, v, m); }), "lit", true);
    mine.filter(function (i) { return i.kind === "approve"; }).forEach(function (i) { h += wire(i.open ? "hold" : "lit") + '<i class="gate' + (i.open ? "" : " ok") + '"></i>' + wire(i.open ? "hold" : "lit") + ask(S, U, i); });
    prev = s;
  });
  return h;
};
