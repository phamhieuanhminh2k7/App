// The phone as ONE talk with the lead agent. Everything on screen is drawn from PhoneAPI.state(); this page keeps only what is about the
// screen itself: which sheet is open, what the next words are about, a file on its way.
(function () {
  var Q = new URLSearchParams(location.search), root = document.getElementById("app"), S = null, busy = {}, later = {}, about = null, opened = null, seen = {}, quick = false, sent = [], held = null, drawn = [], wait = 0, from = 1e9, first = true, top = "", layer = null;
  var $ = function (s, e) { return (e || document).querySelector(s); }, esc = function (s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); };
  var by = function (L, id) { return (L || []).filter(function (x) { return x.id === id; })[0]; }, sleep = function (ms) { return new Promise(function (f) { setTimeout(f, ms); }); };
  var make = function (h) { var d = document.createElement("div"); d.innerHTML = h; return d.firstElementChild; };
  var I = {}, P = { user: '<circle cx="12" cy="8.5" r="3.7"/><path d="M4.8 20c.8-3.7 3.6-5.6 7.2-5.6s6.4 1.9 7.2 5.6"/>', plus: '<path d="M12 5v14M5 12h14"/>', up: '<path d="M12 19V5.5M6 11l6-6 6 6"/>', down: '<path d="M12 5v13.5M6 13l6 6 6-6"/>', x: '<path d="M6 6l12 12M18 6L6 18"/>',
    next: '<path d="M9.5 5.5L16 12l-6.500 6.500"/>', back: '<path d="M14.500 5.500L8 12l6.500 6.500"/>', ok: '<path d="M5 12.500l4.500 4.500L19 7.500"/>', play: '<path d="M8 5.200v13.600a.6.6 0 0 0 .9.5l11-6.800a.6.6 0 0 0 0-1L8.900 4.700a.6.6 0 0 0-.9.5z"/>', file: '<path d="M6.500 3.500h7.500l4 4v13h-11.500zM14 3.500v4h4"/>' };
  Object.keys(P).forEach(function (k) { I[k] = '<svg viewBox="0 0 24 24" aria-hidden="true">' + P[k] + "</svg>"; });
  var BEAT = '<span class="beat"><i></i><i></i><i></i></span>';
  var theme = function (t) { document.documentElement.setAttribute("data-theme", t); try { localStorage.setItem("phone.theme", t); } catch (e) { } };
  var kept = ""; try { kept = localStorage.getItem("phone.theme") || ""; } catch (e) { } theme(Q.get("theme") || kept || "dark");
  if (Q.get("pc")) PhoneAPI.connect(Q.get("pc"));
  var demo = function () { return PhoneAPI.mode() === "demo"; };

  // ---- words, kept short
  var one = function (t) { var m = String(t || "").match(/^.*?[.?!](?=\s|$)/); return m ? m[0] : String(t || ""); };
  var clock = function (n) { n = Math.max(0, Math.round(n || 0)); return Math.floor(n / 60) + ":" + ("0" + n % 60).slice(-2); };
  var hm = function (d) { return ("0" + d.getHours()).slice(-2) + ":" + ("0" + d.getMinutes()).slice(-2); };
  var day = function (at) { var d = new Date(at), a = new Date(), n = Math.round((new Date(a.getFullYear(), a.getMonth(), a.getDate()) - new Date(d.getFullYear(), d.getMonth(), d.getDate())) / 864e5); return (n < 1 ? "Today" : n === 1 ? "Yesterday" : d.toLocaleDateString("en-GB", { day: "numeric", month: "long" })) + " " + hm(d); };
  var ago = function (at) { var m = Math.round((Date.now() - new Date(at)) / 6e4); return m < 1 ? "now" : m < 60 ? m + " min" : m < 1440 ? Math.round(m / 60) + " h" : Math.round(m / 1440) + " d"; };
  var video = function (id) { return by(S.videos, id); }, name = function (id) { return (video(id) || {}).title || ""; }, item = function (id) { return by(S.inbox, id); };
  var thing = function (i) { var m = i.resource && by((video(i.video) || {}).materials, i.resource); return m ? m.name : ""; }, low = function (t) { return t ? t[0].toLowerCase() + t.slice(1) : ""; };
  var title = function (i) { return i.kind === "approve" ? "Approve " + (thing(i) ? low(thing(i)) : "this") + "?" : i.title; };
  var price = function (i) { var m = String(i.cost || "").match(/about [\d,]+ credits/i); return m && i.kind !== "question" ? m[0][0].toUpperCase() + m[0].slice(1) : i.kind === "question" && !i.waits ? one(i.cost) : ""; };
  var lead = function () { return S.lead || { name: "Lead", state: "", now: "", lines: [] }; };
  var working = function () { return S.videos.filter(function (v) { return v.state === "working"; }); };
  var share = function (v) { var A = v.agents || []; return v.state === "done" ? 1 : A.length ? A.reduce(function (n, a) { return n + (a.state === "done" ? 1 : a.state === "waiting" ? 0 : +a.share || 0); }, 0) / A.length : 0; };
  var pc = function () { return S.pc.state === "on" ? "" : S.pc.state === "asleep" ? "The PC is asleep" : "The PC is off"; };
  var now = function () { var n = working().length; return pc() || String(lead().now || "").replace(/^Watching \d+ videos?$/, n ? "Watching " + n + (n > 1 ? " videos" : " video") : "Nothing running"); };

  // ---- the pieces of the talk
  var kind = function (v) { return "k" + Math.max(0, S.projects.map(function (p) { return p.id; }).indexOf(v.project)) % 3; };
  var cover = function (v) { return '<div class="cover ' + kind(v) + '"><div class="play">' + I.play + '</div><div class="name">' + esc(v.title) + '</div></div>'; };
  var bar = function (n) { return '<div class="bar"><i style="transform:scaleX(' + Math.max(.01, n).toFixed(3) + ')"></i></div>'; };
  var making = function (v) { var w = { working: "", waiting: "Waits for you", stopped: "Stopped", failed: "Stopped", "new": "Not started" }[v.state] || "", p = Math.round(share(v) * 100) + "%"; return '<div class="make ' + (v.state === "working" ? "" : "still") + '">' + (v.state === "working" ? BEAT : "") + bar(share(v)) + "<span>" + (w || p) + "</span></div>"; };
  var choices = function (i) {
    var C = i.choices || [], b = function (c, k) { return '<button class="btn ' + k + (busy[i.id] === c ? " hit" : "") + '" data-do="answer" data-id="' + esc(i.id) + '" data-choice="' + esc(c) + '">' + esc(c) + (c === i.guess ? "<small>My guess</small>" : "") + "</button>"; };
    if (i.kind === "approve") return '<div class="two"><button class="btn" data-do="notyet" data-id="' + esc(i.id) + '">Not yet</button><button class="btn main' + (busy[i.id] ? " hit" : "") + '" data-do="approve" data-id="' + esc(i.id) + '">Yes</button></div>';
    if (C.length === 2 && C[0].length + C[1].length < 26 && !i.guess) return '<div class="two">' + b(C[1], "") + b(C[0], "main") + "</div>";
    if (i.kind === "give") return '<div class="two"><button class="btn main" data-do="pick" data-video="' + esc(i.video) + '" data-need="' + esc(i.needs || "") + '">Send it</button></div>';
    return '<div class="pick">' + (C.length ? C.map(function (c) { return b(c, c === i.guess ? "guess" : ""); }).join("") : '<button class="btn mid" data-do="answer" data-id="' + esc(i.id) + '" data-choice="Seen">Seen</button>') + "</div>";
  };
  var card = function (i) {
    if (!i.open) return '<button class="done" data-go="#read/' + esc(i.id) + '">' + I.ok + "<div><b>" + esc(i.kind === "approve" ? (thing(i) || "It") + " approved" : i.answer) + "</b></div></button>";
    if (later[i.id]) return '<button class="done open" data-do="reopen" data-id="' + esc(i.id) + '"><div><b>' + esc(thing(i) || title(i)) + ": not yet</b></div>" + I.next + "</button>";
    if (opened !== i.id) return '<button class="done wait" id="c-' + esc(i.id) + '" data-do="reopen" data-id="' + esc(i.id) + '"><i class="dot"></i><div><b>' + esc(title(i)) + "</b></div>" + I.next + "</button>";
    var pr = price(i), ap = i.kind === "approve";
    return '<div class="card' + (busy[i.id] ? " busy" : "") + '" id="c-' + esc(i.id) + '">' + (ap ? "<div>" : '<button class="more" data-go="#read/' + esc(i.id) + '">') + '<div class="of">' + esc(name(i.video)) + '</div><div class="t"><h2>' + esc(title(i)) + "</h2>" + (ap ? "" : I.next) + "</div>" + (ap ? "</div>" : "</button>") +
      (pr ? "<p>" + esc(pr) + "</p>" : "") + (ap ? '<button class="read" data-go="#read/' + esc(i.id) + '"><span>Read ' + esc(low(thing(i)) || "it") + "</span>" + I.next + "</button>" : "") + choices(i) + "</div>";
  };
  var filed = function (l) { var f = sent.filter(function (x) { return x.label === l.file; })[0], n = f && f.size ? f.have / f.size : 0;
    return '<div class="file"><div class="n">' + I.file + "<span>" + esc(l.file) + "</span></div>" + (f && f.state === "going" ? '<div class="go">' + bar(n) + "<span>" + Math.round(n * 100) + "%</span></div>" : f && f.state === "done" ? '<div class="go">' + I.ok + "<span>On the PC</span></div>" : f && f.state === "bad" ? '<div class="go"><span>Did not arrive</span></div>' : "") + "</div>"; };
  var line = function (l, newest, before) {
    var v = l.video && video(l.video), i = l.card && item(l.card);
    if (l.who === "you") return '<div class="line you">' + (v ? '<div class="about">' + esc(v.title) + "</div>" : "") + (l.file ? filed(l) : "") + (l.text ? '<div class="bubble">' + esc(l.text) + "</div>" : "") + "</div>";
    var f = before && before.file && sent.filter(function (x) { return x.label === before.file && x.video && !x.known; })[0];
    return '<div class="line lead' + (newest && i && i.open && opened === i.id && !later[i.id] ? " alone" : "") + '">' + (l.text ? '<div class="say">' + esc(l.text) + "</div>" : "") + (v ? v.state === "done" ? '<button class="open" data-go="#watch/' + esc(v.id) + '" aria-label="Open the video">' + cover(v) + "</button>" : making(v) : "") + (i ? card(i) : "") + (f ? '<div class="done">' + I.ok + "<div><b>" + esc(name(f.video)) + "</b></div></div>" : "") + "</div>";
  };
  var asks = function (f) {                                                       // a file without its video yet: the lead asks, the videos are the choices
    var L = S.videos.filter(function (v) { return v.state !== "done"; }).sort(function (a, b) { return ((b.needs || []).length ? 1 : 0) - ((a.needs || []).length ? 1 : 0); }), most = f.all ? L.length : 3;
    return '<div class="line lead ask"><div class="pick" style="margin-top:-14px">' + L.slice(0, most).map(function (v) { return '<button class="btn" data-do="file" data-video="' + esc(v.id) + '">' + esc(v.title) + "</button>"; }).join("") + (L.length > most ? '<button class="btn" data-do="allvideos">Another one</button>' : "") + "</div></div>";
  };

  // ---- drawing the talk: only what changed is touched, so nothing jumps and what is new can move
  var near = function () { var t = $(".talk"); return !t || t.scrollHeight - t.scrollTop - t.clientHeight < 90; };
  var bottom = function (soft) { var t = $(".talk"); if (t) t.scrollTo({ top: t.scrollHeight, behavior: soft && !matchMedia("(prefers-reduced-motion:reduce)").matches ? "smooth" : "auto" }); };
  var settle = function (old, neu) {                                             // a card takes its quiet form: the height follows in a short move
    var a = old.offsetHeight; old.replaceWith(neu); if (quick) return; var b = neu.offsetHeight; if (Math.abs(a - b) < 4 || !neu.animate || matchMedia("(prefers-reduced-motion:reduce)").matches) return;
    neu.style.overflow = "hidden"; neu.animate([{ height: a + "px" }, { height: b + "px" }], { duration: 220, easing: "cubic-bezier(.2,.7,.2,1)" }).onfinish = function () { neu.style.overflow = ""; };
  };
  function shell() {
    top = "talk"; drawn = []; first = true;
    root.innerHTML = '<div class="page" id="talk"><div class="head"><button class="who" data-go="#working"><b></b><span></span></button><button class="round" data-go="#account" aria-label="Account">' + I.user + '</button></div><div class="talk"><div class="lines"></div></div><div class="foot"><button class="pill" data-do="jump"></button><div class="to"></div><div class="write"><button class="round" data-do="pick" aria-label="Send files">' + I.plus + '</button><textarea rows="1" aria-label="Message"></textarea><button class="send none" data-do="say" aria-label="Send">' + I.up + "</button></div></div></div>";
    $(".talk").addEventListener("scroll", pill, { passive: true });
    var t = $("textarea"); t.addEventListener("input", grow); t.addEventListener("keydown", function (e) { if (e.key === "Enter" && !e.shiftKey && !e.isComposing && matchMedia("(pointer:fine)").matches) { e.preventDefault(); say(); } });
  }
  function grow() { var t = $("textarea"); t.style.height = "48px"; t.style.height = Math.min(144, t.scrollHeight) + "px"; $(".send").classList.toggle("none", !t.value.trim()); }
  function to() { var e = $(".to"), t = $("textarea"); if (!e) return; e.innerHTML = about ? '<div class="re"><span>' + esc(about.label) + '</span><button class="round" data-do="drop" aria-label="Close">' + I.x + "</button></div>" : ""; t.placeholder = about ? about.ask : "Message " + lead().name; }
  function talk() {
    if (top !== "talk") shell();
    var b = $(".who b"), st = $(".who span"), h = esc(lead().name) + '<i class="dot ' + esc(S.pc.state) + '"></i>', w = (working().length && !pc() ? BEAT : "") + esc(now());
    if (b._h !== h) b.innerHTML = b._h = h; if (st._h !== w) st.innerHTML = st._h = w;
    var L = lead().lines, box = $(".lines"), was = near(), last = null, want = [], n = held == null ? L.length : Math.min(held, L.length);
    var C = L.slice(0, n).filter(function (l) { var i = l.card && item(l.card); return i && i.open; }), nw = C[C.length - 1];    // one decision stands open at a time: the newest, or the one he tapped
    if (nw && !seen[nw.card]) { seen[nw.card] = 1; if (!first || !opened) opened = nw.card; }
    box.classList.toggle("room", C.filter(function (l) { return !later[l.card]; }).length > (nw && nw === L[n - 1] ? 1 : 0));
    L.slice(0, n).forEach(function (l, k) { if (!last || day(last).split(" ")[0] !== day(l.at).split(" ")[0] || new Date(l.at) - new Date(last) > 72e5) want.push(["d" + k, '<div class="day">' + esc(day(l.at)) + "</div>"]); last = l.at; want.push(["l" + k, line(l, k === L.length - 1 && !wait && !sent.some(function (x) { return x.state === "ask"; }), L[k - 1])]); });
    var f = sent.filter(function (x) { return x.state === "ask"; })[0]; if (wait) want.push(["typing", '<div class="line typing">' + BEAT + "</div>"]); else if (f) want.push(["ask", asks(f)]);
    var had = {}; drawn.forEach(function (d) { had[d[0]] = d; }); var keep = {}; want.forEach(function (x) { keep[x[0]] = 1; });
    drawn.forEach(function (d) { if (!keep[d[0]]) d[2].remove(); });
    var grew = false; drawn = want.map(function (x, k) {
      var o = had[x[0]], e;
      if (o && o[1] === x[1]) e = o[2]; else { e = make(x[1]); if (o) { var i1 = $(".file .bar i", o[2]), i2 = $(".file .bar i", e); if (i1 && i2) { i1.style.transform = i2.style.transform; $(".go span", o[2]).textContent = $(".go span", e).textContent; e = o[2]; } else settle(o[2], e); } else { box.insertBefore(e, box.children[k] || null); if (!first) { e.classList.add("in"); grew = true; } } }
      return [x[0], x[1], e]; });
    if (first) from = L.length;
    room(); setTimeout(room, 240);
    if (first) bottom(); else if (grew && was) bottom(true);
    if (first) { first = false; to(); } pill();
  }
  function room() {                                                             // what he just sent, and its answer, get the screen to themselves; the older talk lies above
    var k = -1, t = $(".talk"); lead().lines.forEach(function (l, n) { if (n >= from && l.who === "you") k = n; }); if (!t || k < 0) return;
    var a = drawn.filter(function (d) { return d[0] === "l" + k; })[0], z = drawn[drawn.length - 1]; if (!a || !a[2].isConnected) return; drawn.forEach(function (d) { if (d !== a && d[2].style.marginTop) d[2].style.marginTop = ""; });
    var was = near(), h = z[2].getBoundingClientRect().bottom - a[2].getBoundingClientRect().top, m = Math.max(32, Math.round(t.clientHeight - h - parseFloat(getComputedStyle($(".lines")).paddingBottom)) + 6) + "px"; if (a[2].style.marginTop !== m) { a[2].style.marginTop = m; if (was) bottom(true); }
  }
  function open() { return lead().lines.slice(0, held == null ? undefined : held).filter(function (l) { var i = l.card && item(l.card); return i && i.open && !later[i.id]; }).map(function (l) { return document.getElementById("c-" + l.card); }).filter(Boolean); }
  function pill() {
    var p = $(".pill"), t = $(".talk"); if (!p || !t) return; var r = t.getBoundingClientRect(), up = [], dn = [];
    open().forEach(function (c) { var b = c.getBoundingClientRect(); if (b.top < r.top - 60) up.push(c); else if (b.top > r.bottom - 120) dn.push(c); });
    var L = up.concat(dn), plain = !L.length && !near(), h = L.length ? "<span>" + L.length + " to decide</span>" + (up.length ? I.up : I.down) : plain ? I.down : p._h || "";
    p._to = up.length ? up[up.length - 1] : dn[0] || null; if (p._h !== h) p.innerHTML = p._h = h; if (L.length || plain) { p.classList.toggle("plain", plain); p.setAttribute("aria-label", plain ? "To the newest" : L.length + " to decide"); }
    p.classList.toggle("show", (L.length > 0 || plain) && !about);
  }
  function show(id, soft) { var c = document.getElementById("c-" + id) || drawn.filter(function (d) { return d[1].indexOf("#read/" + id) > 0; }).map(function (d) { return d[2]; })[0], t = $(".talk"); if (!c) return; var y = c.getBoundingClientRect().top - t.getBoundingClientRect().top + t.scrollTop, room = t.clientHeight - c.offsetHeight; t.scrollTo({ top: y - Math.max(16, room / 2), behavior: soft ? "smooth" : "auto" }); if (soft) { c.classList.remove("lit"); void c.offsetWidth; c.classList.add("lit"); } pill(); }

  function stand(id) { delete later[id]; seen[id] = 1; opened = id; quick = true; talk(); quick = false; }

  // ---- what lies over the talk
  var head = function (t) { return "<header><h1>" + esc(t) + '</h1><button class="round" data-do="close" aria-label="Close">' + I.x + "</button></header>"; };
  var sheet = function (h) { return '<div class="over"><div class="shade" data-do="close"></div><div class="sheet" role="dialog">' + h + "</div></div>"; };
  function jobs() { var W = working(); return W.length ? W.map(function (v) { var a = v.agents.filter(function (x) { return x.state === "working" && x.work; })[0]; return '<div class="job"><b>' + esc(v.title) + "</b>" + making(v) + (a ? "<small>" + esc(a.work) + "</small>" : "") + "</div>"; }).join("") : '<div class="job"><b>Nothing is running.</b></div>'; }
  function over(where, id) {
    if (where === "read") {
      var i = item(id); if (!i) return null;
      var e = make(sheet(head(i.kind === "approve" ? thing(i) || "To approve" : title(i)) + '<div class="in-it ' + (i.kind === "approve" ? "words" : "") + '">' + (i.kind === "approve" ? "" : "<p>" + esc(i.text) + "</p>" + (i.cost ? '<p class="q">' + esc(i.cost) + "</p>" : "")) + "</div>" +
        (!i.open ? "" : '<div class="low">' + (i.kind === "approve" ? choices(i) : '<button class="btn mid" data-do="words" data-id="' + esc(i.id) + '">Answer in words</button>') + "</div>")));
      if (i.kind === "approve") PhoneAPI.resource(i.video, i.resource).then(function (r) { $(".in-it", e).innerHTML = String(r.text || "").split("\n").filter(Boolean).map(function (x) { return "<p>" + esc(x) + "</p>"; }).join("") + (i.cost && i.open ? '<p class="q" style="font-size:16px;line-height:24px;margin-top:24px">' + esc(i.cost) + "</p>" : ""); }, fail);
      return e;
    }
    if (where === "working") return make(sheet(head("In the making") + '<div class="in-it jobs">' + jobs() + "</div>"));
    if (where === "account") { var a = S.account, c = typeof a.credits === "number" ? a.credits.toLocaleString("en-US") : ""; return make('<div class="over"><div class="page side"><div class="top"><button class="round" data-do="close" aria-label="Back">' + I.back + '</button></div><div class="body"><h1>' + esc(a.name || "Account") + '</h1><div class="mail">' + esc(a.email) + "</div>" + (c ? '<div class="row"><b>' + c + "</b><span>credits left</span></div>" : "") + '<div class="row"><b>' + esc(S.pc.name) + '</b><span><i class="dot ' + esc(S.pc.state) + '"></i>' + ({ on: "On", asleep: "Asleep" }[S.pc.state] || "Off") + '</span></div><div class="fill"></div>' +
      (demo() ? '<div class="try"><button data-do="theme">Light or dark</button><button data-go="#lock">Lock screen</button></div>' : "") + '<button class="btn mid" data-do="signout">Sign out</button></div></div></div>'); }
    if (where === "watch") { var v = video(id); if (!v) return null; var u = PhoneAPI.preview(id), n = v.preview && v.preview.seconds || v.seconds;
      return make('<div class="over"><div class="page full"><div class="top"><button class="round" data-do="close" aria-label="Close">' + I.x + '</button></div><div class="stage">' + (u ? '<video src="' + esc(u) + '" controls playsinline></video>' : '<button class="open" data-do="play" data-n="' + n + '" aria-label="Play">' + cover(v) + "</button>") + "</div>" + (u ? "" : '<div class="time"><span>0:00</span>' + bar(0) + "<span>" + clock(n) + "</span></div>") + '<div class="low"><button class="btn mid" data-do="change" data-id="' + esc(id) + '">Change something</button></div></div></div>'); }
    return null;
  }
  function put(e) { if (layer) { var o = layer; o.classList.add("away"); setTimeout(function () { o.remove(); }, 210); } layer = e; if (e) root.appendChild(e); }

  // ---- the screens before the talk, and the lock
  function signin() { top = "signin"; root.innerHTML = '<form class="page gate"><h1>Sign in</h1><input class="mailin" type="email" placeholder="Email" autocomplete="email" aria-label="Email" required><button class="btn main mid">Continue</button><div class="bad" role="alert"></div></form>'; $("form").onsubmit = function (e) { e.preventDefault(); act("signin", { email: $(".mailin").value }); }; }
  function pair() {
    top = "pair"; root.innerHTML = '<div class="page gate"><h1>Code on your PC</h1><div class="code"><i></i><i></i><i></i><i></i><i></i><i></i><input inputmode="numeric" autocomplete="one-time-code" maxlength="6" aria-label="Code on your PC"></div><div class="bad" role="alert"></div></div>';
    var n = $(".code input"), d = function () { var t = n.value = n.value.replace(/\D/g, "").slice(0, 6); $(".code").classList.toggle("f", document.activeElement === n); root.querySelectorAll(".code i").forEach(function (e, k) { e.textContent = t[k] || ""; e.classList.toggle("at", k === Math.min(5, t.length)); }); if (t.length === 6 && !n.disabled) { n.disabled = true; PhoneAPI.do("pair", { code: t }).then(function () { if (demo()) hold(); return look(); }, function (e) { fail(e); n.disabled = false; n.value = ""; d(); n.focus(); }); } };
    n.oninput = n.onfocus = n.onblur = d; n.focus(); d();
  }
  function lock() {
    top = "lock"; var L = lead().lines.slice().reverse(), q = L.filter(function (l) { return l.card && item(l.card) && item(l.card).open; })[0], v = L.filter(function (l) { return l.video && (video(l.video) || {}).state === "done"; })[0], d = new Date();
    var bell = function (go, at, t) { return '<button class="bell" data-go="' + go + '"><span class="mark">' + BEAT + '</span><div><div class="h"><span>' + esc(lead().name) + "</span><small>" + ago(at) + "</small></div><p>" + esc(t) + "</p></div></button>"; };
    root.innerHTML = '<div class="page lock"><div class="date">' + d.toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long" }) + '</div><div class="clock">' + hm(d) + '</div><div class="fill"></div>' + (q ? bell("#card/" + q.card, q.at, title(item(q.card))) : "") + (v ? bell("#watch/" + v.video, v.at, v.text) : "") + '<div class="home"></div></div>';
  }

  // ---- the address says what is shown
  var hash = function () { return location.hash.replace(/^#/, "").split("/"); }, shown = null;
  function route() {
    if (!S) return; var h = hash(), key = h.join("/");
    if (h[0] === "lock") { put(null); if (top !== "lock") lock(); shown = key; return; }
    if (!S.signed) { layer = null; if (top !== "signin") signin(); shown = key; return; }
    if (!S.paired) { layer = null; if (top !== "pair") pair(); shown = key; return; }
    if (h[0] === "signin" || h[0] === "pair") { history.replaceState(null, "", "#talk"); h = ["talk"]; key = "talk"; }
    var fresh = top !== "talk"; if (fresh) layer = null; talk();
    if (key !== shown || fresh) { if (h[0] === "card" && item(h[1])) { stand(h[1]); } shown = key; put(over(h[0], h[1])); if (h[0] === "card") show(h[1]); if (h[0] === "talk" && h[1] === "day") { var y = root.querySelectorAll(".day"), t = $(".talk"); if (y.length) t.scrollTop = [].slice.call(y).filter(function (e) { return /Today/.test(e.textContent); })[0].offsetTop - t.offsetTop - 97; pill(); } }
    else if (h[0] === "working" && layer) { var j = $(".jobs", layer), n = jobs(); if (j._h !== n) j.innerHTML = j._h = n; }
  }
  var go = function (h) { if (location.hash === h) { shown = null; route(); } else location.hash = h; };
  var close = function () { go("#talk"); };

  // ---- the truth, every two seconds and after every action
  var tried = 0;
  function look() { var mine = ++tried; return PhoneAPI.state().then(function (s) { if (mine < tried) return; var old = S ? lead().lines.length : 0; S = s; var L = lead().lines; if (held != null && held >= L.length && !wait) held = null; if (held == null && old && L.length > old) arrive(L, old); route(); }, function (e) { if (S) fail(e); else { S = { signed: true, paired: false }; route(); fail(e); } }); }
  function banner(l) { var o = $(".banner"); if (o) o.remove(); var i = l.card && item(l.card), b = make('<button class="banner" data-go="' + (l.card ? "#card/" + esc(l.card) : "#talk") + '"><span class="mark">' + BEAT + "</span><div><b>" + esc(lead().name) + "</b><span>" + esc(i ? title(i) : l.text) + "</span></div></button>"); root.appendChild(b); setTimeout(function () { b.classList.add("away"); setTimeout(function () { b.remove(); }, 220); }, 5000); }
  function arrive(L, old) {                                                     // new lines: his own at once; the lead's after a short sign that it writes
    var k = old; while (k < L.length && L[k].who === "you") k++; if (k >= L.length) return;
    var away = !!(layer || hash()[0] === "lock"), up = !near() && L[k - 1] && L[k - 1].who !== "you" && !recent;
    if (away || up) { banner(L[L.length - 1]); return; } if (!demo()) return; held = k; wait = 1;
    setTimeout(function () { held = null; wait = 0; if (S) route(); }, 900);
  }
  function hold() { if (Q.has("still")) return; PhoneAPI.state().then(function (s) { held = s.lead.lines.length - 1; setTimeout(function () { wait = 1; route(); }, 2600); setTimeout(function () { held = null; wait = 0; var L = lead().lines; if (layer || top !== "talk") banner(L[L.length - 1]); route(); }, 4000); }); }
  function fail(e) { var b = $(".bad"); if (b) { b.textContent = e.message; return; } var o = $(".banner"); if (o) o.remove(); var n = make('<button class="banner" data-do="hide"><div><b>' + esc(e.message || e) + "</b></div></button>"); root.appendChild(n); setTimeout(function () { n.remove(); }, 4000); }
  var recent = false;
  function act(what, body) { recent = true; setTimeout(function () { recent = false; }, 1500); return PhoneAPI.do(what, body).then(function (r) { return look().then(function () { return r; }); }, function (e) { fail(e); throw e; }); }
  var mute = function () { };

  // ---- what a tap does
  function say() {
    var t = $("textarea"), x = t.value.trim(); if (!x) return; var a = about; about = null; t.value = ""; grow(); to(); bottom(true);
    (a && a.answer ? act("answer", { id: a.answer, choice: "", text: x }) : (opened = null, act("say", { text: x, file: "", video: a && a.video || "" }))).then(function () { if (a && a.later) { later[a.later] = 1; route(); } bottom(true); }, function () { t.value = x; about = a; to(); grow(); });
  }
  function talkabout(a) { about = a; close(); setTimeout(function () { to(); pill(); $("textarea").focus({ preventScroll: true }); }, 30); }
  function pick(v, need) { var f = document.createElement("input"); f.type = "file"; f.multiple = true; f.id = "pick"; f.hidden = true; f.onchange = function () { var L = [].slice.call(f.files); f.remove(); if (L.length) give(L, v, need); }; f.oncancel = function () { f.remove(); }; var o = $("#pick"); if (o) o.remove(); document.body.appendChild(f); if (!Q.has("nopick")) f.click(); }
  function give(L, v, need) { var x = { files: L, label: L[0].name + (L.length > 1 ? " and " + (L.length - 1) + " more" : ""), state: "ask", known: !!v, have: 0, size: L.reduce(function (n, f) { return n + f.size; }, 0) }; sent = sent.filter(function (o) { return o.state !== "ask"; }); sent.push(x); opened = null; act("say", { text: "", file: x.label, video: v || "" }).then(function () { bottom(true); if (v) send(x, v, need); }, function () { x.state = "bad"; }); }
  function send(x, v, need) {
    x.state = "going"; x.video = v; route(); var base = 0, n = (video(v).needs || [])[0]; need = need || (n ? n.id : "");
    x.files.reduce(function (p, f, k) { return p.then(function () { return PhoneAPI.upload(v, f, k ? "" : need, function (h) { x.have = base + h.have; if (S && top === "talk") talk(); }); }).then(function () { base += f.size; }); }, Promise.resolve()).then(function () { x.state = "done"; return look(); }, function (e) { x.state = "bad"; route(); fail(e); });
  }
  var playing = 0;
  function play(b) { var c = $(".cover", b), n = +b.dataset.n || 1, i = $(".time i"), s = $(".time span"); if (playing) { clearInterval(playing); playing = 0; c.classList.remove("going"); return; } c.classList.add("going"); var t = (+b.dataset.at || 0); playing = setInterval(function () { t += .1; if (t >= n || !document.contains(b)) { clearInterval(playing); playing = 0; t = 0; c.classList.remove("going"); } b.dataset.at = t; i.style.transform = "scaleX(" + t / n + ")"; s.textContent = clock(Math.floor(t)); }, 100); }
  var T = {
    close: close, hide: function (b) { b.remove(); }, say: say, drop: function () { about = null; to(); pill(); }, play: play, pick: function (b) { pick(b.dataset.video, b.dataset.need); },
    jump: function (b) { if (b._to) { var id = b._to.id.slice(2); stand(id); show(id, true); } else bottom(true); },
    answer: function (b) { var id = b.dataset.id, c = b.dataset.choice; if (busy[id]) return; busy[id] = c; route(); if (layer) close(); act("answer", { id: id, choice: c, text: "" }).then(function () { delete busy[id]; route(); }, function () { delete busy[id]; route(); }); },
    approve: function (b) { var id = b.dataset.id; if (busy[id]) return; busy[id] = "yes"; route(); if (layer) close(); act("approve", { id: id }).then(function () { delete busy[id]; route(); }, function () { delete busy[id]; route(); }); },
    notyet: function (b) { var i = item(b.dataset.id); talkabout({ label: thing(i) || title(i), ask: "What should change?", video: i.video, later: i.id }); },
    reopen: function (b) { delete later[b.dataset.id]; opened = b.dataset.id; route(); }, words: function (b) { var i = item(b.dataset.id); talkabout({ label: title(i), ask: "Your answer", answer: i.id }); },
    change: function (b) { talkabout({ label: name(b.dataset.id), ask: "What should change?", video: b.dataset.id }); },
    file: function (b) { var x = sent.filter(function (f) { return f.state === "ask"; })[0]; if (x) send(x, b.dataset.video); }, allvideos: function () { sent.forEach(function (f) { f.all = 1; }); route(); },
    theme: function () { theme(document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark"); }, signout: function () { act("signout").then(function () { go("#signin"); }, mute); }
  };
  root.addEventListener("click", function (e) { var b = e.target.closest("[data-go],[data-do]"); if (!b || !root.contains(b)) return; if (b.classList.contains("banner")) b.remove(); if (b.dataset.go) go(b.dataset.go); else T[b.dataset.do](b); });
  addEventListener("keydown", function (e) { if (e.key === "Escape" && layer) close(); }); addEventListener("hashchange", function () { route(); });
  var fit = function () { var v = window.visualViewport, was = near(); document.documentElement.style.setProperty("--h", (v ? v.height : innerHeight) + "px"); root.style.top = (v ? v.offsetTop : 0) + "px"; if (was) bottom(); };
  if (window.visualViewport) { visualViewport.addEventListener("resize", fit); visualViewport.addEventListener("scroll", fit); } addEventListener("resize", fit); fit();
  (Q.get("demo") === "signed" && demo() ? PhoneAPI.do("signin", { email: "" }).then(function () { return PhoneAPI.do("pair", { code: "000000" }); }) : Promise.resolve()).then(look).then(function () { (function again() { setTimeout(function () { (document.hidden ? Promise.resolve() : look()).then(again, again); }, 2000); })(); });
})();
