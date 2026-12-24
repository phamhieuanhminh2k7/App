// The phone app's one door to the PC. A plain script (no modules, no build): it works from a file too.
// PhoneAPI.state() gives the whole picture; PhoneAPI.do(what, body) changes it; PhoneAPI.upload() sends a file in pieces.
// Two modes: "demo" (made-up data kept in this page; nothing is sent anywhere) and "live" (the PC's phone door, engine/phone_app.py).
// The shapes are the contract in SPEC.md: the demo and the PC answer in exactly the same form.
(function () {
  var KEY = "phone.link", link = {}; try { link = JSON.parse(localStorage.getItem(KEY) || "{}"); } catch (e) { }
  var min = function (n) { return new Date(Date.now() - n * 60000).toISOString(); };
  var A = function (id, name, kind, model, state, share, credits, work) { return { id: id, name: name, kind: kind, model: model, state: state, share: share, credits: credits, work: work }; };
  var demo = {
    v: 1, signed: false, paired: false,
    account: { name: "Mika Tran", email: "mika@example.com", plan: "Creator", credits: 41250, per_dollar: 1000, renews: "2027-01-14", spent_month: 18750,
      bills: [{ at: "2026-12-14", text: "Creator plan, 60,000 credits", amount: "$60.00" }, { at: "2026-11-14", text: "Creator plan, 60,000 credits", amount: "$60.00" }] },
    pc: { name: "Studio PC", state: "on", seen: min(0), working: 2, version: "2.0", limits: { five_hours: 56, week: 66 }, disk_free_gb: 212 },
    projects: [
      { id: "among", name: "Among Us Short", kind: "Gameplay short with a narrator", agents: 9, branch: "main", learnt: 3, cover: "" },
      { id: "mc", name: "Minecraft Short", kind: "Animated explainer filmed in Minecraft", agents: 7, branch: "main", learnt: 0, cover: "" },
      { id: "talk", name: "Talk Cut", kind: "Short cut from a long conversation", agents: 5, branch: "tighter-hooks", learnt: 1, cover: "" }],
    videos: [
      { id: "v1", project: "among", title: "I Guarded a Dead Button", state: "waiting", credits: 4413, expected: 7800, ceiling: 10000, seconds: 0, updated: min(4), preview: null,
        agents: [A("a1", "Reads the recording", "tool", "", "done", 1, 0, ""), A("a2", "Script writer", "model", "Opus 5.6", "waiting", 1, 1240, "The script waits for your approval"),
          A("a3", "Voice", "tool", "", "waiting", 0, 0, ""), A("a4", "Allocator", "model", "Sonnet 5.6", "waiting", 0, 0, ""), A("a5", "Cutter", "crew", "Sonnet 5.6", "waiting", 0, 0, ""),
          A("a6", "Effects", "model", "Sonnet 5.6", "waiting", 0, 0, ""), A("a7", "Side things", "model", "Sonnet 5.6", "waiting", 0, 0, ""), A("a8", "Captions", "tool", "", "waiting", 0, 0, ""), A("a9", "Final reviewer", "model", "Opus 5.6", "waiting", 0, 0, "")],
        materials: [{ id: "m1", name: "round 14 full.mp4", kind: "video", size: 3221225472, from: "you", v: 1 }, { id: "m2", name: "The script", kind: "text", size: 2140, from: "Script writer", v: 2, state: "approval" }, { id: "m3", name: "What happened in the game", kind: "list", size: 6800, from: "Reads the recording", v: 1 }] },
      { id: "v2", project: "mc", title: "Minecraft Recipes Are Broken", state: "working", credits: 5120, expected: 7600, ceiling: 9000, seconds: 22, updated: min(1), preview: { url: "", poster: "", seconds: 22 },
        agents: [A("b1", "Planner", "model", "Sonnet 5.6", "done", 1, 610, ""), A("b2", "Plan judge", "model", "Sonnet 5.6", "done", 1, 190, ""), A("b3", "Set builder", "crew", "Sonnet 5.6", "done", 1, 880, ""),
          A("b4", "Place judge", "crew", "Sonnet 5.6", "done", 1, 90, ""), A("b5", "Shot writer", "crew", "Sonnet 5.6", "working", 0.62, 3286, "Writing shot 21 of 33"), A("b6", "Films the stills", "tool", "", "working", 0.4, 0, "13 of 33 filmed"),
          A("b7", "Shot judge", "crew", "Sonnet 5.6", "asked", 0.29, 64, "Asked you one question"), A("b8", "Films the video", "tool", "", "waiting", 0, 0, ""), A("b9", "Film judge", "crew", "Sonnet 5.6", "waiting", 0, 0, "")],
        materials: [{ id: "m4", name: "script.txt", kind: "text", size: 3100, from: "you", v: 1 }, { id: "m5", name: "voice.mp3", kind: "sound", size: 1048576, from: "you", v: 1 }, { id: "m6", name: "The plan", kind: "list", size: 9100, from: "Planner", v: 2 }, { id: "m7", name: "Stills of the shots", kind: "pictures", size: 18874368, from: "Films the stills", v: 1 }] },
      { id: "v3", project: "talk", title: "Why most channels stall at 10k", state: "done", credits: 612, expected: 700, ceiling: 1500, seconds: 58, updated: min(190), preview: { url: "", poster: "", seconds: 58 },
        agents: [A("c1", "Transcript", "tool", "", "done", 1, 0, ""), A("c2", "Finds the moments", "model", "Opus 5.6", "done", 1, 310, ""), A("c3", "Cutter", "tool", "", "done", 1, 0, ""), A("c4", "Captions", "tool", "", "done", 1, 0, ""), A("c5", "Reviewer", "model", "Sonnet 5.6", "done", 1, 302, "")],
        materials: [{ id: "m8", name: "episode 41.mp4", kind: "video", size: 5905580032, from: "you", v: 1 }, { id: "m9", name: "The final video", kind: "video", size: 24117248, from: "Cutter", v: 3 }] },
      { id: "v4", project: "among", title: "The Vent Nobody Checked", state: "working", credits: 2980, expected: 7800, ceiling: 10000, seconds: 0, updated: min(2), preview: null,
        agents: [A("a1", "Reads the recording", "tool", "", "done", 1, 0, ""), A("a2", "Script writer", "model", "Opus 5.6", "done", 1, 1310, ""), A("a3", "Voice", "tool", "", "stopped", 0.55, 0, "Stopped at the daily voice limit. Goes on at 09:00."),
          A("a4", "Allocator", "model", "Sonnet 5.6", "working", 0.7, 420, "Giving each scene its footage"), A("a5", "Cutter", "crew", "Sonnet 5.6", "waiting", 0, 0, ""), A("a6", "Effects", "model", "Sonnet 5.6", "waiting", 0, 0, ""), A("a7", "Side things", "model", "Sonnet 5.6", "waiting", 0, 0, ""), A("a8", "Captions", "tool", "", "waiting", 0, 0, ""), A("a9", "Final reviewer", "model", "Opus 5.6", "waiting", 0, 0, "")],
        materials: [{ id: "m10", name: "round 15 full.mp4", kind: "video", size: 2791728742, from: "you", v: 1 }, { id: "m11", name: "The script", kind: "text", size: 2260, from: "Script writer", v: 1 }] },
      { id: "v5", project: "talk", title: "The one habit that fixed my editing", state: "new", credits: 0, expected: 700, ceiling: 1500, seconds: 0, updated: min(35), preview: null,
        agents: [A("c1", "Transcript", "tool", "", "waiting", 0, 0, ""), A("c2", "Finds the moments", "model", "Opus 5.6", "waiting", 0, 0, ""), A("c3", "Cutter", "tool", "", "waiting", 0, 0, ""), A("c4", "Captions", "tool", "", "waiting", 0, 0, ""), A("c5", "Reviewer", "model", "Sonnet 5.6", "waiting", 0, 0, "")],
        materials: [], needs: [{ id: "n1", name: "The conversation", kind: "video" }] },
      { id: "v6", project: "mc", title: "Every Minecraft Boat Is Wrong", state: "failed", credits: 1840, expected: 7600, ceiling: 9000, seconds: 0, updated: min(1300), preview: null,
        agents: [A("b1", "Planner", "model", "Sonnet 5.6", "done", 1, 640, ""), A("b2", "Plan judge", "model", "Sonnet 5.6", "done", 1, 200, ""), A("b3", "Set builder", "crew", "Sonnet 5.6", "failed", 0.3, 1000, "The PC went to sleep in the middle of its work"), A("b5", "Shot writer", "crew", "Sonnet 5.6", "waiting", 0, 0, "")],
        materials: [{ id: "m12", name: "script.txt", kind: "text", size: 2900, from: "you", v: 1 }] }],
    inbox: [
      { id: "i1", video: "v1", agent: "a2", kind: "approve", resource: "m2", title: "The script v2 waits for your approval", text: "Cold open on the dead button. 142 words, about 41 seconds at the narrator's pace. I kept the ending and changed only the two lines your note touched.", body: "I stood on a button that did nothing.\nFor four rounds.\nEverybody else ran tasks. I guarded a floor tile.\n...\nAnd the one time I stepped off, that was the round they needed it.", cost: "After your yes the voice is made (paid, about 900 credits) and five agents start from this text.", at: min(4), open: true },
      { id: "i2", video: "v2", agent: "b7", kind: "question", title: "Giant button: small and far, or filling the frame?", text: "In shot 4 the button is 3 blocks wide and the camera stands 14 blocks away. The words say \"a button the size of a house\".", choices: ["Fill the frame", "Keep it far, add a figure for size", "Leave it"], guess: "Fill the frame", waits: false, cost: "I go on with my guess in 10 minutes. A different answer later re-films 3 shots (about 240 credits).", at: min(2), open: true },
      { id: "i3", video: "v4", agent: "a3", kind: "told", title: "Stopped at the daily voice limit", text: "31 of 56 lines are spoken. The rest goes on by itself at 09:00. Nothing for you to do.", at: min(26), open: true },
      { id: "i4", video: "v2", agent: "b5", kind: "credits", title: "Above the expected credits", text: "Shot writer has used 3,286 credits; 2,400 were expected for this step. The ceiling of the video is 9,000.", choices: ["Go on", "Stop this video"], guess: "Go on", cost: "Stopping keeps everything made so far.", at: min(7), open: true },
      { id: "i5", video: "v6", agent: "b3", kind: "permission", title: "Go on after the PC slept?", text: "Set builder was cut off at 30 percent. 4 of 11 places are built and kept.", choices: ["Go on", "Rest this video"], cost: "Going on costs about 700 credits for the 7 places left.", at: min(1300), open: true },
      { id: "i6", video: "v5", agent: "c1", kind: "give", title: "The conversation is missing", text: "This video cannot start without its recording.", needs: "n1", at: min(35), open: true },
      { id: "i7", video: "v3", agent: "c5", kind: "told", title: "The video is finished", text: "58 seconds. I sent the cut back once for a caption that covered the speaker's mouth; it is repaired.", at: min(190), open: false, answer: "Seen" }],
    chats: {
      "v1/a2": [{ who: "you", text: "The second line is too slow. Get to the button faster.", at: min(31), reach: "video" }, { who: "Script writer", text: "Done with your note. I kept the rest and changed lines 2 and 3. The script v2 waits for your approval.", at: min(4) }],
      "v2/b7": [{ who: "Shot judge", text: "Shot 4: the giant button is small and far away, and the label \"1 BUTTON\" is cut off at the right edge. I sent it back to Shot writer.", at: min(9) }],
      "v3/c2": [{ who: "you", text: "Always open on the strongest sentence, not on the question that led to it.", at: min(400), reach: "always", reason: "People leave in the first two seconds" }, { who: "Finds the moments", text: "Kept as a rule of this project, with your reason. It held in this video: the cut opens on \"Most channels stall because they copy the wrong thing\".", at: min(398) }] },
    uploads: [],
    // the ONE agent the user talks with on the phone. It passes his words to the agents on the PC and brings back what they need from him.
    // a line may carry: card (an inbox id, drawn as a decision or approval inside the talk), video (an id, drawn as a small preview or progress), file (a name he sent)
    lead: { name: "Lead", state: "working", now: "Watching 2 videos", lines: [
      { who: "you", text: "Make the boat one next. Same style as the recipes video.", at: min(1310) },
      { who: "lead", text: "Started \"Every Minecraft Boat Is Wrong\" in Minecraft Short.", video: "v6", at: min(1309) },
      { who: "lead", text: "The PC went to sleep while the sets were being built. 4 of 11 are kept.", card: "i5", at: min(1300) },
      { who: "lead", text: "\"Why most channels stall at 10k\" is finished. 58 seconds.", video: "v3", at: min(190) },
      { who: "you", text: "The second line of the button script is too slow.", at: min(31) },
      { who: "lead", text: "Told the Script writer. It changed two lines and kept the rest.", card: "i1", at: min(4) },
      { who: "lead", text: "One thing in the recipes video:", card: "i2", at: min(2) }] }
  };
  // what the PC works out with one rule for every place (engine/standing.py), made here for the made-up data
  var stand = function (s) {
    s.inbox.forEach(function (i) { i.counts = !!i.open && i.kind !== "told" && !i.aside; });
    s.videos.forEach(function (v) { v.at_work = v.agents.some(function (g) { return g.state === "working"; }); v.can_stop = v.state === "working" || v.state === "waiting"; }); return s;
  };
  var sleep = function (ms) { return new Promise(function (f) { setTimeout(f, ms); }); };
  var find = function (L, id) { return L.filter(function (x) { return x.id === id; })[0]; };
  var D = {                                                                 // what each action does to the made-up data
    signin: function (a) { demo.signed = true; }, signout: function () { demo.signed = false; demo.paired = false; },
    pair: function (a) { if (!/^\d{6}$/.test(String(a.code || ""))) throw new Error("That code is not six digits."); demo.paired = true; }, unpair: function () { demo.paired = false; },
    approve: function (a) { var i = find(demo.inbox, a.id), v = find(demo.videos, i.video); i.open = false; demo.lead.lines.push({ who: "lead", text: "Approved. The next agents have started.", at: min(0) }); i.answer = "Approved"; v.state = "working"; find(v.agents, i.agent).state = "done"; var n = v.agents[v.agents.indexOf(find(v.agents, i.agent)) + 1]; if (n) { n.state = "working"; n.work = "Started after your yes"; } },
    answer: function (a) { var i = find(demo.inbox, a.id); i.open = false; demo.lead.lines.push({ who: "lead", text: "Done: " + (a.choice || a.text || "seen") + ".", at: min(0) }); i.answer = a.choice || a.text || "Seen"; var v = find(demo.videos, i.video), g = find(v.agents, i.agent); if (g && g.state === "asked") { g.state = "working"; g.work = "Going on with your answer"; } if (i.kind === "permission" && a.choice === "Go on") { v.state = "working"; g.state = "working"; } if (a.choice === "Stop this video") v.state = "stopped"; if (a.choice === "Rest this video") v.state = "parked"; },
    not_yet: function (a) { var i = find(demo.inbox, a.id); if (!i || !i.open) throw new Error("This is not asked any more."); i.aside = true; },      // it stays open: it can still be approved or answered
    note: function (a) { var k = a.video + "/" + a.agent, v = find(demo.videos, a.video), g = find(v.agents, a.agent); (demo.chats[k] = demo.chats[k] || []).push({ who: "you", text: a.text, at: min(0), reach: a.reach || "video", reason: a.reason || "" }); demo.chats[k].push({ who: g.name, text: a.reach && a.reach !== "video" ? "Kept as a rule (" + a.reach + ")" + (a.reason ? ", with your reason" : "") + ". I change only what it touches." : "Got it. I keep my work and change only what your note touches.", at: min(0) }); },
    say: function (a) { var L = demo.lead.lines, t = String(a.text || ""); L.push({ who: "you", text: t, file: a.file || "", video: a.video || "", at: min(0) }); L.push({ who: "lead", text: a.file ? "Got " + a.file + ". Which video is it for?" : /stop/i.test(t) ? "Which video should stop?" : "On it. I will come back when there is something to decide.", at: min(0) }); },
    run: function (a) { var v = find(demo.videos, a.video); v.state = "working"; var g = v.agents.filter(function (x) { return x.state !== "done"; })[0]; if (g) { g.state = "working"; g.work = "Started"; } }, stop: function (a) { find(demo.videos, a.video).state = "stopped"; },
    new_video: function (a) { var p = find(demo.projects, a.project), old = demo.videos.filter(function (v) { return v.project === a.project; })[0], id = "v" + (demo.videos.length + 1); demo.videos.unshift({ id: id, project: a.project, title: a.title || "New video", state: "new", credits: 0, expected: old ? old.expected : 0, ceiling: old ? old.ceiling : 0, seconds: 0, updated: min(0), preview: null, agents: (old ? old.agents : []).map(function (g) { return A(g.id, g.name, g.kind, g.model, "waiting", 0, 0, ""); }), materials: [] }); return { video: id }; }
  };
  var live = function (path, o) { o = o || {}; o.headers = Object.assign({ "X-Phone": link.token || "" }, o.headers || {}); return (window.PhoneAway ? PhoneAway.fetch : fetch)(link.base + "/phone/" + path, o).then(function (r) { if (r.status === 401) { link.token = ""; save(); } if (!r.ok) return r.text().then(function (t) { var e = new Error(t || "The PC did not answer (" + r.status + ")"); e.code = r.status; throw e; }); return r.json(); }, function () { var e = new Error("The PC cannot be reached."); e.code = 0; throw e; }); };      // e.code: the PC's answer, 0 when there was none
  // a <video> or an <img> sends no token, and a token does not belong into an address: they get a ticket, good for ten minutes and for one video.
  // state() asks for the ones it needs by itself and puts whole addresses into preview.url, preview.poster and cover.
  var tickets = {}, good = function (id) { var t = tickets[id]; return t && t.until > Date.now() + 120000 ? t : null; };
  var ask = function (ids, want) { return live("do/tickets", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ videos: ids, want: !!want }) }).then(function (r) { Object.keys(r.tickets).forEach(function (id) { var t = r.tickets[id]; tickets[id] = { ticket: t.ticket, until: Date.now() + t.seconds * 1000, ready: t.ready, say: t.say }; }); }); };
  var address = function (what, id) { var t = tickets[id]; return link.base && t && t.until > Date.now() ? link.base + "/phone/" + what + "?video=" + encodeURIComponent(id) + "&ticket=" + encodeURIComponent(t.ticket) : ""; };
  var whole = function (path) { var m = /[?&]video=([^&]+)/.exec(path || ""), t = m && tickets[decodeURIComponent(m[1])]; return !path ? "" : t ? link.base + path + "&ticket=" + encodeURIComponent(t.ticket) : ""; };
  var look = function (s) {
    var need = s.videos.filter(function (v) { return v.preview && (v.preview.url || v.preview.poster) && !good(v.id); }).map(function (v) { return v.id; });
    var fill = function () { s.videos.forEach(function (v) { if (v.preview) { v.preview.url = whole(v.preview.url); v.preview.poster = whole(v.preview.poster); } }); s.projects.forEach(function (p) { p.cover = whole(p.cover); }); return s; };
    return need.length ? ask(need).then(fill, fill) : fill();
  };
  var state = function () { var c = window.AbortController && new AbortController(), t = c && setTimeout(function () { c.abort(); }, 15000), end = function () { clearTimeout(t); }; return live("state", c ? { signal: c.signal } : {}).then(function (s) { end(); return look(s); }, function (e) { end(); throw e; }); };      // a PC that has gone to sleep answers nothing at all
  var save = function () { try { localStorage.setItem(KEY, JSON.stringify(link)); } catch (e) { } };
  window.PhoneAPI = {
    mode: function () { return link.base ? "live" : "demo"; },
    connect: function (base) { link = base ? { base: String(base).replace(/\/+$/, "") } : {}; tickets = {}; save(); },                 // "" goes back to the demo
    state: function () { return link.base ? state() : sleep(60).then(function () { return stand(JSON.parse(JSON.stringify(demo))); }); },
    do: function (what, body) {
      if (link.base) return live("do/" + what, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body || {}) }).then(function (r) { if (what === "pair" && r.token) { link.token = r.token; save(); } return r; });
      return sleep(120).then(function () { if (!D[what]) throw new Error("Unknown: " + what); var r = D[what](body || {}) || {}; demo.v++; r.ok = true; return r; });
    },
    // need: the id of the missing thing this file is for, or "" when nobody has said. heard({have, size, done}). Its end: {ok, id, done, used, problem}; used is false for
    // a file that arrived and is not used yet: it stands in state().uploads until do("give_file", {upload, need})
    upload: function (video, file, need, heard) {
      var size = file.size, name = file.name, PIECE = 4 * 1024 * 1024;
      if (!link.base) return (function step(have) { heard && heard({ have: have, size: size, done: have >= size }); if (have >= size) { var v = find(demo.videos, video); v.materials.push({ id: "m" + Date.now(), name: name, kind: /^video/.test(file.type) ? "video" : /^audio/.test(file.type) ? "sound" : /^image/.test(file.type) ? "picture" : "file", size: size, from: "you", v: 1 }); if (need) { v.needs = (v.needs || []).filter(function (n) { return n.id !== need; }); demo.inbox.forEach(function (i) { if (i.needs === need) { i.open = false; i.answer = "Given"; } }); } demo.v++; return Promise.resolve({ ok: true }); } return sleep(250).then(function () { return step(Math.min(size, have + Math.max(PIECE, size / 12))); }); })(0);
      return live("upload/start", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ video: video, name: name, size: size, need: need || "" }) }).then(function (u) {
        var bad = 0, last = u.have || 0;                                     // tries without a byte more, each a longer wait after the one before: a lift or a dark screen ends no upload
        var again = function (e) { if (++bad > 20 || /^(400|401|403|404|413)$/.test(e.code)) throw e; return sleep(Math.min(20000, 1500 * bad)).then(function () { return live("upload/" + u.id); }).then(step, again); };
        function step(r) {
          var have = r.have || 0; if (have > last) { bad = 0; last = have; } heard && heard({ have: have, size: size, done: !!r.done });
          if (r.done) return { ok: true, id: u.id, done: true, used: !!r.used, problem: r.problem || "" };
          if (have >= size) return again(new Error("The file is on the PC, but it could not be put into the video yet."));      // all of it is there; the PC is taking it in
          return live("upload/" + u.id + "?at=" + have, { method: "PUT", headers: { "Content-Type": "application/octet-stream" }, body: file.slice(have, have + PIECE) }).then(step, again);
        }
        return step(u); });
    },
    preview: function (video) { return address("preview", video); },          // an address for a <video>, good for some minutes; "" in the demo, and while there is no ticket yet
    poster: function (video) { return address("poster", video); },            // the same for an <img>
    watch: function (video) { return link.base ? ask([video], true).then(function () { var t = tickets[video] || {}; return { url: t.ready ? address("preview", video) : "", say: t.say || "" }; }) : sleep(60).then(function () { return { url: "", say: "" }; }); },      // he wants to see it now: a new ticket, and the PC makes the small copy if there is none (say: how far it is)
    resource: function (video, id) { return link.base ? live("resource?video=" + encodeURIComponent(video) + "&id=" + encodeURIComponent(id)) : sleep(60).then(function () { var i = demo.inbox.filter(function (x) { return x.resource === id; })[0]; return { text: i ? i.body : "(made-up material: nothing to show)" }; }); }
  };
})();
