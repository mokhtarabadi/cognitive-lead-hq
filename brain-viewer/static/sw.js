/* Sibling Docs: brain-viewer/README.md | Decisions: brain-viewer/DECISIONS.md
   Zero-cache notification service worker for Brain ACP Chat.
   No fetch handler and no offline response cache.
   Asset version ?v=21. */
"use strict";

self.addEventListener("install", function () {
  // Activate immediately so notification clicks work on the first visit.
  self.skipWaiting();
});

self.addEventListener("activate", function (event) {
  // Take control of existing chat tabs without caching their responses.
  event.waitUntil(self.clients.claim());
});

self.addEventListener("notificationclick", function (event) {
  var data = (event.notification && event.notification.data) || {};
  if (event.notification && typeof event.notification.close === "function") {
    event.notification.close();
  }
  event.waitUntil(
    self.clients.matchAll({ type: "window", includeUncontrolled: true }).then(function (list) {
      for (var i = 0; i < list.length; i++) {
        var client = list[i];
        if (typeof client.focus === "function") {
          client.focus();
        }
        if (data.session_id && typeof client.postMessage === "function") {
          client.postMessage({
            type: "bv-focus-session",
            session_id: String(data.session_id),
          });
        }
        return;
      }
      if (self.clients.openWindow) {
        return self.clients.openWindow("/");
      }
    })
  );
});
