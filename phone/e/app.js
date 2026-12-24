// Design E: one thing at a time. Everything is drawn from PhoneAPI.state(); nothing is kept here but what is open and what was just touched.
(function () {
  var $ = function (id) { return document.getElementById(id); }, app = $("app"), view = $("view"), Q = new URLSearchParams(location.search);
  var esc = function (s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return "&#" + c.charCodeAt(0) + ";"; }); };
  var svg = function (d) { return '<svg viewBox="0 0 24 24" aria-hidden="true">' + d + "</svg>"; };
  var I = { back: svg('<path d="M15 5l-7 7 7 7"/>'), next: svg('<path d="M9 5l7 7-7 7"/>'), x: svg('<path d="M6 6l12 12M18 6L6 18"/>'), clip: svg('<path d="M12 5v14M5 12h14"/>'), send: svg('<path d="M12 19V5M6 11l6-6 6 6"/>'),
    play: svg('<path d="M8 5.5v13l11-6.5z"/>'), ok: svg('<path d="M5 12.5l4.5 4.5L19 7.5"/>') };
  var WAVE = '<span class="wave" aria-hidden="true"><i></i><i></i><i></i></span>';
  // the made-up cards said shorter; any other card is drawn with its own words, cut to three and two lines, the rest behind "More"
  var SHORT = {
    "Giant button: small and far, or filling the frame?": ["How big should the giant button look?", "Now it looks small and far away. In 10 minutes I go with my guess."],
    "The script v2 waits for your approval": ["Approve the new script?", "Two lines changed. Yes also makes the voice: about 900 credits."],
    "Go on after the PC slept?": ["Go on with the boat video?", "The PC slept. 4 of 11 sets are kept; the rest costs about 700 credits."] };
  var WORD = { waiting: "Waiting", working: "Working", done: "Ready", "new": "New", stopped: "Stopped" };

  var S = null, base = "home", param = "", over = "", talking = false, drawn = {}, stageKey = null, busy = false;
  var asked = {}, order = [], later = {}, told = {}, about = null, files = [], sending = [], seen = null, holdTill = 0, quiet = false, ownText = {}, bannerTo = "talk", bannerT = 0, playT = 0;
  var by = function (L, id) { return (L || []).filter(function (x) { return x.id === id; })[0]; };
  var video = function (id) { return by(S.videos, id); }, item = function (id) { return by(S.inbox, id); };
  var put = function (el, html) { if (drawn[el.id] !== html) { drawn[el.id] = html; el.innerHTML = html; return true; } };
  var go = function (h, instead) { if (instead || location.hash === "#" + h) history.replaceState(null, "", "#" + h); else history.pushState(null, "", "#" + h); draw(true); };   // not location.hash: that takes the focus (and the keyboard) away from the field
  var home = function () { return base === "video" ? "video/" + param : base; };
  var kindOf = function (i) { return i.kind === "approve" ? "approve" : (i.choices || []).length ? "choose" : ""; };
  var name = function (i) { var n = i.title.replace(/( v\d+)? waits for your approval$/, ""); return n === i.title ? "it" : esc(n.charAt(0).toLowerCase() + n.slice(1)); };
  var words = function (i) { var s = SHORT[i.title]; if (s) return s; var n = /^(.*?)(?: v\d+)? waits for your approval$/.exec(i.title); return [n ? "Approve " + n[1].charAt(0).toLowerCase() + n[1].slice(1) + "?" : i.title, i.text || ""]; };
  var share = function (v) { return v.state === "done" ? 1 : v.agents.length ? v.agents.reduce(function (n, a) { return n + (a.share || 0); }, 0) / v.agents.length : 0; };
  var clock = function (s) { return s ? Math.floor(s / 60) + ":" + ("0" + Math.round(s % 60)).slice(-2) : ""; };
  var bar = function (n) { return '<div class="bar"><i style="width:' + Math.round(n * 100) + '%"></i></div>'; };

  // the decisions the lead brought, newest first; one put off goes to the end
  function waiting() {
    var L = S.lead.lines.filter(function (l) { return l.card; }).map(function (l) { return item(l.card); }).filter(function (i) { return i && i.open && kindOf(i) && !told[i.id]; }).reverse();
    return L.sort(function (a, b) { return (later[a.id] || 0) - (later[b.id] || 0); });
  }
  function frame(v, small, real) {
    var p = v.preview || {}, url = real && v.preview && (p.url || PhoneAPI.preview(v.id));
    return '<span class="frame ' + esc(v.project) + (small ? " small" : "") + '">' + (url ? '<video playsinline preload="metadata" src="' + esc(url) + '"' + (p.poster ? ' poster="' + esc(p.poster) + '"' : "") + "></video>" : p.poster ? '<img alt="" src="' + esc(p.poster) + '">' : "") +
      (url || p.poster ? "" : '<b class="cover">' + esc(v.title) + "</b>") +
      (v.preview ? '<span class="play">' + I.play + "</span>" + (small ? "" : "<time>" + clock(p.seconds || v.seconds) + "</time>") : "") + "</span>";
  }
  function buttons(i) {
    if (kindOf(i) === "approve") return '<div class="pick two"><button class="b main" data-act="yes" data-id="' + esc(i.id) + '">Yes</button><button class="b" data-act="notyet" data-id="' + esc(i.id) + '">Not yet</button></div>';
    var g = i.guess;
    return '<div class="pick' + (i.choices.length === 2 && i.choices.join("").length < 26 ? " two" : "") + '">' + i.choices.map(function (c, n) { return '<button class="b' + (c === g || (!g && !n && i.kind === "permission") ? " main" : "") + '" data-act="choose" data-id="' + esc(i.id) + '" data-n="' + n + '"><span>' + esc(c) + "</span>" + (c === g ? "<small>guess</small>" : "") + "</button>"; }).join("") + "</div>";
  }

  // ---- the home: one thing
  function stage() {
    var W = waiting(), pick = param && by(W, param), i = pick || W[0];
    W.forEach(function (x) { if (!asked[x.id]) { asked[x.id] = 1; order.push(x.id); } });
    if (!W.length) { asked = {}; order = []; }
    if (i) {
      var w = words(i), v = video(i.video), n = order.length - W.length + 1 + W.indexOf(i), long = kindOf(i) === "approve" ? "Read " + name(i) : "More";
      return ["c" + i.id, (order.length > 1 ? '<div class="count">' + n + " of " + order.length + "</div>" : "") + '<article class="one"><div class="of">' + esc(v ? v.title : "") + "</div><h2>" + esc(w[0]) + "</h2><p>" + esc(w[1]) + '</p><button class="more" data-go="text/' + esc(i.id) + '">' + long + I.next + "</button>" + buttons(i) + "</article>"];
    }
    var V = S.videos.slice().sort(function (a, b) { return a.updated < b.updated ? 1 : -1; }), on = V.filter(function (v) { return v.state === "working"; })[0], d = on || V.filter(function (v) { return v.state === "done"; })[0];
    if (!d) return ["none", ""];
    var a = on && on.agents.filter(function (g) { return g.state === "working" && g.work; }).sort(function (x, y) { return y.share - x.share; })[0];
    return ["v" + d.id + d.state, '<div class="show"><button class="hold" aria-label="Watch" data-go="video/' + esc(d.id) + '">' + frame(d) + "</button>" + ((d.preview || {}).poster ? "<h2>" + esc(d.title) + "</h2>" : "") + (on ? bar(share(d)) + "<p>" + esc(a ? a.work : "Working") + "</p>" : "<p>Ready to watch</p>") + "</div>"];
  }
  function drawStage() {
    var el = $("stage"), s; if (!el || busy) return; s = stage();
    if (stageKey === null || !el.childNodes.length) { el.innerHTML = s[1]; stageKey = s[0]; drawn.stage = s[1]; return; }
    if (stageKey === s[0]) return void put(el, s[1]);
    busy = true; el.classList.add("out");
    setTimeout(function () { busy = false; if (!el.isConnected) return; s = stage(); stageKey = s[0]; drawn.stage = null; put(el, s[1]); el.className = "in"; }, 200);
  }

  // ---- the other screens
  var SCREEN = {
    home: function () { return '<div class="top"><button class="pc" data-go="account" aria-label="Account"><i class="dot ' + esc(S.pc.state) + '"></i>' + esc(S.pc.name) + (S.pc.state === "on" ? "" : " " + esc(S.pc.state)) + '</button><button class="pc" style="padding:0 8px 0 16px" data-go="videos">Videos</button></div><div id="stage"></div>'; },
    videos: function () {
      return '<div class="head"><button class="ic" data-go="home" aria-label="Back">' + I.back + '</button><h1>Videos</h1></div><div class="grid" id="grid">' + S.videos.slice().sort(function (a, b) { return a.updated < b.updated ? 1 : -1; }).map(function (v) {
        return '<button class="tile" data-go="video/' + esc(v.id) + '"><span style="position:relative;display:block">' + frame(v, true) + (v.state === "working" ? bar(share(v)) : "") + "</span>" + ((v.preview || {}).poster ? "<b>" + esc(v.title) + "</b>" : "") + '<span class="s"><i class="dot ' + esc(v.state) + '"></i>' + esc(WORD[v.state] || v.state) + "</span></button>"; }).join("") + "</div>"; },
    video: function () { var v = video(param); if (!v) return SCREEN.videos();
      return '<div class="head"><button class="ic" data-act="leave" aria-label="Close">' + I.x + '</button><h1 style="font-size:18px;line-height:23px">' + (PhoneAPI.preview(v.id) || (v.preview || {}).poster ? esc(v.title) : "") + '</h1></div><div class="large"><button class="hold" data-act="play" aria-label="Play">' + frame(v, false, true) + "</button>" + (v.preview ? '<div class="bar"><i id="played" style="width:0"></i></div>' : '<p style="color:var(--soft);margin-top:12px">' + (v.state === "working" ? "No picture yet" : esc(WORD[v.state] || v.state)) + "</p>") + "</div>"; },
    account: function () { var n = S.account.credits;
      return '<div class="head"><button class="ic" data-go="home" aria-label="Back">' + I.back + '</button><h1>Account</h1></div><div class="acc"><div class="big">' + (n === "" || n == null ? "–" : Number(n).toLocaleString("en-US")) + '</div><p>credits left</p><div class="sets"><div class="set"><i class="dot ' + esc(S.pc.state) + '"></i><span>' + esc(S.pc.name) + "</span><em>" + esc(S.pc.state) + '</em></div><div class="set"><span>' + esc(S.account.email) + '</span></div><div class="set"><span>Theme</span><button data-act="theme">' + (document.documentElement.dataset.theme === "light" ? "Light" : "Dark") + '</button></div></div><button class="b" data-act="signout">Sign out</button></div>'; },
    signin: function () { return '<form class="plain" id="signin"><h1>Sign in</h1><input class="field" id="email" type="email" required autocomplete="email" inputmode="email" placeholder="Email" aria-label="Email"><button class="b main">Continue</button><p class="err" role="alert"></p></form>'; },
    pair: function () { return '<div class="head"><button class="ic" data-act="signout" aria-label="Back">' + I.back + '</button></div><form class="plain" id="pair"><h1>Type the code your PC shows</h1><div class="code"><span class="here"></span><span></span><span></span><span></span><span></span><span></span><input id="code" inputmode="numeric" autocomplete="one-time-code" maxlength="6" aria-label="Code"></div><p class="err" role="alert"></p></form>'; },
    lock: function () { var d = new Date(), i = waiting()[0], r = S.lead.lines.filter(function (l) { var v = l.video && video(l.video); return v && v.state === "done"; }).pop(), v = r && video(r.video), ago = function (t) { var m = Math.max(0, Math.round((d - new Date(t)) / 60000)); return m < 1 ? "now" : m < 60 ? m + " min" : Math.round(m / 60) + " h"; };
      return '<div class="lock"><div class="day">' + d.toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long" }) + '</div><div class="clock">' + d.getHours() + ":" + ("0" + d.getMinutes()).slice(-2) + "</div>" +
        (i ? '<button class="push" data-go="home/' + esc(i.id) + '"><u>Lead<i style="font-style:normal">' + ago(i.at) + "</i></u><b>" + esc(words(i)[0]) + "</b><span>" + esc((video(i.video) || {}).title) + "</span></button>" : "") +
        (v ? '<button class="push" data-go="video/' + esc(v.id) + '"><u>Lead<i style="font-style:normal">' + ago(r.at) + "</i></u><b>Your video is ready</b><span>" + esc(v.title) + "</span></button>" : "") + "</div>"; }
  };

  // ---- the talk
  function line(l, last) {
    var h = "", i = l.card && item(l.card), v = l.video && video(l.video);
    if (l.who === "you") return esc(l.text || l.file);
    h = "<div>" + esc(l.text) + "</div>";
    if (i) {
      if (!i.open) h += '<div class="settled">' + I.ok + "<span>" + esc(i.answer) + "</span></div>";
      else if (told[i.id]) h += '<div class="settled"><span>Not yet</span></div>';
      else if (i.id === last) h += '<div class="ask"><h3>' + esc(words(i)[0]) + "</h3>" + buttons(i) + "</div>";
      else h += '<button class="row" data-go="home/' + esc(i.id) + '"><i class="dot waiting"></i><span>' + esc(words(i)[0]) + "</span>" + I.next + "</button>";
    } else if (v && v.state === "done") h += '<button class="hold" aria-label="Watch" data-go="video/' + esc(v.id) + '">' + frame(v, true) + "</button>";
    else if (v && v.state === "working") h += bar(share(v));
    return h;
  }
  function lines() {
    var box = $("lines"), L = S.lead.lines, key = function (l) { return l.at + l.who + l.text; }, first = seen === null, W = waiting(), end = box.scrollHeight - box.scrollTop - box.clientHeight < 80, grew = first;
    if (first) { seen = {}; L.forEach(function (l) { seen[key(l)] = 1; }); }
    var fresh = L.filter(function (l) { return !seen[key(l)]; });
    var now = Date.now(), wait = false, show = L.filter(function (l) { if (seen[key(l)]) return true; if (l.who === "you") { seen[key(l)] = 1; return true; } if (now < holdTill) { wait = true; return false; } seen[key(l)] = 1; return true; });
    if (wait) setTimeout(draw, holdTill - now + 20);
    var html = show.map(function (l) { return ["k" + key(l), "l " + (l.who === "you" ? "you" : "lead"), line(l, W[0] && !(about && about.card) && W[0].id)]; });
    sending.forEach(function (u) { html.push(["u" + u.id, "l you", esc(u.name) + bar(u.have)]); });
    if (wait) html.push(["wave", "l lead", WAVE]);
    var old = {}; [].forEach.call(box.children, function (c) { old[c._k] = c; });
    html.forEach(function (r, n) {
      var c = old[r[0]]; delete old[r[0]];
      if (!c) { c = document.createElement("div"); c._k = r[0]; c.className = r[1] + (first ? "" : " in"); grew = true; }
      if (c._h !== r[2]) { var i = c._h && c.querySelector(".bar i"), w = i && /width:(\d+)%/.exec(r[2]); if (i && w && c._h.replace(/width:\d+%/, "") === r[2].replace(/width:\d+%/, "")) i.style.width = w[1] + "%"; else c.innerHTML = r[2]; c._h = r[2]; }
      if (box.children[n] !== c) box.insertBefore(c, box.children[n] || null);
    });
    Object.keys(old).forEach(function (k) { old[k].remove(); });
    if (first || (grew && end) || sending.length || wait) box.scrollTop = box.scrollHeight;
    var news = fresh.filter(function (l) { return l.who !== "you" && seen[key(l)]; }).pop();
    if (news && !talking) { if (quiet) quiet = false; else banner(news); }
  }
  function banner(l) { var i = l.card && item(l.card); bannerTo = i && i.open ? "home/" + i.id : l.video && (video(l.video) || {}).state === "done" ? "video/" + l.video : "talk"; $("banner").innerHTML = "<b>Lead</b><span>" + esc(l.text) + "</span>"; $("banner").classList.add("up"); clearTimeout(bannerT); bannerT = setTimeout(function () { $("banner").classList.remove("up"); }, 5000); }

  // ---- a sheet over everything: the whole text, or which video a file is for
  function drawOver() {
    var el = $("over"), i, h;
    if (over === "which") {
      var V = S.videos.filter(function (v) { return v.state !== "done"; }).sort(function (a, b) { return (b.needs || []).length - (a.needs || []).length || (a.updated < b.updated ? 1 : -1); }).slice(0, 4);
      return void put(el, '<div class="grab" data-act="close"><i></i></div><h2>Which video is it for?</h2><div class="pick">' + V.map(function (v) { return '<button class="b" data-act="for" data-id="' + esc(v.id) + '"><span>' + esc(v.title) + "</span>" + ((v.needs || []).length ? '<span class="f">needs a file</span>' : "") + "</button>"; }).join("") + "</div>");
    }
    i = item(over); if (!i) return;
    var paint = function (text) { put(el, '<div class="grab" data-act="close"><i></i></div><h2>' + esc(kindOf(i) === "approve" ? i.title.replace(/( v\d+)? waits for your approval$/, "") : words(i)[0]) + '</h2><div class="read">' + text + "</div>" + (i.open && !told[i.id] ? buttons(i) : "")); };
    h = i.id + i.open; if (el._for === h) return; el._for = h;
    if (kindOf(i) !== "approve") return paint('<p class="q">' + esc(i.text) + '</p><p class="q">' + esc(i.cost) + "</p>");
    PhoneAPI.resource(i.video, i.resource).then(function (r) { if (over === i.id) paint(String(r.text).split("\n").map(function (t) { return "<p>" + esc(t) + "</p>"; }).join("")); }, function (e) { paint('<p class="q">' + esc(e.message) + "</p>"); });
  }

  // ---- drawing it all
  function draw(turn) {
    if (!S) return;
    var h = (location.hash.slice(1) || "home").split("/"), was = base + param, b = h[0], p = decodeURIComponent(h[1] || ""), t = false, o = "";
    if (b === "talk") t = true; else if (b === "text") o = p; else if (b === "which" && files.length) o = "which"; else { base = SCREEN[b] ? b : "home"; param = p; }
    if (base !== "lock") { if (!S.signed) base = "signin"; else if (!S.paired) base = "pair"; else if (base === "signin" || base === "pair") base = "home"; }
    var inside = /^(home|videos|video)$/.test(base); if (!inside) t = false, o = "";
    var changed = was !== base + param || !drawn.view, side = { videos: 1, account: 1, video: 2 };
    if (o && !over && t !== talking) t = talking; if (o) t = talking;
    over = o; if (talking !== t) { talking = t; if (!t) $("say").blur(); else setTimeout(function () { $("lines").scrollTop = $("lines").scrollHeight; }, 0); }
    app.className = (inside ? "dock " : "") + (t ? "talking " : "") + (o ? "over " : "") + (about ? "abouting" : "");
    var html = SCREEN[base]();
    if (!(base === "video" && !changed) && !(/^(signin|pair)$/.test(base) && !changed)) {
      var top = $("grid") && $("grid").scrollTop;
      if (put(view, html)) {
        if (base === "home") { stageKey = null; busy = false; }
        if (!changed && $("grid")) $("grid").scrollTop = top;
        if (changed && turn) { view.className = ""; void view.offsetWidth; view.className = was.indexOf("lock") === 0 ? "fade" : base === "home" ? "left" : side[base] ? "right" : "fade"; }
      }
    }
    if (changed) clearInterval(playT);
    if (base === "home") drawStage();
    if (inside) {
      var now = /^Watching/.test(S.lead.now || "") && !S.videos.some(function (v) { return v.state === "working"; }) ? "" : S.lead.now || "";
      put($("now"), (S.lead.state === "working" && now ? WAVE : "") + "<span>" + esc(now || S.lead.name) + "</span>");
      $("tname").textContent = S.lead.name; $("tnow").textContent = now;
      put($("about"), about ? "<span>" + esc(about.text) + '</span><button class="ic" data-act="noabout" aria-label="Remove">' + I.x + "</button>" : "");
      $("say").placeholder = about && about.ask || (base === "video" && !t ? "Tell " + S.lead.name + " about this..." : "Tell " + S.lead.name + "...");
      lines();
    }
    if (o) drawOver(); else $("over")._for = "";
  }
  var load = function (turn) { return PhoneAPI.state().then(function (s) { S = s; draw(turn === true); }, function () { if (S && S.pc.state === "on") { S.pc.state = "off"; draw(); } }); };
  var act = function (what, body) { return PhoneAPI.do(what, body).then(function (r) { return load(true).then(function () { return r; }); }, function (e) { banner({ text: e.message }); throw e; }); };
  var close = function () { files = over === "which" ? [] : files; go(talking && over ? "talk" : home(), true); };

  function answered(btn, what, body) {                                       // the chosen button stays, the others fade, then the next one comes
    var box = btn.parentNode; if (box.classList.contains("chosen")) return; box.classList.add("chosen"); btn.classList.add("its"); btn.innerHTML = "<span>" + btn.firstChild.textContent + "</span>" + I.ok;
    var sheet = over; busy = base === "home";
    setTimeout(function () { quiet = !talking; param = ""; busy = false; if (sheet) close(); else if (base === "home" && !talking) history.replaceState(null, "", "#home"); act(what, body).catch(function () { quiet = false; drawn.stage = drawn.over = ""; $("over")._for = ""; [].forEach.call($("lines").children, function (c) { c._h = ""; }); draw(); }); }, 380);
  }
  function say(text) {
    var a = about, v = a ? a.video : base === "video" && !talking ? param : ""; holdTill = Date.now() + 1100;
    if (a && a.card) told[a.card] = 1; about = null; $("say").value = ""; size();
    return act("say", { text: text, video: v || "" }).catch(function () { if (a && a.card) delete told[a.card]; about = a; $("say").value = text; size(); draw(); });
  }
  function send(id) {
    var v = video(id), L = files; files = []; go("talk", true);
    L.reduce(function (before, f) { return before.then(function () {
      var n = (v.needs || []).filter(function (x) { return !x.kind || (f.type || "").indexOf(x.kind === "sound" ? "audio" : x.kind) === 0; })[0], u = { id: Date.now() + f.name, name: f.name, have: 0 }; sending.push(u); draw();
      return PhoneAPI.upload(id, f, n ? n.id : "", function (x) { u.have = x.size ? x.have / x.size : 1; draw(); }).then(function () { sending.splice(sending.indexOf(u), 1); return say("Sent " + f.name + " for \"" + v.title + "\""); }, function (e) { sending.splice(sending.indexOf(u), 1); banner({ text: e.message }); draw(); });
    }); }, Promise.resolve());
  }
  function play() {
    var hold = view.querySelector(".hold"), f = hold.querySelector("video"), v = video(param), len, t0; if (!v || !v.preview) return;
    var on = !hold.classList.contains("playing"), i = $("played"); hold.classList.toggle("playing", on); clearInterval(playT);
    if (f) { if (on) f.play(); else f.pause(); if (on) playT = setInterval(function () { i.style.width = 100 * f.currentTime / (f.duration || 1) + "%"; if (f.ended) { clearInterval(playT); hold.classList.remove("playing"); } }, 200); return; }
    len = (v.preview.seconds || 1) * 1000; t0 = Date.now() - (parseFloat(i.style.width) || 0) / 100 * len; if (!on) return;
    playT = setInterval(function () { var p = Math.min(1, (Date.now() - t0) / len); i.style.width = p * 100 + "%"; if (p === 1) { clearInterval(playT); hold.classList.remove("playing"); i.style.width = 0; } }, 200);
  }
  function size() { var s = $("say"); s.style.height = "48px"; s.style.height = Math.min(123, Math.max(48, s.scrollHeight)) + "px"; $("form").classList.toggle("full", !!s.value.trim()); }

  // ---- touches
  document.addEventListener("click", function (e) {
    var b = e.target.closest("[data-go],[data-act]"), a, i; if (!b) return; if (b.dataset.go) return go(b.dataset.go); a = b.dataset.act; i = b.dataset.id;
    if (a === "talk") go("talk");
    else if (a === "close") close();
    else if (a === "leave") go(waiting().length || S.videos.length < 2 ? "videos" : "home");
    else if (a === "play") play();
    else if (a === "yes") answered(b, "approve", { id: i });
    else if (a === "choose") answered(b, "answer", { id: i, choice: item(i).choices[+b.dataset.n] });
    else if (a === "notyet") { var x = item(i); later[i] = Date.now(); param = ""; about = { card: i, video: x.video, text: words(x)[0], ask: "What should change?" }; if (base === "home") stageKey = null, drawn.stage = ""; $("say").focus({ preventScroll: true }); go("talk", true); }
    else if (a === "noabout") { about = null; draw(); }
    else if (a === "for") send(i);
    else if (a === "banner") { $("banner").classList.remove("up"); go(bannerTo); }
    else if (a === "signout") act("signout").then(function () { go("signin", true); });
    else if (a === "theme") { theme(document.documentElement.dataset.theme === "light" ? "dark" : "light", true); draw(); }
  });
  document.addEventListener("submit", function (e) {
    e.preventDefault(); var f = e.target, bad = function (x) { var p = f.querySelector(".err"); if (p) p.textContent = x.message; };
    if (f.id === "form") { var t = $("say").value.trim(); if (t) say(t); }
    if (f.id === "signin") PhoneAPI.do("signin", { email: $("email").value }).then(function () { return load(true); }).catch(bad);
  });
  document.addEventListener("input", function (e) {
    if (e.target.id === "say") size();
    if (e.target.id === "code") { var c = e.target, n = c.value = c.value.replace(/\D/g, "").slice(0, 6); [].forEach.call(c.parentNode.querySelectorAll("span"), function (s, i) { s.textContent = n[i] || ""; s.className = i === n.length ? "here" : ""; });
      if (n.length === 6) PhoneAPI.do("pair", { code: n }).then(function () { return load(true); }).catch(function (x) { view.querySelector(".err").textContent = x.message; c.value = ""; [].forEach.call(c.parentNode.querySelectorAll("span"), function (s, i) { s.textContent = ""; s.className = i ? "" : "here"; }); }); }
  });
  $("say").addEventListener("focus", function () { if (!talking) { if (base === "video" && !about) { var v = video(param); if (v) about = { video: v.id, text: v.title }; } go("talk"); } });
  $("say").addEventListener("keydown", function (e) { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); var t = this.value.trim(); if (t) say(t); } });
  $("file").addEventListener("change", function () { files = [].slice.call(this.files); this.value = ""; if (!files.length) return; if (about) { var v = about.video; about = null; send(v); } else if (base === "video" && !talking) send(param); else go("which"); });
  // a swipe on the home shows the videos, back brings the home; a sheet follows the finger down
  var x0, y0, drag;
  document.addEventListener("touchstart", function (e) { var t = e.touches[0]; x0 = t.clientX; y0 = t.clientY; drag = e.target.closest(".grab") && e.target.closest(".sheet"); }, { passive: true });
  document.addEventListener("touchmove", function (e) { if (!drag) return; drag.classList.add("drag"); drag.style.transform = "translateY(" + Math.max(0, e.touches[0].clientY - y0) + "px)"; }, { passive: true });
  document.addEventListener("touchend", function (e) {
    var t = e.changedTouches[0], dx = t.clientX - x0, dy = t.clientY - y0;
    if (drag) { drag.classList.remove("drag"); drag.style.transform = ""; if (dy > 90) close(); drag = null; return; }
    if (talking || over || Math.abs(dx) < 70 || Math.abs(dy) > 50) return; if (base === "home" && dx < 0) go("videos"); if (base === "videos" && dx > 0) go("home");
  });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && (talking || over)) close(); });
  window.addEventListener("hashchange", function () { draw(true); });
  var vv = window.visualViewport, fit = function () { app.style.setProperty("--h", (vv ? vv.height : innerHeight) + "px"); window.scrollTo(0, 0); }; if (vv) { vv.addEventListener("resize", fit); vv.addEventListener("scroll", fit); } fit();
  app.addEventListener("scroll", function () { app.scrollTop = 0; });
  function theme(t, keep) { document.documentElement.dataset.theme = t; document.querySelector("meta[name=theme-color]").content = t === "light" ? "#f6f5f2" : "#0e0f11"; if (keep) try { localStorage.setItem("phone.e.theme", t); } catch (e) { } }
  var kept = ""; try { kept = localStorage.getItem("phone.e.theme"); } catch (e) { } theme(Q.get("theme") || kept || "dark");

  $("form").querySelector(".ic").insertAdjacentHTML("beforeend", I.clip); $("form").querySelector(".send").innerHTML = I.send;
  // ?demo=signed starts signed in; &day=clear: everything answered; &day=ready: and nothing being made; &news=1: a line arrives
  var start = Promise.resolve(), D = function (w, b) { start = start.then(function () { return PhoneAPI.do(w, b); }); };
  if (Q.get("demo") === "signed" && PhoneAPI.mode() === "demo") {
    D("signin", { email: "mika@example.com" }); D("pair", { code: "123456" });
    if (Q.get("day")) { D("answer", { id: "i2", choice: "Fill the frame" }); D("approve", { id: "i1" }); D("answer", { id: "i5", choice: "Go on" }); }
    if (Q.get("day") === "ready") ["v1", "v2", "v4", "v6"].forEach(function (v) { D("stop", { video: v }); });
  }
  start.then(function () { return load(); }).then(function () { if (Q.get("news")) setTimeout(function () { banner(S.lead.lines.filter(function (l) { return l.video === "v3"; })[0]); }, 400); setInterval(load, 2000); });
})();
