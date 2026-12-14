// Offline cache for LN Pins. Bump VERSION when app files change.
// Same origin as Ana's Book (hawnzs.github.io): only ever touch caches named 'ln-pins-*'.
var VERSION = 'ln-pins-app-2';
var IMG = 'ln-pins-img';
var FILES = ['./', './index.html', './catalog.json', './manifest.webmanifest', './icon-180.png', './icon-192.png', './icon-512.png', './getnuts-s15.webp'];

self.addEventListener('install', function (e) {
  e.waitUntil(caches.open(VERSION).then(function (c) { return c.addAll(FILES); }).then(function () { return self.skipWaiting(); }));
});
self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (keys) {
    return Promise.all(keys.filter(function (k) { return k.indexOf('ln-pins-app-') === 0 && k !== VERSION; }).map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});
self.addEventListener('fetch', function (e) {
  var req = e.request, url = new URL(req.url);
  if (req.method !== 'GET') return;
  // Leen product photos: keep a copy so the inventory works offline (CORS only, never opaque)
  if (url.hostname === 'cdn.shopify.com' && req.mode === 'cors') {
    e.respondWith(caches.open(IMG).then(function (c) {
      return c.match(req).then(function (hit) {
        return hit || fetch(req).then(function (res) { if (res.ok) c.put(req, res.clone()); return res; });
      });
    }));
    return;
  }
  if (url.origin !== self.location.origin) return; // Leen catalog feed etc: network only
  // app files: network first, cache as fallback
  e.respondWith(fetch(req).then(function (res) {
    if (res.ok) { var copy = res.clone(); caches.open(VERSION).then(function (c) { c.put(req, copy); }); }
    return res;
  }).catch(function () { return caches.match(req).then(function (hit) { return hit || caches.match('./index.html'); }); }));
});
