// Design F: four places (Profile, the assistant, Notifications, Projects). Everything is drawn from PhoneAPI.state();
// the page itself only remembers what is open, what was just touched and what is being sent.
(function () {
  var $ = function (id) { return document.getElementById(id); }, app = $("app"), view = $("view"), root = document.documentElement, Q = new URLSearchParams(location.search);
  var esc = function (s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return "&#" + c.charCodeAt(0) + ";"; }); };
  var svg = function (d, c) { return '<svg viewBox="0 0 24 24" aria-hidden="true"' + (c ? ' class="' + c + '"' : "") + ">" + d + "</svg>"; };
  var I = { back: svg('<path d="M15 5l-7 7 7 7"/>'), next: svg('<path d="M9 5l7 7-7 7"/>'), down: svg('<path d="M5 9l7 7 7-7"/>'), x: svg('<path d="M6 6l12 12M18 6L6 18"/>'), plus: svg('<path d="M12 5v14M5 12h14"/>'), send: svg('<path d="M12 19V5M6 11l6-6 6 6"/>'),
    play: svg('<path d="M8 5.5v13l11-6.5z"/>'), ok: svg('<path d="M5 12.5l4.5 4.5L19 7.5"/>', "ok"),
    profile: svg('<circle cx="12" cy="8.5" r="3.75"/><path d="M4.75 20c.7-3.6 3.6-5.5 7.250-5.500s6.550 1.900 7.250 5.500"/>'),
    lead: svg('<circle cx="12" cy="6" r="2.750"/><circle cx="5.500" cy="18" r="2.250"/><circle cx="18.500" cy="18" r="2.250"/><path d="M12 8.750V12M5.500 15.750V14a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1.750"/>'),
    bell: svg('<path d="M6 10a6 6 0 0 1 12 0c0 5 2 6.500 2 6.500H4S6 15 6 10zM10 19.750a2.200 2.200 0 0 0 4 0"/>'),
    folder: svg('<path d="M3.500 7.500a2 2 0 0 1 2-2h3.700l2.300 2.500h7a2 2 0 0 1 2 2v7a2 2 0 0 1-2 2h-13a2 2 0 0 1-2-2z"/>') };
  var WAVE = '<span class="wave" aria-hidden="true"><i></i><i></i><i></i></span>', GRAB = '<div class="grab" data-act="close"><i></i></div>';
  // the made-up notifications said shorter; any other is drawn with its own words, two lines of them, the rest behind "More"
  var SHORT = {
    "Giant button: small and far, or filling the frame?": ["How big should the button look?", "I go with my guess in 10 minutes."],
    "The script v2 waits for your approval": ["Approve the new script?", "Next: the voice, about 900 credits."],
    "Above the expected credits": ["Keep spending on this video?", "3,286 credits used, 2,400 expected."],
    "Go on after the PC slept?": ["Go on after the PC slept?", "The rest costs about 700 credits."],
    "Stopped at the daily voice limit": ["Voice limit reached for today", "It goes on by itself at 09:00."] };
  var WORD = { waiting: "Waiting", working: "Working", done: "Ready", "new": "New", stopped: "Stopped", failed: "Failed" };
  var AWORD = { waiting: "Waiting", working: "Working", asked: "Asked you", done: "Done", stopped: "Stopped", failed: "Failed" };
  var REACH = [["video", "This video"], ["kind", "This kind"], ["always", "Always"]];
  var TAB = { profile: "profile", assistant: "assistant", notifications: "notifications", projects: "projects", folder: "projects", "new": "projects", video: "projects" };
  var DEEP = { projects: 1, folder: 2, "new": 3, video: 3, watch: 4 };

  var S = null, base = "", param = "", over = "", drawn = {}, open = null, kept = {}, told = {}, sending = [], files = [], fresh = [], fileFor = "", seen = null, known = null, holdTill = 0, quietTill = 0, bannerTo = "", bannerT = 0, playT = 0, reach = "video", draft = "", making = false, all = false;
  var by = function (L, id) { return (L || []).filter(function (x) { return x.id === id; })[0]; };
  var video = function (id) { return by(S.videos, id); }, item = function (id) { return by(S.inbox, id); }, project = function (id) { return by(S.projects, id); };
  var agent = function (v, id) { return by((v || {}).agents, id) || {}; };
  var newest = function (a, b) { return a.at < b.at ? 1 : a.at > b.at ? -1 : 0; };
  var latest = function (L) { return L.slice().sort(function (a, b) { return a.updated < b.updated ? 1 : -1; }); };
  var put = function (el, html) { if (el && drawn[el.id] !== html) { drawn[el.id] = html; el.innerHTML = html; return true; } };
  var go = function (h, instead) { if (instead || location.hash === "#" + h) history.replaceState(null, "", "#" + h); else history.pushState(null, "", "#" + h); draw(true); };
  var here = function () { return base + (param ? "/" + param : ""); };
  var kindOf = function (i) { return i.kind === "approve" ? "approve" : (i.choices || []).length ? "choose" : i.kind === "give" ? "give" : ""; };
  var waits = function (i) { return i.open && !!kindOf(i) && !told[i.id]; };
  var first = function () { return S.inbox.filter(waits).sort(newest)[0]; };
  var made = function (i) { return i.title.replace(/( v\d+)? waits for your approval$/, ""); };
  var low = function (s) { return s.charAt(0).toLowerCase() + s.slice(1); };
  var words = function (i) { return SHORT[i.title] || [made(i) !== i.title ? "Approve " + low(made(i)) + "?" : i.title, i.text || ""]; };
  var ago = function (t) { var m = Math.max(0, Math.round((Date.now() - new Date(t)) / 60000)); return m < 1 ? "now" : m < 60 ? m + " min" : m < 1440 ? Math.floor(m / 60) + " h" : Math.floor(m / 1440) + " d"; };
  var share = function (v) { return v.state === "done" ? 1 : v.agents.length ? v.agents.reduce(function (n, a) { return n + (a.share || 0); }, 0) / v.agents.length : 0; };
  var clock = function (s) { return s ? Math.floor(s / 60) + ":" + ("0" + Math.round(s % 60)).slice(-2) : ""; };
  var bar = function (n) { return '<div class="bar"><i style="width:' + Math.round(n * 100) + '%"></i></div>'; };
  var many = function (n) { return n + (n === 1 ? " video" : " videos"); };
  var now = function () { return /^Watching/.test(S.lead.now || "") && !S.videos.some(function (v) { return v.state === "working"; }) ? "" : S.lead.now || ""; };
  var hasPic = function (v) { return !!(v.preview && (v.preview.url || v.preview.poster || PhoneAPI.preview(v.id))); };

  // a list whose rows keep their element, so that a row can open, settle and arrive softly
  function sync(box, rows, first) {
    var old = {}, grew = false; [].forEach.call(box.children, function (c) { old[c._k] = c; });
    rows.forEach(function (r, n) {
      var c = old[r[0]]; delete old[r[0]];
      if (!c) { c = document.createElement("div"); c._k = r[0]; c.className = r[1] + (first ? "" : " in"); c._c = r[1]; grew = true; }
      else if (c._c !== r[1]) { c.className = r[1]; c._c = r[1]; }
      if (c._h !== r[2]) { var i = c._h && c.querySelector(".bar i"), w = i && /width:(\d+)%/.exec(r[2]); if (w && c._h.replace(/width:\d+%/, "") === r[2].replace(/width:\d+%/, "")) i.style.width = w[1] + "%"; else c.innerHTML = r[2]; c._h = r[2]; }
      if (box.children[n] !== c) box.insertBefore(c, box.children[n] || null);
    });
    Object.keys(old).forEach(function (k) { old[k].remove(); });
    return grew;
  }
  function frame(v, small, real) {
    var p = v.preview || {}, pic = hasPic(v), url = real && pic && (p.url || PhoneAPI.preview(v.id));
    return '<span class="frame ' + esc(v.project) + (small ? " small" : "") + '">' + (url ? '<video playsinline preload="metadata" src="' + esc(url) + '"' + (p.poster ? ' poster="' + esc(p.poster) + '"' : "") + "></video>" : p.poster ? '<img alt="" src="' + esc(p.poster) + '">' : "") +
      (url || p.poster ? "" : '<b class="cover">' + esc(v.title) + "</b>") + (v.preview ? '<span class="play">' + I.play + "</span>" + (small ? "" : "<time>" + clock(p.seconds || v.seconds) + "</time>") : "") + "</span>";
  }
  function buttons(i) {
    var k = kindOf(i), g = i.guess, up = sending.filter(function (u) { return u.card === i.id; })[0];
    if (k === "approve") return '<div class="pick two"><button class="b main" data-act="yes" data-id="' + esc(i.id) + '">Approve</button><button class="b" data-go="notyet/' + esc(i.id) + '">Not yet</button></div>';
    if (k === "give") return up ? "<p>" + esc(up.name) + "</p>" + bar(up.have) : '<div class="pick"><button class="b main mid" data-act="give" data-id="' + esc(i.id) + '">Send the file</button></div>';
    if (k === "choose") return '<div class="pick' + (i.choices.length === 2 && i.choices.join("").length < 26 ? " two" : "") + '">' + i.choices.map(function (c, n) { var two = i.choices.length === 2; return '<button class="b' + (c === g || (!g && !n && i.kind === "permission") ? " main" : "") + '" data-act="choose" data-id="' + esc(i.id) + '" data-n="' + n + '"><span>' + esc(c) + "</span>" + (c === g && !two ? "<small>guess</small>" : "") + "</button>"; }).join("") + "</div>";
    return "";
  }

  // ---- the screens
  var SCREEN = {
    signin: function () { return '<form class="plain" id="signin"><h1>Sign in</h1><input class="field" id="email" type="email" required autocomplete="email" inputmode="email" placeholder="Email" aria-label="Email"><button class="b main mid">Continue</button><p class="err" role="alert"></p></form>'; },
    pair: function () { return '<div class="head"><button class="ic" data-act="signout" aria-label="Back">' + I.back + '</button></div><form class="plain" id="pair"><h1>Type the code your PC shows</h1><div class="code"><span class="here"></span><span></span><span></span><span></span><span></span><span></span><input id="code" inputmode="numeric" autocomplete="one-time-code" maxlength="6" aria-label="Code"></div><p class="err" role="alert"></p></form>'; },
    lock: function () {
      var d = new Date(), i = first(), n = S.inbox.filter(function (x) { return !kindOf(x) && (video(x.video) || {}).state === "done"; }).sort(newest)[0];
      var push = function (x, to) { var v = video(x.video) || {}; return '<button class="push" data-go="' + to + '"><u>' + esc(agent(v, x.agent).name) + "<i>" + ago(x.at) + "</i></u><b>" + esc(words(x)[0]) + "</b><span>" + esc(v.title) + "</span></button>"; };
      return '<div class="lock"><div class="day">' + d.toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long" }) + '</div><div class="clock">' + d.getHours() + ":" + ("0" + d.getMinutes()).slice(-2) + "</div>" + (i ? push(i, "notifications/" + esc(i.id)) : "") + (n ? push(n, "video/" + esc(n.video)) : "") + "</div>"; },
    profile: function () {
      var a = S.account, n = a.credits, t = root.dataset.theme;
      return '<div class="head"><h1>' + esc(a.name || a.email) + '</h1></div><div class="scroll acc"><p class="who">' + esc(a.plan ? a.plan + " plan" : "") + '</p><div class="big">' + (n === "" || n == null ? "–" : Number(n).toLocaleString("en-US")) + '</div><p>credits left</p><div class="sets"><div class="set"><span>' + esc(S.pc.name) + '</span><i class="dot ' + esc(S.pc.state) + '"></i><em>' + esc(S.pc.state.charAt(0).toUpperCase() + S.pc.state.slice(1)) + '</em></div><div class="set"><span>Theme</span><div class="seg">' + ["dark", "light"].map(function (x) { return '<button data-act="theme" data-id="' + x + '" class="' + (x === t ? "on" : "") + '">' + (x === "dark" ? "Dark" : "Light") + "</button>"; }).join("") + '</div></div></div><button class="b mid" data-act="signout">Sign out</button></div>'; },
    assistant: function () { return '<div class="head"><h1>' + esc(S.lead.name) + '</h1><div id="now"></div></div><div id="lines" aria-live="polite"></div><form id="form"><button type="button" class="ic" data-act="attach" aria-label="Send a file">' + I.plus + '</button><textarea id="say" rows="1" autocomplete="off" enterkeyhint="send" placeholder="Tell ' + esc(S.lead.name) + '..."></textarea><button class="ic send" aria-label="Send">' + I.send + "</button></form>"; },
    notifications: function () { return '<div class="head"><h1>Notifications</h1></div><div class="scroll" id="notes"></div>'; },
    projects: function () {
      return '<div class="head"><h1>Projects</h1></div><div class="scroll" id="scroll">' + S.projects.map(function (p) {
        var n = S.videos.filter(function (v) { return v.project === p.id; }).length;
        return '<button class="folder f-' + esc(p.id) + '" data-go="folder/' + esc(p.id) + '"><span class="plate"></span><span class="in">' + "<i></i><i></i><i></i>".slice(0, 7 * Math.min(3, n)) + '</span><span class="front"><b>' + esc(p.name) + '</b><span class="k">' + esc(p.kind) + '</span><span class="c">' + many(n) + "</span></span></button>"; }).join("") + "</div>"; },
    folder: function () {
      var p = project(param); if (!p) return SCREEN.projects();
      return '<div class="head"><button class="ic" data-go="projects" aria-label="Projects">' + I.back + "</button><h1>" + esc(p.name) + '</h1></div><div class="scroll" id="scroll"><div class="grid">' + latest(S.videos.filter(function (v) { return v.project === p.id; })).map(function (v) {
        return '<button class="tile" data-go="video/' + esc(v.id) + '"><span style="position:relative;display:block">' + frame(v, true) + (v.state === "working" ? bar(share(v)) : "") + "</span>" + ((v.preview || {}).poster ? "<b>" + esc(v.title) + "</b>" : "") + '<span class="s"><i class="dot ' + (v.state === "new" ? "idle" : esc(v.state)) + '"></i>' + esc(WORD[v.state] || v.state) + "</span></button>"; }).join("") + '</div></div><div class="foot"><button class="b main mid" data-go="new/' + esc(p.id) + '">New video</button></div>'; },
    "new": function () {
      var p = project(param); if (!p) return SCREEN.projects();
      return '<div class="head"><button class="up" data-go="folder/' + esc(p.id) + '">' + I.back + esc(p.name) + '</button></div><form id="make" style="display:contents"><div class="scroll"><h1 style="font-size:28px;line-height:35px;font-weight:600;letter-spacing:-.3px;margin:4px 0 20px">New video</h1><input class="field" id="title" autocomplete="off" enterkeyhint="done" placeholder="Name" aria-label="Name"><button type="button" class="b add" data-act="addfile">' + I.plus + 'Add files</button><div id="flist"></div><p class="err" role="alert"></p></div><div class="foot"><button class="b main mid" id="create" disabled>Create</button></div></form>'; },
    video: function () {
      var v = video(param); if (!v) return SCREEN.projects();
      var p = project(v.project) || {}, W = S.inbox.filter(function (i) { return i.video === v.id && waits(i); }).sort(newest), on = v.state === "working";
      var a = on && v.agents.filter(function (g) { return g.state === "working"; }).sort(function (x, y) { return y.share - x.share; })[0];
      return '<div class="head"><button class="up" data-go="folder/' + esc(v.project) + '">' + I.back + esc(p.name) + '</button></div><div class="scroll" id="scroll">' + (v.preview ? '<button class="hold" aria-label="Play" data-go="watch/' + esc(v.id) + '">' + frame(v) + "</button>" : '<div class="hold none">' + frame(v) + "</div>") + (hasPic(v) ? '<p class="vt">' + esc(v.title) + "</p>" : "") +
        (on ? '<div class="doing">' + bar(share(v)) + "<p>" + esc(a && (a.work || a.name) || "Working") + "</p></div>" : "") +
        W.map(function (i) { return '<button class="row" data-go="notifications/' + esc(i.id) + '"><i class="dot waiting"></i><span>' + esc(words(i)[0]) + "</span>" + I.next + "</button>"; }).join("") +
        (!W.length && /^(new|stopped)$/.test(v.state) && !(v.needs || []).length ? '<button class="b main mid" data-act="run" data-id="' + esc(v.id) + '">' + (v.state === "new" ? "Start" : "Go on") + "</button>" : "") +
        '<h2 class="sub">Agents</h2>' + v.agents.map(function (g) {
          var s = W.some(function (i) { return i.agent === g.id && i.kind !== "credits" && i.kind !== "permission" && i.kind !== "give"; }) ? "asked" : g.state;
          return '<button class="ag' + (s === "waiting" ? " off" : "") + '" data-go="agent/' + esc(v.id) + "/" + esc(g.id) + '"><span>' + esc(g.name) + "</span>" + (s === "waiting" || s === "done" ? "" : '<i class="dot ' + esc(s) + '"></i>') + "<em>" + esc(AWORD[s] || s) + "</em></button>"; }).join("") + "</div>"; },
    watch: function () {
      var v = video(param); if (!v || !v.preview) return SCREEN.video();
      return '<div class="head"><button class="ic" data-go="video/' + esc(v.id) + '" aria-label="Close">' + I.x + '</button></div><div class="large"><button class="hold" data-act="play" aria-label="Play">' + frame(v, false, true) + '</button><div class="bar"><i id="played" style="width:0"></i></div></div>'; }
  };

  // ---- notifications: what waits, then the rest; what was answered on this visit keeps its place
  function note(i) {
    var v = video(i.video) || {}, w = words(i), wait = waits(i), k = kindOf(i), is = open === i.id, body = "";
    var said = told[i.id] ? "Not yet" : !i.open && i.answer !== "Seen" ? i.answer : "";
    if (wait || !k) body = '<p class="p">' + esc(w[1]) + '</p><div class="links">' + (wait && k !== "give" ? '<button data-go="text/' + esc(i.id) + '">' + (k === "approve" ? "Read " + esc(low(made(i))) : "More") + I.next + "</button>" : "") + '<button data-go="video/' + esc(i.video) + '">Video' + I.next + "</button></div>" + (wait ? buttons(i) : "");
    return ["i" + i.id, "n" + (wait ? " wait" : " quiet") + (kept[i.id] && !wait ? " fresh" : "") + (is && body ? " open" : ""),
      '<button class="h" data-act="open" data-id="' + esc(i.id) + '"><span class="m"><span>' + esc(agent(v, i.agent).name) + " · " + esc(v.title) + "</span><time>" + ago(i.at) + '</time></span><b class="t">' + esc(w[0]) + "</b>" + (said ? '<span class="done">' + (told[i.id] ? "" : I.ok) + "<span>" + esc(said) + "</span></span>" : "") + "</button>" + (body ? '<div class="in"><div>' + body + "</div></div>" : "")];
  }
  function notes(firstTime) {
    var up = S.inbox.filter(function (i) { return waits(i) || kept[i.id]; }).sort(newest), down = S.inbox.filter(function (i) { return up.indexOf(i) < 0; }).sort(newest), n = 0;
    var show = up.filter(function (i) { return all || kept[i.id] || i.id === open || ++n <= 3 - (open && item(open) && waits(item(open)) ? 1 : 0); }), hid = up.length - show.length; if (hid < 2) { show = up; hid = 0; }
    sync($("notes"), show.map(note).concat(hid ? [["more", "fold", '<button data-act="all">' + hid + " more waiting" + I.down + "</button>"]] : [], up.length && down.length ? [["part", "part", "Earlier"]] : [], down.map(note)), firstTime);
  }
  function openNote(id) { open = id; notes(); setTimeout(function () { var box = $("notes"), c = box && [].filter.call(box.children, function (x) { return x._k === "i" + id; })[0]; if (!c) return; var r = c.getBoundingClientRect(), b = box.getBoundingClientRect(); if (r.bottom > b.bottom - 8 || r.top < b.top) box.scrollTo({ top: box.scrollTop + Math.min(r.top - b.top - 4, r.bottom - b.bottom + 12), behavior: "smooth" }); }, 260); }

  // ---- the talk
  function line(l) {
    var i = l.card && item(l.card), v = l.video && video(l.video), h = "<div>" + esc(l.text) + "</div>";
    if (l.who === "you") return esc(l.text || l.file);
    if (i) return h + '<button class="row' + (waits(i) ? "" : " was") + '" data-go="notifications/' + esc(i.id) + '">' + (waits(i) ? '<i class="dot waiting"></i>' : told[i.id] ? "" : I.ok) + "<span>" + esc(waits(i) ? words(i)[0] : told[i.id] ? "Not yet" : i.answer) + "</span>" + I.next + "</button>";
    if (v) return h + '<button class="row" data-go="video/' + esc(v.id) + '"><i class="th ' + esc(v.project) + '">' + (v.preview ? I.play : "") + "</i><span>" + (l.text.indexOf(v.title) < 0 ? esc(v.title) : v.state === "done" ? "Watch" : esc(WORD[v.state] || v.state)) + "</span>" + I.next + "</button>";
    return h;
  }
  function lines(firstTime) {
    var box = $("lines"), key = function (l) { return l.at + l.who + l.text; }, L = S.lead.lines, t = Date.now(), wait = false; if (!seen) { seen = {}; L.forEach(function (l) { seen[key(l)] = 1; }); }
    var news = null, show = L.filter(function (l) { var k = key(l); if (seen[k]) return true; if (l.who !== "you" && t < holdTill) { wait = true; return false; } seen[k] = 1; if (l.who !== "you") news = l; return true; });
    if (wait) setTimeout(draw, holdTill - t + 20);
    if (!box) { if (news && t > quietTill) banner(S.lead.name, news.text, "assistant"); return; }
    var end = firstTime || box.scrollHeight - box.scrollTop - box.clientHeight < 80, up = sending.filter(function (u) { return u.talk; });
    var grew = sync(box, show.map(function (l) { return ["k" + key(l), "l " + (l.who === "you" ? "you" : "lead"), line(l)]; }).concat(up.map(function (u) { return ["u" + u.id, "l you", esc(u.name) + bar(u.have)]; }), wait ? [["wave", "l lead", WAVE]] : []), firstTime);
    if (firstTime || (grew && end) || up.length) box.scrollTop = box.scrollHeight;
  }
  function banner(who, text, to) { bannerTo = to; $("banner").innerHTML = "<b>" + esc(who) + "</b><span>" + esc(text) + "</span>"; $("banner").classList.add("up"); clearTimeout(bannerT); bannerT = setTimeout(function () { $("banner").classList.remove("up"); }, 5000); }
  function arrived() {                                                       // a notification that was not there before
    var L = S.inbox.filter(function (i) { return known && !known[i.id]; }); known = known || {}; S.inbox.forEach(function (i) { known[i.id] = 1; });
    var i = L.sort(newest)[0]; if (i && base !== "notifications" && base !== "lock") banner(agent(video(i.video), i.agent).name, words(i)[0], "notifications/" + i.id);
  }

  // ---- the sheet: a text to read, "not yet", a note to an agent, which video a file is for
  function sheet() {
    var el = $("over"), p = over.split("/"), i, v, g, key = over;
    if (p[0] === "agent") {
      v = video(p[1]); g = agent(v, p[2]); if (!g.id) return;
      if (el._for !== key) { reach = "video"; el._for = key; el.innerHTML = GRAB + "<h2>" + esc(g.name) + '</h2><div id="last"></div><form id="teach"><textarea class="note" id="words" placeholder="Write a note" aria-label="Note"></textarea><div class="seg">' + REACH.map(function (r) { return '<button type="button" data-act="reach" data-id="' + r[0] + '" class="' + (r[0] === reach ? "on" : "") + '">' + r[1] + "</button>"; }).join("") + '</div><button class="b main mid" disabled>Send</button></form>'; drawn.last = ""; }
      var L = (S.chats[p[1] + "/" + p[2]] || []).slice(-2); put($("last"), L.map(function (c) { return "<p" + (c.who === "you" ? ' class="you"' : "") + ">" + esc(c.text) + "</p>"; }).join("")); return;
    }
    if (p[0] === "which") key += S.v;
    if (el._for === key) return;
    if (p[0] === "which") {
      el._for = key; var V = S.videos.filter(function (x) { return x.state !== "done"; }).sort(function (a, b) { return (b.needs || []).length - (a.needs || []).length || (a.updated < b.updated ? 1 : -1); }).slice(0, 4);
      el.innerHTML = GRAB + '<h2>Which video is it for?</h2><div class="pick">' + V.map(function (x) { return '<button class="b" data-act="for" data-id="' + esc(x.id) + '"><span>' + esc(x.title) + "</span></button>"; }).join("") + "</div>"; return;
    }
    i = item(p[1]); if (!i) return; el._for = key;
    if (p[0] === "notyet") { el.innerHTML = GRAB + '<h2>What should change?</h2><form id="change"><textarea class="note" id="words" placeholder="Write to ' + esc(agent(video(i.video), i.agent).name) + '" aria-label="Note"></textarea><button class="b main mid" disabled>Send</button></form>'; return; }
    var paint = function (h) { if (over === key) el.innerHTML = GRAB + "<h2>" + esc(i.kind === "approve" ? made(i) : words(i)[0]) + '</h2><div class="read">' + h + "</div>" + (waits(i) ? buttons(i) : ""); };
    if (i.kind !== "approve") return paint('<p class="q">' + esc(i.text) + '</p><p class="q">' + esc(i.cost) + "</p>");
    PhoneAPI.resource(i.video, i.resource).then(function (r) { paint(String(r.text).split("\n").map(function (t) { return "<p>" + esc(t) + "</p>"; }).join("")); }, function (e) { paint('<p class="q">' + esc(e.message) + "</p>"); });
  }

  // ---- drawing it all
  function draw(turn) {
    if (!S) return;
    var h = location.hash.slice(1).split("/").map(decodeURIComponent), was = base, wasAt = here(), b = h[0], p = h[1] || "", o = "";
    if (b === "text" || b === "notyet") { o = b + "/" + p; b = "notifications"; } else if (b === "agent") { o = h.slice(0, 3).join("/"); b = "video"; } else if (b === "which") { o = files.length ? "which" : ""; b = "assistant"; p = ""; }
    if (!SCREEN[b]) { b = first() ? "notifications" : "assistant"; p = ""; }
    if (b !== "lock") { if (!S.signed) b = "signin"; else if (!S.paired) b = "pair"; else if (b === "signin" || b === "pair") { b = first() ? "notifications" : "assistant"; p = ""; } if (b === "signin" || b === "pair") { o = ""; p = ""; } }
    if (b === "notifications") { var want = p; p = ""; }
    base = b; param = p; over = o;
    var changed = wasAt !== here(), keys = app.classList.contains("keys");
    app.className = (TAB[b] ? "tabbed " : "") + (o ? "over " : "") + (keys ? "keys" : "");
    if (changed) { clearInterval(playT); kept = {}; all = false; if (b === "new") fresh = []; }
    if (changed || !/^(signin|pair|new|watch)$/.test(b)) {
      var top = $("scroll") && $("scroll").scrollTop;
      if (put(view, SCREEN[b]())) {
        if (!changed && $("scroll")) $("scroll").scrollTop = top;
        if (changed && turn) { var d = (DEEP[b] || 0) - (DEEP[was] || 0); view.className = ""; void view.offsetWidth; view.className = DEEP[b] && DEEP[was] && d ? (d > 0 ? "right" : "left") : "fade"; }
        if (b === "assistant") { $("say").value = draft; size(); drawn.now = null; }
      }
    }
    if (TAB[b]) {
      var n = S.inbox.filter(waits).length, t = function (id, icon, name, count) { return '<button data-go="' + id + '" class="' + (TAB[b] === id ? "on" : "") + '">' + icon + (count ? "<em>" + count + "</em>" : "") + "<span>" + esc(name) + "</span></button>"; };
      put($("tabs"), t("profile", I.profile, "Profile") + t("assistant", I.lead, S.lead.name) + t("notifications", I.bell, "Notifications", n) + t("projects", I.folder, "Projects"));
    }
    document.title = S.lead.name;
    if (b === "notifications") {
      if (want && (changed || turn) && !o) { if (changed) { open = want; notes(true); } openNote(want); history.replaceState(null, "", "#notifications"); }
      else { if (changed) { if (!o) open = (first() || {}).id; else open = want; } notes(changed); }
    }
    if (b === "assistant") put($("now"), (S.lead.state === "working" && now() ? WAVE : "") + "<span>" + esc(now()) + "</span>");
    if (TAB[b]) lines(changed);
    if (o) sheet(); else $("over")._for = "";
  }
  var load = function (turn) { return PhoneAPI.state().then(function (s) { S = s; draw(turn === true); arrived(); }, function () { if (S && S.pc.state === "on") { S.pc.state = "off"; draw(); } }); };
  var act = function (what, body) { return PhoneAPI.do(what, body).then(function (r) { return load().then(function () { return r; }); }, function (e) { banner(S.pc.name, e.message, ""); throw e; }); };
  var close = function () { if (over === "which") files = []; if (document.activeElement) document.activeElement.blur(); go(here(), true); };

  function answered(btn, what, body) {                                       // the chosen button stays, the others fade, the card settles where it is and the next one opens
    var box = btn.parentNode, id = body.id; if (box.classList.contains("chosen")) return; box.classList.add("chosen"); btn.classList.add("its"); btn.innerHTML = "<span>" + btn.firstChild.textContent + "</span>" + I.ok;
    setTimeout(function () { if (over) close(); settle(id); act(what, body).catch(function () { delete kept[id]; open = id; [].forEach.call(($("notes") || {}).children || [], function (c) { c._h = ""; }); draw(); }); }, 380);
  }
  function settle(id) { var W = S.inbox.filter(function (i) { return waits(i) || i.id === id; }).sort(newest), n = W.indexOf(item(id)); kept[id] = 1; quietTill = Date.now() + 1500; open = (W[n + 1] || W[n - 1] || {}).id; }
  function say(text) {
    holdTill = Date.now() + 1100; draft = ""; if ($("say")) { $("say").value = ""; size(); }
    return act("say", { text: text }).catch(function () { draft = text; if ($("say")) { $("say").value = text; size(); } });
  }
  function sendTo(id, L, card, talk, heard) {                                // files go one after the other; a missing material is filled by the first that fits
    return L.reduce(function (before, f) { return before.then(function () {
      var v = video(id), n = ((v && v.needs) || []).filter(function (x) { return card || !x.kind || (f.type || "").indexOf(x.kind === "sound" ? "audio" : x.kind) === 0; })[0], u = { id: Date.now() + f.name, name: f.name, have: 0, card: card, talk: talk }; sending.push(u); draw();
      return PhoneAPI.upload(id, f, n ? n.id : "", function (x) { u.have = x.size ? x.have / x.size : 1; if (heard) heard(f, u.have); draw(); }).then(function () { sending.splice(sending.indexOf(u), 1); if (talk) return say("Sent " + f.name + " for \"" + v.title + "\""); return load(); }, function (e) { sending.splice(sending.indexOf(u), 1); banner(S.pc.name, e.message, ""); draw(); });
    }); }, Promise.resolve());
  }
  function flist() { put($("flist"), fresh.map(function (f, n) { return '<div class="f"><span>' + esc(f.name) + "</span>" + (making ? '<div class="bar"><i id="f' + n + '" style="width:0"></i></div>' : "") + "</div>"; }).join("")); }
  function play() {
    var hold = view.querySelector(".hold"), f = hold.querySelector("video"), v = video(param), len, t0, i = $("played"), on = !hold.classList.contains("playing"); hold.classList.toggle("playing", on); clearInterval(playT);
    if (f) { if (on) f.play(); else f.pause(); if (on) playT = setInterval(function () { i.style.width = 100 * f.currentTime / (f.duration || 1) + "%"; if (f.ended) { clearInterval(playT); hold.classList.remove("playing"); } }, 200); return; }
    len = (v.preview.seconds || 1) * 1000; t0 = Date.now() - (parseFloat(i.style.width) || 0) / 100 * len; if (!on) return;
    playT = setInterval(function () { var p = Math.min(1, (Date.now() - t0) / len); i.style.width = p * 100 + "%"; if (p === 1) { clearInterval(playT); hold.classList.remove("playing"); i.style.width = 0; } }, 200);
  }
  function size() { var s = $("say"); s.style.height = "48px"; s.style.height = Math.min(123, Math.max(48, s.scrollHeight)) + "px"; $("form").classList.toggle("full", !!s.value.trim()); }
  function choose(what, accept) { fileFor = what; $("file").value = ""; $("file").multiple = what.indexOf("give/") !== 0; $("file").click(); }

  // ---- touches
  document.addEventListener("click", function (e) {
    var b = e.target.closest("[data-go],[data-act]"), a, i; if (!b) return; if (b.dataset.go) { go(b.dataset.go); if (base === "watch") play(); return; } a = b.dataset.act; i = b.dataset.id;
    if (a === "close") close();
    else if (a === "open") { if (open === i) { open = null; notes(); } else openNote(i); }
    else if (a === "all") { all = true; notes(); }
    else if (a === "yes") answered(b, "approve", { id: i });
    else if (a === "choose") answered(b, "answer", { id: i, choice: item(i).choices[+b.dataset.n] });
    else if (a === "give") choose("give/" + i);
    else if (a === "attach") choose("talk");
    else if (a === "addfile") choose("new");
    else if (a === "for") { var L = files; files = []; go("assistant", true); sendTo(i, L, "", true); }
    else if (a === "reach") { reach = i; [].forEach.call(b.parentNode.children, function (c) { c.className = c === b ? "on" : ""; }); }
    else if (a === "run") act("run", { video: i });
    else if (a === "play") play();
    else if (a === "banner") { $("banner").classList.remove("up"); if (bannerTo) go(bannerTo); }
    else if (a === "signout") PhoneAPI.do("signout").then(function () { told = {}; seen = null; go("signin", true); return load(); });
    else if (a === "theme") { theme(i, true); draw(); }
  });
  document.addEventListener("submit", function (e) {
    e.preventDefault(); var f = e.target, t, p = over.split("/"), bad = function (x) { var q = f.querySelector(".err"); if (q) q.textContent = x.message; };
    if (f.id === "form") { t = $("say").value.trim(); if (t) say(t); }
    if (f.id === "signin") PhoneAPI.do("signin", { email: $("email").value }).then(function () { return load(true); }).catch(bad);
    if (f.id === "teach" && (t = $("words").value.trim())) { quietTill = Date.now() + 1500; $("words").value = ""; f.lastChild.disabled = true; act("note", { video: p[1], agent: p[2], text: t, reach: reach, reason: "" }).catch(function () { $("words").value = t; f.lastChild.disabled = false; }); }
    if (f.id === "change" && (t = $("words").value.trim())) { var i = item(p[1]); told[i.id] = 1; close(); settle(i.id); act("note", { video: i.video, agent: i.agent, text: t, reach: "video", reason: "" }).catch(function () { delete told[i.id]; delete kept[i.id]; open = i.id; draw(); }); }
    if (f.id === "make" && !making && (t = $("title").value.trim())) {
      making = true; $("create").disabled = true; var at = here(), L = fresh.slice(); flist();
      PhoneAPI.do("new_video", { project: param, title: t }).then(function (r) { return load().then(function () { return sendTo(r.video, L, "", false, function (file, n) { var x = $("f" + L.indexOf(file)); if (x) x.style.width = n * 100 + "%"; }); }).then(function () { making = false; if (here() === at) go("video/" + r.video, true); }); }).catch(function (x) { making = false; $("create").disabled = false; flist(); bad(x); });
    }
  });
  document.addEventListener("input", function (e) {
    var c = e.target;
    if (c.id === "say") { draft = c.value; size(); }
    if (c.id === "words") c.form.lastChild.disabled = !c.value.trim();
    if (c.id === "title") $("create").disabled = making || !c.value.trim();
    if (c.id === "code") { var S6 = c.parentNode.querySelectorAll("span"), show = function (n) { [].forEach.call(S6, function (s, i) { s.textContent = n[i] || ""; s.className = i === n.length ? "here" : ""; }); }, n = c.value = c.value.replace(/\D/g, "").slice(0, 6); show(n);
      if (n.length === 6) PhoneAPI.do("pair", { code: n }).then(function () { return load(true); }).catch(function (x) { view.querySelector(".err").textContent = x.message; c.value = ""; show(""); }); }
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
  document.addEventListener("touchstart", function (e) { y0 = e.touches[0].clientY; drag = e.target.closest(".grab") && $("over"); }, { passive: true });
  document.addEventListener("touchmove", function (e) { if (!drag) return; drag.classList.add("drag"); drag.style.transform = "translateY(" + Math.max(0, e.touches[0].clientY - y0) + "px)"; }, { passive: true });
  document.addEventListener("touchend", function (e) { if (!drag) return; drag.classList.remove("drag"); drag.style.transform = ""; if (e.changedTouches[0].clientY - y0 > 90) close(); drag = null; });
  window.addEventListener("hashchange", function () { draw(true); }); window.addEventListener("popstate", function () { draw(true); });
  var vv = window.visualViewport, tall = innerHeight, fit = function () {      // the keyboard: the page takes what is left and the four buttons step aside
    var h = vv ? vv.height : innerHeight, typing = /^(TEXTAREA|INPUT)$/.test((document.activeElement || {}).tagName); tall = typing ? Math.max(tall, innerHeight) : innerHeight;
    app.style.setProperty("--h", h + "px"); app.classList.toggle("keys", typing && h < tall - 150); window.scrollTo(0, 0); var L = $("lines"); if (L && typing) L.scrollTop = L.scrollHeight; };
  if (vv) { vv.addEventListener("resize", fit); vv.addEventListener("scroll", fit); } fit();
  app.addEventListener("scroll", function () { app.scrollTop = 0; });
  function theme(t, keep) { root.dataset.theme = t; document.querySelector("meta[name=theme-color]").content = t === "light" ? "#f6f5f2" : "#0e0f11"; if (keep) try { localStorage.setItem("phone.f.theme", t); } catch (e) { } }
  var mine = ""; try { mine = localStorage.getItem("phone.f.theme"); } catch (e) { } theme(Q.get("theme") || mine || "dark");

  // ?demo=signed starts signed in and paired; &news=1 shows a notification arriving
  var start = Promise.resolve();
  if (Q.get("demo") === "signed" && PhoneAPI.mode() === "demo") start = PhoneAPI.do("signin", { email: "mika@example.com" }).then(function () { return PhoneAPI.do("pair", { code: "123456" }); });
  start.then(function () { return load(); }).then(function () { if (Q.get("news")) setTimeout(function () { var i = item("i2"); banner(agent(video(i.video), i.agent).name, words(i)[0], "notifications/i2"); }, 400); setInterval(load, 2000); });
})();
