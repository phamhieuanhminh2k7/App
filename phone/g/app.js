// Design G: four places (profile, the assistant, notifications, projects), led by the pictures of the videos.
// Everything is drawn from PhoneAPI.state(); kept here is only what is open and what was just touched.
(function () {
  var $ = function (id) { return document.getElementById(id); }, app = $("app"), view = $("view"), Q = new URLSearchParams(location.search);
  var esc = function (s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return "&#" + c.charCodeAt(0) + ";"; }); };
  var svg = function (d) { return '<svg viewBox="0 0 24 24" aria-hidden="true">' + d + "</svg>"; };
  var I = { back: svg('<path d="M15 5l-7 7 7 7"/>'), next: svg('<path d="M9 5l7 7-7 7"/>'), x: svg('<path d="M6 6l12 12M18 6L6 18"/>'), plus: svg('<path d="M12 5v14M5 12h14"/>'), send: svg('<path d="M12 19V5M6 11l6-6 6 6"/>'),
    play: svg('<path d="M8 5.5v13l11-6.5z"/>'), ok: svg('<path d="M5 12.5l4.5 4.5L19 7.5"/>'), user: svg('<circle cx="12" cy="8.5" r="3.7"/><path d="M4.800 20c.8-3.700 3.600-5.600 7.200-5.600s6.400 1.900 7.200 5.600"/>'),
    lead: svg('<path d="M5 5.500h14v10.500h-8l-4 3.500v-3.500H5z"/>'), bell: svg('<path d="M6.500 16.500V11a5.500 5.500 0 0 1 11 0v5.500l1.500 1.500H5zM10.300 20.500h3.400"/>'), folder: svg('<path d="M3.500 6h6l2 2.500h9V19h-17z"/>') };
  var BEAT = '<span class="beat" aria-hidden="true"><i></i><i></i><i></i></span>';
  // the made-up notifications said shorter; any other one is drawn with its own title and its own first words
  var SHORT = {
    "Giant button: small and far, or filling the frame?": ["How big is the button?", "It looks small and far away. In 10 minutes I go with my guess."],
    "The script v2 waits for your approval": ["Approve the script?", "Two lines changed. Your yes makes the voice, about 900 credits."],
    "Go on after the PC slept?": ["Go on with the boat?", "The PC slept. 4 of 11 sets are kept. The rest costs about 700 credits."],
    "Above the expected credits": ["Over the expected credits", "3,286 used on this step, 2,400 expected."],
    "The conversation is missing": ["Send the conversation", "The video cannot start without its recording."],
    "Stopped at the daily voice limit": ["The voice goes on at 09:00", "Daily limit reached. 31 of 56 lines are spoken."],
    "The video is ready": ["The video is ready", "58 seconds."] };
  var WORD = { waiting: "Waiting", working: "Working", done: "Ready", "new": "New", stopped: "Stopped" };
  var AWORD = { waiting: "Waiting", working: "Working", asked: "Asks you", done: "Done", stopped: "Stopped", failed: "Failed" };
  var REACH = [["video", "This video"], ["kind", "This kind"], ["always", "Always"]];

  var S = null, base = "", param = "", over = "", overId = "", told = {}, sending = [], picked = [], fileFor = null, reach = "video", noting = false, sent = null, newName = "";
  var seenLines = null, seenInbox = null, hold = 0, holdFrom = 0, playT = 0, bannerT = 0, bannerTo = "";
  var by = function (L, id) { return (L || []).filter(function (x) { return x.id === id; })[0]; };
  var video = function (id) { return by(S.videos, id); }, item = function (id) { return by(S.inbox, id); };
  var put = function (el, html) { if (el && el._h !== html) { el._h = html; el.innerHTML = html; return true; } };
  var newest = function (k) { return function (a, b) { return a[k] < b[k] ? 1 : -1; }; };
  var ago = function (t) { var m = Math.max(0, Math.round((Date.now() - new Date(t)) / 60000)); return m < 1 ? "now" : m < 60 ? m + "m" : m < 1440 ? Math.round(m / 60) + "h" : Math.round(m / 1440) + "d"; };
  var clock = function (s) { return s ? Math.floor(s / 60) + ":" + ("0" + Math.round(s % 60)).slice(-2) : ""; };
  var bar = function (n) { return '<span class="bar"><i style="width:' + Math.round(n * 100) + '%"></i></span>'; };
  var share = function (v) { return v.agents.length ? v.agents.reduce(function (n, a) { return n + (a.share || 0); }, 0) / v.agents.length : 0; };
  var agentName = function (i) { var v = video(i.video), a = v && by(v.agents, i.agent); return a ? a.name : S.lead.name; };
  var words = function (i) { var n = /^(.*?)(?: v\d+)? waits for your approval$/.exec(i.title); return SHORT[i.title] || [n ? "Approve " + n[1].charAt(0).toLowerCase() + n[1].slice(1) + "?" : i.title, i.text || ""]; };
  var thing = function (i) { var n = /^(.*?)(?: v\d+)? waits for your approval$/.exec(i.title); return n ? n[1].charAt(0).toLowerCase() + n[1].slice(1) : "it"; };
  var needsYou = function (i) { return i.kind === "approve" || i.kind === "give" || !!i.needs || (i.choices || []).length > 0; };
  var waits = function (i) { return i.open && !told[i.id] && needsYou(i); };
  var waiting = function (v) { return S.inbox.filter(function (i) { return waits(i) && (!v || i.video === v); }).sort(newest("at")); };

  // one frame of a video: its picture when there is one; else two flat tints of its project, cut at a height of its own
  function frame(v, o) {
    o = o || {}; if (!v) return '<span class="frame ' + (o.cls || "") + ' t4"></span>';
    var p = v.preview || {}, n = S.projects.map(function (x) { return x.id; }).indexOf(v.project), h = 0, url = o.real && v.preview && (p.url || PhoneAPI.preview(v.id)); String(v.id + v.title).split("").forEach(function (c) { h = (h * 31 + c.charCodeAt(0)) % 997; });
    return '<span class="frame ' + (o.cls || "") + " t" + (n < 0 ? 4 : n % 5 + 1) + '"><i style="height:' + (24 + h % 40) + '%"></i>' + (p.poster ? '<img alt="" src="' + esc(p.poster) + '">' : "") + (url ? '<video playsinline preload="metadata" src="' + esc(url) + '"></video>' : "") +
      (v.preview && !o.bare ? '<span class="play">' + I.play + "</span>" : "") + (o.more || "") + "</span>";
  }

  // ---- moving between places. A sheet always lies on its own place, so closing it (or the phone's back) lands there
  function under(h) { var p = h.split("/"); return p[0] === "n" || p[0] === "read" ? "notifications" : p[0] === "agent" ? "video/" + p[1] : p[0] === "new" ? "folder/" + p[1] : p[0] === "which" ? "lead" : ""; }
  function go(h, instead) {
    var u = under(h), now = location.hash.slice(1); if (now === h) return;
    if (u && !instead && now !== u) history.pushState({}, "", "#" + u);
    if (instead) history.replaceState(history.state, "", "#" + h); else history.pushState(u ? { sheet: 1 } : {}, "", "#" + h);
    draw(true);
  }
  function close() { if (!over) return; if (document.activeElement) document.activeElement.blur(); if (history.state && history.state.sheet) history.back(); else go(under(location.hash.slice(1)), true); }

  // ---- notifications
  function row(i) {
    var v = video(i.video), w = words(i), a = waits(i), ap = a && i.kind === "approve", ans = told[i.id] || (!i.open && i.answer !== "Seen" && i.answer);
    return '<div class="n' + (a ? "" : " old") + (ap ? " has" : "") + '" data-key="' + esc(i.id) + (a ? "" : "-") + '"><button class="go" data-go="n/' + esc(i.id) + '" aria-label="' + esc(w[0]) + '"></button>' + frame(v, { cls: "s", bare: i.kind !== "told" }) +
      '<div class="w"><div class="hd"><b>' + esc(w[0]) + "</b><time>" + ago(i.at) + "</time></div>" + (ans ? '<u class="ok">' + I.ok + '<span class="cut">' + esc(ans) + "</span></u>" : '<u class="cut">' + (a ? esc(agentName(i)) + (v ? ", " : "") : "") + esc(v ? v.title : "") + "</u>") + (ap ? '<button class="ap" data-act="quick" data-id="' + esc(i.id) + '">Approve</button>' : "") + "</div></div>";
  }
  function listHtml() {
    var W = waiting(), O = S.inbox.filter(function (i) { return !waits(i); }).sort(newest("at"));
    return (W.length ? "<h3>Waiting</h3>" + W.map(row).join("") : "") + (O.length ? "<h3>Earlier</h3>" + O.map(row).join("") : "") || '<p class="none">Nothing here</p>';
  }
  function choices(i) {
    if (i.kind === "approve") return '<div class="pick two"><button class="b" data-act="notyet">Not yet</button><button class="b main" data-act="yes" data-id="' + esc(i.id) + '">Approve</button></div>';
    if (i.needs) return '<button class="b main mid" data-act="give" data-id="' + esc(i.id) + '">Choose the file</button>';
    return '<div class="pick">' + (i.choices || []).map(function (c, n) { return '<button class="b' + (c === i.guess || (!i.guess && !n) ? " main" : "") + '" data-act="choose" data-id="' + esc(i.id) + '" data-n="' + n + '"><span>' + esc(c) + "</span>" + (c === i.guess && i.kind === "question" ? "<small>guess</small>" : "") + "</button>"; }).join("") + "</div>";
  }
  var GRAB = '<div class="grab" data-act="close"><i></i></div>';
  var SHEET = {
    n: function (id) {
      var i = item(id), v = i && video(i.video), w, u, full = over === "read"; if (!i) return GRAB + '<p class="none">Nothing here</p>'; w = words(i);
      u = sending.filter(function (x) { return x.need && x.need === i.needs; })[0];
      var top = '<div class="top">' + frame(v, { bare: true }) + "<div><u>" + esc(agentName(i)) + "</u><h2>" + esc(w[0]) + "</h2><u>" + esc(v ? v.title : "") + "</u></div></div>";
      if (!waits(i)) return GRAB + top + '<p class="say">' + esc(i.kind === "told" ? i.text : w[1]) + "</p>" + (told[i.id] || i.answer && i.answer !== "Seen" ? '<div class="settled">' + I.ok + "<span>" + esc(told[i.id] || i.answer) + "</span></div>" : "") + (v ? '<button class="b mid" data-go="video/' + esc(v.id) + '">' + (v.state === "done" ? "Watch" : "Open the video") + "</button>" : "");
      if (noting) return GRAB + '<h2>What should change?</h2><span class="sub" style="margin-bottom:14px">' + esc(agentName(i)) + '</span><textarea class="field" id="why" aria-label="What should change?"></textarea><button class="b main mid" data-act="sendwhy" data-id="' + esc(i.id) + '" disabled>Send</button>';
      if (u) return GRAB + top + '<p class="say">' + esc(u.name) + "</p>" + bar(u.have) + '<div style="height:20px"></div>';
      if (full) return GRAB + '<h2 style="margin-bottom:10px">' + (i.kind === "approve" ? esc(thing(i).replace(/^./, function (c) { return c.toUpperCase(); })) : esc(w[0])) + '</h2><div class="read" id="text"></div>' + choices(i);
      return GRAB + top + '<p class="say">' + esc(w[1]) + "</p>" + (i.kind === "approve" ? '<button class="link" data-act="read" data-id="' + esc(i.id) + '">Read ' + esc(thing(i)) + I.next + "</button>" : "") + choices(i);
    },
    "new": function () {
      return GRAB + '<h2>New video</h2><span class="sub" style="margin-bottom:16px">' + esc((by(S.projects, param) || {}).name) + '</span><input class="field" id="name" placeholder="Name" aria-label="Name" autocomplete="off" value="' + esc(newName) + '"><div class="fs">' + picked.map(function (f, n) { return '<div class="f"><span class="cut">' + esc(f.name) + '</span><button class="ic" data-act="drop" data-n="' + n + '" aria-label="Remove">' + I.x + "</button></div>"; }).join("") + '</div><button class="link" data-act="pickfiles" style="border-bottom:0;margin-bottom:0">' + (picked.length ? "Add more files" : "Add files") + I.plus + '</button><button class="b main mid" data-act="make"' + (newName.trim() ? "" : " disabled") + ">Start</button>";
    },
    agent: function (id) {
      var v = video(param), a = v && by(v.agents, id); if (!a) return GRAB;
      if (sent) return GRAB + "<h2>" + esc(a.name) + '</h2><div style="display:flex;flex-direction:column;gap:18px;padding:12px 0 18px"><div class="l you">' + esc(sent.text) + '</div><div class="l in">' + esc(sent.reply) + '</div></div><button class="b mid" data-act="close">Done</button>';
      return GRAB + "<h2>" + esc(a.name) + '</h2><span class="sub" style="margin-bottom:16px">' + esc(a.work || AWORD[a.state] || a.state) + '</span><textarea class="field" id="note" placeholder="Write a note" aria-label="Note"></textarea><div class="seg">' + REACH.map(function (r) { return '<button data-act="reach" data-r="' + r[0] + '"' + (r[0] === reach ? ' class="on"' : "") + ">" + r[1] + "</button>"; }).join("") + '</div><button class="b main mid" data-act="sendnote" data-id="' + esc(id) + '" disabled>Send</button>';
    },
    which: function () {
      var V = S.videos.filter(function (v) { return v.state !== "done"; }).sort(function (a, b) { return (b.needs || []).length - (a.needs || []).length || newest("updated")(a, b); }).slice(0, 9);
      return GRAB + '<h2>Which video is it for?</h2><div class="fs"><div class="which" style="padding-bottom:4px">' + V.map(function (v) { return '<button data-act="for" data-id="' + esc(v.id) + '">' + frame(v, { bare: true }) + esc(v.title) + "</button>"; }).join("") + "</div></div>";
    }
  };
  SHEET.read = SHEET.n;

  // ---- the places
  var PLACE = {
    notifications: function () { return '<h1 class="title">Notifications</h1><div class="scroll" id="list"></div>'; },
    lead: function () { return '<div class="lead"><h1>' + esc(S.lead.name) + '</h1><p id="now"></p></div><div class="scroll" id="lines" aria-live="polite"></div><form id="form"><button type="button" class="ic" data-act="sendfile" aria-label="Send a file">' + I.plus + '</button><textarea id="say" rows="1" autocomplete="off" enterkeyhint="send" placeholder="Message ' + esc(S.lead.name) + '" aria-label="Message"></textarea><button class="ic send" aria-label="Send">' + I.send + "</button></form>"; },
    projects: function () { return '<h1 class="title">Projects</h1><div class="scroll"><div class="folders" id="folders"></div></div>'; },
    folder: function () { return '<div class="head"><button class="ic" data-go="projects" aria-label="Back">' + I.back + "</button><h1>" + esc((by(S.projects, param) || {}).name) + '</h1></div><div class="scroll"><div class="grid" id="grid"></div></div><div class="foot"><button class="b main mid" data-act="new">New video</button></div>'; },
    video: function () { var v = video(param); return '<div class="head"><button class="ic" data-go="folder/' + esc(v.project) + '" aria-label="Back">' + I.back + '</button></div><div class="scroll"><button class="hold" id="hold" data-act="play" aria-label="Play">' + frame(v, { real: true, more: v.preview ? "<time>" + clock(v.preview.seconds || v.seconds) + '</time><span class="bar" style="opacity:0;bottom:0;left:0;right:0"><i id="played" style="width:0"></i></span>' : "" }) + '</button><div class="vt" id="vt"></div><div class="wait" id="wait"></div><div class="ag" id="ag"></div></div>'; },
    profile: function () { return '<h1 class="title">Profile</h1><div class="scroll acc" id="acc"></div>'; },
    signin: function () { return '<form class="plain" id="signin"><h1>Sign in</h1><input class="field" id="email" type="email" required autocomplete="email" inputmode="email" placeholder="Email" aria-label="Email"><button class="b main mid">Continue</button><p class="err" role="alert"></p></form>'; },
    pair: function () { return '<div class="head"><button class="ic" data-act="signout" aria-label="Back">' + I.back + '</button></div><form class="plain" id="pair"><h1>Type the code your PC shows</h1><div class="code"><span class="here"></span><span></span><span></span><span></span><span></span><span></span><input id="code" inputmode="numeric" autocomplete="one-time-code" maxlength="6" aria-label="Code"></div><p class="err" role="alert"></p></form>'; },
    lock: function () {
      var d = new Date(), L = waiting().slice(0, 1).concat(S.inbox.filter(function (i) { return i.kind === "told" && (video(i.video) || {}).state === "done"; }).sort(newest("at")).slice(0, 1));
      return '<div class="lock"><div class="day">' + d.toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long" }) + '</div><div class="clock">' + d.getHours() + ":" + ("0" + d.getMinutes()).slice(-2) + "</div>" + L.map(function (i, n) { var v = video(i.video); return '<button class="push" style="animation-delay:' + n * .12 + 's" data-go="' + (waits(i) ? "n/" + esc(i.id) : "video/" + esc(i.video)) + '"><div><u><span>' + esc(agentName(i)) + "</span><span>" + ago(i.at) + "</span></u><b>" + esc(words(i)[0]) + '</b><span class="v cut">' + esc(v ? v.title : "") + "</span></div>" + frame(v, { bare: true }) + "</button>"; }).join("") + "</div>";
    }
  };
  var FILL = {                                                              // the parts that change while a place is open
    notifications: function () { var el = $("list"), old = {}, first = !el._h; [].forEach.call(el.querySelectorAll("[data-key]"), function (r) { old[r.dataset.key] = 1; }); if (el.querySelector(".its")) return; if (put(el, listHtml()) && !first) [].forEach.call(el.querySelectorAll("[data-key]"), function (r) { if (!old[r.dataset.key]) r.classList.add("in"); }); },
    lead: function () { var now = S.lead.now || "", on = S.lead.state === "working" && now; put($("now"), (on ? BEAT : "") + "<span>" + esc(now) + "</span>"); lines(); },
    projects: function () { put($("folders"), S.projects.map(function (p) { var V = S.videos.filter(function (v) { return v.project === p.id; }).sort(newest("updated")); return '<button class="folder" data-go="folder/' + esc(p.id) + '"><span class="strip">' + V.slice(0, 3).map(function (v) { var n = waiting(v.id).length; return frame(v, { bare: true, more: n ? "<em>" + n + "</em>" : "" }); }).join("") + '</span><span class="nm">' + esc(p.name) + "<i>" + V.length + '</i></span><span class="kd cut">' + esc(p.kind) + "</span></button>"; }).join("") || '<p class="none">No projects</p>'); },
    folder: function () { put($("grid"), S.videos.filter(function (v) { return v.project === param; }).sort(newest("updated")).map(function (v) { var n = waiting(v.id).length; return '<button class="tile" data-go="video/' + esc(v.id) + '">' + frame(v, { more: (n ? "<em>" + n + "</em>" : "") + (v.state === "working" ? bar(share(v)) : "") }) + "<b>" + esc(v.title) + '</b><u><i class="dot ' + (v.state === "waiting" ? "asked" : esc(v.state)) + '"></i>' + esc(WORD[v.state] || v.state) + "</u></button>"; }).join("") || '<p class="none" style="padding:14px 0">No videos</p>'); },
    video: function () {
      var v = video(param), W = waiting(v.id), u = sending.filter(function (x) { return x.video === v.id; })[0], a = v.agents.filter(function (g) { return g.state === "working"; }).sort(function (x, y) { return (y.work ? 1 : 0) + y.share - (x.work ? 1 : 0) - x.share; })[0];
      put($("vt"), "<h1>" + esc(v.title) + "</h1>" + (u ? bar(u.have) + '<p class="cut">Sending ' + esc(u.name) + "</p>" : v.state === "working" ? bar(share(v)) + "<p>" + esc(a && a.work || "Working") + "</p>" : "<p>" + esc(WORD[v.state] || v.state) + "</p>" + (!W.length && /^(new|stopped)$/.test(v.state) ? '<button class="b main mid" data-act="run">' + (v.state === "new" ? "Start" : "Go on") + "</button>" : "")));
      put($("wait"), W.map(function (i) { return '<button class="n" data-go="n/' + esc(i.id) + '" style="padding-top:4px;padding-bottom:4px"><i class="dot asked"></i><span class="w"><b style="font-size:17px">' + esc(words(i)[0]) + "</b></span>" + I.next + "</button>"; }).join(""));
      put($("ag"), v.agents.map(function (g) { var s = W.some(function (i) { return i.agent === g.id; }) ? "asked" : g.state; return '<button data-go="agent/' + esc(v.id) + "/" + esc(g.id) + '"><span>' + esc(g.name) + "</span><em>" + esc(AWORD[s] || s) + '</em><i class="dot ' + esc(s) + '"></i></button>'; }).join(""));
    },
    profile: function () { var A = S.account, t = document.documentElement.dataset.theme; put($("acc"), '<div class="big">' + (A.credits === "" || A.credits == null ? "–" : Number(A.credits).toLocaleString("en-US")) + '</div><p>credits left</p><div class="set"><span>' + esc(A.name || A.email) + "</span><em>" + esc(A.plan) + '</em></div><div class="set"><span>' + esc(S.pc.name) + "</span><em>" + esc(S.pc.state) + '</em><i class="dot ' + esc(S.pc.state) + '"></i></div><div class="set" style="border-bottom:1px solid var(--line);margin-bottom:24px"><span>Theme</span><div class="seg">' + ["light", "dark"].map(function (x) { return '<button data-act="theme" data-t="' + x + '"' + (x === t ? ' class="on"' : "") + ">" + (x === "light" ? "Light" : "Dark") + "</button>"; }).join("") + '</div></div><button class="b mid" data-act="signout">Sign out</button>'); }
  };

  // ---- the talk
  function line(l) {
    var i = l.card && item(l.card), v = l.video && video(l.video), h; if (l.who === "you") return esc(l.text || l.file);
    h = "<div>" + esc(l.text) + "</div>";
    if (i) return h + '<button class="to' + (waits(i) ? "" : " old") + '" data-go="n/' + esc(i.id) + '">' + frame(video(i.video), { bare: true }) + '<span class="cut">' + esc(waits(i) ? words(i)[0] : told[i.id] || i.answer || "Seen") + "</span>" + (waits(i) ? I.next : '<span class="ok">' + I.ok + "</span>") + "</button>";
    if (v) return h + '<button class="to" data-go="video/' + esc(v.id) + '">' + frame(v) + "<span>" + (v.state === "done" ? "Watch" : esc(WORD[v.state] || v.state)) + "</span>" + I.next + "</button>";
    return h;
  }
  function lines() {
    var box = $("lines"), L = S.lead.lines, first = !box._rows, end = box.scrollHeight - box.scrollTop - box.clientHeight < 90, wait = Date.now() < hold, grew = first, R;
    R = L.map(function (l, n) { return ["k" + n, l.who === "you" ? "l you" : "l", wait && n >= holdFrom && l.who !== "you" ? null : line(l)]; }).filter(function (r) { return r[2] !== null; });
    sending.filter(function (u) { return u.talk; }).forEach(function (u) { R.push(["u" + u.id, "l you", esc(u.name) + bar(u.have)]); });
    if (wait) { R.push(["beat", "l", BEAT]); setTimeout(draw, hold - Date.now() + 20); }
    var old = box._rows || {}, now = {};
    R.forEach(function (r, n) {
      var c = old[r[0]]; delete old[r[0]]; if (!c) { c = document.createElement("div"); c.className = r[1] + (first ? "" : " in"); grew = true; } now[r[0]] = c;
      if (c._h !== r[2]) { var w = c._h && c.querySelector(".bar i"), m = w && /width:(\d+)%/.exec(r[2]); if (m) w.style.width = m[1] + "%"; else c.innerHTML = r[2]; c._h = r[2]; }
      if (box.children[n] !== c) box.insertBefore(c, box.children[n] || null);
    });
    Object.keys(old).forEach(function (k) { old[k].remove(); }); box._rows = now;
    if (first || (grew && end)) box.scrollTop = box.scrollHeight;
  }

  // ---- drawing it all
  function draw(turn) {
    if (!S) return; turn = turn === true;
    var h = location.hash.slice(1), u = under(h), hp = h.split("/").map(decodeURIComponent), bp = (u || h).split("/").map(decodeURIComponent), was = base + "/" + param, b = bp[0], p = bp[1] || "", o = u ? hp[0] : "", oid = u ? (hp[0] === "agent" ? hp[2] : hp[1]) || "" : "";
    if (!PLACE[b]) b = "";
    if (b !== "lock") { if (!S.signed) b = "signin"; else if (!S.paired) b = "pair"; else if (!b || b === "signin" || b === "pair") b = waiting().length ? "notifications" : "lead"; }
    if ((b === "video" && !video(p)) || (b === "folder" && !by(S.projects, p))) { b = "projects"; o = ""; }
    if (!FILL[b] || (o === "which" && !picked.length)) o = "";
    var turned = was !== b + "/" + p, deep = { projects: 1, folder: 2, video: 3 }, from = base; base = b; param = p;
    if (turned) {
      clearInterval(playT); view._h = null; view.innerHTML = PLACE[b](); $("banner").classList.remove("up");
      view.className = ""; if (turn && from) { void view.offsetWidth; view.className = deep[from] && deep[b] ? (deep[b] > deep[from] ? "right" : "left") : "fade"; }
    }
    if (o !== over || oid !== overId) { if (!(/^(n|read)$/.test(o) && /^(n|read)$/.test(over) && oid === overId)) { noting = false; sent = null; reach = "video"; } if (o) $("over")._h = null; over = o; overId = oid; }
    app.className = (FILL[b] ? "in " : "") + (o ? "over " : "") + (app.classList.contains("typing") ? "typing" : "");
    if (FILL[b]) FILL[b]();
    if (o && !$("over").querySelector(".chosen")) sheet();
    if (seenLines === null || b === "lead") seenLines = S.lead.lines.length;
    if (FILL[b]) { var n = waiting().length, on = { profile: "profile", lead: "lead", notifications: "notifications", projects: "projects", folder: "projects", video: "projects" }[b];
      put($("tabs"), [["profile", "Profile", I.user], ["lead", S.lead.name, I.lead], ["notifications", "Notifications", I.bell], ["projects", "Projects", I.folder]].map(function (t) { return '<button data-go="' + t[0] + '"' + (t[0] === on ? ' class="on" aria-current="page"' : "") + "><span>" + t[2] + (t[0] === "notifications" && n ? "<em>" + n + "</em>" : t[0] === "lead" && S.lead.lines.length > seenLines ? '<em class="new"></em>' : "") + '</span><span class="cut" style="max-width:100%">' + esc(t[1]) + "</span></button>"; }).join("")); }
  }
  function sheet() {
    var el = $("over"), f = el.querySelector("input,textarea"), typed = f && f.value, had = f && f.id; if (!put(el, SHEET[over](overId))) return;
    f = el.querySelector("input,textarea"); if (f && f.id === had && f.id !== "name") { f.value = typed; ready(f); }
    if ($("text")) { var i = item(overId), t = $("text"), say = function (x) { t.innerHTML = String(x).split("\n").map(function (p) { return "<p>" + esc(p) + "</p>"; }).join(""); }; PhoneAPI.resource(i.video, i.resource).then(function (r) { say(r.text); }, function (e) { say(e.message); }); }
  }
  function ready(f) { var b = $("over").querySelector(".b.main"); if (b) b.disabled = !f.value.trim(); }
  function banner(title, sub, v, to) { bannerTo = to || ""; $("banner").innerHTML = (v ? frame(v, { bare: true }) : "") + "<span><b>" + esc(title) + "</b>" + (sub ? "<u>" + esc(sub) + "</u>" : "") + "</span>"; $("banner").classList.add("up"); clearTimeout(bannerT); bannerT = setTimeout(function () { $("banner").classList.remove("up"); }, 5000); }
  var tell = function (i) { banner(words(i)[0], (video(i.video) || {}).title, video(i.video), "n/" + i.id); };
  var load = function (turn) {
    return PhoneAPI.state().then(function (s) {
      S = s; var N = seenInbox ? s.inbox.filter(function (i) { return !seenInbox[i.id]; }) : []; seenInbox = {}; s.inbox.forEach(function (i) { seenInbox[i.id] = 1; });
      draw(turn === true); if (N.length && base !== "notifications" && FILL[base]) tell(N[N.length - 1]);
    }, function () { if (S && S.pc.state === "on") { S.pc.state = "off"; draw(); } });
  };
  var act = function (what, body, mine) { return PhoneAPI.do(what, body).then(function (r) { return PhoneAPI.state().then(function (s) { if (mine && base !== "lead") seenLines = s.lead.lines.length; return load(); }).then(function () { return r; }); }, function (e) { banner(e.message); throw e; }); };

  // the chosen button stays, the others fade, the sheet goes down, the row settles under Earlier
  function answered(btn, what, body) {
    var box = btn.parentNode; if (box.classList.contains("chosen")) return; box.classList.add("chosen"); btn.classList.add("its"); btn.innerHTML = "<span>" + esc(btn.firstChild.textContent) + "</span>" + I.ok;
    setTimeout(function () { var fail = function () { box.classList.remove("chosen"); $("over")._h = null; draw(); }; act(what, body, true).then(function () { box.classList.remove("chosen"); btn.classList.remove("its"); if (over) close(); else draw(); }, fail); }, 300);
  }
  function upload(id, files, o) {
    return files.reduce(function (before, f) { return before.then(function () {
      var v = video(id), n = o.need ? { id: o.need } : ((v && v.needs) || []).filter(function (x) { return !x.kind || (f.type || "").indexOf(x.kind === "sound" ? "audio" : x.kind) === 0; })[0], u = { id: Date.now() + f.name, name: f.name, have: 0, video: id, need: n && n.id, talk: o.talk }; sending.push(u); draw();
      var off = function () { sending.splice(sending.indexOf(u), 1); };
      return PhoneAPI.upload(id, f, n ? n.id : "", function (x) { u.have = x.size ? x.have / x.size : 1; draw(); }).then(function () { off(); if (!o.talk) return load(); return say(f.name + " for \"" + v.title + "\"", id); }, function (e) { off(); banner(e.message); draw(); throw e; });
    }); }, Promise.resolve());
  }
  function say(text, v) { hold = Date.now() + 1100; holdFrom = S.lead.lines.length; return act("say", { text: text, video: v || "" }); }
  function play() {
    var h = $("hold"), f = h.querySelector("video"), v = video(param), i = $("played"); if (!v.preview) return;
    var on = !h.classList.contains("playing"), len = (v.preview.seconds || 1) * 1000, t0 = Date.now() - (parseFloat(i.style.width) || 0) / 100 * len; h.classList.toggle("playing", on); i.parentNode.style.opacity = 1; clearInterval(playT);
    if (f) { if (on) f.play(); else f.pause(); } if (!on) return;
    playT = setInterval(function () { var p = f ? f.currentTime / (f.duration || 1) : Math.min(1, (Date.now() - t0) / len); i.style.width = p * 100 + "%"; if (p >= 1 || (f && f.ended)) { clearInterval(playT); h.classList.remove("playing"); i.style.width = 0; } }, 200);
  }
  function size() { var s = $("say"); s.style.height = "48px"; s.style.height = Math.min(123, Math.max(48, s.scrollHeight)) + "px"; $("form").classList.toggle("full", !!s.value.trim()); }
  function speak() { var t = $("say").value.trim(); if (!t) return; $("say").value = ""; size(); say(t).catch(function () { hold = 0; if ($("say")) { $("say").value = t; size(); } }); setTimeout(function () { var b = $("lines"); if (b) b.scrollTop = b.scrollHeight; }, 260); }
  function choose(why) { fileFor = why; $("file").click(); }

  // ---- touches
  document.addEventListener("click", function (e) {
    var b = e.target.closest("[data-go],[data-act]"), a, i; if (!b) return; if (b.dataset.go) { if (base === "lock") history.replaceState({}, "", "#notifications"); return go(b.dataset.go); } a = b.dataset.act; i = b.dataset.id;
    if (a === "close") close();
    else if (a === "quick" || a === "yes") answered(b, "approve", { id: i });
    else if (a === "choose") answered(b, "answer", { id: i, choice: item(i).choices[+b.dataset.n] });
    else if (a === "read") go("read/" + i, true);
    else if (a === "notyet") { noting = true; sheet(); $("why").focus({ preventScroll: true }); }
    else if (a === "sendwhy") { var x = item(i); b.disabled = true; act("note", { video: x.video, agent: x.agent, text: $("why").value.trim(), reach: "video", reason: "" }).then(function () { told[i] = "Not yet, note sent"; close(); draw(); }, function () { b.disabled = false; }); }
    else if (a === "give") choose({ give: i });
    else if (a === "sendfile") choose({ talk: 1 });
    else if (a === "for") { var F = picked; picked = []; close(); upload(i, F, { talk: 1 }).catch(function () { }); }
    else if (a === "new") { picked = []; newName = ""; go("new/" + param); }
    else if (a === "pickfiles") choose({ make: 1 });
    else if (a === "drop") { picked.splice(+b.dataset.n, 1); sheet(); }
    else if (a === "make") { b.disabled = true; var G = picked; PhoneAPI.do("new_video", { project: param, title: newName.trim() }).then(function (r) { picked = []; return load().then(function () { go("video/" + r.video, true); return upload(r.video, G, {}); }).then(function () { return act("run", { video: r.video }, true); }); }).catch(function (x) { b.disabled = false; banner(x.message); }); }
    else if (a === "run") act("run", { video: param }, true).catch(function () { });
    else if (a === "reach") { reach = b.dataset.r; [].forEach.call(b.parentNode.children, function (c) { c.className = c === b ? "on" : ""; }); }
    else if (a === "sendnote") { var t = $("note").value.trim(), k = param + "/" + i; b.disabled = true; act("note", { video: param, agent: i, text: t, reach: reach, reason: "" }).then(function () { var c = (S.chats[k] || []).slice(-1)[0]; sent = { text: t, reply: c && c.who !== "you" ? c.text : "Sent" }; sheet(); }, function () { b.disabled = false; }); }
    else if (a === "play") play();
    else if (a === "banner") { $("banner").classList.remove("up"); if (bannerTo) go(bannerTo); }
    else if (a === "signout") act("signout").then(function () { history.replaceState({}, "", "#signin"); draw(true); }).catch(function () { });
    else if (a === "theme") { theme(b.dataset.t, true); draw(); }
  });
  document.addEventListener("submit", function (e) {
    e.preventDefault(); var f = e.target; if (f.id === "form") speak();
    if (f.id === "signin") PhoneAPI.do("signin", { email: $("email").value }).then(function () { return load(true); }).catch(function (x) { f.querySelector(".err").textContent = x.message; });
  });
  document.addEventListener("input", function (e) {
    var t = e.target; if (t.id === "say") size(); if (t.id === "name") newName = t.value; if (/^(name|why|note)$/.test(t.id)) ready(t);
    if (t.id === "code") { var n = t.value = t.value.replace(/\D/g, "").slice(0, 6), show = function (n) { [].forEach.call(t.parentNode.querySelectorAll("span"), function (s, i) { s.textContent = n[i] || ""; s.className = i === n.length ? "here" : ""; }); }; show(n);
      if (n.length === 6) PhoneAPI.do("pair", { code: n }).then(function () { return load(true); }).catch(function (x) { view.querySelector(".err").textContent = x.message; t.value = ""; show(""); }); }
  });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") close(); if (e.target.id === "say" && e.key === "Enter" && !e.shiftKey) { e.preventDefault(); speak(); } });
  $("file").addEventListener("change", function () {
    var F = [].slice.call(this.files), w = fileFor || { talk: 1 }; this.value = ""; if (!F.length) return;
    if (w.give) { var i = item(w.give); upload(i.video, F.slice(0, 1), { need: i.needs }).then(function () { if (over === "n" && overId === i.id) close(); }, function () { }); }
    else if (w.make) { picked = picked.concat(F); sheet(); }
    else { picked = F; go("which"); }
  });
  var y0, drag;                                                             // a sheet follows the finger down
  document.addEventListener("touchstart", function (e) { y0 = e.touches[0].clientY; drag = e.target.closest(".grab") && $("over"); }, { passive: true });
  document.addEventListener("touchmove", function (e) { if (!drag) return; drag.classList.add("drag"); drag.style.transform = "translateY(" + Math.max(0, e.touches[0].clientY - y0) + "px)"; }, { passive: true });
  document.addEventListener("touchend", function (e) { if (!drag) return; drag.classList.remove("drag"); drag.style.transform = ""; if (e.changedTouches[0].clientY - y0 > 80) close(); drag = null; });
  window.addEventListener("popstate", function () { draw(true); });
  var vv = window.visualViewport, fit = function () { app.style.setProperty("--h", (vv ? vv.height : innerHeight) + "px"); app.classList.toggle("typing", !!vv && vv.height < innerHeight * .8); window.scrollTo(0, 0); }; if (vv) { vv.addEventListener("resize", fit); vv.addEventListener("scroll", fit); } fit();
  function theme(t, keep) { document.documentElement.dataset.theme = t; document.querySelector("meta[name=theme-color]").content = t === "light" ? "#f6f5f2" : "#0e0f11"; if (keep) try { localStorage.setItem("phone.g.theme", t); } catch (e) { } }
  var kept = ""; try { kept = localStorage.getItem("phone.g.theme"); } catch (e) { } theme(Q.get("theme") || kept || "light");

  // ?demo=signed starts signed in and paired; &news=1 brings the banner for a picture
  var start = Promise.resolve();
  if (Q.get("demo") === "signed" && PhoneAPI.mode() === "demo") start = PhoneAPI.do("signin", { email: "mika@example.com" }).then(function () { return PhoneAPI.do("pair", { code: "123456" }); });
  start.then(function () { return load(); }).then(function () { if (Q.get("news")) setTimeout(function () { tell(S.inbox[0]); }, 400); setInterval(load, 2000); });
})();
