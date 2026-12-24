// The service worker of the phone page: it shows a notification that the relay sent, and opens the app at that very thing when it is touched.
// It keeps nothing and answers no request of the page: what is seen always comes from the PC.
// A message is {title: the real question, body: the video's name, tag: the notification's id, open: "notifications/<id>" or "video/<id>"} (engine/phone_link.py).
self.addEventListener("install", function () { self.skipWaiting(); });
self.addEventListener("activate", function (e) { e.waitUntil(self.clients.claim()); });
self.addEventListener("push", function (e) {
  var m = {}; try { m = e.data.json(); } catch (x) { }
  if (!m.title) m = { title: "Something new on your PC", body: "", tag: "news", open: "notifications" };      // a push must always show something, or the phone takes the right away
  e.waitUntil(self.registration.showNotification(m.title, { body: m.body || "", tag: m.tag || "news", icon: "icon.png", data: { open: m.open || "notifications" } }));
});
self.addEventListener("notificationclick", function (e) {
  var to = String((e.notification.data || {}).open || "notifications"); e.notification.close();
  if (!/^(notifications|video)(\/[^\/?#]+)?$/.test(to)) to = "notifications";
  e.waitUntil(self.clients.matchAll({ type: "window", includeUncontrolled: true }).then(function (L) {
    if (!L.length) return self.clients.openWindow("/#" + to);
    L[0].postMessage({ open: to }); return L[0].focus();
  }));
});
