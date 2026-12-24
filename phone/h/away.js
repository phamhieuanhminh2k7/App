// The phone away from home: behind the relay (relay/README.md) every request to the PC is signed with a key the relay never sees, and this phone can be
// told when something waits. At home, straight at the PC, this does nothing. Loaded before api.js, which calls PhoneAway.fetch in place of fetch.
// The key comes in the address the PC shows (#key=..., a part no browser sends anywhere) or is typed by hand.
(function () {
  var KEY = "phone.away", off = 0, away = window.isSecureContext && /^[a-z2-7]{26}\./.test(location.hostname), key = "", asked = false;
  var plain = function (k) { return String(k || "").toUpperCase().replace(/[^A-Z0-9]/g, ""); }, hex = function (b) { return [].map.call(new Uint8Array(b), function (x) { return ("0" + x.toString(16)).slice(-2); }).join(""); }, utf = function (s) { return new TextEncoder().encode(s); };
  try { key = localStorage.getItem(KEY) || ""; } catch (e) { }
  var keep = function (k) { key = plain(k); try { localStorage.setItem(KEY, key); } catch (e) { } };
  var m = /[#&]key=([^&]+)/.exec(location.hash); if (m) { if (away) keep(decodeURIComponent(m[1])); history.replaceState(null, "", location.pathname + location.search); }
  var bytes = function (b) { return b == null ? Promise.resolve(new ArrayBuffer(0)) : typeof b === "string" ? Promise.resolve(utf(b)) : b.arrayBuffer ? b.arrayBuffer() : Promise.resolve(b); };
  var signed = function (path, o, body) {
    var at = Math.floor(Date.now() / 1000) + off, once = hex(crypto.getRandomValues(new Uint8Array(16)));
    return Promise.all([crypto.subtle.digest("SHA-256", body), crypto.subtle.importKey("raw", utf(key), { name: "HMAC", hash: "SHA-256" }, false, ["sign"])]).then(function (r) {
      return crypto.subtle.sign("HMAC", r[1], utf([(o.method || "GET").toUpperCase(), path, at, once, hex(r[0])].join("\n")));
    }).then(function (mac) { return fetch(path, Object.assign({}, o, { body: o.body == null ? undefined : body, headers: Object.assign({}, o.headers, { "X-Away": at + "." + once + "." + hex(mac) }) })); });
  };
  var send = function (url, o, again) {
    var u = new URL(url, location.href); o = o || {}; if (!away || u.origin !== location.origin) return fetch(url, o);
    return (key ? bytes(o.body).then(function (b) { return signed(u.pathname + u.search, o, b); }) : fetch(u.pathname + u.search, { headers: o.headers })).then(function (r) {
      var why = r.headers.get("X-Away") || "", c = /^clock (\d+)$/.exec(why); if (r.status !== 403 || !why || again) return r;
      if (c) { off = +c[1] - Math.floor(Date.now() / 1000); return send(url, o, true); }
      if (asked) return r; asked = true; var k = prompt("The key your PC shows in Settings, Phone"); if (!plain(k)) return r; keep(k); return send(url, o, true).then(function (r) { if (r.status === 403 && r.headers.get("X-Away") === "key") asked = false; return r; });      // a wrong one is asked for again
    });
  };
  var can = function () { return away && "serviceWorker" in navigator && "PushManager" in window && "Notification" in window; };
  var subscribe = function () {
    return fetch("/relay/push").then(function (r) { return r.ok ? r.json() : r.text().then(function (t) { throw new Error(t); }); }).then(function (k) {
      return navigator.serviceWorker.register("/sw.js").then(function () { return navigator.serviceWorker.ready; }).then(function (w) {
        var raw = Uint8Array.from(atob(k.key.replace(/-/g, "+").replace(/_/g, "/")), function (c) { return c.charCodeAt(0); });
        return w.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: raw });
      });
    }).then(function (s) { return window.PhoneAPI.do("push", { subscription: s.toJSON() }); });
  };
  window.PhoneAway = {
    away: away, fetch: send, key: keep,
    can: can,                                                                // false on an iPhone until the page is on the home screen and opened from there
    on: function () { return can() && Notification.permission === "granted" && localStorage.getItem("phone.push") === "1"; },
    push: function () { return Notification.requestPermission().then(function (p) { if (p !== "granted") throw new Error("Notifications are not allowed in this phone's settings."); return subscribe(); }).then(function () { localStorage.setItem("phone.push", "1"); }); },      // only from a touch
    quiet: function () { return window.PhoneAPI.do("push", { off: true }).then(function () { localStorage.removeItem("phone.push"); }); }
  };
  if (can()) {
    navigator.serviceWorker.addEventListener("message", function (e) { if (e.data && e.data.open) location.hash = "#" + e.data.open; });
    setTimeout(function () { if (window.PhoneAway.on()) subscribe().catch(function () { }); }, 4000);      // the phone's address at the push service can change
  }
})();
