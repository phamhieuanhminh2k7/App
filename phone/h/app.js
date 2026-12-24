// Design H: the owner's four places, with D and E's blocks and the first round's substance. Everything is drawn from PhoneAPI.state();
// the page itself only remembers what is open, what was just touched and what is being sent.
(function () {
  var $ = function (id) { return document.getElementById(id); }, app = $("app"), view = $("view"), Q = new URLSearchParams(location.search);
  var esc = function (s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return "&#" + c.charCodeAt(0) + ";"; }); };
  var svg = function (d, c) { return '<svg viewBox="0 0 24 24" aria-hidden="true"' + (c ? ' class="' + c + '"' : "") + ">" + d + "</svg>"; };
  var I = { back: svg('<path d="M15 5l-7 7 7 7"/>'), next: svg('<path d="M9 5l7 7-7 7"/>', "nx"), x: svg('<path d="M6 6l12 12M18 6L6 18"/>'), plus: svg('<path d="M12 5v14M5 12h14"/>'), send: svg('<path d="M12 19V5M6 11l6-6 6 6"/>'),
    play: svg('<path d="M8 5.5v13l11-6.5z"/>'), pause: svg('<path d="M7 5.5h3.500v13H7zM13.500 5.500H17v13h-3.500z"/>'), ok: svg('<path d="M5 12.5l4.5 4.5L19 7.5"/>', "ok"), file: svg('<path d="M7 3.500h7l4 4v13H7zM14 3.500v4h4"/>'),
    profile: svg('<circle cx="12" cy="8.5" r="3.75"/><path d="M4.75 20c.7-3.6 3.6-5.5 7.250-5.500s6.550 1.900 7.250 5.500"/>'),
    lead: svg('<circle cx="12" cy="6" r="2.750"/><circle cx="5.500" cy="18" r="2.250"/><circle cx="18.500" cy="18" r="2.250"/><path d="M12 8.750V12M5.500 15.750V14a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1.750"/>'),
    bell: svg('<path d="M6 10a6 6 0 0 1 12 0c0 5 2 6.500 2 6.500H4S6 15 6 10zM10 19.750a2.200 2.200 0 0 0 4 0"/>'),
    folder: svg('<rect x="3.500" y="8.500" width="17" height="11.500" rx="2"/><path d="M6 5.750h12M8.500 3.250h7"/>') };
  var WORKS = '<span class="works" aria-hidden="true"><i></i><i></i><i></i><i></i></span>', GRAB = '<div class="grab" data-act="close"><i></i></div>';
  // the made-up notifications said shorter; any other is drawn with its own words, two lines of them, the rest behind a touch
  var SHORT = {
    "Giant button: small and far, or filling the frame?": ["How big should the button look?", "Goes with its guess in 10 minutes. Changing it later costs 240 credits."],
    "The script v2 waits for your approval": ["Approve the new script?", "Makes the voice: about 900 credits."],
    "Above the expected credits": ["Keep spending on this video?", "This step used 3,286 credits, not 2,400."],
    "Go on after the PC slept?": ["Go on after the PC slept?", "The 7 places left cost about 700 credits."],
    "The conversation is missing": ["Send the conversation", "The video starts when it arrives."],
    "Stopped at the daily voice limit": ["Voice goes on at 09:00", ""] };
  var WORD = { waiting: "Waits for you", working: "Working", done: "Finished", "new": "Not started", stopped: "Stopped", failed: "Stopped by a problem", parked: "Resting" };      // the words of engine/standing.py
  var AWORD = { waiting: "Waiting", working: "Working", asked: "Asks you", done: "Done", stopped: "Stopped", failed: "Stopped" };
  var REACH = [["video", "This video"], ["kind", "This kind"], ["always", "Always"]];
  var TAB = { profile: "profile", assistant: "assistant", notifications: "notifications", projects: "projects", skill: "projects", video: "projects" };
  var DEEP = { projects: 1, skill: 2, video: 3, watch: 4 };
  var calm = matchMedia("(prefers-reduced-motion:reduce)");

  var AWAY = window.PhoneAway, wish = "", ringing = false;                    // AWAY: the way from outside (away.js; not in single.html). wish: the notification the page was opened for
  var S = null, base = "", param = "", over = "", drawn = {}, open = null, kept = {}, told = {}, sending = [], files = [], fresh = [], fileFor = "", seen = null, known = null, holdTill = 0, quietTill = 0, bannerTo = "", bannerT = 0, playT = 0, mine = [], off = "", asking = false, reach = "video", draft = "", making = false, all = false, tops = {}, from = null, pushed = false;
  var by = function (L, id) { return (L || []).filter(function (x) { return x.id === id; })[0]; };
  var video = function (id) { return by(S.videos, id); }, item = function (id) { return by(S.inbox, id); }, project = function (id) { return by(S.projects, id); };
  var agent = function (v, id) { return by((v || {}).agents, id) || {}; };
  var newest = function (a, b) { return a.at < b.at ? 1 : a.at > b.at ? -1 : 0; };
  var latest = function (L) { return L.slice().sort(function (a, b) { return a.updated < b.updated ? 1 : -1; }); };
  var put = function (el, html) { if (el && drawn[el.id] !== html) { drawn[el.id] = html; el.innerHTML = html; return true; } };
  var go = function (h, instead) { pushed = !instead && location.hash !== "#" + h && /^(text|notyet|write|agent|new|fix|whose|which|watching)\b/.test(h); if (instead || location.hash === "#" + h) history.replaceState(null, "", "#" + h); else history.pushState(null, "", "#" + h); draw(true); };
  var here = function () { return base + (param ? "/" + param : ""); };
  var kindOf = function (i) { return i.kind === "approve" ? "approve" : i.kind === "give" ? "give" : (i.choices || []).length ? "choose" : i.kind === "question" ? "write" : ""; };
  var dotOf = function (v) { return v.state === "waiting" ? "asked" : v.state === "new" ? "idle" : v.state === "parked" ? "stopped" : v.state; };
  var can = function (i) { return i.open && i.kind !== "told" && !told[i.id]; };     // it can still be answered; "aside": he said "Not yet" and it stays there quietly
  var waits = function (i) { return !!i.counts && can(i) && !i.aside; };      // counts: the PC's one rule of what waits for him; the rest is only what was touched here a moment ago
  var need = function (i) { return by((video(i.video) || {}).needs, i.needs) || {}; }, real = function () { return PhoneAPI.mode() === "live"; };
  var waiting = function (test) { return S.inbox.filter(function (i) { return waits(i) && (!test || test(i)); }).sort(newest); };
  var made = function (i) { return i.title.replace(/( v\d+)? waits for your approval$/, ""); };
  var low = function (s) { return s.charAt(0).toLowerCase() + s.slice(1); };
  var num = function (n) { return Number(n || 0).toLocaleString("en-US"); };
  var more = function (i) { var t = String(i.text || "").trim(); return t.indexOf(i.title) === 0 ? t.slice(i.title.length).trim() : t; };
  var words = function (i) { return !real() && SHORT[i.title] || [i.kind === "approve" && made(i) !== i.title ? "Approve " + low(made(i)).replace(/^the /, / v\d+ waits/.test(i.title) ? "the new " : "the ") + "?" : i.title, i.kind === "approve" ? i.cost || i.text || "" : more(i) || i.cost || ""]; };
  var plain = function (t) { return String(t || "").split("\n").map(function (x) { return x.replace(/^\s*#+\s*/, "").trim(); }).filter(Boolean); };
  var ago = function (t) { var m = Math.max(0, Math.round((Date.now() - new Date(t)) / 60000)); return m < 1 ? "now" : m < 60 ? m + " min" : m < 1440 ? Math.floor(m / 60) + " h" : Math.floor(m / 1440) + " d"; };
  var share = function (v) { return v.state === "done" ? 1 : v.agents.length ? v.agents.reduce(function (n, a) { return n + (a.share || 0); }, 0) / v.agents.length : 0; };
  var clock = function (s) { return s ? Math.floor(s / 60) + ":" + ("0" + Math.round(s % 60)).slice(-2) : ""; };
  var bar = function (n) { return '<div class="bar"><i style="width:' + Math.round(n * 100) + '%"></i></div>'; };
  var many = function (n, w) { return n + " " + w + (n === 1 ? "" : "s"); };
  var busy = function (v) { return v.agents.filter(function (g) { return g.state === "working"; }).sort(function (x, y) { return y.share - x.share; })[0]; };
  var doing = function (v) {                                                 // one line of what a video does now
    var a = busy(v), f = v.agents.filter(function (g) { return g.state === "failed" || g.state === "stopped"; })[0], left = v.agents.filter(function (g) { return g.state !== "done"; });
    if (v.state === "working") return a ? a.work || a.name : "";
    if (v.state === "done") return clock(v.seconds) ? Math.round(v.seconds) + " seconds" : "";
    if (v.state === "waiting") { var w = waiting(function (i) { return i.video === v.id; })[0]; return w ? (agent(v, w.agent).name || "It") + " asks you" : S.inbox.some(function (i) { return i.video === v.id && i.aside && can(i); }) ? 'You said "Not yet"' : ""; }
    if (v.state === "new") return (v.needs || []).length ? v.needs[0].name + " is missing" : "";
    return f ? f.name + " stopped" : left.length ? many(left.length, "agent") + " left" : "";
  };
  var asks = function (v, g) { return waiting(function (i) { return i.video === v.id && i.agent === g.id && /^(approve|question|give)$/.test(i.kind); }).length > 0; };
  var stateOf = function (v, g) { return asks(v, g) ? "asked" : g.state === "asked" && !S.inbox.some(function (i) { return can(i) && i.video === v.id && i.agent === g.id; }) ? "working" : g.state; };      // answered here a moment ago: it goes on
  var strip = function (v) { return '<div class="strip">' + v.agents.map(function (g) { var s = stateOf(v, g), part = s === "working" || s === "stopped" || s === "failed"; return '<i class="' + s + '">' + (part ? '<b style="width:' + Math.round(Math.max(.08, g.share || 0) * 100) + '%"></b>' : "") + "</i>"; }).join("") + "</div>"; };
  var credits = function (v) { var top = Math.max(v.ceiling || 0, v.expected || 0, v.credits, 1); return '<div class="cr"><i style="width:' + 100 * v.credits / top + '%"' + (v.expected && v.credits > v.expected ? ' class="more"' : "") + "></i>" + (v.expected ? '<b style="left:' + 100 * v.expected / top + '%"></b>' : "") + "</div>"; };
  var live = function () { return S.videos.filter(function (v) { return v.at_work; }); };
  var now = function () { return /^Watching/.test(S.lead.now || "") && live().length ? "Watching " + many(live().length, "video") : /^Watching/.test(S.lead.now || "") ? "" : S.lead.now || ""; };

  // a frame: the real poster when there is one, otherwise a stand-in scene
  function pic(v) { var p = v.preview || {}; return p.poster ? '<img alt="" src="' + esc(p.poster) + '">' : scene(v); }
  function thumb(v) { return '<span class="th">' + pic(v) + "</span>"; }

  // a list whose rows keep their element, so that a block can open, settle and arrive softly
  function sync(box, rows, first) {
    if (!box) return; var old = {}, grew = false; [].forEach.call(box.children, function (c) { old[c._k] = c; });
    rows.forEach(function (r, n) {
      var c = old[r[0]]; delete old[r[0]];
      if (!c) { c = document.createElement("div"); c._k = r[0]; c.className = r[1] + (first ? "" : " in"); c.innerHTML = r[2]; grew = true; }
      else if (c._c !== r[1] || c._h !== r[2]) {
        var turned = c._c !== r[1], h0 = turned && c.offsetHeight, i = c.querySelector(".bar i"), w = i && /width:(\d+)%/.exec(r[2]);
        if (turned) c.className = r[1];
        if (w && c._h.replace(/width:\d+%/, "") === r[2].replace(/width:\d+%/, "")) i.style.width = w[1] + "%"; else if (c._h !== r[2]) c.innerHTML = r[2];
        if (turned && !calm.matches && c.animate) { c.animate([{ height: h0 + "px", overflow: "hidden" }, { height: c.offsetHeight + "px", overflow: "hidden" }], { duration: 230, easing: "cubic-bezier(.2,.7,.2,1)" }); [].forEach.call(c.children, function (x) { x.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 230 }); }); }
      }
      c._c = r[1]; c._h = r[2];
      if (box.children[n] !== c) box.insertBefore(c, box.children[n] || null);
    });
    Object.keys(old).forEach(function (k) { old[k].remove(); });
    return grew;
  }

  // ---- a file he sent that is not used: still coming, arrived and waiting for his one tap, or never finished
  var use = function (u, need, text) { return '<button class="b mid" data-act="use" data-id="' + esc(u.id) + '" data-n="' + esc(need) + '"><span>Use ' + esc(text) + "</span></button>"; };
  var weigh = function (n) { return n >= 1e9 ? (n / 1e9).toFixed(1) + " GB" : n >= 1e5 ? (n / 1e6).toFixed(1) + " MB" : Math.max(1, Math.round(n / 1e3)) + " KB"; };
  function sent(u) {
    var part = u.state === "coming", t = u.state === "gone" ? "Did not arrive whole" : part ? weigh(u.have) + " of " + weigh(u.size) + " arrived. Choose the same file again to go on" : "Arrived, not used yet";
    return ["f" + u.id, "n quiet fresh sent", '<div class="line">' + I.file + '<span class="duo"><b>' + esc(u.name) + "</b><small>" + esc(t) + "</small></span></div>" + (u.why ? '<p class="p">' + esc(u.why) + "</p>" : "") + (u.fits.length ? '<div class="pick">' + u.fits.map(function (n) { return use(u, n.id, "as " + low(n.name)); }).join("") + "</div>" : "")];
  }

  // ---- the block: one thing an agent wants, with its answers
  function buttons(i) {
    var k = kindOf(i), g = i.guess, there = base === "video" ? [] : S.uploads.filter(function (u) { return u.video === i.video && u.state === "unused" && by(u.fits, i.needs); }), up = sending.filter(function (u) { return u.card === i.id; })[0], id = esc(i.id);
    if (k === "approve") return '<div class="pick two"><button class="b main" data-act="yes" data-id="' + id + '"><span>Approve</span></button><button class="b" data-go="notyet/' + id + '"><span>Not yet</span></button></div>';
    if (k === "give") { var text = /^(text|list)$/.test(need(i).kind); return up ? '<div class="upl"><span>' + esc(up.name) + "</span>" + bar(up.have) + "</div>" : '<div class="pick">' + there.map(function (u) { return use(u, i.needs, u.name); }).join("") + (text ? '<button class="b main mid" data-go="write/' + id + '"><span>Write it</span></button>' : "") + '<button class="b mid' + (text ? "" : " main") + '" data-act="give" data-id="' + id + '"><span>Choose the file</span></button>' + (i.choices || []).map(function (c, n) { return '<button class="b mid" data-act="choose" data-id="' + id + '" data-n="' + n + '"><span>' + esc(c) + "</span></button>"; }).join("") + "</div>"; }
    if (k === "write") return '<div class="pick"><button class="b main mid" data-go="write/' + id + '"><span>Write it</span></button></div>';
    if (k !== "choose") return "";
    var two = i.choices.length === 2 && i.choices.join("").length < 26;
    return '<div class="pick' + (two ? " two" : "") + '">' + i.choices.map(function (c, n) { return '<button class="b' + (c === g || (!g && !n && i.kind === "permission") ? " main" : "") + '" data-act="choose" data-id="' + id + '" data-n="' + n + '"><span>' + esc(c) + "</span>" + (c === g && !two ? "<small>its guess</small>" : "") + "</button>"; }).join("") + "</div>";
  }
  var said = function (i) { return told[i.id] || (i.aside && i.open) ? "Not yet" : i.answer && i.answer !== "Seen" ? i.answer : ""; };
  function inside(i, v) {
    var w = words(i), h = '<p class="p">' + esc(w[1]) + "</p>";
    if (i.kind === "approve" && i.body) h = '<button class="quote" data-go="text/' + esc(i.id) + '"><span>' + esc(plain(i.body).slice(0, 2).join("\n")) + "</span><em>Read " + esc(low(made(i))) + I.next + "</em></button>" + h;
    if (i.kind === "credits" && v.ceiling) h += '<div class="spent">' + credits(v) + "<span>" + num(v.credits) + "</span><span>" + num(v.ceiling) + " ceiling</span></div>";
    return h + buttons(i);
  }
  function block(i) {                                                        // in Notifications: whose it is, what it asks, the answers
    var v = video(i.video) || { agents: [], id: i.video }, w = words(i), id = esc(i.id);
    if (!waits(i)) return ["i" + i.id, "n quiet" + (kept[i.id] ? " fresh" : ""), '<button class="line" data-go="' + (can(i) ? "text/" + id : "video/" + esc(v.id)) + '">' + (can(i) ? '<i class="dot stopped"></i>' : said(i) ? I.ok : '<i class="dot ' + (v.state === "done" ? "done" : "stopped") + '"></i>') + '<span class="duo"><b>' + esc(w[0]) + "</b><small>" + esc(i.aside && can(i) && !kept[i.id] ? v.title : said(i) || v.title) + "</small></span><time>" + ago(i.at) + "</time></button>"];
    return ["i" + i.id, "n", '<div class="h"><button class="tv" data-go="video/' + esc(v.id) + '" aria-label="' + esc(v.title) + '">' + thumb(v) + '</button><button class="tt" data-go="text/' + id + '"><span class="m"><span>' + esc(agent(v, i.agent).name || "Video") + "</span><time>" + ago(i.at) + '</time></span><span class="of">' + esc(v.title) + '</span></button></div><button class="t" data-go="text/' + id + '">' + esc(w[0]) + "</button>" + inside(i, v)];
  }
  function own(i, one) {                                                     // on a video's page: closed to one line until it is touched
    var v = video(i.video), w = words(i), id = esc(i.id), is = waits(i) && (one || open === i.id);
    if (can(i) && i.aside) return ["i" + i.id, "n quiet fresh", '<button class="line" data-go="text/' + id + '"><i class="dot stopped"></i><span class="duo"><b>' + esc(w[0]) + "</b><small>Not yet</small></span>" + I.next + "</button>"];
    if (!waits(i)) return ["i" + i.id, "n quiet fresh", '<div class="line">' + I.ok + '<span class="duo"><b>' + esc(w[0]) + "</b><small>" + esc(said(i)) + "</small></span></div>"];
    if (!is) return ["i" + i.id, "n shut", '<button class="line" data-act="open" data-id="' + id + '"><i class="dot asked"></i><span class="duo"><b>' + esc(w[0]) + "</b><small>" + esc(agent(v, i.agent).name || "Video") + "</small></span>" + I.next + "</button>"];
    return ["i" + i.id, "n", '<button class="tt solo" data-go="text/' + id + '"><span class="m"><i class="dot asked"></i><span>' + esc(agent(v, i.agent).name || "Video") + "</span><time>" + ago(i.at) + '</time></span></button><button class="t" data-go="text/' + id + '">' + esc(w[0]) + "</button>" + inside(i, v)];
  }

  // ---- the screens
  var SCREEN = {
    signin: function () { return '<form class="plain" id="signin"><h1>Sign in</h1><input class="field" id="email" type="email" required autocomplete="email" inputmode="email" placeholder="Email" aria-label="Email"><button class="b main mid">Continue</button><p class="err" role="alert"></p></form>'; },
    pair: function () { return '<div class="head"><button class="ic" data-act="signout" aria-label="Back">' + I.back + '</button></div><form class="plain" id="pair"><h1>Type the code your PC shows</h1><div class="code"><span class="here"></span><span></span><span></span><span></span><span></span><span></span><input id="code" inputmode="numeric" autocomplete="one-time-code" maxlength="6" aria-label="Code"></div><p class="err" role="alert"></p></form>'; },
    lock: function () {
      var d = new Date(), i = waiting()[0], n = S.inbox.filter(function (x) { return x.kind === "told" && (video(x.video) || {}).state === "done"; }).sort(newest)[0];
      var push = function (x, to) { var v = video(x.video); return '<button class="push" data-go="' + to + '">' + thumb(v) + "<span><u>" + esc(agent(v, x.agent).name) + "<i>" + ago(x.at) + "</i></u><b>" + esc(words(x)[0]) + "</b><em>" + esc(v.title) + "</em></span></button>"; };
      return '<div class="lock"><div class="day">' + d.toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long" }) + '</div><div class="clock">' + d.getHours() + ":" + ("0" + d.getMinutes()).slice(-2) + "</div>" + (i ? push(i, "notifications/" + esc(i.id)) : "") + (n ? push(n, "video/" + esc(n.video)) : "") + "</div>"; },
    profile: function () {
      var a = S.account, p = S.pc, L = p.limits || {}, day = a.renews && new Date(a.renews).toLocaleDateString("en-GB", { day: "numeric", month: "long" });
      var lim = function (t, n) { return n == null || n === "" ? "" : '<div class="lim"><span>' + t + "</span>" + bar(n / 100) + "<em>" + n + "%</em></div>"; };
      var has = function (x) { return x !== "" && x != null; }, plan = a.plan ? '<div class="set"><span>' + esc(a.plan) + " plan</span><em>" + (day ? "Renews " + day : "") + "</em></div>" : "";
      return '<div class="head"><h1>' + esc(a.name || a.email || "Profile") + '</h1></div><div class="scroll acc" id="scroll">' + (has(a.credits) ? '<div class="card"><div class="big">' + num(a.credits) + '</div><p>credits left</p>' + (has(a.spent_month) ? '<div class="set"><span>Used this month</span><em>' + num(a.spent_month) + "</em></div>" : "") + plan + "</div>" : a.plan ? '<div class="card one">' + plan + "</div>" : "") + '<div class="card"><div class="pc"><i class="dot ' + (p.state === "on" ? "done" : "stopped") + '"></i><b>' + esc(p.name) + "</b><em>" + esc(p.state === "on" ? "On, " + p.working + " working" : p.state.charAt(0).toUpperCase() + p.state.slice(1) + ", seen " + ago(p.seen)) + "</em></div>" + lim("5 hours", L.five_hours) + lim("Week", L.week) + (AWAY && AWAY.can() ? '<button class="set" data-act="ring"><span>Notifications on this phone</span><em>' + (AWAY.on() ? "On" : "Off") + "</em></button>" : "") + '<button class="set" data-act="unpair"><span>Pair another PC</span>' + I.next + '</button></div><button class="b mid out" data-act="signout">Sign out</button></div>'; },
    assistant: function () { return '<div class="head talk"><h1>' + esc(S.lead.name) + '</h1><button id="now" data-go="watching"></button></div><div id="lines" aria-live="polite"></div><form id="form"><button type="button" class="ic" data-act="attach" aria-label="Send a file">' + I.plus + '</button><textarea id="say" rows="1" autocomplete="off" enterkeyhint="send" placeholder="Message ' + esc(S.lead.name) + '" aria-label="Message"></textarea><button class="ic send" aria-label="Send">' + I.send + "</button></form>"; },
    notifications: function () { return '<div class="head"><h1>Notifications</h1><div class="chips">' + [["", "Waiting"], ["1", "All"]].map(function (c) { return '<button data-act="filter" data-id="' + c[0] + '" class="' + (all === !!c[0] ? "on" : "") + '">' + c[1] + "</button>"; }).join("") + '</div></div><div class="scroll" id="scroll"><div id="notes"></div></div>'; },
    projects: function () {
      return '<div class="head"><h1>Projects</h1></div><div class="scroll" id="scroll">' + (S.projects.length ? "" : '<p class="empty">No projects on the PC yet</p>') + S.projects.map(function (p) {
        var V = latest(S.videos.filter(function (v) { return v.project === p.id; })), c = V.filter(function (v) { return v.state !== "new"; })[0] || V[0], w = waiting(function (i) { return V.some(function (v) { return v.id === i.video; }); }).length, on = V.filter(function (v) { return v.at_work; })[0];
        return '<button class="skill' + (V.length > 1 ? " pile" : "") + '" data-go="skill/' + esc(p.id) + '"><span class="pic">' + (p.cover ? '<img alt="" src="' + esc(p.cover) + '">' : c ? pic(c) : scene({ id: p.id, project: p.id })) + (w ? '<em class="badge">' + w + (w === 1 ? " waits" : " wait") + "</em>" : "") + '</span><span class="cap"><span class="r"><b>' + esc(p.name) + "</b><i>" + many(V.length, "video") + '</i></span><span class="k">' + (on ? '<i class="dot working"></i><span>' + esc(doing(on)) + "</span>" : "<span>" + esc(p.kind || many(p.agents, "agent")) + "</span>") + "</span>" + (on ? strip(on) : "") + "</span></button>"; }).join("") + "</div>"; },
    skill: function () {
      var p = project(param); if (!p) return SCREEN.projects(); var V = latest(S.videos.filter(function (v) { return v.project === p.id; }));
      return '<div class="head"><button class="ic" data-go="projects" aria-label="Projects">' + I.back + "</button><h1>" + esc(p.name) + '</h1></div><div class="scroll" id="scroll"><p class="about">' + (p.kind ? esc(p.kind) + "<br>" : "") + many(p.agents, "agent") + (p.learnt ? ", " + many(p.learnt, "rule") + " learnt" : "") + '</p>' + (V.length ? "" : '<p class="empty">No videos yet</p>') + '<div class="grid' + (V.length < 3 ? " g" + V.length : "") + '">' + V.map(function (v) {
        var n = waiting(function (i) { return i.video === v.id; }).length, on = v.state === "working";
        return '<button class="tile' + (v.state === "new" ? " dim" : "") + '" data-go="video/' + esc(v.id) + '"><span class="pic">' + pic(v) + (n ? '<em class="badge">' + n + (n === 1 ? " waits" : " wait") + "</em>" : "") + (v.preview ? '<span class="play">' + I.play + "</span><time>" + clock(v.preview.seconds || v.seconds) + "</time>" : "") + (on ? bar(share(v)) : "") + "</span><b>" + esc(v.title) + '</b><span class="s"><i class="dot ' + dotOf(v) + '"></i>' + esc(WORD[v.state] || v.state) + (on ? " " + Math.round(share(v) * 100) + "%" : "") + '</span><span class="s w1">' + esc(doing(v)) + "</span></button>"; }).join("") + '</div></div><div class="foot"><button class="b main mid" data-go="new/' + esc(p.id) + '">' + I.plus + "New video</button></div>"; },
    video: function () {
      var v = video(param); if (!v) return SCREEN.projects(); var p = project(v.project) || {};
      return '<div class="head vh"><button class="ic" data-go="skill/' + esc(v.project) + '" aria-label="' + esc(p.name) + '">' + I.back + '</button><div><small>' + esc(p.name) + "</small><h1>" + esc(v.title) + '</h1></div></div><div id="vstrip"></div><div class="scroll" id="scroll" data-v="' + esc(v.id) + '"><div class="first"><' + (v.preview ? 'button class="pic" aria-label="Play" data-go="watch/' + esc(v.id) + '"' : 'div class="pic none"') + ">" + pic(v) + (v.preview ? '<span class="play">' + I.play + "</span><time>" + clock(v.preview.seconds || v.seconds) + "</time>" : "<small>No preview yet</small>") + "</" + (v.preview ? "button" : "div") + '><div id="vnow"></div></div><div id="vwaits"></div><div id="vfiles"></div><h2 class="sub"><span>Agents</span><span id="vdone"></span></h2><div class="card ags" id="vags"></div></div>'; },
    watch: function () {
      var v = video(param); if (!v || !v.preview) return SCREEN.video(); var u = v.preview.url, len = clock(v.preview.seconds || v.seconds);
      return '<div class="head"><button class="ic" data-go="video/' + esc(v.id) + '" aria-label="Close">' + I.x + '</button><h1 class="small">' + esc(v.title) + '</h1></div><div class="large"><button class="pic" data-act="play" aria-label="Play">' + (u ? '<video playsinline preload="metadata" src="' + esc(u) + '"' + (v.preview.poster ? ' poster="' + esc(v.preview.poster) + '"' : "") + "></video>" : pic(v)) + '<span class="play"' + (u || !real() ? "" : " hidden") + ">" + I.play + '</span></button><p class="making" id="making"></p><div class="time"><span id="at">0:00</span><div class="bar"><i id="played" style="width:0"></i></div><span>' + len + '</span></div></div><div class="foot"><button class="b mid" data-go="' + (real() ? "whose/" : "fix/") + esc(v.id) + '">Change something</button></div>'; }
  };

  function videoParts(firstTime) {
    var v = video(param); if (!v || !$("vnow")) return;
    var L = S.inbox.filter(function (i) { return i.video === v.id && (can(i) || kept[i.id]); }).sort(newest), W = L.filter(waits), on = v.at_work, s = dotOf(v), line = doing(v);
    put($("vstrip"), strip(v));
    put($("vnow"), '<p class="st"><i class="dot ' + esc(s) + '"></i>' + esc(WORD[v.state] || v.state) + '</p>' + (on ? v.agents.filter(function (g) { return g.work && /^(working|stopped)$/.test(g.state); }).sort(function (a, b) { return (b.state === "working") - (a.state === "working"); }).slice(0, 2).map(function (g) { return '<p class="do"><small>' + esc(g.name) + "</small>" + esc(g.state === "stopped" ? "Stopped at " + Math.round(g.share * 100) + "%" : g.work) + "</p>"; }).join("") : line ? '<p class="do">' + esc(line) + "</p>" : "") + '<p class="c"><b>' + num(v.credits) + "</b>" + (v.expected ? " of " + num(v.expected) : "") + " credits</p>" + (v.expected || v.ceiling ? credits(v) : "") + (v.ceiling ? '<p class="ce">Ceiling ' + num(v.ceiling) + "</p>" : "") +
      (v.can_stop ? '<button class="b mid low" data-act="stop" data-id="' + esc(v.id) + '">Stop</button>' : v.state === "done" && v.preview ? '<button class="b mid low main" data-go="watch/' + esc(v.id) + '">Watch</button>' : /^(new|stopped|failed|parked)$/.test(v.state) && !W.some(function (i) { return i.kind === "permission"; }) && !(v.needs || []).length ? '<button class="b mid low main" data-act="run" data-id="' + esc(v.id) + '">' + (v.state === "new" ? "Start" : "Go on") + "</button>" : ""));
    sync($("vwaits"), L.map(function (i) { return own(i, W.length === 1); }), firstTime);
    sync($("vfiles"), S.uploads.filter(function (u) { return u.video === v.id && !sending.some(function (x) { return x.video === v.id && x.name === u.name; }); }).map(sent), firstTime);
    put($("vdone"), !v.agents.length ? "" : v.agents.filter(function (g) { return g.state === "done"; }).length + " of " + v.agents.length + " done");
    sync($("vags"), v.agents.map(function (g) {
      var s = stateOf(v, g), half = s === "working" || (s === "stopped" && g.share < 1) || s === "failed", work = s === "asked" || s === "waiting" || s === "done" ? "" : g.work;
      return ["g" + g.id, "ag " + s, '<button data-go="agent/' + esc(v.id) + "/" + esc(g.id) + '"><i class="dot ' + (s === "waiting" ? "idle" : s) + '"></i><span class="r"><b>' + esc(g.name) + "</b><em>" + (g.unused && s === "done" ? "Not used" : AWORD[s]) + (half && g.share ? " " + Math.round(g.share * 100) + "%" : "") + '</em></span><span class="r k"><span>' + (g.kind === "crew" ? '<u>Crew</u>' : g.kind === "tool" ? "Tool" : esc(g.model)) + (work ? " · " + esc(work) : g.kind === "crew" ? " · " + esc(g.model) : "") + "</span>" + (g.credits ? "<i>" + num(g.credits) + " cr</i>" : "") + "</span>" + (half ? bar(g.share) : "") + "</button>"]; }), firstTime);
  }

  // ---- notifications: what waits, then the rest; what was answered on this visit keeps its place
  function notes(firstTime) {
    var up = S.inbox.filter(function (i) { return waits(i) || kept[i.id]; }).sort(newest), later = S.inbox.filter(function (i) { return i.aside && can(i) && !kept[i.id]; }).sort(newest), down = all ? S.inbox.filter(function (i) { return up.indexOf(i) < 0 && later.indexOf(i) < 0; }).sort(newest) : [];
    sync($("notes"), up.map(block).concat(up.length ? [] : [["none", "empty" + (later.length || down.length ? " short" : ""), "Nothing waits"]], later.length ? [["later", "part", "Not yet"]] : [], later.map(block), down.length ? [["part", "part", "Earlier"]] : [], down.map(block)), firstTime);
  }
  function show(id) { var box = $("scroll"), c = [].filter.call(($("notes") || $("vwaits") || { children: [] }).children, function (x) { return x._k === "i" + id; })[0]; if (!c) return; var r = c.getBoundingClientRect(), b = box.getBoundingClientRect(); if (r.top < b.top || r.bottom > b.bottom - 8) box.scrollTo({ top: box.scrollTop + Math.min(r.top - b.top - 4, r.bottom - b.bottom + 14), behavior: calm.matches ? "auto" : "smooth" }); }

  // ---- the talk
  function line(l) {
    var i = l.card && item(l.card), v = l.video && video(l.video), h = "<div>" + esc(l.text) + "</div>";
    if ((l.choices || []).length) return h + '<section class="pick">' + l.choices.map(function (c) { return '<button class="b" data-act="tell"><span>' + esc(c) + "</span></button>"; }).join("") + "</section>";      // its question: what he touches is sent as his message
    var row = function (to, v, a, b) { return h + '<button class="row" data-go="' + to + '">' + thumb(v) + '<span class="duo"><b>' + esc(a) + "</b><small>" + b + "</small></span>" + I.next + "</button>"; };
    if (l.who === "you") return esc(l.text || l.file);
    if (i && video(i.video)) return row("notifications/" + esc(i.id), video(i.video), words(i)[0], waits(i) ? '<i class="dot asked"></i>Waits for you' : can(i) ? '<i class="dot stopped"></i>Not yet' : I.ok + "<span>" + esc(said(i) || "Settled") + "</span>");
    if (v) return row("video/" + esc(v.id), v, v.title, '<i class="dot ' + dotOf(v) + '"></i>' + esc(WORD[v.state] || v.state) + (v.state === "working" ? " " + Math.round(share(v) * 100) + "%" : ""));
    return h;
  }
  var when = function (t) { var d = new Date(t), n = Math.round((new Date().setHours(0, 0, 0, 0) - new Date(t).setHours(0, 0, 0, 0)) / 864e5); return (n < 1 ? "Today" : n === 1 ? "Yesterday" : d.toLocaleDateString("en-GB", { day: "numeric", month: "long" })) + " " + d.getHours() + ":" + ("0" + d.getMinutes()).slice(-2); };
  function lines(firstTime) {
    var box = $("lines"), key = function (l) { return l.at + l.who + (l.card || l.text); }, L = mine.length ? S.lead.lines.concat(mine).sort(function (a, b) { return a.at < b.at ? -1 : a.at > b.at ? 1 : 0; }) : S.lead.lines, t = Date.now(), wait = false; if (!seen) { seen = {}; L.forEach(function (l) { seen[key(l)] = 1; }); }
    var news = null, list = L.filter(function (l) { var k = key(l); if (seen[k]) return true; if (l.who !== "you" && t < holdTill) { wait = true; return false; } seen[k] = 1; if (l.who !== "you") news = l; return true; });
    if (wait) setTimeout(draw, holdTill - t + 20);
    if (!box) { if (news && t > quietTill && !real()) banner(S.lead.name, news.text, "assistant"); return; }
    var end = firstTime || box.scrollHeight - box.scrollTop - box.clientHeight < 80, up = sending.filter(function (u) { return u.talk; }), was = 0, rows = [];
    list.forEach(function (l) { if (new Date(l.at) - was > 36e5) rows.push(["t" + key(l), "when", when(l.at)]); was = +new Date(l.at); rows.push(["k" + key(l), "l " + (l.who === "you" ? "you" : "lead"), line(l)]); });
    up.forEach(function (u) { rows.push(["u" + u.id, "l you file", I.file + "<div><span>" + esc(u.name) + "</span>" + bar(u.have) + "</div>"]); });
    if (!rows.length && !wait) rows.push(["none", "empty", "Nothing has happened yet"]);
    if (wait) rows.push(["wave", "l lead thinks", WORKS]);
    var grew = sync(box, rows, firstTime);
    if (firstTime || (grew && end) || up.length) box.scrollTop = box.scrollHeight;
  }
  function banner(who, text, to) { bannerTo = to; $("banner").innerHTML = "<b>" + esc(who) + "</b><span>" + esc(text) + "</span>"; $("banner").classList.add("up"); clearTimeout(bannerT); bannerT = setTimeout(function () { $("banner").classList.remove("up"); }, 5000); }
  function arrived() {                                                       // a notification that was not there before
    var L = S.inbox.filter(function (i) { return known && !known[i.id]; }); known = known || {}; S.inbox.forEach(function (i) { known[i.id] = 1; });
    var i = L.sort(newest)[0]; if (i && !making && base !== "notifications" && base !== "lock" && !(base === "video" && param === i.video)) banner(agent(video(i.video), i.agent).name || (video(i.video) || {}).title, words(i)[0], "notifications/" + i.id);
  }

  // ---- the sheets: an agent, a text to read, "not yet", a new video, which video a file is for, what is being watched
  function agentSheet(el, p) {
    var v = video(p[1]), g = agent(v, p[2]); if (!g.id) return; var s = stateOf(v, g), q = waiting(function (i) { return i.video === v.id && i.agent === g.id; })[0];
    if (el._for !== over) { reach = "video"; el._for = over; el.innerHTML = GRAB + '<div id="who"></div><div id="last"></div><form id="teach"><textarea class="note" id="words" placeholder="Write a note" aria-label="Note"></textarea><div class="seg">' + REACH.map(function (r) { return '<button type="button" data-act="reach" data-id="' + r[0] + '" class="' + (r[0] === reach ? "on" : "") + '">' + r[1] + "</button>"; }).join("") + '</div><input class="field" id="why" placeholder="Why (optional)" aria-label="Why" hidden><button class="b main mid" disabled>Send</button></form>'; drawn.last = drawn.who = null; }
    put($("who"), "<h2>" + esc(g.name) + '</h2><p class="w"><span class="s ' + s + '"><i class="dot ' + (s === "waiting" ? "idle" : s) + '"></i>' + (g.unused && s === "done" ? "Not used" : AWORD[s]) + (s === "working" ? " " + Math.round(g.share * 100) + "%" : "") + "</span><span>" + (g.kind === "crew" ? "<u>Crew</u> · " + esc(g.model) : g.kind === "tool" ? "Tool" : esc(g.model)) + "</span>" + (g.credits ? "<span>" + num(g.credits) + " credits</span>" : "") + "</p>" + (s === "working" ? bar(g.share) + '<p class="do">' + esc(g.work) + "</p>" : ""));
    var L = (S.chats[p[1] + "/" + p[2]] || []).slice(-4), word = { kind: "This kind", always: "Always" };
    if (put($("last"), L.map(function (c) { return '<p class="' + (c.who === "you" ? "you" : "") + '">' + esc(c.text) + (word[c.reach] ? "<small>" + word[c.reach] + (c.reason ? ": " + esc(c.reason) : "") + "</small>" : "") + "</p>"; }).join("") + (q ? '<button class="row" data-act="to" data-id="' + esc(q.id) + '"><i class="dot asked"></i><span class="duo"><b>' + esc(words(q)[0]) + "</b></span>" + I.next + "</button>" : ""))) $("last").scrollTop = 1e5;
  }
  function pickVideo(title, V, act) { return GRAB + "<h2>" + title + '</h2><div class="rows">' + V.map(function (x) { return '<button class="row" ' + act + esc(x.id) + '">' + thumb(x) + '<span class="duo"><b>' + esc(x.title) + "</b><small>" + esc(doing(x)) + "</small>" + (x.at_work && !/which/.test(over) ? strip(x) : "") + "</span>" + I.next + "</button>"; }).join("") + "</div>"; }
  function sheet() {
    var el = $("over"), p = over.split("/"), i, key = over, v;
    if (p[0] === "agent") return agentSheet(el, p);
    if (p[0] === "which" || p[0] === "watching") key += S.v;
    if (el._for === key) return; el._for = key;
    var ask = function (id, h, ph) { el.innerHTML = GRAB + "<h2>" + h + '</h2><form id="' + id + '"><textarea class="note" id="words" placeholder="' + esc(ph) + '" aria-label="Note"></textarea><button class="b main mid" disabled>Send</button></form>'; };
    if (p[0] === "which") { el.innerHTML = pickVideo("Which video is it for?", S.videos.filter(function (x) { return x.state !== "done"; }).sort(function (a, b) { return (b.needs || []).length - (a.needs || []).length || (a.updated < b.updated ? 1 : -1); }).slice(0, 5), 'data-act="for" data-id="'); return; }
    if (p[0] === "watching") { el.innerHTML = pickVideo(live().length ? "Working now" : "Nothing is working", latest(live()), 'data-go="video/'); return; }
    if (p[0] === "new") { fresh = []; drawn.flist = null; el.innerHTML = GRAB + '<h2>New video</h2><form id="make"><input class="field" id="title" autocomplete="off" enterkeyhint="done" placeholder="Name" aria-label="Name"><div id="flist"></div><button type="button" class="b add" data-act="addfile">' + I.plus + '<span>Add files</span></button><p class="err" role="alert"></p><button class="b main mid" id="create" disabled>Create</button></form>'; return; }
    if (p[0] === "whose") { v = video(p[1]); el.innerHTML = GRAB + "<h2>Which agent should change it?</h2><div class=\"rows\">" + v.agents.map(function (g) { return '<button class="row slim" data-go="agent/' + esc(v.id) + "/" + esc(g.id) + '"><span class="duo"><b>' + esc(g.name) + "</b></span>" + I.next + "</button>"; }).join("") + "</div>"; return; }
    if (p[0] === "fix") { v = video(p[1]); ask("fix", "What should change?", "Message " + S.lead.name); return; }
    i = item(p[1]); if (!i) return; v = video(i.video);
    if (p[0] === "notyet") { ask("change", "What should change?", "Write to " + agent(v, i.agent).name); el.querySelector("form").lastChild.insertAdjacentHTML("beforebegin", '<button type="button" class="b mid gap" data-act="aside" data-id="' + esc(i.id) + '">Not yet, without a note</button>'); return; }
    if (p[0] === "write") { ask("write", i.kind === "question" ? words(i)[0] : made(i).replace(/ is (missing|needed)$/, ""), "Write it here"); return; }
    var paint = function (h) { if (over === key) el.innerHTML = GRAB + '<h2>' + esc(i.kind === "approve" ? made(i) : i.title) + '</h2><p class="w"><span>' + esc(agent(v, i.agent).name) + "</span><span>" + esc(v.title) + '</span></p><div class="read">' + h + "</div>" + (can(i) ? '<div class="end">' + buttons(i) + "</div>" : ""); }, q = '<p class="q">' + esc(i.text) + "</p>" + (i.cost ? '<p class="q">' + esc(i.cost) + "</p>" : "");
    if (i.kind !== "approve") return paint(q);
    PhoneAPI.resource(i.video, i.resource).then(function (r) { paint(String(r.text).split("\n").map(function (t) { var m = /^\s*#+\s*(.*)/.exec(t); return m ? "<h3>" + esc(m[1]) + "</h3>" : t.trim() || !real() ? "<p>" + esc(t) + "</p>" : ""; }).join("") + '<p class="q">' + esc(i.cost) + "</p>"); }, function (e) { paint('<p class="q">' + esc(e.message) + "</p>"); });
  }

  // ---- drawing it all
  function draw(turn) {
    $("off").textContent = off; app.classList.toggle("off", !!off); if (!S) return;
    var h = location.hash.slice(1).split("/").map(decodeURIComponent), was = base, wasAt = here(), b = h[0], p = h[1] || "", o = "", stay = base === "video" || base === "notifications";
    if (b === "text" || b === "notyet" || b === "write") { if (!item(p)) b = "video"; }
    if (b === "text" || b === "notyet" || b === "write") { o = b + "/" + p; b = stay ? base : "notifications"; p = base === "video" ? param : ""; } else if (b === "agent") { o = h.slice(0, 3).join("/"); b = "video"; } else if (b === "new") { o = "new/" + p; b = "skill"; } else if (b === "fix" || b === "whose") { o = b + "/" + p; b = "watch"; } else if (b === "which") { o = files.length ? "which" : ""; b = "assistant"; p = ""; } else if (b === "watching") { o = b; b = "assistant"; }
    if (b === "video" && !video(p) || b === "skill" && !project(p)) { b = "projects"; p = o = ""; }
    if (b === "watch" && !(video(p) || {}).preview) { b = video(p) ? "video" : "projects"; o = ""; }
    if (!SCREEN[b]) { b = waiting()[0] ? "notifications" : "assistant"; p = ""; }
    if (b !== "lock") { if (!S.signed) b = "signin"; else if (!S.paired) b = "pair"; else if (b === "signin" || b === "pair") { b = waiting()[0] ? "notifications" : "assistant"; p = ""; } if (b === "signin" || b === "pair") { o = ""; p = ""; } }
    var want = ""; if (b === "notifications") { want = p; p = ""; }
    if ($("scroll")) tops[wasAt] = $("scroll").scrollTop;
    base = b; param = p; over = o;
    var changed = wasAt !== here(), keys = app.classList.contains("keys"), box;
    app.className = (TAB[b] ? "tabbed " : "") + (b === "watch" ? "black " : "") + (o ? "over " : "") + (off ? "off " : "") + (keys ? "keys" : "");
    if (changed) { clearInterval(playT); kept = {}; open = null; if (was !== "video") all = b === "notifications" ? all : false; }
    if (changed || !/^(signin|pair|watch)$/.test(b)) {
      var html = SCREEN[b](), top = $("scroll") && $("scroll").scrollTop;
      if (drawn.view !== html) {
        drawn = { view: html, tabs: drawn.tabs, last: drawn.last, who: drawn.who, flist: drawn.flist }; view.innerHTML = html;
        var up = (DEEP[b] || 0) - (DEEP[was] || 0), inner = DEEP[b] && DEEP[was] && up;
        if ((box = $("scroll"))) box._top = changed ? (inner < 0 ? tops[here()] || 0 : 0) : top;
        if (changed && turn) { view.className = ""; void view.offsetWidth; if (from) { view.style.transformOrigin = from; } view.className = inner ? (up > 0 ? from ? "into" : "right" : "outof") : "fade"; }
        if (b === "assistant") { $("say").value = draft; size(); }
        var newBox = true;
      }
    }
    from = null;
    if (TAB[b]) {
      var n = waiting().length, t = function (id, icon, name, count) { return '<button data-go="' + id + '" class="' + (TAB[b] === id ? "on" : "") + '">' + icon + (count ? "<em>" + count + "</em>" : "") + "<span>" + esc(name) + "</span></button>"; };
      put($("tabs"), t("profile", I.profile, "Profile") + t("assistant", I.lead, S.lead.name) + t("notifications", I.bell, "Notifications", n) + t("projects", I.folder, "Projects"));
    }
    document.title = S.lead.name;
    if (b === "notifications") { notes(newBox); if (want) { history.replaceState(null, "", "#notifications"); wish = want; } if (wish && item(wish)) { want = wish; wish = ""; if (!waits(item(want)) && !all) { all = true; draw(); } setTimeout(function () { show(want); }, 30); } }      // one that is newer than what the page knows comes with the next look at the PC
    else wish = "";
    if (b === "video") videoParts(newBox); if (b === "watch" && newBox) watching();
    if (newBox && $("scroll")) $("scroll").scrollTop = $("scroll")._top || 0;
    if (b === "assistant") put($("now"), (S.lead.state === "working" && now() ? WORKS : "") + "<span>" + esc(now()) + "</span>");
    if (TAB[b]) lines(newBox);
    if (o) sheet(); else $("over")._for = "";
  }
  var EMPTY = function () { return { v: 0, signed: true, paired: false, account: {}, pc: { name: "PC", state: "off", limits: {} }, projects: [], videos: [], inbox: [], chats: {}, uploads: [], lead: { name: "Lead", state: "", now: "", lines: [] } }; };
  var turns = 0, load = function (turn) {
    var n = ++turns; asking = true;
    return PhoneAPI.state().then(function (s) { if (n !== turns) return; asking = false; off = ""; S = s; draw(turn === true); arrived(); },
      function (e) { if (n !== turns) return; asking = false; if (e.code === 401) { off = ""; S = S || EMPTY(); S.paired = false; } else { off = e.message + " Trying again."; if (S) S.pc.state = "off"; } draw(); });      // what was seen last stays on the page
  };
  var act = function (what, body) { return PhoneAPI.do(what, body).then(function (r) { return load().then(function () { return r; }); }, function (e) { banner(S.pc.name || "PC", e.message, ""); if (e.code !== 0) load(); throw e; }); };
  var close = function () { if (over === "which") files = []; if (document.activeElement) document.activeElement.blur(); if (pushed) { pushed = false; history.back(); } else go(here(), true); };

  function answered(btn, what, body) {                                       // the chosen button stays, the others fade, then the block settles into one quiet line where it is
    var box = btn.parentNode, id = body.id; if (box.classList.contains("chosen")) return; box.classList.add("chosen"); btn.classList.add("its"); btn.innerHTML = "<span>" + btn.firstChild.textContent + "</span>" + I.ok;
    setTimeout(function () { if (over) close(); settle(id); act(what, body).catch(function () { delete kept[id]; [].forEach.call(($("notes") || $("vwaits") || {}).children || [], function (c) { c._h = ""; }); draw(); }); }, 320);
  }
  function settle(id) { kept[id] = 1; quietTill = Date.now() + 1500; if (base === "video") open = (waiting(function (i) { return i.video === param && i.id !== id; })[0] || {}).id; }
  function say(text, about) {
    holdTill = Date.now() + 1300; draft = ""; if ($("say")) { $("say").value = ""; size(); }
    if (real()) return PhoneAPI.do("say", { text: text, video: about || "" }).then(function () { return load(); }, function (e) {      // what the PC refuses stands in the talk, on this phone only
      if (!e.code) { banner(S.pc.name || "PC", e.message, ""); draft = text; if ($("say")) { $("say").value = text; size(); } return; }
      var t = Date.now(), a = { who: "you", text: text, at: new Date(t).toISOString() }, b = { who: "lead", text: e.message, at: new Date(t + 1).toISOString() }; holdTill = 0; mine.push(a, b); mine = mine.slice(-20); draw(); });
    return act("say", { text: text, video: about || "" }).catch(function () { draft = text; if ($("say")) { $("say").value = text; size(); } });
  }
  function sendTo(id, L, card, talk, heard) {
    // files go one after the other, and each says from its start what it is for: the thing of the card he touched; without a card only where nothing has to be
    // guessed (one missing thing of its kind, one file of that kind). Any other arrives, and he says on the video's page what it is
    var is = function (x, f) { return !!x.kind && (f.type || "").indexOf(x.kind === "sound" ? "audio" : x.kind) === 0; }, asked = card && item(card) && item(card).needs, needs = ((video(id) || {}).needs || []).slice();
    var goal = function (f) { if (card) return asked || ""; var N = needs.filter(function (x) { return is(x, f); }); return N.length === 1 && L.filter(function (g) { return is(N[0], g); }).length === 1 ? N[0].id : ""; };
    return L.reduce(function (before, f) { return before.then(function () {
      var v = video(id), u = { id: Date.now() + f.name, video: id, name: f.name, have: 0, card: card, talk: talk }; sending.push(u); draw();
      return PhoneAPI.upload(id, f, goal(f), function (x) { u.have = x.size ? x.have / x.size : 1; if (heard) heard(f, u.have); draw(); }).then(function (r) { sending.splice(sending.indexOf(u), 1); if (r.used === false) banner(f.name, "Arrived, not used yet" + (r.problem ? ". " + r.problem : ""), "video/" + id); if (talk && !real()) return say("Sent " + f.name + " for \"" + v.title + "\""); return load(); }, function (e) { sending.splice(sending.indexOf(u), 1); banner(S.pc.name || "PC", e.message, ""); draw(); });
    }); }, Promise.resolve());
  }
  function flist() { put($("flist"), fresh.map(function (f, n) { return '<div class="f">' + I.file + "<div><span>" + esc(f.name) + "</span>" + (making ? '<div class="bar"><i id="f' + n + '" style="width:0"></i></div>' : "") + "</div></div>"; }).join("")); }
  function watching(old) {                                                    // the PC makes the small copy when it is first wanted; an address that got too old is asked for again
    var id = param, box = view.querySelector(".large .pic"), f = box && box.querySelector("video"); if (base !== "watch" || !real() || (f && !old)) return;
    PhoneAPI.watch(id).then(function (r) {
      if (base !== "watch" || param !== id || !$("making")) return; $("making").textContent = r.url ? "" : r.say;
      if (!r.url) { setTimeout(function () { watching(old); }, 2000); return; }
      var at = f ? f.currentTime : 0; if (f) f.remove(); else { var g = box.querySelector("img,svg.sc"); if (g) g.remove(); }
      f = document.createElement("video"); f.playsInline = true; f.preload = "metadata"; f.src = r.url; if (at) f.currentTime = at; box.insertBefore(f, box.firstChild); box.querySelector(".play").hidden = false; box.classList.remove("playing");
    }, function (e) { if ($("making")) $("making").textContent = e.message; setTimeout(function () { watching(old); }, 3000); });
  }
  document.addEventListener("error", function (e) { var t = e.target; if (t.tagName === "VIDEO") { if (t._again) return; t._again = 1; watching(true); } else if (t.tagName === "IMG") t.style.visibility = "hidden"; }, true);
  function play() {
    var hold = view.querySelector(".large .pic"), f = hold.querySelector("video"), v = video(param), len, t0, i = $("played"), on = !hold.classList.contains("playing"), at = function (s) { $("at").textContent = clock(Math.floor(s)) || "0:00"; }; hold.classList.toggle("playing", on); clearInterval(playT);
    if (!f && real()) { hold.classList.remove("playing"); return; }
    if (f) { if (on) f.play().catch(function () { hold.classList.remove("playing"); }); else f.pause(); if (on) playT = setInterval(function () { i.style.width = 100 * f.currentTime / (f.duration || 1) + "%"; at(f.currentTime); if (f.ended) { clearInterval(playT); hold.classList.remove("playing"); } }, 200); return; }
    len = (v.preview.seconds || 1) * 1000; t0 = Date.now() - (parseFloat(i.style.width) || 0) / 100 * len; if (!on) return;
    playT = setInterval(function () { var p = Math.min(1, (Date.now() - t0) / len); i.style.width = p * 100 + "%"; at(p * len / 1000); if (p === 1) { clearInterval(playT); hold.classList.remove("playing"); i.style.width = 0; at(0); } }, 200);
  }
  function size() { var s = $("say"); s.style.height = "48px"; s.style.height = Math.min(123, Math.max(48, s.scrollHeight)) + "px"; $("form").classList.toggle("full", !!s.value.trim()); }
  function choose(what) { fileFor = what; $("file").value = ""; $("file").multiple = what.indexOf("give/") !== 0; $("file").click(); }

  // ---- touches
  document.addEventListener("click", function (e) {
    var b = e.target.closest("[data-go],[data-act]"), a, i; if (!b) return;
    if (b.dataset.go) { if (/^(skill|tile|pic)\b/.test(b.className) || b.classList.contains("tv")) { var r = b.getBoundingClientRect(), o = app.getBoundingClientRect(); from = Math.round(r.left - o.left + r.width / 2) + "px " + Math.round(r.top - o.top + r.height / 2) + "px"; } go(b.dataset.go); return; }
    a = b.dataset.act; i = b.dataset.id;
    if (a === "close") close();
    else if (a === "open") { open = i; draw(); setTimeout(function () { show(i); }, 250); }
    else if (a === "to") { open = i; close(); setTimeout(function () { show(i); }, 250); }
    else if (a === "filter") { all = !!i; [].forEach.call(b.parentNode.children, function (c) { c.className = c === b ? "on" : ""; }); drawn.view = SCREEN.notifications(); kept = {}; $("scroll").scrollTop = 0; notes(); }
    else if (a === "yes") answered(b, "approve", { id: i });
    else if (a === "choose") answered(b, "answer", { id: i, choice: item(i).choices[+b.dataset.n] });
    else if (a === "aside") { quietTill = Date.now() + 1500; close(); settle(i); item(i).aside = true; draw(); act("not_yet", { id: i }).catch(function () { delete kept[i]; draw(); }); }
    else if (a === "give") choose("give/" + i);
    else if (a === "use") { if (b.disabled) return; b.disabled = true; quietTill = Date.now() + 1500; S.inbox.forEach(function (x) { var u = by(S.uploads, i); if (u && x.video === u.video && x.needs === b.dataset.n && x.open) kept[x.id] = 1; }); act("give_file", { upload: i, need: b.dataset.n }).catch(function () { b.disabled = false; }); }
    else if (a === "tell") say(b.textContent);
    else if (a === "attach") choose("talk");
    else if (a === "addfile") choose("new");
    else if (a === "for") { var L = files; files = []; go("assistant", true); sendTo(i, L, "", true); }
    else if (a === "reach") { reach = i; [].forEach.call(b.parentNode.children, function (c) { c.className = c === b ? "on" : ""; }); $("why").hidden = i === "video"; }
    else if (a === "run" || a === "stop") { quietTill = Date.now() + 1500; act(a, { video: i }).catch(function () { }); }
    else if (a === "play") play();
    else if (a === "banner") { $("banner").classList.remove("up"); if (bannerTo) go(bannerTo); }
    else if (a === "ring") { if (ringing) return; ringing = true; (AWAY.on() ? AWAY.quiet() : AWAY.push()).catch(function (e) { banner(S.pc.name || "PC", e.message, ""); }).then(function () { ringing = false; draw(); }); }
    else if (a === "unpair") act("unpair").catch(function () { });
    else if (a === "signout") PhoneAPI.do("signout").then(function () { told = {}; mine = []; seen = null; known = null; go("signin", true); return load(); });
  });
  document.addEventListener("submit", function (e) {
    e.preventDefault(); var f = e.target, t, p = over.split("/"), bad = function (x) { var q = f.querySelector(".err"); if (q) q.textContent = x.message; };
    if (f.id === "form") { t = $("say").value.trim(); if (t) say(t); }
    if (f.id === "signin") PhoneAPI.do("signin", { email: $("email").value }).then(function () { return load(true); }).catch(bad);
    if (f.id === "teach" && (t = $("words").value.trim())) { var why = reach === "video" ? "" : $("why").value.trim(); quietTill = Date.now() + 1500; $("words").value = $("why").value = ""; f.lastChild.disabled = true; act("note", { video: p[1], agent: p[2], text: t, reach: reach, reason: why }).catch(function () { $("words").value = t; $("why").value = why; f.lastChild.disabled = false; }); }
    if (f.id === "change" && (t = $("words").value.trim())) { var i = item(p[1]); told[i.id] = 1; close(); settle(i.id); draw(); act("note", { video: i.video, agent: i.agent, text: t, reach: "video", reason: "" }).catch(function () { delete told[i.id]; delete kept[i.id]; draw(); }); }
    if (f.id === "write" && (t = $("words").value.trim())) { var w = item(p[1]); close(); settle(w.id); act("answer", { id: w.id, text: t }).catch(function () { delete kept[w.id]; draw(); }); }
    if (f.id === "fix" && (t = $("words").value.trim())) { go("assistant", true); say(t, p[1]); }
    if (f.id === "make" && !making && (t = $("title").value.trim())) {
      making = true; $("create").disabled = true; var at = over, L = fresh.slice(); flist();
      PhoneAPI.do("new_video", { project: param, title: t }).then(function (r) { return load().then(function () { return sendTo(r.video, L, "", false, function (file, n) { var x = $("f" + L.indexOf(file)); if (x) x.style.width = n * 100 + "%"; }); }).then(function () { making = false; if (over === at) go("video/" + r.video, true); }); }).catch(function (x) { making = false; if ($("create")) $("create").disabled = false; flist(); bad(x); });
    }
  });
  document.addEventListener("input", function (e) {
    var c = e.target;
    if (c.id === "say") { draft = c.value; size(); }
    if (c.id === "words") c.form.lastChild.disabled = !c.value.trim();
    if (c.id === "title") $("create").disabled = making || !c.value.trim();
    if (c.id === "code") { var S6 = c.parentNode.querySelectorAll("span"), fill = function (n) { [].forEach.call(S6, function (s, i) { s.textContent = n[i] || ""; s.className = i === n.length ? "here" : ""; }); }, n = c.value = c.value.replace(/\D/g, "").slice(0, 6); fill(n);
      if (n.length === 6) PhoneAPI.do("pair", { code: n }).then(function () { if (AWAY && AWAY.on()) AWAY.push().catch(function () { }); return load(true); }).catch(function (x) { view.querySelector(".err").textContent = x.message; c.value = ""; fill(""); }); }
  });
  document.addEventListener("keydown", function (e) { if (e.target.id === "say" && e.key === "Enter" && !e.shiftKey) { e.preventDefault(); var t = e.target.value.trim(); if (t) say(t); } if (e.key === "Escape" && over) close(); });
  $("file").addEventListener("change", function () {
    var L = [].slice.call(this.files), p = fileFor.split("/"); if (!L.length) return;
    if (p[0] === "new") { fresh = fresh.concat(L); flist(); }
    else if (p[0] === "give") { var i = item(p[1]); quietTill = Date.now() + 9000; kept[i.id] = 1; sendTo(i.video, L, i.id, false).then(function () { if (!item(i.id).open) { settle(i.id); draw(); } }); }
    else { files = L; go("which"); }
  });
  // a sheet follows the finger down
  var y0, drag;
  document.addEventListener("touchstart", function (e) { y0 = e.touches[0].clientY; drag = e.target.closest(".grab,.sheet h2") && $("over"); }, { passive: true });
  document.addEventListener("touchmove", function (e) { if (!drag) return; drag.classList.add("drag"); drag.style.transform = "translateY(" + Math.max(0, e.touches[0].clientY - y0) + "px)"; }, { passive: true });
  document.addEventListener("touchend", function (e) { if (!drag) return; drag.classList.remove("drag"); drag.style.transform = ""; if (e.changedTouches[0].clientY - y0 > 90) close(); drag = null; });
  window.addEventListener("hashchange", function () { draw(true); }); window.addEventListener("popstate", function () { draw(true); });
  var vv = window.visualViewport, tall = innerHeight, fit = function () {      // the keyboard: the page takes what is left and the four buttons step aside
    var h = vv ? vv.height : innerHeight, typing = /^(TEXTAREA|INPUT)$/.test((document.activeElement || {}).tagName); tall = typing ? Math.max(tall, innerHeight) : innerHeight;
    app.style.setProperty("--h", h + "px"); app.classList.toggle("keys", typing && h < tall - 150); window.scrollTo(0, 0); var L = $("lines"); if (L && typing) L.scrollTop = L.scrollHeight; };
  if (vv) { vv.addEventListener("resize", fit); vv.addEventListener("scroll", fit); } fit();
  app.addEventListener("scroll", function () { app.scrollTop = 0; });

  // ?demo=signed starts signed in and paired; &news=1 shows a notification arriving
  var start = Promise.resolve();
  if (Q.get("demo") === "signed" && PhoneAPI.mode() === "demo") start = PhoneAPI.do("signin", { email: "mika@example.com" }).then(function () { return PhoneAPI.do("pair", { code: "123456" }); });
  start.then(function () { return load(); }).then(function () { if (Q.get("news")) setTimeout(function () { var i = item("i2"); banner(agent(video(i.video), i.agent).name, words(i)[0], "notifications/i2"); }, 400); setInterval(function () { if (!asking) load(); }, 2000); });
})();
